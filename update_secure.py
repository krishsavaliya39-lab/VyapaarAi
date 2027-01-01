"""Logo thi dashboard, logout pachhi Back bandh, session timeout."""
import re
from pathlib import Path

base = Path("templates/base.html")
settings = Path("vyapaar/settings.py")
if not (base.exists() and settings.exists()):
    raise SystemExit("Aa file manage.py vala folder ma chalavo.")

# 1. Logo: staff ne dashboard, admin ne panel, customer ne form
target = ('<a class="brand" href="{% if user.is_superuser %}/panel/{% elif user.is_staff %}'
          "{% url 'dashboard' %}{% else %}{% url 'new_ticket' %}{% endif %}\">")
html = base.read_text(encoding="utf-8-sig")
if "{% elif user.is_staff %}" not in target or target not in html:
    html, count = re.subn(r"<a class=\"brand\" href=\"\{% url 'new_ticket' %\}\">", lambda m: target, html)
    print("Logo:", "sudharyo" if count else "link malyo nahi")
    base.write_text(html, encoding="utf-8")

# 2. Page browser ma save na thay
Path("desk/secure.py").write_text('''from django.utils.cache import add_never_cache_headers


class NoStore:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if "text/html" in response.get("Content-Type", ""):
            add_never_cache_headers(response)
        return response
''', encoding="utf-8")

# 3. Session
text = settings.read_text(encoding="utf-8-sig")
if "desk.secure.NoStore" not in text:
    text += '''
SESSION_COOKIE_AGE = 30 * 60              # 30 minute kai na karo to logout
SESSION_SAVE_EVERY_REQUEST = True         # darek click par samay fari sharu
SESSION_EXPIRE_AT_BROWSER_CLOSE = True    # browser bandh thay to logout
LOGOUT_REDIRECT_URL = "login"
MIDDLEWARE.append("desk.secure.NoStore")
'''
    settings.write_text(text, encoding="utf-8")
print("Thai gayu. Server chalu kari Ctrl+F5 karo.")
