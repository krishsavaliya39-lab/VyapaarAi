"""Dukan no card: chhat vali design ane star, badha page par."""
from pathlib import Path

if not Path("manage.py").exists():
    raise SystemExit("Aa file manage.py vala folder ma chalavo.")

CODE = r'''import json
from pathlib import Path

from django.conf import settings

SCRIPT = """<style>
.shop-card{position:relative;overflow:hidden;display:flex;align-items:center;gap:1rem;margin:0 0 1.25rem;padding:1.6rem 1.25rem 1rem;background:#12343b;border-radius:14px;color:#fff;text-align:left}
.shop-card::after{content:"";position:absolute;top:0;right:0;width:30%;height:30px;background:linear-gradient(#f2a900,#f2a900) 0 0/100% 15px no-repeat,radial-gradient(circle at 15px 15px,#f2a900 15px,transparent 15.5px) 0 0/30px 30px repeat-x}
.shop-card i{flex:none;display:grid;place-items:center;width:3.6rem;height:3.6rem;border-radius:50%;background:#f2a900}
.shop-card b{display:block;font-size:1.5rem;line-height:1.3;color:#fff}
.shop-card small{display:block;font-size:.85rem;color:#f2a900}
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
'''

Path("desk/login_shop.py").write_text(CODE, encoding="utf-8")
settings = Path("vyapaar/settings.py")
text = settings.read_text(encoding="utf-8-sig")
if "desk.login_shop.LoginShop" not in text:
    settings.write_text(text + '\nMIDDLEWARE.append("desk.login_shop.LoginShop")\n', encoding="utf-8")
print("Card lagi gayu. Have runserver chalavo ane Ctrl+F5 karo.")
