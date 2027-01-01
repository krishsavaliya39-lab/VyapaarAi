"""Dashboard na rating card ma expected rating."""
import re
from pathlib import Path

stats = Path("desk/stats.py")
page = Path("templates/desk/dashboard.html")
if not (stats.exists() and page.exists() and Path("desk/predict.py").exists()):
    raise SystemExit("Pehla update_predict.py chalavo (manage.py vala folder ma).")

code = stats.read_text(encoding="utf-8-sig")
if "def expected" not in code:
    code = code.replace('"tickets": tickets, "status": status, "me": work(request.user)}',
        '"tickets": tickets, "status": status, "me": work(request.user),\n                   "guess": expected(request.user)}')
    code += '''

def expected(user):
    """Staff na chhella reply par thi rating no andaj."""
    from .predict import ml_score, rule_score
    last = {}
    for a in Activity.objects.filter(user=user, action="Reply").select_related("ticket").order_by("at"):
        last[a.ticket_id] = a
    scores = []
    for a in last.values():
        ml, _ = ml_score(a.ticket, a.detail)
        scores.append(rule_score(a.ticket, a.detail)[0] if ml is None else ml)
    if not scores:
        return None
    return {"score": round(sum(scores) / len(scores)), "count": len(scores)}
'''
    stats.write_text(code, encoding="utf-8")

html = page.read_text(encoding="utf-8-sig")
new = '''{% else %}{% if guess %}<div class="donut" style="--p:{{ guess.score }}"><span>{{ guess.score }}%</span></div>Expected happy (estimate from {{ guess.count }} replies). No real ratings yet.{% else %}Save a reply to see the expected rating.{% endif %}{% endif %}'''
if "Expected happy" not in html:
    html, n = re.subn(r"\{% else %\}No customer ratings yet\.\{% endif %\}", lambda m: new, html)
    if not n:
        raise SystemExit("Dashboard ma rating card malyu nahi.")
    page.write_text(html, encoding="utf-8")
print("Thai gayu. Server chalu kari Ctrl+F5 karo.")
