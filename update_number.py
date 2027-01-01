from pathlib import Path


def read(p):
    return Path(p).read_text(encoding="utf-8-sig")


def save(p, text):
    Path(p).write_text(text, encoding="utf-8")


html = read("templates/desk/flagged.html")
for name, state, color in [("Valid", "valid", "#2e8b57"), ("Reject", "rejected", "#c93c3c")]:
    test = '{% if f.state == "' + state + '" %}'
    button = ('<button ' + test + 'style="background:' + color + ';color:#fff"{% endif %}>'
              + test + '&#10003; {% endif %}' + name + '</button>')
    html = html.replace('<button>' + name + '</button>', button)
save("templates/desk/flagged.html", html)

save("static/ticketno.js", r'''(() => {
  const root = document.querySelector("main");
  if (!root) return;
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  const nodes = [];
  while (walker.nextNode()) {
    const node = walker.currentNode;
    if (/#\d+/.test(node.textContent) && !node.parentElement.closest("textarea,script,style,.tno")) nodes.push(node);
  }
  nodes.forEach(node => {
    const parts = node.textContent.split(/(#\d+)/).map(part => {
      if (!/^#\d+$/.test(part)) return part;
      const badge = document.createElement("span");
      badge.className = "tno";
      badge.textContent = part;
      badge.style.cssText = "display:inline-block;padding:0 .55rem;border-radius:8px;background:#12343b;color:#fff;font-size:1rem;font-weight:700;white-space:nowrap";
      return badge;
    });
    node.replaceWith(...parts);
  });
})();
''')

for name in ["templates/base.html", "templates/desk/complaints.html"]:
    if Path(name).exists():
        page = read(name)
        if "ticketno.js" not in page:
            save(name, page.replace("</body>", '<script src="/static/ticketno.js"></script></body>'))
print("Done")
