const P = {
  ticket: "M3 7h18v3a2 2 0 000 4v3H3v-3a2 2 0 000-4z",
  search: "M11 4a7 7 0 100 14 7 7 0 000-14zM21 21l-5-5",
  send: "M22 2L11 13M22 2l-7 20-4-9-9-4z",
  chat: "M4 4h16v12H9l-5 4z",
  user: "M12 4a4 4 0 100 8 4 4 0 000-8zM4 21c0-4 4-6 8-6s8 2 8 6",
  mail: "M3 5h18v14H3zM3 6l9 7 9-7",
  phone: "M7 2h10v20H7zM11 18h2",
  box: "M3 7l9-4 9 4v10l-9 4-9-4zM3 7l9 4 9-4M12 11v10",
  date: "M4 5h16v16H4zM4 10h16M8 3v4M16 3v4",
  check: "M4 12l5 5L20 6",
  edit: "M4 20h4L20 8l-4-4L4 16z"
};
const rules = [
  [/track|search/i, "search"], [/submit|send/i, "send"], [/repl/i, "chat"],
  [/save/i, "check"], [/email/i, "mail"], [/mobile/i, "phone"],
  [/product/i, "box"], [/date|bought/i, "date"], [/name|staff|profile/i, "user"],
  [/complaint|ticket/i, "ticket"], [/./, "edit"]
];
const skip = "header, nav, aside, .topbar, .userchip, .brand, .shop-card, .card, .authbody, .stub";
document.querySelectorAll("main h1, main h2, main label, main button, main a").forEach(el => {
  if (el.matches(".stub") || el.closest(skip) || /flagged messages/i.test(el.textContent)) return;
  const name = rules.find(([word]) => word.test(el.textContent));
  if (!name) return;
  el.insertAdjacentHTML("afterbegin", '<svg class="fx-i" aria-hidden="true" width="1em" height="1em" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-.12em"><path d="' + P[name[1]] + '"/></svg>');
});

if (document.body.classList.contains("auth")) {
  const box = document.querySelector(".authbox");
  const art = [...document.querySelectorAll("svg")]
    .filter(s => box && !box.contains(s))
    .sort((a, b) => b.querySelectorAll("*").length - a.querySelectorAll("*").length)[0];
  if (art) {
    let el = art;
    while (el.parentElement !== document.body && !el.parentElement.contains(box)) el = el.parentElement;
    el.style.cssText = "position:fixed;top:0;left:0;width:100vw;height:100vh;max-width:none;max-height:none;margin:0;padding:0;z-index:0;pointer-events:none";
    for (let n = art; n !== el; n = n.parentElement) {
      n.style.width = "100%";
      n.style.height = "100%";
      n.style.maxHeight = "none";
    }
    art.setAttribute("preserveAspectRatio", "xMidYMid slice");
    box.style.position = "relative";
    box.style.zIndex = "1";
  }
}

const token = document.querySelector("input[name=csrfmiddlewaretoken]");
if (token && location.pathname.startsWith("/panel") && !location.pathname.startsWith("/panel/delete")) {
  const done = new Set();
  document.querySelectorAll("table td").forEach(cell => {
    const m = cell.textContent.trim().match(/^#(\d+)\s/);
    if (!m || done.has(m[1])) return;
    done.add(m[1]);
    const btn = document.createElement("button");
    btn.type = "button";
    btn.textContent = "Delete";
    btn.style.cssText = "display:block;margin-top:.4rem;padding:.2rem .7rem;background:#c93c3c;color:#fff";
    btn.onclick = async () => {
      if (!confirm("Delete ticket #" + m[1] + " permanently?")) return;
      const body = new URLSearchParams({pk: m[1], csrfmiddlewaretoken: token.value});
      const r = await fetch("/panel/delete/", {method: "POST", body: body});
      if (r.ok && r.url.includes("/panel/delete/")) location.reload();
      else alert("Delete failed");
    };
    cell.appendChild(btn);
  });
}


const stubs = [...document.querySelectorAll("a.stub")];
if (stubs.length > 1) {
  const number = el => parseInt(el.querySelector(".num").textContent.replace(/\D/g, ""), 10);
  const mark = document.createComment("tickets");
  stubs[0].before(mark);
  stubs.sort((a, b) => number(a) - number(b)).forEach(el => mark.before(el));
}

document.querySelectorAll("p, div").forEach(el => {
  if (!/^\s*Reason:/.test(el.textContent)) return;
  const msg = el.previousElementSibling;
  if (msg) msg.style.cssText = "background:#fdecec;border-left:6px solid #c93c3c;border-radius:8px;padding:.8rem 1rem;font-size:1.15rem;font-weight:700;color:#7a1616";
});
