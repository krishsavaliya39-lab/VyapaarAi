from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Flag, Ticket


def hidden_from(user, ticket):
    return not user.is_superuser and Flag.objects.filter(ticket=ticket).exclude(state="valid").exists()


admin_only = user_passes_test(lambda u: u.is_superuser, login_url="login")


@admin_only
def flagged(request):
    return render(request, "desk/flagged.html",
                  {"flags": with_drafts()})


@admin_only
@require_POST
def decide(request, pk, state):
    if state in ("valid", "rejected"):
        Flag.objects.filter(pk=pk).update(state=state)
    return redirect("/flagged/")


@staff_member_required(login_url="login")
@require_POST
def report(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    Flag.objects.update_or_create(ticket=ticket, defaults={
        "reason": "Reported by " + request.user.username, "state": "pending"})
    return redirect("dashboard")


def with_drafts():
    from .views import REPLIES
    flags = list(Flag.objects.select_related("ticket").order_by("-pk"))
    for f in flags:
        reply = REPLIES.get(f.ticket.category, REPLIES["General"])
        f.draft = f"Hello {f.ticket.name},\n\n{reply}\n\nTeam {settings.SHOP_NAME}"
    return flags
