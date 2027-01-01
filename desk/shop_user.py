import json


class ShopUser:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        user = getattr(request, "user", None)
        if (not user or not user.is_authenticated or response.status_code != 200
                or response.streaming or "text/html" not in response.get("Content-Type", "")):
            return response
        name = json.dumps(user.get_full_name() or user.username).replace("<", "\\u003c")
        script = """<script>
document.addEventListener("DOMContentLoaded", () => {
  const card = document.querySelector(".shop-card");
  if (!card || card.querySelector(".userchip, .shop-user")) return;
  const tag = document.createElement("span");
  tag.className = "shop-user";
  tag.textContent = __NAME__;
  tag.style.cssText = "margin-left:auto;font-size:1.2rem;font-weight:700;color:#fff";
  card.appendChild(tag);
});
</script></body>""".replace("__NAME__", name)
        head, found, tail = response.content.rpartition(b"</body>")
        if found:
            response.content = head + script.encode() + tail
            if response.has_header("Content-Length"):
                response["Content-Length"] = str(len(response.content))
        return response
