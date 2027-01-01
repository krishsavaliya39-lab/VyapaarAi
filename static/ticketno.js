(() => {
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
