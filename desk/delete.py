from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import get_object_or_404, redirect, render

from .models import Ticket


@user_passes_test(lambda u: u.is_superuser, login_url="login")
def delete_tickets(request):
    if request.method == "POST":
        ticket = get_object_or_404(Ticket, pk=request.POST.get("pk"))
        number = ticket.pk
        ticket.delete()
        messages.success(request, f"Ticket #{number} deleted.")
        return redirect("delete_tickets")
    return render(request, "desk/delete.html", {"tickets": Ticket.objects.order_by("-pk")})