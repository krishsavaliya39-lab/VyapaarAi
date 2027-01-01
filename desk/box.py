import base64
import io

import numpy as np
from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from PIL import Image


@staff_member_required(login_url="login")
def box_check(request):
    context = {}
    photo = request.FILES.get("photo")
    path = settings.BASE_DIR / "ml" / "box_model.keras"
    if request.method == "POST" and photo:
        if not path.exists():
            context["error"] = "Model is not trained yet."
        else:
            try:
                image = Image.open(photo).convert("RGB")
            except OSError:
                context["error"] = "Please upload a valid photo."
            else:
                import keras
                from .photo import load_model; model = load_model()
                small = np.array([image.resize((160, 160))], dtype="float32")
                ok = float(model.predict(small)[0][0])
                image.thumbnail((600, 600))
                buffer = io.BytesIO()
                image.save(buffer, format="JPEG")
                context = {"label": "OK" if ok >= 0.5 else "Damaged",
                           "score": f"{max(ok, 1 - ok):.0%}", "name": photo.name,
                           "image": base64.b64encode(buffer.getvalue()).decode()}
    return render(request, "desk/box.html", context)