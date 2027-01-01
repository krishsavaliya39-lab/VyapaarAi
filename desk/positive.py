from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render

from .models import Ticket


@user_passes_test(lambda u: u.is_superuser, login_url="login")
def positive(request):
    tickets = Ticket.objects.filter(sentiment="Positive").order_by("-created_at")
    return render(request, "desk/positive.html", {"tickets": tickets})
