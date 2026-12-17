"""A review page for a drawn package: the same page every time, so only the drawings and the notes change.

    python generator/page.py "<package>.pdf" "<notes>.json" "<out>.html" ["<PANEL> BOM.xlsx"]

The page is: a heading, what is the user's call and what changed in this revision, then every drawing sheet in the
package's own order, as vector, each with its own zoom. With the BOM sheet (bom_export.py) the bill of materials is
a table at the end with the quantities editable, after the BOM sheet as drawn; edits are copied out as text
for the agent, who changes the workbook. Nothing describes a drawing: the sheet says it. The notes are the JSON
file kept beside the workbook:

    {"heading": "Auto Sensory Control Panel", "line": "Axia Electric · Ranchland WTP Phase 1",
     "rev": "rev 19, 13 Nov 2026", "calls": ["<b>Job number</b> for the drawing prefix."], "changed": ["..."],
     "files": "..."}

Publishing the page is the agent's step, not this script's.
"""
import base64
import html
import json
import re
import sys

import fitz

STYLE = """<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;600&display=swap">
<style>
/* layout: one column, notes first, then each drawn sheet full width on white paper, in the package's order */
:root { --bg:#f3f5f7; --surface:#ffffff; --fg:#17212b; --muted:#566573; --line:#d5dbe1; --accent:#0b5cab;
  --display:"Space Grotesk","Segoe UI",sans-serif; --body:"Inter","Segoe UI",system-ui,sans-serif; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --bg:#11171d; --surface:#1a232c; --fg:#e6ecf1; --muted:#9aa8b5; --line:#2e3b47; --accent:#6db3f2; color-scheme:dark } }
:root[data-theme="dark"] { --bg:#11171d; --surface:#1a232c; --fg:#e6ecf1; --muted:#9aa8b5; --line:#2e3b47; --accent:#6db3f2; color-scheme:dark }
body { background:var(--bg); color:var(--fg); font-family:var(--body); font-size:15px; line-height:1.55; }
.wrap { max-width:1280px; margin:0 auto; padding-block:28px 56px; padding-left:max(16px, env(safe-area-inset-left, 0px)); padding-right:max(16px, env(safe-area-inset-right, 0px)); display:flex; flex-direction:column; gap:28px; }
h1,h2,h3 { font-family:var(--display); text-wrap:balance; margin:0; }
h1 { font-size:30px; line-height:1.15; } h2 { font-size:19px; } h3 { font-size:17px; }
.eyebrow { font-size:12px; letter-spacing:.08em; text-transform:uppercase; color:var(--muted); }
.cols { display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:20px; }
.cols > div { min-width:0; }
ul { margin:8px 0 0; padding-left:20px; } li { margin:4px 0; }
.sheet { margin:0; display:flex; flex-direction:column; gap:10px; }
.sheet p { margin:2px 0 0; color:var(--muted); max-width:75ch; }
.tag { font-size:12px; letter-spacing:.06em; text-transform:uppercase; color:var(--accent); }
.paper { background:#fff; border:1px solid var(--line); border-radius:6px; overflow:auto; max-height:88vh; cursor:grab; }
.paper.drag { cursor:grabbing; user-select:none; }
.paper img { display:block; width:100%; min-width:720px; max-width:none; height:auto; -webkit-user-drag:none; }
.bar { display:flex; gap:6px; align-items:center; flex-wrap:wrap; }
.bar button { font:inherit; font-size:13px; min-width:34px; padding:4px 10px; border:1px solid var(--line); border-radius:6px; background:var(--surface); color:var(--fg); cursor:pointer; }
.bar button:hover { border-color:var(--accent); }
.bar span { font-size:12px; color:var(--muted); min-width:44px; }
.bom { overflow-x:auto; }
.bom table { border-collapse:collapse; font-size:12.5px; line-height:1.3; font-variant-numeric:tabular-nums; width:100%; }
.bom th { text-align:left; font-weight:600; color:var(--muted); font-size:11px; letter-spacing:.06em; text-transform:uppercase; padding:3px 10px 3px 0; border-bottom:1px solid var(--line); }
.bom td { padding:2px 10px 2px 0; border-bottom:1px solid var(--line); white-space:nowrap; }
.bom td.d { white-space:normal; min-width:260px; color:var(--muted); }
.bom td.n, .bom th.n { text-align:right; }
.bom input { font:inherit; width:56px; text-align:right; padding:1px 4px; border:1px solid transparent; border-radius:4px; background:transparent; color:var(--fg); }
.bom input:hover, .bom input:focus { border-color:var(--line); background:var(--surface); }
.bom tr.ch td { background:color-mix(in srgb, var(--accent) 12%, transparent); }
.bom input.c { width:170px; text-align:left; }
.bom input.ch { border-color:var(--accent); }
#bomout { width:100%; min-height:70px; font:12.5px/1.4 ui-monospace,Consolas,monospace; background:var(--surface); color:var(--fg); border:1px solid var(--line); border-radius:6px; padding:8px; }
code { font-size:13px; overflow-wrap:anywhere; }
</style>
"""
SCRIPT = """
<script>
document.querySelectorAll('.sheet').forEach(function (fig) {
  var paper = fig.querySelector('.paper'), img = paper.querySelector('img'), out = fig.querySelector('.bar span'), z = 1;
  function set(nz, cx, cy) {
    nz = Math.max(1, Math.min(8, nz));
    var r = paper.getBoundingClientRect();
    if (cx === undefined) { cx = r.width / 2; cy = r.height / 2; }
    var fx = (paper.scrollLeft + cx) / img.clientWidth, fy = (paper.scrollTop + cy) / img.clientHeight;
    z = nz; img.style.width = (z * 100) + '%'; out.textContent = Math.round(z * 100) + '%';
    paper.scrollLeft = fx * img.clientWidth - cx; paper.scrollTop = fy * img.clientHeight - cy;
  }
  fig.querySelectorAll('.bar button').forEach(function (b) {
    b.addEventListener('click', function () { set(b.dataset.z === 'fit' ? 1 : z * (b.dataset.z === 'in' ? 1.5 : 1 / 1.5)); });
  });
  paper.addEventListener('wheel', function (e) {
    if (!e.ctrlKey && !e.metaKey) return;
    e.preventDefault(); var r = paper.getBoundingClientRect();
    set(z * (e.deltaY < 0 ? 1.2 : 1 / 1.2), e.clientX - r.left, e.clientY - r.top);
  }, { passive: false });
  paper.addEventListener('dblclick', function (e) { var r = paper.getBoundingClientRect(); set(z * 2, e.clientX - r.left, e.clientY - r.top); });
  var d = null;
  paper.addEventListener('pointerdown', function (e) { if (e.pointerType === 'touch') return; d = [e.clientX, e.clientY, paper.scrollLeft, paper.scrollTop]; paper.classList.add('drag'); });
  window.addEventListener('pointermove', function (e) { if (!d) return; paper.scrollLeft = d[2] - (e.clientX - d[0]); paper.scrollTop = d[3] - (e.clientY - d[1]); });
  window.addEventListener('pointerup', function () { d = null; paper.classList.remove('drag'); });
});
(function () {
  var box = document.querySelector('.bom'); if (!box) return;
  var btn = document.getElementById('bomcopy'), out = document.getElementById('bomout');
  function changes() {
    var lines = [];
    box.querySelectorAll('tbody tr').forEach(function (tr) {
      var on = false;
      tr.querySelectorAll('input').forEach(function (i) {
        var v = i.value.trim(), ch = v !== i.dataset.was;
        i.classList.toggle('ch', ch); on = on || ch;
        if (ch) lines.push('Item ' + tr.dataset.item + ' ' + tr.dataset.cat + ': ' + i.dataset.f + ' ' + i.dataset.was + ' -> ' + v);
      });
      tr.classList.toggle('ch', on);
    });
    btn.hidden = !lines.length; btn.textContent = 'Copy ' + lines.length + ' change' + (lines.length === 1 ? '' : 's');
    if (!lines.length) out.hidden = true;
    return lines.join('\\n');
  }
  box.addEventListener('input', changes);
  btn.addEventListener('click', function () {
    var t = changes();
    function show() { out.hidden = false; out.value = t; out.select(); }
    try { navigator.clipboard.writeText(t).then(function () { btn.textContent = 'Copied'; }, show); } catch (e) { show(); }
  });
})();
</script>"""


def bom_table(xlsx):
    """The BOM sheet (bom_export.py) as a tight table, the quantities editable; changed lines copy out as text."""
    if not xlsx:
        return ""
    import openpyxl
    sheet = list(openpyxl.load_workbook(xlsx, read_only=True).active.iter_rows(values_only=True))
    head = list(sheet[0])
    col = lambda *names: next((head.index(n) for n in names if n in head), None)     # by header: the column order is inside sales'
    at = [col("Item"), col("Qty"), col("Mfg"), col("Part Number", "Catalog"), col("Description")]
    rows = [[r[k] if k is not None else "" for k in at] for r in sheet[1:] if r and r[at[0]] is not None]   # not the SHIP LOOSE gap
    e = lambda v: html.escape("" if v is None else str(v))
    body = "".join(f'<tr data-item="{e(i)}" data-cat="{e(c)}"><td class="n">{e(i)}</td>'
                   f'<td class="n"><input type="text" inputmode="numeric" data-f="Qty" value="{e(q)}" data-was="{e(q)}" aria-label="Quantity, item {e(i)}"></td>'
                   f'<td>{e(m)}</td><td><input type="text" class="c" data-f="Catalog" value="{e(c)}" data-was="{e(c)}" aria-label="Catalog, item {e(i)}"></td>'
                   f'<td class="d">{e(d)}</td></tr>' for i, q, m, c, d in rows)
    return ('\n<section class="sheet"><h3>Bill of materials</h3><div class="bom"><table><thead><tr><th class="n">Item</th>'
            '<th class="n">Qty</th><th>Mfg</th><th>Catalog</th><th>Description</th></tr></thead><tbody>' + body +
            '</tbody></table></div><div class="bar"><button id="bomcopy" hidden>Copy changes</button></div>'
            '<textarea id="bomout" hidden readonly aria-label="Changed quantities"></textarea></section>')
TITLES = {"BOM": "Bill of materials", "ENC": "Enclosure layout", "SUB": "Subpanel layout", "RACK": "Rack layout",
          "TSDC": "24 VDC terminal strips", "PLA": "Placards and nameplates"}
SKIP = ("CVR", "TOC")                    # the cover and contents are not review sheets


def sheet(page):
    """(code, title) from the title block: the drawing name is the lowest, right-most TAS-... word on the sheet; its last
    part is the sheet's code, which names it (TITLES)."""
    norm = lambda t: t.replace("‐", "-").replace("­", "-").replace(" ", " ")
    words = [(w[3], w[0], norm(w[4])) for w in page.get_text("words")]
    names = [w for w in words if re.fullmatch(r"TAS-[A-Z0-9_-]+", w[2]) and w[0] > page.rect.height * 0.9]
    if not names:
        return "", ""
    y, x, name = max(names)
    code = name.split("-")[-1]
    return code, TITLES.get(re.sub(r"\d+$", "", code), code)


def build(pdf, notes_path, out, bom=None):
    notes = json.loads(open(notes_path, encoding="utf-8").read())
    doc = fitz.open(pdf)
    figs = []
    for n, page in enumerate(doc, start=1):
        code, title = sheet(page)
        if code in SKIP or not code:
            continue
        svg = base64.b64encode(page.get_svg_image(text_as_path=True).encode("utf-8")).decode()
        figs.append(f'<figure class="sheet"><figcaption><span class="tag">Sheet {n} of {len(doc)} · {html.escape(code)}</span>'
                    f'<h3>{html.escape(title)}</h3></figcaption>'
                    f'<div class="bar"><button data-z="out" aria-label="Zoom out">&minus;</button><button data-z="in" aria-label="Zoom in">+</button>'
                    f'<button data-z="fit">Fit</button><span>100%</span></div>'
                    f'<div class="paper"><img alt="{html.escape(title)}" src="data:image/svg+xml;base64,{svg}"></div></figure>')

    def block(heading, items):
        return f"<h2>{heading}</h2><ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>" if items else ""
    page_html = (f"<title>{html.escape(notes.get('title', notes['heading']))}</title>\n" + STYLE + '<div class="wrap">\n<header>'
                 f'<div class="eyebrow">{html.escape(notes["line"])} · {html.escape(notes["rev"])}</div><h1>{html.escape(notes["heading"])}</h1></header>\n'
                 f'<section class="cols"><div>{block("Changed in this revision", notes.get("changed"))}</div>'
                 f'<div>{block("Your call", notes.get("calls"))}</div></section>\n' + "\n".join(figs) + bom_table(bom) + SCRIPT +
                 f'\n<footer class="eyebrow">Files: <code>{html.escape(str(notes.get("files", "")))}</code></footer>\n</div>')
    open(out, "w", encoding="utf-8").write(page_html)
    print(f"{out}: {len(figs)} sheets, {len(page_html) // 1024} KB")


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5):
        sys.exit(__doc__)
    build(*sys.argv[1:])
