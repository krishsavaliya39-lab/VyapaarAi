import csv
from datetime import timedelta

from django.contrib.auth.decorators import user_passes_test
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from .models import Ticket

admin_only = user_passes_test(lambda u: u.is_superuser, login_url="login")


def safe(value):
    text = str(value)
    return "'" + text if text.startswith(("=", "+", "-", "@")) else text


@admin_only
def download_csv(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="tickets.csv"'
    response.write("\ufeff")
    writer = csv.writer(response)
    writer.writerow(["Ticket", "Date", "Name", "Email", "Category", "Priority", "Status", "Sentiment", "Complaint"])
    for t in Ticket.objects.order_by("pk"):
        date = timezone.localtime(t.created_at).strftime("%d-%m-%Y %H:%M")
        writer.writerow([t.pk, date, safe(t.name), safe(t.email), t.category,
                         t.priority, t.status, t.sentiment, safe(t.message)])
    return response


@admin_only
def late_tickets(request):
    limit = timezone.now() - timedelta(hours=24)
    tickets = Ticket.objects.filter(status="open", created_at__lt=limit).order_by("created_at")
    return render(request, "desk/late.html", {"tickets": tickets})