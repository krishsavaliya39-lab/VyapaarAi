"""Complaint form ma puri detail, submit pachhi badhi detail batavvi."""
from pathlib import Path

names = ["desk/models.py", "vyapaar/urls.py", "templates/desk/ticket.html"]
if not all(Path(n).exists() for n in names):
    raise SystemExit("Aa file manage.py vala folder ma chalavo.")

def read(p):
    return Path(p).read_text(encoding="utf-8-sig")

def save(p, text):
    Path(p).write_text(text, encoding="utf-8")

models = read("desk/models.py")
if "class TicketDetail" not in models:
    save("desk/models.py", models + '''

class TicketDetail(models.Model):
    ticket = models.OneToOneField(Ticket, on_delete=models.CASCADE, related_name="detail")
    phone = models.CharField(max_length=10)
    product = models.CharField(max_length=100)
    order_number = models.CharField(max_length=40, blank=True)
    purchase_date = models.DateField(null=True, blank=True)
    wants = models.CharField(max_length=20)
''')

save("desk/intake.py", '''from django import forms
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
''')

save("templates/desk/facts.html", '''{% if t.detail %}<dl class="facts">
<dt>Mobile</dt><dd>{{ t.detail.phone }}</dd><dt>Product</dt><dd>{{ t.detail.product }}</dd>
<dt>Order no.</dt><dd>{{ t.detail.order_number|default:"-" }}</dd>
<dt>Bought on</dt><dd>{{ t.detail.purchase_date|date:"d M Y"|default:"-" }}</dd>
<dt>Wants</dt><dd>{{ t.detail.wants }}</dd></dl>{% endif %}
''')

save("templates/desk/new.html", '''{% extends "base.html" %}{% block body %}
<style>.facts{display:grid;grid-template-columns:8rem 1fr;gap:.4rem}.facts dt{font-weight:700}.facts dd{margin:0;overflow-wrap:anywhere}</style>
<section class="narrow">
{% if done %}<h1>Complaint submitted</h1><p>Please note your ticket number to track it.</p>
<div class="panel"><h2>Ticket #{{ done.pk }}</h2>
<dl class="facts"><dt>Date</dt><dd>{{ done.created_at|date:"d M Y, h:i A" }}</dd><dt>Name</dt><dd>{{ done.name }}</dd><dt>Email</dt><dd>{{ done.email }}</dd></dl>
{% include "desk/facts.html" with t=done %}<p><b>Complaint:</b></p>{{ done.message|linebreaks }}
<p><a href="/track/">Track ticket</a> | <a href="/">New complaint</a></p></div>
{% else %}<h1>Tell us what happened</h1><p>Please use polite language.</p>
<form method="post" class="panel">{% csrf_token %}{{ form.as_p }}<button>Submit complaint</button></form>{% endif %}
</section>{% endblock %}
''')

block = '<div class="panel">{% include "desk/facts.html" with t=ticket %}</div>\n'
page = read("templates/desk/ticket.html")
if "desk/facts.html" not in page:
    at = page.find("<form ")
    if at < 0:
        raise SystemExit("ticket.html ma form malyu nahi.")
    save("templates/desk/ticket.html", page[:at] + block + page[at:])

listing = Path("templates/desk/complaints.html")
if listing.exists() and "desk/facts.html" not in read(listing):
    save(listing, read(listing).replace("<td>{{ t.message }}</td>",
         '<td>{{ t.message }}{% include "desk/facts.html" %}</td>'))

urls = read("vyapaar/urls.py")
if "desk.intake" not in urls:
    save("vyapaar/urls.py", urls + '\nfrom desk.intake import new_ticket as intake\nurlpatterns.insert(0, path("", intake, name="new_ticket"))\n')
print("Thai gayu. Have makemigrations ane migrate chalavo.")
