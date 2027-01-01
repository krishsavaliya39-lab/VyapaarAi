"""Staff sidebar: Admin panel ane New ticket kadhvu, My profile ane upar naam."""
import re
from pathlib import Path

base = Path("templates/base.html")
urls = Path("vyapaar/urls.py")
style = Path("static/style.css")
if not (base.exists() and urls.exists() and style.exists()):
    raise SystemExit("Aa file manage.py vala folder ma chalavo.")

page = base.read_text(encoding="utf-8-sig")
page = re.sub(r"\{% if user\.is_superuser %\}<a href=\"\{% url 'panel' %\}\">Admin panel</a>\{% endif %\}", "", page)
page = re.sub(r"<a href=\"\{% url 'new_ticket' %\}\">New ticket</a>\n?", "", page)
if "userchip" not in page:
    page = page.replace("<form method=\"post\" action=\"{% url 'logout' %}\">",
        "<a href=\"{% url 'profile' %}\">My profile</a>\n<form method=\"post\" action=\"{% url 'logout' %}\">", 1)
    chip = '''<main>{% if user.is_staff %}<div class="topbar"><a class="userchip" href="{% if user.is_superuser %}{% url 'panel' %}{% else %}{% url 'profile' %}{% endif %}">
<span>{{ user.first_name|default:user.username|first|upper }}</span>{{ user.first_name|default:user.username }}</a></div>{% endif %}'''
    page = page.replace("<main>", chip, 1)
page = re.sub(r"style\.css' %\}(\?v=\d+)?", "style.css' %}?v=50", page)
base.write_text(page, encoding="utf-8")

Path("desk/profile.py").write_text('''from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render

from .models import Activity, StaffProfile


@staff_member_required(login_url="login")
def profile(request):
    mine = Activity.objects.filter(user=request.user)
    return render(request, "desk/profile.html", {
        "info": StaffProfile.objects.filter(user=request.user).first(),
        "replies": mine.filter(action="Reply").count(),
        "updates": mine.filter(action="Update").count()})
''', encoding="utf-8")

Path("templates/desk/profile.html").write_text('''{% extends "base.html" %}{% block body %}
<section class="narrow">
<div class="panel who"><span class="avatar">{{ user.first_name|default:user.username|first|upper }}</span>
<div><h1>{{ user.first_name|default:user.username }}</h1><p>Staff ID: <b class="sid">{{ user.username }}</b></p></div></div>
<div class="panel"><dl>
<dt>Mobile</dt><dd>{{ info.phone|default:"-" }}</dd>
<dt>Email</dt><dd>{{ user.email|default:"-" }}</dd>
<dt>Joined</dt><dd>{{ user.date_joined|date:"d M Y" }}</dd>
<dt>Last login</dt><dd>{{ user.last_login|date:"d M Y, h:i A" }}</dd></dl>
<p>To change these details, ask your admin.</p></div>
<div class="cards counts"><div class="card"><b>{{ replies }}</b>Replies saved</div><div class="card"><b>{{ updates }}</b>Ticket updates</div></div>
</section>
{% endblock %}
''', encoding="utf-8")

text = urls.read_text(encoding="utf-8-sig")
if "desk.profile" not in text:
    text += '\nfrom desk.profile import profile\nurlpatterns.insert(0, path("profile/", profile, name="profile"))\n'
    urls.write_text(text, encoding="utf-8")

css = style.read_text(encoding="utf-8-sig")
if ".userchip" not in css:
    css += '''
.topbar{display:flex;justify-content:flex-end;margin-bottom:1rem}
.userchip{display:flex;align-items:center;gap:.6rem;background:#fff;border:1px solid var(--line);border-radius:99px;padding:.3rem 1rem .3rem .3rem;color:var(--ink);font-weight:700;text-decoration:none}
.userchip span{width:2.2rem;height:2.2rem;border-radius:50%;display:grid;place-items:center;background:var(--ink);color:var(--gold)}
.sid{display:inline-block;background:var(--ink);color:var(--gold);border-radius:6px;padding:.1rem .6rem}
dl{display:grid;grid-template-columns:8rem 1fr;gap:.5rem;margin:0}
dt{font-weight:700}
dd{margin:0;overflow-wrap:anywhere}
.counts{margin-top:1.25rem}
'''
    style.write_text(css, encoding="utf-8")
print("Thai gayu. Server chalu kari Ctrl+F5 karo.")
