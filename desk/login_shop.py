import json
from pathlib import Path

from django.conf import settings

SCRIPT = """<style>
.shop-card{position:relative;overflow:hidden;display:flex;align-items:center;gap:1rem;margin:0 0 1.25rem;padding:1.6rem 1.25rem 1rem;background:#12343b;border-radius:14px;color:#fff;text-align:left}
.shop-card::after{content:"";position:absolute;top:0;right:0;width:30%;height:30px;background:linear-gradient(#f2a900,#f2a900) 0 0/100% 15px no-repeat,radial-gradient(circle at 15px 15px,#f2a900 15px,transparent 15.5px) 0 0/30px 30px repeat-x}
.shop-card i{flex:none;display:grid;place-items:center;width:3.6rem;height:3.6rem;border-radius:50%;background:#f2a900}
.shop-card b{display:block;font-size:1.5rem;line-height:1.3;color:#fff}
.shop-card small{display:block;font-size:.85rem;color:#f2a900}
.shop-card .userchip{background:none!important;border:0!important;box-shadow:none;color:#fff!important;padding:0!important;align-self:center}
.shop-card .userchip span{background:#f2a900!important;color:#12343b!important}
.shop-card .userchip:hover{color:#f2a900!important}
.brand::after{content:"Customer Support Desk";display:block;position:static;width:auto;height:auto;background:none;margin-top:.15rem;font:500 .8rem/1.3 "Anek Latin",system-ui,sans-serif;letter-spacing:.4px;color:#f2a900;white-space:nowrap}
</style><script>
(() => {
  if (window !== window.top || document.querySelector(".shop-card")) return;
  const title = document.querySelector(".authbody h1");
  const main = document.querySelector("main");
  if (!title && !main) return;
  const card = document.createElement("div");
  card.className = "shop-card";
  card.innerHTML = '<i aria-hidden="true"><svg width="30" height="30" viewBox="0 0 24 24" fill="#12343b"><path d="M12 2l3 6.5 7 .8-5.2 4.8 1.4 7-6.2-3.5-6.2 3.5 1.4-7L2 9.3l7-.8z"/></svg></i><span><b></b><small>Customer support desk</small></span>';
  card.querySelector("b").textContent = __NAME__;
  if (title) title.before(card); else main.prepend(card);
  if (!title) {
    const head = document.querySelector("header");
    let top = 0;
    if (head && head.offsetHeight < window.innerHeight / 2) {
      head.style.position = "sticky";
      head.style.top = "0";
      head.style.zIndex = "30";
      top = head.offsetHeight + 12;
    }
    card.style.position = "sticky";
    card.style.top = top + "px";
    card.style.zIndex = "20";
    card.style.boxShadow = "0 -12px 0 #f3f6f6";
  }
  const chip = document.querySelector(".topbar .userchip");
  if (chip) {
    const bar = chip.parentElement;
    chip.style.cssText = "margin-left:auto;flex:none;position:relative;z-index:1";
    card.appendChild(chip);
    bar.remove();
  }
})();
</script><style>
.authbody .shop-card{padding:2rem 1rem .9rem;gap:.8rem}
.authbody .shop-card::after{width:100%;height:20px;background:linear-gradient(#f2a900,#f2a900) 0 0/100% 10px no-repeat,radial-gradient(circle at 10px 10px,#f2a900 10px,transparent 10.5px) 0 0/20px 20px repeat-x}
.authbody .shop-card small{display:none}
.authbody h1{text-align:center}
.authbody form:not(.code)>button,#adminbtn{width:100%}
.code{flex-wrap:wrap!important}
.codebox:not(.open){display:none!important}
.codebox.open{flex-basis:100%;max-width:100%;animation:codein .35s ease}
@keyframes codein{from{opacity:0;transform:translateY(-.5rem)}}
</style><script id="public-clean">
(() => {
  if (!["/", "/track/", "/login/", "/admin-login/"].includes(location.pathname)) return;
  const clean = () => {
    document.querySelectorAll(".topbar, .userchip").forEach(el => el.remove());
    document.querySelectorAll(".shop-card").forEach(card => {
      [...card.children].slice(2).forEach(el => el.remove());
    });
  };
  clean();
  new MutationObserver(clean).observe(document.body, {childList: true, subtree: true});
})();
</script></body>"""


class LoginShop:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if response.status_code != 200 or response.streaming or "text/html" not in response.get("Content-Type", ""):
            return response
        file = Path(settings.BASE_DIR) / "shop.txt"
        name = file.read_text(encoding="utf-8-sig").strip() if file.exists() else "XYZ Super Market"
        script = SCRIPT.replace("__NAME__", json.dumps(name).replace("<", "\\u003c"))
        head, tag, tail = response.content.rpartition(b"</body>")
        if tag:
            response.content = head + script.encode() + tail
            if response.has_header("Content-Length"):
                response["Content-Length"] = str(len(response.content))
        return response
