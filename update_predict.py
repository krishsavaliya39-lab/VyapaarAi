"""Reply lakhta j customer rating no andaj."""
from pathlib import Path

page = Path("templates/desk/ticket.html")
urls = Path("vyapaar/urls.py")
if not (page.exists() and urls.exists() and Path("desk/stats.py").exists()):
    raise SystemExit("Aa file manage.py vala folder ma, update_dashboard.py pachhi chalavo.")

Path("desk/predict.py").write_text('''from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST

from .models import Feedback, Ticket


def rule_score(ticket, reply):
    text = reply.lower()
    score, tips = 50, []
    if any(w in text for w in ["sorry", "apolog", "thank"]):
        score += 15 if ticket.sentiment == "Negative" else 8
    else:
        tips.append("say sorry or thank you")
    if any(w in text for w in ["refund", "replace", "resolved", "fixed", "we will", "we have"]):
        score += 15
    else:
        tips.append("say what you will do")
    if any(w in text for w in ["today", "tomorrow", "hour", "days", "within"]):
        score += 12
    else:
        tips.append("give a time")
    if len(text.split()) < 12:
        score -= 20
        tips.append("write a little more")
    if any(w in text for w in ["your fault", "not our", "cannot help", "stupid"]):
        score -= 40
        tips.append("remove harsh words")
    return max(5, min(95, score)), tips


def ml_score(ticket, reply):
    """30 ratings (darek prakar na 8) thay tyare j ML."""
    rows, labels = [], []
    for f in Feedback.objects.select_related("ticket"):
        last = f.ticket.replies.order_by("-sent_at").first()
        if last:
            rows.append(f.ticket.message + " " + last.text)
            labels.append(f.happy)
    if len(labels) < 30 or min(labels.count(True), labels.count(False)) < 8:
        return None, len(labels)
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    model = make_pipeline(TfidfVectorizer(), LogisticRegression(class_weight="balanced"))
    model.fit(rows, labels)
    chance = model.predict_proba([ticket.message + " " + reply])[0][1]
    return round(100 * chance), len(labels)


@staff_member_required(login_url="login")
@require_POST
def predict(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    reply = request.POST.get("reply", "")[:3000]
    rule, tips = rule_score(ticket, reply)
    ml, count = ml_score(ticket, reply)
    return JsonResponse({"score": rule if ml is None else ml, "tips": tips,
                         "source": "rule estimate" if ml is None else f"ML, {count} ratings"})
''', encoding="utf-8")

html = page.read_text(encoding="utf-8-sig")
if 'id="guess"' not in html:
    if "{{ draft }}</textarea>" not in html:
        raise SystemExit("ticket.html ma reply box malyu nahi.")
    html = html.replace("{{ draft }}</textarea>", '''{{ draft }}</textarea>
<p id="guess" data-url="{% url 'predict' ticket.pk %}" aria-live="polite"></p>''')
    html = html.replace("{% endblock %}", '''<script>
const box = document.getElementById("draft"), out = document.getElementById("guess");
let timer;
async function check() {
  const body = new FormData(box.form);
  const res = await fetch(out.dataset.url, {method: "POST", body});
  if (!res.ok) { out.textContent = ""; return; }
  const d = await res.json();
  out.textContent = `Expected: ${d.score >= 60 ? "Happy" : d.score >= 40 ? "Unsure" : "Not happy"} (${d.score}%, ${d.source})`
    + (d.tips.length ? ". Tip: " + d.tips.join(", ") : "");
}
box.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(check, 500); });
check();
</script>
{% endblock %}''')
    page.write_text(html, encoding="utf-8")

u = urls.read_text(encoding="utf-8-sig")
if "desk.predict" not in u:
    urls.write_text(u + '\nfrom desk.predict import predict\nurlpatterns.insert(0, path("ticket/<int:pk>/predict/", predict, name="predict"))\n', encoding="utf-8")
print("Thai gayu. Server chalu kari Ctrl+F5 karo.")
