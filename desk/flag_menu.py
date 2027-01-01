from .models import Flag

SCRIPT = """<script>
(() => {
  const work = [...document.querySelectorAll("a")].find(a => a.textContent.trim() === "Work record");
  const main = document.querySelector("main");
  if (!work || !main) return;
  const link = work.cloneNode();
  link.removeAttribute("class");
  link.href = "#flagged";
  link.textContent = "Flagged (COUNT)";
  work.after(link);
  let frame;
  const close = () => {
    if (!frame) return;
    frame.remove();
    frame = null;
    [...main.children].forEach(el => el.style.display = "");
  };
  const open = () => {
    if (frame) return;
    [...main.children].forEach(el => el.style.display = "none");
    frame = document.createElement("iframe");
    frame.style.cssText = "width:100%;height:80vh;border:0;visibility:hidden";
    frame.onload = () => {
      const page = frame.contentDocument;
      page.body.className = "";
      const style = page.createElement("style");
      style.textContent = 'body>header,a[href="/panel/"]{display:none!important}';
      page.head.appendChild(style);
      frame.style.visibility = "visible";
    };
    frame.src = "/flagged/";
    main.appendChild(frame);
  };
  link.addEventListener("click", e => { e.preventDefault(); open(); });
  work.parentElement.addEventListener("click", e => {
    const other = e.target.closest("a");
    if (other && other !== link) close();
  });
})();
</script></body>"""


class FlagMenu:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if request.path != "/panel/" or response.status_code != 200 or not request.user.is_superuser:
            return response
        count = Flag.objects.filter(state="pending").count()
        script = SCRIPT.replace("COUNT", str(count))
        response.content = response.content.replace(b"</body>", script.encode())
        return response
