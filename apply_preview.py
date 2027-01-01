"""preview.html mathi animation laine Django login page ma mukе chhe."""
import re
from pathlib import Path

src = Path("preview.html").read_text(encoding="utf-8-sig")
page_path = Path("templates/registration/login.html")
page = page_path.read_text(encoding="utf-8-sig")

# 1. Drawing + animation (debug guide vagar)
start = src.index('<svg id="sceneSvg"')
svg = src[start:src.index("</svg>", start) + len("</svg>")]
svg = re.sub(r'<g id="debugLayer">.*?(?=<!-- =+\s*EXACT \.fx)', "", svg, flags=re.S)

# 2. Animation no CSS
a = src.index("/* Ambient pulsing")
css = src[a:src.index("/* Optional Debug Guide", a)]
css = ":root{--speed:1;--glow:1;--play-state:running}\n" + css + """
.auth{position:relative;min-height:100vh;overflow:hidden;background:#0a2026}
.auth::before,.auth::after,html:has(.auth)::after{content:none}
.authbox{position:relative;z-index:3}
@media(prefers-reduced-motion:reduce){.flow path,.nodes circle,.ambient-glow{animation:none}.flow path{display:none}}
"""

# 3. Login box pehla no bhag badlo; form ane Admin button em j rahe
scene = '<body class="auth">\n<div class="ambient-glow" aria-hidden="true"></div>\n' + svg + "\n"
page, count = re.subn(r'<body class="auth">.*?(?=<div class="authbox">)',
                      lambda m: scene, page, flags=re.S)
if count != 1:
    raise SystemExit("login.html ma login box malyu nahi. Kai badlayu nathi.")

page = re.sub(r"<link[^>]*login_fx\.css[^>]*>\n?", "", page)
page = page.replace("</head>", '<link rel="stylesheet" href="{% static \'login_fx.css\' %}?v=30">\n</head>')

Path(str(page_path) + ".bak").write_text(page_path.read_text(encoding="utf-8-sig"), encoding="utf-8")
page_path.write_text(page, encoding="utf-8")
Path("static/login_fx.css").write_text(css, encoding="utf-8")
print("Thai gayu. Server chalu kari Ctrl+F5 karo.")
