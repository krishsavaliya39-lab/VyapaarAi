"""Admin ane staff panel alag; admin mathi staff nu account kholvu."""
import re
from pathlib import Path

names = ["templates/base.html", "templates/desk/panel.html", "desk/stats.py", "vyapaar/urls.py"]
files = {n: Path(n) for n in names}
if not all(f.exists() for f in files.values()):
    raise SystemExit("Aa file manage.py vala folder ma, update_dashboard.py pachhi chalavo.")
t = {n: f.read_text(encoding="utf-8-sig") for n, f in files.items()}

# 1. Admin ne kyarey staff nu sidebar na dekhay
t["templates/base.html"] = t["templates/base.html"].replace(
    "{% if user.is_staff %}", "{% if user.is_staff and not user.is_superuser %}")

s = t["desk/stats.py"]
if "def staff_view" not in s:
    s = s.replace('    status = request.GET.get("status", "")\n',
        '    if request.user.is_superuser:\n        return redirect("panel")\n    status = request.GET.get("status", "")\n')
    s += '''

@user_passes_test(lambda u: u.is_superuser, login_url="login")
def staff_view(request, pk):
    person = get_object_or_404(User, pk=pk, is_staff=True, is_superuser=False)
    logs = Activity.objects.filter(user=person).order_by("-at")
    tickets = Ticket.objects.filter(pk__in=logs.values("ticket_id")).order_by("-created_at")
    return render(request, "desk/staff_view.html", {
        "person": person, "info": StaffProfile.objects.filter(user=person).first(),
        "me": work(person), "tickets": tickets, "logs": logs[:100]})
'''
    s = s.replace("from django.shortcuts import redirect, render",
        "from django.contrib.auth.decorators import user_passes_test\nfrom django.shortcuts import get_object_or_404, redirect, render")
    s = s.replace("from .models import Activity, Feedback, Ticket",
        "from .models import Activity, Feedback, StaffProfile, Ticket")
t["desk/stats.py"] = s

p = t["templates/desk/panel.html"]
p = p.replace('<a href="{% url \'dashboard\' %}">Tickets</a>', "")
p = p.replace('href="?staff={{ s.pk }}#work"', 'href="{% url \'staff_view\' s.pk %}"')
p = p.replace('<span class="sid">{{ s.username }}</span> {{ s.first_name }}',
              '<a class="sid" href="{% url \'staff_view\' s.pk %}">{{ s.username }}</a> {{ s.first_name }}')
p = re.sub(r"<a href=\"\{% url 'ticket' l\.ticket\.pk %\}\">(.*?)</a>", r"<b>\1</b>", p)
if "Open account" not in p:
    p = p.replace('href="?detail={{ s.pk }}#detail">Show detail</a>',
                  'href="?detail={{ s.pk }}#detail">Show detail</a> <a class="btn" href="{% url \'staff_view\' s.pk %}">Open account</a>')
t["templates/desk/panel.html"] = p

Path("templates/desk/staff_view.html").write_text('''{% load static %}<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ person.username }} - VyapaarAi Admin</title>
<link href="https://fonts.googleapis.com/css2?family=Anek+Latin:wght@400;500;700&family=Baloo+2:wght@700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{% static 'admin.css' %}?v=80"></head><body>
<header><a class="brand" href="{% url 'panel' %}"><b>V</b>yapaar<span>Ai</span></a>
<nav><a href="{% url 'panel' %}">Back to admin panel</a></nav><span class="role">Admin</span></header>
<main>
<section class="box"><h2>{{ person.first_name|default:person.username }} <span class="sid">{{ person.username }}</span></h2>
<p>Mobile: {{ info.phone|default:"-" }}<br>Email: {{ person.email|default:"-" }}<br>Status: {% if person.is_active %}Active{% else %}Blocked{% endif %}<br>Last login: {{ person.last_login|date:"d M Y, h:i A"|default:"Not yet" }}</p></section>
<div class="cards"><div class="box">Worked on<strong>{{ me.worked }}</strong></div><div class="box">Solved<strong>{{ me.solved }} ({{ me.solved_pct }}%)</strong></div>
<div class="box">Replies<strong>{{ me.replies }}</strong></div><div class="box">Happy customers<strong>{% if me.rated %}{{ me.happy_pct }}%{% else %}-{% endif %}</strong></div></div>
<section class="box scroll"><h2>Tickets handled</h2><table><tr><th>Ticket</th><th>Customer</th><th>Complaint</th><th>Status</th></tr>
{% for k in tickets %}<tr><td>#{{ k.pk }}</td><td>{{ k.name }}</td><td>{{ k.message }}</td><td>{{ k.get_status_display }}</td></tr>
{% empty %}<tr><td colspan="4">No tickets handled yet.</td></tr>{% endfor %}</table></section>
<section class="box scroll"><h2>Work record</h2><table><tr><th>Date and time</th><th>Ticket</th><th>Action</th><th>Reply or change</th></tr>
{% for l in logs %}<tr><td>{{ l.at|date:"d M Y, h:i A" }}</td><td>#{{ l.ticket_id }}</td><td>{{ l.action }}</td><td>{{ l.detail|linebreaksbr }}</td></tr>
{% empty %}<tr><td colspan="4">No work recorded yet.</td></tr>{% endfor %}</table></section>
</main></body></html>
''', encoding="utf-8")

if "staff_view" not in t["vyapaar/urls.py"]:
    t["vyapaar/urls.py"] += '\nfrom desk import stats\nurlpatterns.insert(0, path("panel/account/<int:pk>/", stats.staff_view, name="staff_view"))\n'

for n, f in files.items():
    f.write_text(t[n], encoding="utf-8")
print("Thai gayu. Server chalu kari Ctrl+F5 karo.")
