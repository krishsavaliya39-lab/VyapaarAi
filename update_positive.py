import re
from pathlib import Path


def read(p):
    return Path(p).read_text(encoding="utf-8-sig")


def save(p, text):
    Path(p).write_text(text, encoding="utf-8")


# 1) staff list mathi Positive tickets kadho
def wrap(m):
    var = re.search(r"url 'ticket' (\w+)\.pk", m.group(0))
    if not var:
        return m.group(0)
    return "{% if " + var.group(1) + '.sentiment != "Positive" %}' + m.group(0) + "{% endif %}"


for page in Path("templates").rglob("*.html"):
    html = read(page)
    staff_list = page.name == "dashboard.html" or "Tickets to work on" in html
    if staff_list and '.sentiment != "Positive"' not in html:
        new, n = re.subn(r'<a class="stub.*?</a>', wrap, html, flags=re.S)
        save(page, new)
        print("List:", page, n)

# 2) admin nu page
save("desk/positive.py", '''from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render

from .models import Ticket


@user_passes_test(lambda u: u.is_superuser, login_url="login")
def positive(request):
    tickets = Ticket.objects.filter(sentiment="Positive").order_by("-created_at")
    return render(request, "desk/positive.html", {"tickets": tickets})
''')

save("templates/desk/positive.html", '''{% extends "base.html" %}{% block body %}
<h1>Positive messages</h1>
<p><a href="/panel/">Back to admin panel</a></p>
<div class="panel scroll"><table>
<tr><th>Date and time</th><th>Customer</th><th>Message</th></tr>
{% for t in tickets %}<tr><td>{{ t.created_at|date:"d M Y, h:i A" }}</td>
<td>#{{ t.pk }} {{ t.name }}<br>{{ t.email }}</td><td>{{ t.message }}</td></tr>
{% empty %}<tr><td colspan="3">No positive messages yet.</td></tr>{% endfor %}
</table></div>
{% endblock %}
''')

urls = read("vyapaar/urls.py")
if "positive.positive" not in urls:
    urls = urls.replace("urlpatterns = [", 'urlpatterns = [\n    path("positive/", positive.positive),')
    save("vyapaar/urls.py", "from desk import positive\n" + urls)

for page in Path("templates").rglob("*.html"):
    html = read(page)
    if "Create staff" in html and "/positive/" not in html:
        save(page, html.replace("{% block body %}", '{% block body %}<p><a href="/positive/">Positive messages</a></p>', 1))
        print("Link:", page)
