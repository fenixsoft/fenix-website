#!/usr/bin/env python3
"""Contact sheet for SVG/PNG logo files: one headless-Chrome screenshot.

usage: sheet.py OUT.png [--cell 200] [--cols 6] [--scale 2] [--bg '#ffffff'] [--dark] FILE [LABEL] ...

Files are shown unscaled-by-design (inline SVG scales to the cell); PNG uses <img>.
The local wrapper `google-chrome --no-sandbox` must be first on PATH when running as root.
"""
import argparse
import html
import os
import re
import subprocess
import sys
import tempfile

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("files", nargs="+")
ap.add_argument("--cell", type=int, default=200)
ap.add_argument("--cols", type=int, default=6)
ap.add_argument("--scale", type=int, default=2)
ap.add_argument("--bg", default="#ffffff")
ap.add_argument("--fg", default="#111111")
ap.add_argument("--pad", type=int, default=12)
ap.add_argument("--label", action="store_true", help="draw the file name under each cell")
a = ap.parse_args()

items = []
for f in a.files:
    label = None
    if len(items) % 2 == 1 and not f.lower().endswith((".svg", ".png", ".jpg", ".webp")):
        items[-1] = (items[-1][0], f)
        continue
    items.append((f, label))
# handle "FILE LABEL" pairs robustly: rebuild
pairs, i = [], 0
while i < len(a.files):
    f = a.files[i]
    lab = a.files[i + 1] if i + 1 < len(a.files) and not a.files[i + 1].lower().endswith((".svg", ".png", ".jpg", ".webp")) else None
    pairs.append((f, lab))
    i += 2 if lab else 1

cells = []
for f, lab in pairs:
    name = lab if lab else os.path.splitext(os.path.basename(f))[0]
    if f.lower().endswith(".svg"):
        with open(f, encoding="utf-8") as fh:
            s = fh.read()
        s = re.sub(r"<\?xml[^>]*\?>", "", s).strip()
        s = re.sub(r"<!DOCTYPE[^>]*>", "", s).strip()
        s = re.sub(r"<svg([^>]*?)\swidth=\"[^\"]*\"", r"<svg\1", s, count=1)
        s = re.sub(r"<svg([^>]*?)\sheight=\"[^\"]*\"", r"<svg\1", s, count=1)
        s = re.sub(r"<svg", '<svg preserveAspectRatio="xMidYMid meet"', s, count=1)
        body = f'<div class="art svg">{s}</div>'
    else:
        body = f'<div class="art"><img src="file://{os.path.abspath(f)}"></div>'
    cap = f'<div class="cap">{html.escape(name)}</div>' if a.label else ""
    cells.append(f'<div class="cell">{body}{cap}</div>')

rows = (len(cells) + a.cols - 1) // a.cols
caph = 22 if a.label else 0
cw, ch = a.cell, a.cell + caph
W, H = a.cols * cw, rows * ch
page = f"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;padding:0;background:{a.bg};color:{a.fg};width:{W}px;height:{H}px;overflow:hidden}}
.grid{{display:grid;grid-template-columns:repeat({a.cols},{cw}px);grid-auto-rows:{ch}px}}
.cell{{display:flex;flex-direction:column;align-items:center;justify-content:center;border:0.5px solid rgba(127,127,127,.25);box-sizing:border-box}}
.art{{width:{a.cell - 2 * a.pad}px;height:{a.cell - 2 * a.pad}px;display:flex;align-items:center;justify-content:center}}
.art.svg svg{{width:100%;height:100%;display:block}}
.art img{{max-width:100%;max-height:100%;image-rendering:auto}}
.cap{{font:11px/22px -apple-system,'Segoe UI',Roboto,sans-serif;color:#888;text-align:center;width:100%;overflow:hidden;white-space:nowrap}}
</style></head><body><div class="grid">{''.join(cells)}</div></body></html>"""

with tempfile.TemporaryDirectory() as tmp:
    hp = os.path.join(tmp, "sheet.html")
    with open(hp, "w", encoding="utf-8") as fh:
        fh.write(page)
    shot = os.path.join(tmp, "shot.png")
    cmd = ["google-chrome", "--headless=new", "--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
           "--no-default-browser-check", "--disable-extensions", f"--force-device-scale-factor={a.scale}",
           f"--window-size={W},{H}", f"--user-data-dir={os.path.join(tmp, 'profile')}",
           f"--screenshot={shot}", "file://" + hp]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60, check=True)
    data = open(shot, "rb").read()
with open(a.out, "wb") as fh:
    fh.write(data)
print(f"wrote {a.out}  {W * a.scale}×{H * a.scale}px  ({len(cells)} items)")
