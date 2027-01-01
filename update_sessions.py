"""Admin, staff ane customer ne ek bija thi alag."""
from pathlib import Path

settings = Path("vyapaar/settings.py")
if not (Path("manage.py").exists() and settings.exists()):
    raise SystemExit("Aa file manage.py vala folder ma chalavo.")

Path("desk/separate.py").write_text('''from urllib.parse import urlsplit

from django.conf import settings
from django.contrib.auth.models import AnonymousUser

ADMIN = ("/panel/", "/admin-login/", "/admin-code/", "/replies/", "/positive/", "/flagged/",
         "/complaints/", "/flag/", "/suggest/", "/flagreply/")
CUSTOMER = ("/", "/track/")
ADMIN_COOKIE = "vyapaar_admin_session"


class AdminSession:
    """Admin pages potani alag login cookie vapre chhe."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path
        if path == "/logout/":
            path = urlsplit(request.META.get("HTTP_REFERER", "")).path
        if not path.startswith(ADMIN):
            return self.get_response(request)
        name = settings.SESSION_COOKIE_NAME
        request.COOKIES.pop(name, None)
        if ADMIN_COOKIE in request.COOKIES:
            request.COOKIES[name] = request.COOKIES[ADMIN_COOKIE]
        response = self.get_response(request)
        if name in response.cookies:
            old = response.cookies.pop(name)
            response.cookies[ADMIN_COOKIE] = old.value
            response.cookies[ADMIN_COOKIE].update(old)
        return response


class CustomerPages:
    """Customer page par koi staff ke admin login ganatu nathi."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path in CUSTOMER:
            request.user = AnonymousUser()
        return self.get_response(request)
''', encoding="utf-8")

text = settings.read_text(encoding="utf-8-sig")
if "desk.separate" not in text:
    text += '''
MIDDLEWARE.insert(MIDDLEWARE.index("django.contrib.sessions.middleware.SessionMiddleware"),
                  "desk.separate.AdminSession")
MIDDLEWARE.insert(MIDDLEWARE.index("django.contrib.auth.middleware.AuthenticationMiddleware") + 1,
                  "desk.separate.CustomerPages")
'''
    settings.write_text(text, encoding="utf-8")
print("Thai gayu. Server chalu kari admin ane staff ma fari login karo.")
