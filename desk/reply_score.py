from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

from .models import Activity

GOOD = [
    "We are sorry for the trouble. Your refund is approved and will reach you in 3 days.",
    "Sorry for the delay. Your order will be delivered tomorrow.",
    "We have fixed the problem. Please try again. Thank you for your patience.",
    "We apologize. We are sending a replacement today.",
    "Thank you for contacting us. We are happy to help you.",
    "Your payment is verified and the extra amount will be refunded today.",
    "Please share your order number so we can solve this quickly. Sorry for the trouble.",
    "We understand your problem and our team will call you within 24 hours.",
]
BAD = [
    "ok",
    "wait",
    "We cannot help you.",
    "This is not our problem.",
    "No refund will be given.",
    "It is your mistake.",
    "Do not message again.",
    "We do not know when it will come.",
]

model = make_pipeline(TfidfVectorizer(ngram_range=(1, 2)), LogisticRegression(C=10))
model.fit(GOOD + BAD, [1] * len(GOOD) + [0] * len(BAD))


@staff_member_required(login_url="login")
def my_score(request):
    texts = list(Activity.objects.filter(user=request.user, action="Reply")
                 .values_list("detail", flat=True))
    if not texts:
        return JsonResponse({"count": 0, "positive": 0, "negative": 0})
    positive = round(float(model.predict_proba(texts)[:, 1].mean()) * 100)
    return JsonResponse({"count": len(texts), "positive": positive, "negative": 100 - positive})
