import re
from pathlib import Path


def read(p):
    return Path(p).read_text(encoding="utf-8-sig")


def save(p, text):
    Path(p).write_text(text, encoding="utf-8")


if not Path("shop.txt").exists():
    save("shop.txt", "Krish Fashion Store")

save("desk/shop.py", '''from django.conf import settings


def shop(request):
    return {"shop_name": settings.SHOP_NAME}
''')

config = read("vyapaar/settings.py")
if "SHOP_NAME" not in config:
    save("vyapaar/settings.py", config + '''
SHOP_NAME = (BASE_DIR / "shop.txt").read_text(encoding="utf-8-sig").strip() or "VyapaarAi"
TEMPLATES[0]["OPTIONS"]["context_processors"].append("desk.shop.shop")
''')

for page in Path("templates").rglob("*.html"):
    html = read(page)
    new = re.sub(r'<b class="v">V</b>yapaar\s*<span>Ai</span>', "{{ shop_name }} <span>Ai</span>", html)
    new = new.replace("<title>VyapaarAi</title>", "<title>{{ shop_name }}</title>")
    if new != html:
        save(page, new)
        print("Updated:", page)

for name in ["desk/views.py", "desk/rag.py", "desk/flags.py"]:
    if Path(name).exists():
        code = read(name)
        if "Team VyapaarAi" in code:
            code = code.replace("Team VyapaarAi", "Team {settings.SHOP_NAME}")
            save(name, "from django.conf import settings\n" + code)
            print("Updated:", name)
