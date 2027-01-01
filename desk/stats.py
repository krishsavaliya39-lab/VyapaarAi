from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from django.db.models import Count
from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import get_object_or_404, redirect, render

from .models import Activity, Feedback, StaffProfile, Ticket


def pct(part, total):
    return round(100 * part / total) if total else 0


def work(user):
    mine = Activity.objects.filter(user=user)
    worked = set(mine.values_list("ticket_id", flat=True))
    solved = set(mine.filter(action="Update", detail__startswith="Resolved",
                             ticket__status="resolved").values_list("ticket_id", flat=True))
    rated = Feedback.objects.filter(staff=user)
    happy = rated.filter(happy=True).count()
    total = Ticket.objects.count()
    return {"total": total, "worked": len(worked), "solved": len(solved),
            "replies": mine.filter(action="Reply").count(),
            "worked_pct": pct(len(worked), total), "solved_pct": pct(len(solved), len(worked)),
            "rated": rated.count(), "happy_pct": pct(happy, rated.count()),
            "unhappy_pct": pct(rated.count() - happy, rated.count())}


def bars(column):
    rows = Ticket.objects.values(column).annotate(n=Count("id")).order_by("-n")
    total = Ticket.objects.count()
    return [(r[column], r["n"], pct(r["n"], total)) for r in rows]


def all_stats():
    total = Ticket.objects.count()
    rated = Feedback.objects.count()
    happy = Feedback.objects.filter(happy=True).count()
    solved = Ticket.objects.filter(status="resolved").count()
    staff = User.objects.filter(is_staff=True, is_superuser=False).order_by("pk")
    return {"cards": [("Total tickets", total), ("Open", Ticket.objects.filter(status="open").count()),
                      ("In progress", Ticket.objects.filter(status="progress").count()),
                      ("Resolved", solved),
                      ("High priority", Ticket.objects.filter(priority="high").count())],
            "solved_pct": pct(solved, total), "rated": rated, "happy_pct": pct(happy, rated),
            "unhappy_pct": pct(rated - happy, rated),
            "groups": [("Category", bars("category")), ("Sentiment", bars("sentiment"))],
            "staff": [(s, work(s)) for s in staff]}


@staff_member_required(login_url="login")
def dashboard(request):
    if request.user.is_superuser:
        return redirect("panel")
    status = request.GET.get("status", "")
    tickets = Ticket.objects.order_by("-created_at")
    tickets = tickets.filter(status=status) if status else tickets.exclude(status="resolved")
    return render(request, "desk/dashboard.html",
                  {"tickets": tickets, "status": status, "me": work(request.user),
                   "guess": expected(request.user)})


def track(request):
    if request.method == "POST" and "find" in request.POST:
        number = request.POST.get("number", "").strip().lstrip("#")
        email = request.POST.get("email", "").strip()
        found = Ticket.objects.filter(pk=number, email__iexact=email).first() if number.isdigit() else None
        if not found:
            messages.error(request, "No ticket matches that number and email.")
        request.session["track"] = found.pk if found else None
        return redirect("track")
    ticket = Ticket.objects.filter(pk=request.session.get("track")).first()
    rating = Feedback.objects.filter(ticket=ticket).first() if ticket else None
    if request.method == "POST" and ticket and not rating and request.POST.get("happy") in ("yes", "no"):
        last = Activity.objects.filter(ticket=ticket, action="Reply").order_by("-at").first()
        if last:
            Feedback.objects.create(ticket=ticket, staff=last.user, happy=request.POST["happy"] == "yes")
        return redirect("track")
    return render(request, "desk/track.html", {"ticket": ticket, "rating": rating})


@user_passes_test(lambda u: u.is_superuser, login_url="login")
def staff_view(request, pk):
    person = get_object_or_404(User, pk=pk, is_staff=True, is_superuser=False)
    logs = Activity.objects.filter(user=person).order_by("-at")
    tickets = Ticket.objects.filter(pk__in=logs.values("ticket_id")).order_by("-created_at")
    return render(request, "desk/staff_view.html", {
        "person": person, "info": StaffProfile.objects.filter(user=person).first(),
        "me": work(person), "tickets": tickets, "logs": logs[:100]})


def expected(user):
    """Staff na chhella reply par thi rating no andaj."""
    from .predict import ml_score, rule_score
    last = {}
    for a in Activity.objects.filter(user=user, action="Reply").select_related("ticket").order_by("at"):
        last[a.ticket_id] = a
    scores = []
    for a in last.values():
        ml, _ = ml_score(a.ticket, a.detail)
        scores.append(rule_score(a.ticket, a.detail)[0] if ml is None else ml)
    if not scores:
        return None
    return {"score": round(sum(scores) / len(scores)), "count": len(scores)}
