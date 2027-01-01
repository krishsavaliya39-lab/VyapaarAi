"""Staff no work dashboard, admin no full dashboard, customer rating."""
import re
from pathlib import Path

names = ["desk/models.py", "desk/panel.py", "templates/base.html", "templates/desk/panel.html",
         "templates/desk/profile.html", "vyapaar/urls.py", "static/style.css", "static/admin.css"]
files = {n: Path(n) for n in names}
if not all(f.exists() for f in files.values()):
    raise SystemExit("Aa file manage.py vala folder ma, pehla na update pachhi chalavo.")
t = {n: f.read_text(encoding="utf-8-sig") for n, f in files.items()}

if "class Feedback" not in t["desk/models.py"]:
    t["desk/models.py"] += '''

class Feedback(models.Model):
    ticket = models.OneToOneField(Ticket, on_delete=models.CASCADE)
    staff = models.ForeignKey("auth.User", null=True, on_delete=models.SET_NULL)
    happy = models.BooleanField()
    at = models.DateTimeField(auto_now_add=True)
'''

Path("desk/stats.py").write_text('''from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from django.db.models import Count
from django.shortcuts import redirect, render

from .models import Activity, Feedback, Ticket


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
    status = request.GET.get("status", "")
    tickets = Ticket.objects.order_by("-created_at")
    tickets = tickets.filter(status=status) if status else tickets.exclude(status="resolved")
    return render(request, "desk/dashboard.html",
                  {"tickets": tickets, "status": status, "me": work(request.user)})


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
''', encoding="utf-8")

Path("templates/desk/dashboard.html").write_text('''{% extends "base.html" %}{% block body %}
<h1>{% if status == "open" %}Open tickets{% elif status == "progress" %}In progress{% elif status == "resolved" %}Resolved tickets{% else %}My work{% endif %}</h1>
{% if not status %}
<div class="cards"><div class="card"><b>{{ me.total }}</b>Total tickets</div><div class="card"><b>{{ me.worked }}</b>I worked on</div>
<div class="card"><b>{{ me.solved }}</b>I solved</div><div class="card"><b>{{ me.replies }}</b>My replies</div></div>
<div class="rings">
<div class="box"><div class="donut" style="--p:{{ me.worked_pct }}"><span>{{ me.worked_pct }}%</span></div>Share of all tickets I worked on</div>
<div class="box"><div class="donut" style="--p:{{ me.solved_pct }}"><span>{{ me.solved_pct }}%</span></div>Of those, solved</div>
<div class="box">{% if me.rated %}<div class="donut" style="--p:{{ me.happy_pct }}"><span>{{ me.happy_pct }}%</span></div>Customers happy. Not happy: {{ me.unhappy_pct }}% ({{ me.rated }} ratings){% else %}No customer ratings yet.{% endif %}</div>
</div>
<h2>Tickets to work on</h2>{% endif %}
{% for t in tickets %}
<a class="stub {{ t.priority }}" href="{% url 'ticket' t.pk %}"><span class="num">#{{ t.pk }}</span>
<span class="text"><strong>{{ t.name }}</strong><span>{{ t.message|truncatechars:90 }}</span></span>
<span class="meta"><i class="c-{{ t.category }}">{{ t.category }}</i><i class="p-{{ t.priority }}">{{ t.get_priority_display }} priority</i><i class="s-{{ t.status }}">{{ t.get_status_display }}</i><i class="m-{{ t.sentiment }}">{{ t.sentiment }}</i></span></a>
{% empty %}<p>No tickets here.</p>{% endfor %}
{% endblock %}
''', encoding="utf-8")

Path("templates/desk/track.html").write_text('''{% extends "base.html" %}{% block body %}
<section class="narrow"><h1>Track your ticket</h1>
<form method="post" class="panel">{% csrf_token %}<label>Ticket number<input name="number" required></label>
<label>Your email<input name="email" type="email" required></label><p><button name="find">Show ticket</button></p></form>
{% if ticket %}<div class="panel"><h2>Ticket #{{ ticket.pk }}: {{ ticket.get_status_display }}</h2>{{ ticket.message|linebreaks }}
{% for r in ticket.replies.all %}<hr><b>Reply, {{ r.sent_at|date:"d M Y, h:i A" }}</b>{{ r.text|linebreaks }}{% empty %}<p>No reply yet.</p>{% endfor %}
{% if rating %}<p><b>Thank you for your rating.</b></p>{% elif ticket.replies.all %}
<form method="post">{% csrf_token %}<p>Are you happy with this answer?</p>
<button name="happy" value="yes">Happy</button> <button name="happy" value="no">Not happy</button></form>{% endif %}</div>{% endif %}
</section>{% endblock %}
''', encoding="utf-8")

board = '''<section id="board"><h2>Dashboard</h2>
<div class="cards">{% for label, number in board.cards %}<div class="box">{{ label }}<strong>{{ number }}</strong></div>{% endfor %}</div>
<div class="cards"><div class="box center"><div class="donut" style="--p:{{ board.solved_pct }}"><span>{{ board.solved_pct }}%</span></div>Tickets solved</div>
<div class="box center">{% if board.rated %}<div class="donut" style="--p:{{ board.happy_pct }}"><span>{{ board.happy_pct }}%</span></div>Customers happy. Not happy: {{ board.unhappy_pct }}% ({{ board.rated }} ratings){% else %}No customer ratings yet.{% endif %}</div>
{% for title, rows in board.groups %}<div class="box"><h2>{{ title }}</h2>{% for name, n, p in rows %}<div>{{ name }}: {{ n }}<div class="bar"><i style="width:{{ p }}%"></i></div></div>{% empty %}No tickets yet.{% endfor %}</div>{% endfor %}</div>
<div class="box scroll"><h2>Staff work</h2><table><tr><th>Staff</th><th>Worked on</th><th>Replies</th><th>Solved</th><th>Happy</th><th>Not happy</th></tr>
{% for s, w in board.staff %}<tr><td><span class="sid">{{ s.username }}</span> {{ s.first_name }}</td><td>{{ w.worked }} ({{ w.worked_pct }}%)</td><td>{{ w.replies }}</td><td>{{ w.solved }} ({{ w.solved_pct }}%)</td>
<td>{% if w.rated %}{{ w.happy_pct }}%{% else %}-{% endif %}</td><td>{% if w.rated %}{{ w.unhappy_pct }}%{% else %}-{% endif %}</td></tr>
{% empty %}<tr><td colspan="6">No staff yet.</td></tr>{% endfor %}</table></div></section>

'''
p = t["templates/desk/panel.html"]
if 'id="board"' not in p:
    p = p.replace('<section id="overview"', board + '<section id="overview"', 1)
    p = p.replace('<a href="#overview">Overview</a>', '<a href="#board">Dashboard</a><a href="#overview">Staff count</a>')
t["templates/desk/panel.html"] = re.sub(r"admin\.css' %\}(\?v=\d+)?", "admin.css' %}?v=70", p)

code = t["desk/panel.py"]
if "all_stats" not in code:
    key = '"new_login": request.session.pop("new_login", None),'
    if key not in code:
        raise SystemExit("panel.py ma jagya mali nahi. Pehla update_staff.py chalavo. Kai badlayu nathi.")
    code = code.replace(key, key + ' "board": all_stats(),')
    code = code.replace("from .models import", "from .stats import all_stats\nfrom .models import")
t["desk/panel.py"] = code

t["templates/desk/profile.html"] = re.sub(r'\s*<p><a class="adminlink".*?</a></p>', "",
                                          t["templates/desk/profile.html"], flags=re.S)
b = t["templates/base.html"]
if "'track'" not in b:
    b = b.replace("{% else %}<a href=\"{% url 'login' %}\">",
                  "{% else %}<a href=\"{% url 'track' %}\">Track ticket</a><a href=\"{% url 'login' %}\">")
t["templates/base.html"] = re.sub(r"style\.css' %\}(\?v=\d+)?", "style.css' %}?v=70", b)

if "desk.stats" not in t["vyapaar/urls.py"]:
    t["vyapaar/urls.py"] += '''
from desk import stats
urlpatterns.insert(0, path("dashboard/", stats.dashboard, name="dashboard"))
urlpatterns.insert(0, path("track/", stats.track, name="track"))
'''

look = '''
.sid,td a.sid{color:#2457c5}
.rings{display:grid;grid-template-columns:repeat(auto-fit,minmax(14rem,1fr));gap:1rem;margin:1rem 0 2rem}
.rings .box,.center{text-align:center}
.donut{width:8rem;height:8rem;margin:0 auto .75rem;border-radius:50%;display:grid;place-items:center;background:radial-gradient(#fff 58%,transparent 59%),conic-gradient(#2e8b57 calc(var(--p)*1%),#e4e9e8 0)}
.donut span{font-size:1.6rem;font-weight:700}
.bar{height:.6rem;background:#e4e9e8;border-radius:9px;margin-bottom:.5rem}
.bar i{display:block;height:100%;background:#f2a900;border-radius:9px}
'''
for n in ("static/style.css", "static/admin.css"):
    if ".donut{" not in t[n]:
        t[n] += look

for n, f in files.items():
    f.write_text(t[n], encoding="utf-8")
print("Thai gayu. Have makemigrations ane migrate chalavo.")
