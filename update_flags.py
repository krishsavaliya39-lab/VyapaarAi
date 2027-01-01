import re
from pathlib import Path


def read(p):
    return Path(p).read_text(encoding="utf-8-sig")


def save(p, text):
    Path(p).write_text(text, encoding="utf-8")


models = read("desk/models.py")
if "class Flag(" not in models:
    save("desk/models.py", models + r'''

import re
from django.db.models.signals import post_save
from django.dispatch import receiver

BAD_WORDS = ["idiot", "stupid", "bastard", "shit", "fuck", "scam", "fraud", "cheater", "chor", "bakwas"]
BAD_PATTERN = re.compile(r"\b(" + "|".join(BAD_WORDS) + r")\w*", re.I)


class Flag(models.Model):
    ticket = models.OneToOneField(Ticket, on_delete=models.CASCADE, related_name="flag")
    reason = models.CharField(max_length=100)
    state = models.CharField(max_length=10, default="pending")


Ticket.safe_message = property(lambda self: BAD_PATTERN.sub("****", self.message))


@receiver(post_save, sender=Ticket)
def auto_flag(sender, instance, created, **kwargs):
    if created and BAD_PATTERN.search(instance.message):
        Flag.objects.create(ticket=instance, reason="Bad words")
''')

save("desk/flags.py", '''from django.contrib.admin.views.decorators import staff_member_required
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
                  {"flags": Flag.objects.select_related("ticket").order_by("-pk")})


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
''')

save("templates/desk/flagged.html", '''{% extends "base.html" %}{% block body %}
<h1>Flagged messages</h1>
<p><a href="/panel/">Back to admin panel</a></p>
<div class="panel scroll"><table>
<tr><th>Ticket</th><th>Original message</th><th>Reason</th><th>Status</th><th>Action</th></tr>
{% for f in flags %}<tr><td>#{{ f.ticket.pk }} {{ f.ticket.name }}<br>{{ f.ticket.email }}</td>
<td>{{ f.ticket.message }}</td><td>{{ f.reason }}</td><td>{{ f.state }}</td>
<td><form method="post" action="/flag/{{ f.pk }}/valid/">{% csrf_token %}<button>Valid</button></form>
<form method="post" action="/flag/{{ f.pk }}/rejected/">{% csrf_token %}<button>Reject</button></form></td></tr>
{% empty %}<tr><td colspan="5">No flagged messages.</td></tr>{% endfor %}
</table></div>
{% endblock %}
''')

urls = read("vyapaar/urls.py")
if "flags.flagged" not in urls:
    urls = urls.replace("urlpatterns = [", '''urlpatterns = [
    path("flagged/", flags.flagged),
    path("flag/<int:pk>/<str:state>/", flags.decide),
    path("report/<int:pk>/", flags.report),''')
    save("vyapaar/urls.py", "from desk import flags\n" + urls)

views = read("desk/views.py")
if "hidden_from" not in views:
    views, n = re.subn(r"\n([ \t]+)(ticket = get_object_or_404\(Ticket, pk=pk\))",
                       r'\n\1\2\n\1if hidden_from(request.user, ticket):\n\1    return redirect("dashboard")', views)
    save("desk/views.py", "from .flags import hidden_from\n" + views)
    print("Views:", n)


def wrap(m):
    var = re.search(r"url 'ticket' (\w+)\.pk", m.group(0))
    if not var:
        return m.group(0)
    v = var.group(1)
    body = m.group(0).replace(v + ".message", v + ".safe_message")
    return "{% if not " + v + ".flag or " + v + '.flag.state == "valid" %}' + body + "{% endif %}"


for page in Path("templates").rglob("*.html"):
    html = read(page)
    new = html
    if page.name == "dashboard.html" and ".flag.state" not in html:
        new, n = re.subn(r'<a class="stub.*?</a>', wrap, html, flags=re.S)
        print("List:", page, n)
    if page.name == "ticket.html" and "/report/" not in html:
        new = new.replace("ticket.message", "ticket.safe_message")
        end = new.rfind("{% endblock")
        new = new[:end] + '{% if not user.is_superuser %}<form method="post" action="/report/{{ ticket.pk }}/" class="narrow panel">{% csrf_token %}<button>Report to Admin</button></form>{% endif %}\n' + new[end:]
    if page.name == "base.html":
        new = new.replace("l.ticket.message", "l.ticket.safe_message")
    if page.name == "new.html" and "polite" not in html:
        new = new.replace("</h1>", "</h1><p>Please use polite language.</p>", 1)
    if "Create staff" in html and "/flagged/" not in html:
        new = new.replace("{% block body %}", '{% block body %}<p><a href="/flagged/">Flagged messages</a></p>', 1)
    if new != html:
        save(page, new)
