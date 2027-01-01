from django.utils.cache import add_never_cache_headers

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
