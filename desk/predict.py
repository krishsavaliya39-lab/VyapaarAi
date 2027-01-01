from django.contrib.admin.views.decorators import staff_member_required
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
