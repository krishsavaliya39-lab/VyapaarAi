"""Logout pakku: admin ane staff nu alag token, Back par page fari load."""
from pathlib import Path

if not (Path("desk/separate.py").exists() and Path("desk/secure.py").exists()):
    raise SystemExit("Pehla update_sessions.py ane update_secure.py chalavo.")

sep = Path("desk/separate.py")
code = sep.read_text(encoding="utf-8")
start, end = code.index("class AdminSession:"), code.index("class CustomerPages:")
sep.write_text(code[:start] + '''class AdminSession:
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


''' + code[end:], encoding="utf-8")

Path("desk/secure.py").write_text('''from django.utils.cache import add_never_cache_headers

RELOAD = b"""<script>
addEventListener("pageshow", e => {
  const nav = performance.getEntriesByType("navigation")[0];
  if (e.persisted || (nav && nav.type === "back_forward")) location.reload();
});
</script></body>"""


class NoStore:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if response.streaming or "text/html" not in response.get("Content-Type", ""):
            return response
        add_never_cache_headers(response)
        head, tag, tail = response.content.rpartition(b"</body>")
        if tag:
            response.content = head + RELOAD + tail
            if response.has_header("Content-Length"):
                response["Content-Length"] = str(len(response.content))
        return response
''', encoding="utf-8")
print("Thai gayu. Server chalu kari banne ma fari login karo.")
