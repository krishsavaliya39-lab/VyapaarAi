import re
from pathlib import Path

flags_file = Path("desk/flags.py")
code = flags_file.read_text(encoding="utf-8-sig")
if "def with_drafts" not in code:
    code = code.replace('Flag.objects.select_related("ticket").order_by("-pk")', "with_drafts()")
    code += '''

def with_drafts():
    from .views import REPLIES
    flags = list(Flag.objects.select_related("ticket").order_by("-pk"))
    for f in flags:
        reply = REPLIES.get(f.ticket.category, REPLIES["General"])
        f.draft = f"Hello {f.ticket.name},\\n\\n{reply}\\n\\nTeam VyapaarAi"
    return flags
'''
    flags_file.write_text(code, encoding="utf-8")

page = Path("templates/desk/flagged.html")
html = page.read_text(encoding="utf-8-sig")
html = re.sub(r'<p><button type="button" class="ai".*?</p>', "<label>Suggested reply</label>", html)
html = re.sub(r"<script>.*?</script>\s*", "", html, flags=re.S)
html = html.replace('placeholder="Reply" required></textarea>', 'required>{{ f.draft }}</textarea>')
page.write_text(html, encoding="utf-8")
print("Done")
