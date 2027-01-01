"""Staff detail: Show detail, Change detail, ID no rang, saaf label."""
import re
from pathlib import Path

files = [Path(p) for p in ("desk/panel.py", "templates/desk/panel.html", "static/admin.css")]
if not all(f.exists() for f in files):
    raise SystemExit("Aa file manage.py vala folder ma chalavo.")
code, page, css = [f.read_text(encoding="utf-8-sig") for f in files]
if "def validate_password" not in code and "password = forms.CharField" not in code:
    raise SystemExit("Pehla update_admin.py chalavo.")

code = re.sub(r'label="Password \(khali[^"]*"', 'label="Password"', code)

if 'action") == "update"' not in code:
    code = code.replace("from django.shortcuts import get_object_or_404, redirect, render\n",
        "from django.shortcuts import get_object_or_404, redirect, render\nfrom django.urls import reverse\n")
    # detail box mate data
    code = code.replace('    return render(request, "desk/panel.html",\n', '''    detail, edit_form = None, None
    chosen = request.GET.get("detail", "")
    if chosen.isdigit():
        detail = staff.filter(pk=chosen).first()
    if detail:
        profile = StaffProfile.objects.filter(user=detail).first()
        edit_form = StaffDetailForm(auto_id="edit_%s", initial={
            "name": detail.first_name, "email": detail.email,
            "phone": profile.phone if profile else ""})
    return render(request, "desk/panel.html",
''')
    code = code.replace('"new_login": request.session.pop("new_login", None)}',
        '"new_login": request.session.pop("new_login", None),\n                   "detail": detail, "edit_form": edit_form}')
    # detail badalvu
    code = code.replace('    if request.POST.get("action") == "reset":\n', '''    if request.POST.get("action") == "update":
        form = StaffDetailForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            user.first_name, user.email = data["name"], data["email"]
            if data["password"]:
                user.set_password(data["password"])
                request.session["new_login"] = {"id": user.username, "password": data["password"]}
            user.save()
            StaffProfile.objects.update_or_create(user=user, defaults={"phone": data["phone"]})
            messages.success(request, f"{user.username} detail saved.")
        else:
            for field, errors in form.errors.items():
                messages.error(request, f"{field}: {' '.join(errors)}")
        return redirect(f"{reverse('panel')}?detail={user.pk}#detail")
    if request.POST.get("action") == "reset":
''')

if 'id="detail"' not in page:
    box = '''{% if detail %}<section id="detail" class="box"><h2>Staff detail <span class="sid">{{ detail.username }}</span></h2>
<dl><dt>Name</dt><dd>{{ detail.first_name|default:"-" }}</dd><dt>Mobile</dt><dd>{{ detail.staffprofile.phone|default:"-" }}</dd>
<dt>Email</dt><dd>{{ detail.email|default:"-" }}</dd><dt>Status</dt><dd>{% if detail.is_active %}Active{% else %}Blocked{% endif %}</dd>
<dt>Created</dt><dd>{{ detail.date_joined|date:"d M Y, h:i A" }}</dd><dt>Last login</dt><dd>{{ detail.last_login|date:"d M Y, h:i A"|default:"Not yet" }}</dd></dl>
<details><summary class="btn">Change detail</summary>
<form method="post" action="{% url 'toggle_staff' detail.pk %}" class="grid">{% csrf_token %}
{% for f in edit_form %}<label>{{ f.label }}{{ f }}</label>{% endfor %}
<button name="action" value="update">Save detail</button></form></details>
<a href="{% url 'panel' %}#staff">Close</a></section>{% endif %}

<section id="staff"'''
    page = page.replace('<section id="staff"', box, 1)
    page = page.replace('<button name="action" value="reset">New password</button></form>',
        '</form> <a class="btn" href="?detail={{ s.pk }}#detail">Show detail</a>')
    page = page.replace('<a href="?staff={{ s.pk }}#work">', '<a class="sid" href="?staff={{ s.pk }}#work">')
    page = page.replace('<a href="{% url \'panel\' %}#work">Show all staff</a>',
        '<p><a class="btn outline" href="{% url \'panel\' %}#work">Show all staff</a></p>')
    page = page.replace('{% for m in messages %}<p class="note">',
        '{% for m in messages %}<p class="note {{ m.tags }}">')
page = re.sub(r"admin\.css' %\}\?v=\d+", "admin.css' %}?v=3", page)

if ".sid{" not in css:
    css += '''
.sid,td a.sid{display:inline-block;background:#12343b;color:#f2a900;font-weight:700;border-radius:6px;padding:.1rem .6rem;text-decoration:none;letter-spacing:.5px}
.btn,td a.btn{display:inline-block;background:#f2a900;color:#12343b;font-weight:700;border-radius:8px;padding:.55rem 1rem;text-decoration:none;cursor:pointer;list-style:none}
.btn.outline{background:#fff;border:2px solid #12343b}
td form{display:inline}
dl{display:grid;grid-template-columns:8rem 1fr;gap:.4rem;margin:0 0 1rem}
dt{font-weight:700}
dd{margin:0;overflow-wrap:anywhere}
details{margin-bottom:1rem}
details form{margin-top:1rem}
.note.error{background:#fde2e2;color:#9b1c1c}
'''

for f, text in zip(files, (code, page, css)):
    f.write_text(text, encoding="utf-8")
print("Thai gayu. Server chalu kari Ctrl+F5 karo.")
