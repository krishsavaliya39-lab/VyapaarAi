from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render

from .models import Activity, StaffProfile


@staff_member_required(login_url="login")
def profile(request):
    mine = Activity.objects.filter(user=request.user)
    return render(request, "desk/profile.html", {
        "info": StaffProfile.objects.filter(user=request.user).first(),
        "replies": mine.filter(action="Reply").count(),
        "updates": mine.filter(action="Update").count()})
