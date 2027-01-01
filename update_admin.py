"""Admin page: teal design, logo, Admin jamni baju, password option, back button."""
import re
from pathlib import Path

files = [Path(p) for p in ("desk/panel.py", "templates/desk/panel.html",
                           "static/admin.css", "static/style.css",
                           "templates/registration/login.html")]
if not all(f.exists() for f in files):
    raise SystemExit("Aa file manage.py vala folder ma, apply_admin.py pachhi chalavo.")
code, page, css, style, login = [f.read_text(encoding="utf-8-sig") for f in files]

# 1. Password option (khali rakhо to jate bane)
if "password = forms.CharField" not in code:
    code = code.replace('    email = forms.EmailField()\n', '''    email = forms.EmailField()
    password = forms.CharField(
        label="Password (khali rakho to jate banshe)", required=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}))

    def clean_password(self):
        value = self.cleaned_data["password"]
        if value:
            validate_password(value)
        return value
''')
    code = code.replace('from django.contrib.auth.decorators import user_passes_test\n',
        'from django.contrib.auth.decorators import user_passes_test\nfrom django.contrib.auth.password_validation import validate_password\n')
    code = code.replace('password = new_password()\n        with transaction',
                        'password = data["password"] or new_password()\n        with transaction')

# 2. Logo, Admin jamni baju, show password
page = re.sub(r'<a class="brand".*?</a>',
    '<a class="brand" href="{% url \'panel\' %}"><b>V</b>yapaar<span>Ai</span></a>', page, flags=re.S)
if 'class="role"' not in page:
    page = page.replace('</nav></header>', '</nav><span class="role">Admin</span></header>')
    page = page.replace('<button>Create staff ID</button>',
        '<button>Create staff ID</button><label class="show"><input type="checkbox" id="show"> Show password</label>')
    page = page.replace('</script>', '''const show = document.getElementById("show");
show.onchange = () => document.getElementById("id_password").type = show.checked ? "text" : "password";
</script>''')
page = re.sub(r"admin\.css' %\}\?v=\d+", "admin.css' %}?v=2", page)

# 3. Website jevo j rang
for old, new in {"#1c1b3a": "#12343b", "#f4f3fb": "#f3f6f6", "#dcdaf0": "#dbe4e3",
                 "#34325f": "#1f4a53", "#3b37a0": "#12343b"}.items():
    css = css.replace(old, new)
if ".role{" not in css:
    css += '''
header{border-bottom:5px solid #f2a900;flex-wrap:wrap}
nav{margin-left:auto}
.brand b{color:#f2a900}
.brand span{display:inline-block;margin-left:.25rem;padding:0 .5rem;background:#f2a900;color:#12343b;border-radius:10px 10px 10px 2px}
.role{color:#f2a900;font-weight:700;border:2px solid #f2a900;border-radius:99px;padding:.15rem .9rem}
.box{box-shadow:0 4px 14px rgba(18,52,59,.07)}
.grid .show{align-self:center}
.show input{display:inline;width:auto}
'''

# 4. "Back to staff login" button jevu
if ".authbody p a{" not in style:
    style += '''
.authbody p a{display:block;text-align:center;margin-top:1rem;padding:.65rem;border:2px solid var(--ink);border-radius:8px;font-weight:700;text-decoration:none;color:var(--ink)}
.authbody p a:hover{background:var(--ink);color:#fff}
'''
login = re.sub(r"style\.css' %\}\?v=\d+", "style.css' %}?v=40", login)

for f, text in zip(files, (code, page, css, style, login)):
    f.write_text(text, encoding="utf-8")
print("Thai gayu. Server chalu kari Ctrl+F5 karo.")
