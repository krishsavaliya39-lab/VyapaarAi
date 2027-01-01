from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render

from .models import Activity


@user_passes_test(lambda u: u.is_superuser, login_url="login")
def replied(request):
    logs = Activity.objects.filter(action="Reply").select_related("user", "ticket").order_by("-at")
    return render(request, "desk/replied.html", {"logs": logs})
