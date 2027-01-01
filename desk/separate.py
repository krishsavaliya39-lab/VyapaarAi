from urllib.parse import urlsplit

from django.conf import settings
from django.contrib.auth.models import AnonymousUser

ADMIN = ("/panel/", "/admin-login/", "/admin-code/", "/replies/", "/positive/", "/flagged/",
         "/complaints/", "/flag/", "/suggest/", "/flagreply/")
CUSTOMER = ("/", "/track/")
ADMIN_COOKIE = "vyapaar_admin_session"


class AdminSession:
    """Admin pages ni session ane CSRF cookie alag."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path
        if path == "/logout/":
            path = urlsplit(request.META.get("HTTP_REFERER", "")).path
        if not path.startswith(ADMIN):
            return self.get_response(request)
        pairs = [(settings.SESSION_COOKIE_NAME, ADMIN_COOKIE)]
        if path != "/admin-code/":  # aa form staff login page parthi aave chhe
            pairs.append((settings.CSRF_COOKIE_NAME, "vyapaar_admin_csrf"))
        for name, own in pairs:
            request.COOKIES.pop(name, None)
            if own in request.COOKIES:
                request.COOKIES[name] = request.COOKIES[own]
        response = self.get_response(request)
        for name, own in pairs:
            if name in response.cookies:
                old = response.cookies.pop(name)
                response.cookies[own] = old.value
                response.cookies[own].update(old)
        return response


class CustomerPages:
    """Customer page par koi staff ke admin login ganatu nathi."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path in CUSTOMER:
            request.user = AnonymousUser()
        return self.get_response(request)
