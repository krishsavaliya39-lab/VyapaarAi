"""Login, form ane track page: card mathi naam kadhvu ane design sarkhi."""
from pathlib import Path

file = Path("desk/login_shop.py")
if not file.exists():
    raise SystemExit("Aa file manage.py vala folder ma chalavo.")
code = file.read_text(encoding="utf-8-sig")

EXTRA = """<style>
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
</script>"""

if 'id="public-clean"' in code:
    print("Pehla thi sudharelu chhe")
else:
    end = code.rfind("</body>\"\"\"")
    if end < 0:
        raise SystemExit("Card no code malyo nahi. Pehla update_card.py chalavo.")
    file.write_text(code[:end] + EXTRA + code[end:], encoding="utf-8")
    print("Thai gayu. Server chalu kari Ctrl+F5 karo.")
