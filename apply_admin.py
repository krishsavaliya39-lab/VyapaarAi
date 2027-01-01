"""VyapaarAi admin panel: staff detail, auto ID, password, upar menu."""
from pathlib import Path

if not Path("manage.py").exists():
    raise SystemExit("Aa file manage.py vala folder ma chalavo.")

PANEL = '''import secrets

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import Activity, StaffProfile

admin_only = user_passes_test(lambda u: u.is_superuser, login_url="login")


class StaffDetailForm(forms.Form):
    name = forms.CharField(label="Full name", max_length=100)
    phone = forms.RegexField(label="Mobile number", regex=r"^[0-9]{10}$",
                             error_messages={"invalid": "Enter 10 digits."})
    email = forms.EmailField()


def new_password():
    letters = "ABCDEFGHJKMNPQRSTUVWXYZabcdefghjkmnpqrstuvwxyz23456789"
    return "".join(secrets.choice(letters) for _ in range(10))


@admin_only
def panel(request):
    form = StaffDetailForm(request.POST or None)
    if form.is_valid():
        data = form.cleaned_data
        password = new_password()
        with transaction.atomic():
            user = User.objects.create_user(
                username="new-" + secrets.token_hex(6), password=password,
                first_name=data["name"], email=data["email"], is_staff=True)
            user.username = f"VA{user.pk:03d}"
            user.save()
            StaffProfile.objects.create(user=user, phone=data["phone"])
        request.session["new_login"] = {"id": user.username, "password": password}
        return redirect("panel")

    staff = User.objects.filter(is_staff=True, is_superuser=False).select_related("staffprofile").order_by("pk")
    logs = Activity.objects.select_related("user", "ticket").order_by("-at")
    selected = request.GET.get("staff", "")
    if selected.isdigit():
        logs = logs.filter(user_id=selected)
    cards = [("Total staff", staff.count()),
             ("Active staff", staff.filter(is_active=True).count()),
             ("Replies today", Activity.objects.filter(action="Reply", at__date=timezone.localdate()).count())]
    return render(request, "desk/panel.html",
                  {"form": form, "staff": staff, "logs": logs[:100], "cards": cards,
                   "new_login": request.session.pop("new_login", None)})


@admin_only
@require_POST
def toggle_staff(request, pk):
    user = get_object_or_404(User, pk=pk, is_superuser=False, is_staff=True)
    if request.POST.get("action") == "reset":
        password = new_password()
        user.set_password(password)
        user.save()
        request.session["new_login"] = {"id": user.username, "password": password}
    else:
        user.is_active = not user.is_active
        user.save()
        messages.success(request, f"{user.username} updated.")
    return redirect("panel")
'''

PAGE = '''{% load static %}<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>VyapaarAi Admin</title>
<link href="https://fonts.googleapis.com/css2?family=Anek+Latin:wght@400;500;700&family=Baloo+2:wght@700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{% static 'admin.css' %}?v=1">
</head><body>
<header><a class="brand" href="{% url 'panel' %}"><b>V</b>yapaarAi <b>Admin</b></a>
<nav><a href="#overview">Overview</a><a href="#create">Create staff</a><a href="#staff">Staff list</a><a href="#work">Work record</a><a href="{% url 'dashboard' %}">Tickets</a>
<form method="post" action="{% url 'logout' %}">{% csrf_token %}<button class="plain">Log out</button></form></nav></header>
<main>
{% for m in messages %}<p class="note">{{ m }}</p>{% endfor %}
<section id="overview" class="cards">{% for label, number in cards %}<div class="box">{{ label }}<strong>{{ number }}</strong></div>{% endfor %}</section>

{% if new_login %}<section class="box login"><h2>Staff login details</h2>
<pre id="details">Staff ID: {{ new_login.id }}
Password: {{ new_login.password }}</pre>
<p>This password is shown only once.</p><button type="button" id="copy">Copy</button></section>{% endif %}

<section id="create" class="box"><h2>Create staff</h2>
<form method="post" class="grid">{% csrf_token %}{% for f in form %}<label>{{ f.label }}{{ f }}{{ f.errors }}</label>{% endfor %}
<button>Create staff ID</button></form></section>

<section id="staff" class="box scroll"><h2>Staff list</h2>
<table><tr><th>Staff ID</th><th>Name</th><th>Mobile</th><th>Email</th><th>Status</th><th>Action</th></tr>
{% for s in staff %}<tr><td><a href="?staff={{ s.pk }}#work">{{ s.username }}</a></td><td>{{ s.first_name|default:"-" }}</td>
<td>{{ s.staffprofile.phone|default:"-" }}</td><td>{{ s.email|default:"-" }}</td><td>{% if s.is_active %}Active{% else %}Blocked{% endif %}</td>
<td><form method="post" action="{% url 'toggle_staff' s.pk %}">{% csrf_token %}
<button name="action" value="toggle">{% if s.is_active %}Block{% else %}Allow{% endif %}</button>
<button name="action" value="reset">New password</button></form></td></tr>
{% empty %}<tr><td colspan="6">No staff yet. Create the first one above.</td></tr>{% endfor %}</table></section>

<section id="work" class="box scroll"><h2>Work record</h2><a href="{% url 'panel' %}#work">Show all staff</a>
<table><tr><th>Date and time</th><th>Staff</th><th>Customer and complaint</th><th>Action</th><th>Reply or change</th></tr>
{% for l in logs %}<tr><td>{{ l.at|date:"d M Y, h:i A" }}</td><td>{{ l.user.username }}<br>{{ l.user.first_name }}</td>
<td><a href="{% url 'ticket' l.ticket.pk %}">#{{ l.ticket.pk }} {{ l.ticket.name }}</a><br>{{ l.ticket.message }}</td>
<td>{{ l.action }}</td><td>{{ l.detail|linebreaksbr }}</td></tr>
{% empty %}<tr><td colspan="5">No work recorded yet.</td></tr>{% endfor %}</table></section>
</main>
<script>
const copy = document.getElementById("copy");
if (copy) copy.onclick = () => navigator.clipboard.writeText(document.getElementById("details").textContent)
  .then(() => copy.textContent = "Copied");
</script>
</body></html>
'''

CSS = '''*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:5rem}
body{margin:0;background:#f4f3fb;color:#1c1b3a;font:16px/1.5 "Anek Latin",system-ui,sans-serif}
header{position:sticky;top:0;display:flex;flex-wrap:wrap;gap:1rem;justify-content:space-between;align-items:center;padding:.8rem 4vw;background:#1c1b3a}
.brand{font:700 1.5rem "Baloo 2",cursive;color:#fff;text-decoration:none}
.brand b{color:#f2a900}
nav{display:flex;flex-wrap:wrap;gap:.4rem;align-items:center}
nav a,.plain{color:#fff;text-decoration:none;padding:.4rem .8rem;border-radius:8px;background:none;font:inherit}
nav a:hover,.plain:hover{background:#34325f}
main{max-width:72rem;margin:auto;padding:1.5rem 4vw}
.box{background:#fff;border:1px solid #dcdaf0;border-radius:12px;padding:1.25rem;margin-bottom:1.25rem}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(12rem,1fr));gap:1rem}
.cards strong{display:block;font-size:2rem}
h2{margin:0 0 .75rem;font-size:1.3rem}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(14rem,1fr));gap:1rem;align-items:start}
input{display:block;width:100%;padding:.6rem;font:inherit;border:1px solid #dcdaf0;border-radius:8px}
button{font:inherit;font-weight:700;border:0;border-radius:8px;padding:.55rem 1rem;background:#f2a900;color:#1c1b3a;cursor:pointer}
.grid button{align-self:end}
.errorlist{color:#9b1c1c;margin:.25rem 0;padding:0;list-style:none}
.login{background:#1c1b3a;color:#fff}
pre{font-size:1.2rem;white-space:pre-wrap}
.scroll{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:.92rem}
th,td{text-align:left;vertical-align:top;padding:.5rem;border-bottom:1px solid #dcdaf0}
td a{color:#3b37a0}
.note{background:#dcf3e4;padding:.7rem 1rem;border-radius:8px}
'''

models = Path("desk/models.py")
code = models.read_text(encoding="utf-8-sig")
if "class StaffProfile" not in code:
    code += '''

class StaffProfile(models.Model):
    user = models.OneToOneField("auth.User", on_delete=models.CASCADE)
    phone = models.CharField(max_length=10)
'''
    models.write_text(code, encoding="utf-8")

Path("desk/panel.py").write_text(PANEL, encoding="utf-8")
Path("templates/desk/panel.html").write_text(PAGE, encoding="utf-8")
Path("static/admin.css").write_text(CSS, encoding="utf-8")
print("Thai gayu. Have makemigrations ane migrate chalavo.")
