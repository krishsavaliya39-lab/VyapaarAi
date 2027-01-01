import base64
from functools import lru_cache

import numpy as np
from django.conf import settings
from django.db.models.signals import post_delete
from django.dispatch import receiver
from PIL import Image

from .models import Ticket

FOLDER = settings.BASE_DIR / "uploads"

FIELD = """<script>
(() => {
  const form = [...document.querySelectorAll("form")].find(f => f.querySelector("textarea"));
  if (!form) return;
  form.enctype = "multipart/form-data";
  const box = document.createElement("div");
  box.innerHTML = '<label>Product photos (optional, up to 5, 5 MB each)<input type="file" name="photos" accept="image/*" multiple></label><div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(6rem,1fr));gap:.5rem;margin:.75rem 0"></div>';
  const button = form.querySelector("button:not([type=button])");
  button.parentNode.insertBefore(box, button);
  const input = box.querySelector("input"), preview = box.lastElementChild;
  input.onchange = () => {
    preview.replaceChildren();
    if (input.files.length > 5) { alert("Please choose up to 5 photos."); input.value = ""; return; }
    [...input.files].forEach(file => {
      const img = document.createElement("img");
      img.src = URL.createObjectURL(file);
      img.style.cssText = "width:100%;aspect-ratio:1;object-fit:cover;border-radius:8px;border:1px solid #dbe4e3";
      preview.appendChild(img);
    });
  };
})();
</script></body>"""


def photos_of(pk):
    return sorted(FOLDER.glob(f"{pk}.jpg")) + sorted(FOLDER.glob(f"{pk}_*.jpg"))


@lru_cache(maxsize=1)
def load_model():
    import keras
    return keras.models.load_model(settings.BASE_DIR / "ml" / "box_model.keras")


@receiver(post_delete, sender=Ticket)
def remove_photos(sender, instance, **kwargs):
    for path in photos_of(instance.pk):
        path.unlink(missing_ok=True)


def card(number, path):
    try:
        with Image.open(path) as image:
            small = np.array([image.resize((160, 160))], dtype="float32")
        ok = float(load_model().predict(small, verbose=0)[0][0])
        label, colour = ("OK", "#2e8b57") if ok >= 0.5 else ("Damaged", "#c93c3c")
        note = f"Model score {max(ok, 1 - ok):.0%}"
    except Exception:
        label, colour, note = "Not checked", "#6b7280", ""
    data = base64.b64encode(path.read_bytes()).decode()
    return (f'<figure style="margin:0;border:1px solid #dbe4e3;border-radius:12px;overflow:hidden;background:#fff">'
            f'<img src="data:image/jpeg;base64,{data}" alt="Customer photo {number}" '
            f'style="display:block;width:100%;height:13rem;object-fit:contain;background:#f3f6f6">'
            f'<figcaption style="padding:.6rem .8rem;border-top:4px solid {colour}">'
            f'<b style="color:{colour}">{label}</b><br><small>Photo {number}. {note}</small></figcaption></figure>')


def photo_panel(pk):
    paths = photos_of(pk)
    if not paths:
        return ""
    cards = "".join(card(n, p) for n, p in enumerate(paths, 1))
    return (f'<section class="narrow"><div class="panel"><h2>Customer photos ({len(paths)})</h2>'
            f'<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(13rem,1fr));gap:1rem">{cards}</div>'
            f'<p><small>Box check is a prototype, please check each photo yourself.</small></p></div></section>')


class TicketPhoto:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        sending = request.method == "POST" and request.path == "/"
        if sending:
            last = Ticket.objects.order_by("-pk").values_list("pk", flat=True).first() or 0
        response = self.get_response(request)
        if sending:
            self.save(request, last)
        elif request.path == "/":
            self.change(response, "</body>", FIELD)
        elif request.path == "/login/":
            self.change(response, ">Username:</label>", ">Staff ID:</label>")
        else:
            parts = request.path.strip("/").split("/")
            if len(parts) == 2 and parts[0] == "ticket" and parts[1].isdigit() and request.user.is_staff:
                panel = photo_panel(int(parts[1]))
                if panel:
                    self.change(response, "</main>", panel + "</main>")
        return response

    def save(self, request, last):
        ticket = Ticket.objects.filter(pk__gt=last, email=request.POST.get("email", "")).first()
        if not ticket:
            return
        for number, photo in enumerate(request.FILES.getlist("photos")[:5], 1):
            if photo.size > 5 * 1024 * 1024:
                continue
            try:
                image = Image.open(photo).convert("RGB")
                image.thumbnail((800, 800))
                FOLDER.mkdir(exist_ok=True)
                image.save(FOLDER / f"{ticket.pk}_{number}.jpg", "JPEG")
            except Exception:
                pass

    def change(self, response, old, new):
        if response.status_code != 200 or response.streaming:
            return
        head, found, tail = response.content.rpartition(old.encode())
        if found:
            response.content = head + new.encode() + tail
            if response.has_header("Content-Length"):
                response["Content-Length"] = str(len(response.content))

import threading

LOCK = threading.Lock()
old_save = TicketPhoto.save


def score(path):
    saved = path.with_suffix(".txt")
    with LOCK:
        if saved.exists():
            return float(saved.read_text())
        with Image.open(path) as image:
            small = np.array([image.resize((160, 160))], dtype="float32")
        ok = float(load_model().predict(small, verbose=0)[0][0])
        saved.write_text(str(ok))
        return ok


def card(number, path):
    try:
        ok = score(path)
        label, colour = ("OK", "#2e8b57") if ok >= 0.5 else ("Damaged", "#c93c3c")
        note = f"Model score {max(ok, 1 - ok):.0%}"
    except Exception:
        label, colour, note = "Not checked", "#6b7280", ""
    data = base64.b64encode(path.read_bytes()).decode()
    return (f'<figure style="margin:0;border:1px solid #dbe4e3;border-radius:12px;overflow:hidden;background:#fff">'
            f'<img src="data:image/jpeg;base64,{data}" alt="Customer photo {number}" '
            f'style="display:block;width:100%;height:13rem;object-fit:contain;background:#f3f6f6">'
            f'<figcaption style="padding:.6rem .8rem;border-top:4px solid {colour}">'
            f'<b style="color:{colour}">{label}</b><br><small>Photo {number}. {note}</small></figcaption></figure>')


def save_and_check(self, request, last):
    old_save(self, request, last)
    ticket = Ticket.objects.filter(pk__gt=last, email=request.POST.get("email", "")).first()
    if ticket:
        paths = photos_of(ticket.pk)
        threading.Thread(target=lambda: [card(1, p) for p in paths], daemon=True).start()


TicketPhoto.save = save_and_check


import re
from django.db.models.signals import pre_save

PROBLEM = re.compile(r"\b(missing|not|broken|damaged?|refund|wrong|late|crash\w*|problem)\b", re.I)


@receiver(pre_save, sender=Ticket)
def keep_problems(sender, instance, **kwargs):
    if instance.sentiment == "Positive" and PROBLEM.search(instance.message):
        instance.sentiment = "Neutral"
