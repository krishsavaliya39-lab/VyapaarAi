"""Close button, green Staff ID, naam par click thi profile, sachu ID."""
import re
from pathlib import Path

names = ["templates/base.html", "templates/desk/panel.html", "templates/desk/profile.html",
         "static/style.css", "static/admin.css"]
files = [Path(n) for n in names]
if not all(f.exists() for f in files):
    raise SystemExit("Aa file manage.py vala folder ma, update_profile.py pachhi chalavo.")
base, panel, profile, style, admin = [f.read_text(encoding="utf-8-sig") for f in files]

# 1. Upar na naam par click karta profile khule
base = re.sub(r'<a class="userchip" href=".*?">\s*<span>',
              '<a class="userchip" href="{% url \'profile\' %}">\n<span>', base, flags=re.S)
base = re.sub(r"style\.css' %\}(\?v=\d+)?", "style.css' %}?v=60", base)

# 2. Close button
panel = panel.replace('<a href="{% url \'panel\' %}#staff">Close</a>',
                      '<p><a class="btn outline" href="{% url \'panel\' %}#staff">Close</a></p>')
panel = re.sub(r"admin\.css' %\}(\?v=\d+)?", "admin.css' %}?v=60", panel)

# 3. Sachu ID (admin mate alag)
new_id = ('{% if user.is_superuser %}<p>Admin ID: <b class="sid">VA{{ user.pk|stringformat:"03d" }}</b><br>'
          'Login username: {{ user.username }}</p>\n'
          '<p><a class="adminlink" href="{% url \'panel\' %}">Open admin panel</a></p>'
          '{% else %}<p>Staff ID: <b class="sid">{{ user.username }}</b></p>{% endif %}')
if "Admin ID:" not in profile:
    profile = profile.replace('<p>Staff ID: <b class="sid">{{ user.username }}</b></p>', new_id)

# 4. ID khali green lakhan
green = "\n.sid,td a.sid{background:none;color:#1e8a4c;padding:0;font-weight:700}\n"
if green not in style:
    style += green + ".adminlink{display:inline-block;background:var(--gold);color:var(--ink);font-weight:700;border-radius:8px;padding:.5rem 1rem;text-decoration:none}\n"
if green not in admin:
    admin += green

for f, text in zip(files, (base, panel, profile, style, admin)):
    f.write_text(text, encoding="utf-8")
print("Thai gayu. Server chalu kari Ctrl+F5 karo.")
