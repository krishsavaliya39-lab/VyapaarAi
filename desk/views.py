from django.conf import settings
from .flags import hidden_from
from datetime import timedelta

import joblib
import pandas as pd
from django.conf import settings
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import NewTicketForm, UpdateTicketForm
from .models import Activity, Ticket

category_model = joblib.load(settings.BASE_DIR / "ml" / "category_model.joblib")
sentiment_model = joblib.load(settings.BASE_DIR / "ml" / "sentiment_model.joblib")

REPLIES = {
    "Refund": "We are sorry for the trouble. We will check your refund request and update you soon.",
    "Billing": "We are checking your payment. Please share your transaction ID.",
    "Order": "We are checking your order status. Please share your order number.",
    "Technical": "Sorry for the problem. Please tell us your device and what you see on screen.",
    "General": "Thank you for contacting us. Our team will reply with the details soon.",
}


def find_priority(message):
    text = message.lower()
    high = ["refund", "damage", "broken", "debited", "charged", "urgent", "crash"]
    low = ["working hours", "discount", "policy", "contact"]
    if any(word in text for word in high):
        return "high"
    if any(word in text for word in low):
        return "low"
    return "medium"


def get_stats():
    cols = ["category", "sentiment", "priority", "status", "created_at"]
    data = pd.DataFrame(list(Ticket.objects.values(*cols)), columns=cols)
    dates = pd.to_datetime(data["created_at"], utc=True).dt.tz_convert("Asia/Kolkata").dt.date
    days = [timezone.localdate() - timedelta(days=i) for i in range(6, -1, -1)]

    def count(column):
        result = data[column].value_counts()
        return {"labels": result.index.tolist(), "values": result.values.tolist()}

    cards = [("Total tickets", len(data)),
             ("Open", int((data["status"] == "open").sum())),
             ("High priority", int((data["priority"] == "high").sum())),
             ("Negative", int((data["sentiment"] == "Negative").sum()))]
    charts = {"category": count("category"), "sentiment": count("sentiment"),
              "trend": {"labels": [d.strftime("%d %b") for d in days],
                        "values": [int((dates == d).sum()) for d in days]}}
    return cards, charts


def new_ticket(request):
    form = NewTicketForm(request.POST or None)
    if form.is_valid():
        ticket = form.save(commit=False)
        ticket.category = category_model.predict([ticket.message])[0]
        ticket.priority = find_priority(ticket.message)
        if ticket.category == "Refund":
            ticket.priority = "high"
        ticket.sentiment = sentiment_model.predict([ticket.message])[0]
        ticket.save()
        messages.success(request, f"Ticket #{ticket.pk} sent. We will reply by email.")
        return redirect("new_ticket")
    return render(request, "desk/new.html", {"form": form})


@staff_member_required(login_url="login")
def dashboard(request):
    status = request.GET.get("status", "")
    tickets = Ticket.objects.order_by("-created_at")
    if status:
        tickets = tickets.filter(status=status)
    cards, charts = get_stats()
    return render(request, "desk/dashboard.html",
                  {"tickets": tickets, "cards": cards, "charts": charts})


@staff_member_required(login_url="login")
def ticket_detail(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if hidden_from(request.user, ticket):
        return redirect("dashboard")
    if not request.user.is_superuser and ticket.replies.exists():
        return redirect("dashboard")
    form = UpdateTicketForm(request.POST or None, instance=ticket)
    if form.is_valid():
        form.save()
        Activity.objects.create(user=request.user, ticket=ticket, action="Update",
            detail=f"{ticket.get_status_display()}, {ticket.get_priority_display()} priority, {ticket.category}")
        messages.success(request, "Changes saved.")
        return redirect("ticket", pk=pk)
    reply = REPLIES.get(ticket.category, REPLIES["General"])
    draft = f"Hello {ticket.name},\n\n{reply}\n\nTeam {settings.SHOP_NAME}"
    return render(request, "desk/ticket.html",
                  {"ticket": ticket, "form": form, "draft": draft})


from django.views.decorators.http import require_POST
from .models import Reply


@staff_member_required(login_url="login")
@require_POST
def send_reply(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if hidden_from(request.user, ticket):
        return redirect("dashboard")
    text = request.POST.get("reply", "").strip()
    if text and not ticket.replies.exists():
        Reply.objects.create(ticket=ticket, recipient=ticket.email, text=text)
        ticket.status = "resolved"
        ticket.save()
        Activity.objects.create(user=request.user, ticket=ticket, action="Reply", detail=text)
        messages.success(request, f"Reply recorded for {ticket.email}.")
    return redirect("ticket", pk=pk)