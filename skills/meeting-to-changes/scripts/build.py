"""Build the before and after document from changes.json.

Usage: python3 build.py <folder> [--no-pdf]
The folder holds changes.json and images/:
  <note>.jpg            crop of the handwritten note, named in each change
  before_<page>_1.jpg   photos of the page today (up to 3: _1, _2, _3)
  planned_<page>.jpg    drawing of the plan
  after_<page>.jpg      photo of the finished page, once it is built (also _1, _2, _3)
Writes before-after.html and before-after.pdf in the folder. Nothing is uploaded.
"""
import glob, html, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

CSS = """@page{size:A4 landscape;margin:11mm}*{box-sizing:border-box}
body{font:15px/1.5 "Avenir Next","Segoe UI",Roboto,sans-serif;color:#20222e;max-width:1060px;margin:0 auto;padding:28px 20px;background:#fff}
h1{font-size:30px;margin:0 0 6px;line-height:1.2}h2{font-size:22px;margin:0 0 2px}h3{font-size:14px;margin:0 0 6px;color:var(--main)}p{margin:0 0 10px;max-width:75ch}
small{display:block;color:#5d6178;font-size:12px;margin-top:6px;line-height:1.35}
section{border-top:3px solid var(--accent);padding-top:14px;margin-top:38px}
.cmp{display:flex;gap:22px;margin:12px 0 18px;align-items:flex-start}.n1{width:190px}.n2{width:386px}.n3{width:560px}
.sl{display:flex;gap:6px;align-items:flex-start}.ph{flex:1;width:100%;min-width:0;border:1px solid #d5d8e8;border-radius:8px}
.slot{width:100%;min-height:150px;border:2px dashed #b9bedb;border-radius:8px;display:grid;place-items:center;text-align:center;padding:14px;color:#5d6178;font-size:13px}
table{width:100%;border-collapse:collapse;font-size:14px}th{text-align:left;color:var(--main);font-size:13px;padding:6px 10px;border-bottom:2px solid #d5d8e8}
td{vertical-align:top;padding:10px;border-bottom:1px solid #e3e5f0}.nt{width:100%;border-radius:4px;display:block}
.st{white-space:nowrap;font-size:12px;font-weight:600;background:#eceef5;color:#444a63;border-radius:99px;padding:3px 9px}.st.y{background:#1f7a4d;color:#fff}
@media screen and (max-width:800px){.cmp{flex-wrap:wrap}.n2,.n3{width:100%}table,tbody,tr,td{display:block;width:100%!important}thead{display:none}}
@media print{body{padding:0;max-width:none}section{break-before:page;margin:0}.cmp,tr{break-inside:avoid}}"""


def find_browser():
    names = ["google-chrome", "chromium", "chromium-browser", "chrome", "msedge"]
    apps = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
    cache = [p for base in ("~/Library/Caches", "~/.cache") for p in glob.glob(os.path.expanduser(f"{base}/ms-playwright/chromium_headless_shell-*/*/*headless*shell"))]
    return next((p for p in cache + [shutil.which(n) for n in names] + apps if p and os.path.exists(p)), None)


def main():
    args = [a for a in sys.argv[1:] if a != "--no-pdf"]
    if len(args) != 1:
        sys.exit(__doc__)
    folder = Path(args[0]).resolve()
    data = json.loads((folder / "changes.json").read_text(encoding="utf-8"))
    esc, problems = html.escape, []

    def photos(kind, key):
        found = [f"{kind}_{key}.jpg"] + [f"{kind}_{key}_{i}.jpg" for i in (1, 2, 3)]
        return [f for f in found if (folder / "images" / f).exists()][:3]

    def column(title, files, caption, empty):
        body = "".join(f'<img class="ph" src="images/{f}" alt="">' for f in files) or f'<div class="slot">{empty}</div>'
        return f'<div class="n{len(files) or 1}"><h3>{title}</h3><div class="sl">{body}</div>' + (f"<small>{esc(caption)}</small>" if caption else "") + "</div>"

    out, total, built = [], 0, 0
    for page in data["pages"]:
        key = page["key"]
        before, planned, after = (photos(k, key) for k in ("before", "planned", "after"))
        if not before:
            problems.append(f"{key}: no before photo")
        rows = ""
        for c in page["changes"]:
            total += 1
            done = bool(c.get("built"))
            built += done
            if done and not after:
                problems.append(f"{key}: a change is marked built, but there is no after photo")
            note = f'{c["note"]}.jpg'
            if not (folder / "images" / note).exists():
                problems.append(f"{key}: missing note crop {note}")
            rows += (f'<tr><td><img class="nt" src="images/{esc(note)}" alt=""><td>{esc(c["before"])}<td>{esc(c["change"])}'
                     f'<td><span class="st{" y" if done else ""}">{"Built" if done else "Not built"}</span>')
        out.append(
            f'<section><h2>{esc(page["title"])}</h2><p>{esc(page.get("line", ""))}</p><div class="cmp">'
            + column("Before", before, page.get("caption", ""), "Photo to be added")
            + column("Planned", planned, "A drawing, not a real page. Numbers are examples." if planned else "", "No drawing")
            + column("After", after, "", "Photo of the real page goes here when it is built")
            + '</div><table><thead><tr><th style="width:43%">What the notes say<th>Before<th>Change<th style="width:88px">State</thead><tbody>' + rows + "</tbody></table></section>")
    color = lambda k, d: data.get(k, d) if re.fullmatch(r"#[0-9a-fA-F]{3,8}", data.get(k, d)) else d
    page = (f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{esc(data["title"])}</title>'
            f'<style>:root{{--main:{color("main_color", "#3c448f")};--accent:{color("accent_color", "#d9822b")}}}{CSS}</style>'
            f'<h1>{esc(data["title"])}</h1><p>{esc(data.get("date", ""))}</p><p>{esc(data.get("intro", ""))}</p><p><b>{built} of {total} changes built.</b></p>' + "".join(out) + "</html>")
    target = folder / "before-after.html"
    target.write_text(page, encoding="utf-8")
    print(f"{target}: {built} of {total} changes built")
    for p in problems:
        print("CHECK:", p)
    if "--no-pdf" in sys.argv:
        return
    browser = find_browser()
    if not browser:
        sys.exit("No Chrome, Edge or Chromium found. Open the HTML and print it to PDF, landscape.")
    pdf, start = folder / "before-after.pdf", time.time()
    subprocess.run([browser, "--headless", "--no-pdf-header-footer", "--allow-file-access-from-files", f"--print-to-pdf={pdf}", target.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    if not pdf.exists() or pdf.stat().st_mtime < start - 1:
        sys.exit("The PDF was not made")
    count = len(re.findall(rb"/Type\s*/Page\b", pdf.read_bytes()))
    print(f"{pdf}: {count} pages")
    if count > 2 + 3 * len(data["pages"]):
        print("CHECK: many pages for this content. Look for split photos.")


if __name__ == "__main__":
    main()
