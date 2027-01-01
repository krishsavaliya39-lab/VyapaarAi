import re
from pathlib import Path


def read(p):
    return Path(p).read_text(encoding="utf-8-sig")


def save(p, text):
    Path(p).write_text(text, encoding="utf-8")


# 1) replied ticket staff ni list mathi kadho
for page in Path("templates").rglob("*.html"):
    html = read(page)
    if "Tickets to work on" in html and "replies.all" not in html:
        def wrap(m):
            var = re.search(r"url 'ticket' (\w+)\.pk", m.group(0))
            if not var:
                return m.group(0)
            return "{% if not " + var.group(1) + ".replies.all %}" + m.group(0) + "{% endif %}"
        new, n = re.subn(r'<a class="stub.*?</a>', wrap, html, flags=re.S)
        save(page, new)
        print("List:", page, n)

# 2) bija vaar reply ke kholvanu bandh
code = read("desk/views.py")
if "ticket.replies.exists()" not in code:
    code, a = re.subn(r"(ticket = get_object_or_404\(Ticket, pk=pk\)\n)(\s+)(form = UpdateTicketForm)",
                      r'\1\2if not request.user.is_superuser and ticket.replies.exists():\n\2    return redirect("dashboard")\n\2\3', code)
    code, b = re.subn(r"\n(\s+)if text:", r"\n\1if text and not ticket.replies.exists():", code)
    code, c = re.subn(r'if ticket\.status == "open":\s+ticket\.status = "progress"\s+ticket\.save\(\)',
                      'ticket.status = "resolved"\n        ticket.save()', code)
    save("desk/views.py", code)
    print("Views:", a, b, c)

# 3) admin nu page
save("desk/replied.py", '''from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render

from .models import Activity


@user_passes_test(lambda u: u.is_superuser, login_url="login")
def replied(request):
    logs = Activity.objects.filter(action="Reply").select_related("user", "ticket").order_by("-at")
    return render(request, "desk/replied.html", {"logs": logs})
''')

save("templates/desk/replied.html", '''{% extends "base.html" %}{% block body %}
<h1>Replied tickets</h1>
<p><a href="/panel/">Back to admin panel</a></p>
<div class="panel scroll"><table>
<tr><th>Date and time</th><th>Staff ID</th><th>Customer</th><th>Message</th><th>Reply</th></tr>
{% for l in logs %}<tr><td>{{ l.at|date:"d M Y, h:i A" }}</td><td>{{ l.user.username }}</td>
<td>#{{ l.ticket.pk }} {{ l.ticket.name }}<br>{{ l.ticket.email }}</td>
<td>{{ l.ticket.message }}</td><td>{{ l.detail|linebreaksbr }}</td></tr>
{% empty %}<tr><td colspan="5">No replies yet.</td></tr>{% endfor %}
</table></div>
{% endblock %}
''')

urls = read("vyapaar/urls.py")
if "replied.replied" not in urls:
    urls = urls.replace("urlpatterns = [", 'urlpatterns = [\n    path("replies/", replied.replied),')
    save("vyapaar/urls.py", "from desk import replied\n" + urls)

for page in Path("templates").rglob("*.html"):
    html = read(page)
    if "Create staff" in html and "/replies/" not in html:
        save(page, html.replace("{% block body %}", '{% block body %}<p><a href="/replies/">Replied tickets</a></p>', 1))
        print("Link:", page)
