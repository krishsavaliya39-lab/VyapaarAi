from django import forms
from django.db import transaction
from django.shortcuts import redirect, render
from django.utils import timezone

from .models import Ticket, TicketDetail
from .views import category_model, find_priority, sentiment_model

WANTS = [(w, w) for w in ["Refund", "Replacement", "Repair", "Information", "Other"]]


class ComplaintForm(forms.Form):
    name = forms.CharField(label="Your name", max_length=80)
    email = forms.EmailField(label="Email")
    phone = forms.RegexField(label="Mobile number", regex=r"^[0-9]{10}$",
                             error_messages={"invalid": "Enter 10 digits."})
    product = forms.CharField(label="Product name", max_length=100)
    order_number = forms.CharField(label="Order or bill number (if you have it)", max_length=40, required=False)
    purchase_date = forms.DateField(label="Purchase date", required=False,
                                    widget=forms.DateInput(attrs={"type": "date"}))
    wants = forms.ChoiceField(label="What do you want?", choices=WANTS)
    message = forms.CharField(label="What went wrong?", max_length=2000, widget=forms.Textarea)

    def clean_purchase_date(self):
        day = self.cleaned_data["purchase_date"]
        if day and day > timezone.localdate():
            raise forms.ValidationError("This date is in the future.")
        return day


def new_ticket(request):
    form = ComplaintForm(request.POST or None)
    if form.is_valid():
        data = form.cleaned_data
        text = data["message"]
        category = category_model.predict([text])[0]
        priority = "high" if category == "Refund" else find_priority(text)
        with transaction.atomic():
            ticket = Ticket.objects.create(
                name=data["name"], email=data["email"], message=text, category=category,
                priority=priority, sentiment=sentiment_model.predict([text])[0])
            TicketDetail.objects.create(ticket=ticket, **{k: data[k] for k in
                ["phone", "product", "order_number", "purchase_date", "wants"]})
        request.session["last_ticket"] = ticket.pk
        return redirect("/?done=1")
    done = None
    if request.GET.get("done"):
        done = Ticket.objects.filter(pk=request.session.get("last_ticket")).first()
    return render(request, "desk/new.html", {"form": form, "done": done})
