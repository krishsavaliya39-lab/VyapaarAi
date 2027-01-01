STYLE = b"""<style>
.brand{display:inline-block!important;text-align:center}
.brand::after{content:"Customer Support Desk";display:block;position:static;width:auto;height:auto;background:none;font:500 .8rem/1.4 "Anek Latin",system-ui,sans-serif;letter-spacing:.5px;white-space:nowrap;color:#f2a900}
</style></body>"""


class Tagline:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if response.streaming or "text/html" not in response.get("Content-Type", ""):
            return response
        head, tag, tail = response.content.rpartition(b"</body>")
        if tag:
            response.content = head + STYLE + tail
            if response.has_header("Content-Length"):
                response["Content-Length"] = str(len(response.content))
        return response
