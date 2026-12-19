#!/usr/bin/env python3
"""Tighten a lockup SVG's viewBox to its drawn bounding box using headless Chrome's getBBox().

usage: tighten.py IN.svg OUT.svg [--margin 2]
"""
import argparse
import os
import re
import subprocess
import tempfile

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("dst")
ap.add_argument("--margin", type=float, default=2.0)
a = ap.parse_args()

svg = open(a.src, encoding="utf-8").read()
with tempfile.TemporaryDirectory() as tmp:
    html = os.path.join(tmp, "t.html")
    open(html, "w", encoding="utf-8").write(
        "<!doctype html><html><body style='margin:0'>" + svg +
        "<script>const s=document.querySelector('svg');const b=s.getBBox();"
        "document.body.setAttribute('data-bbox',[b.x,b.y,b.width,b.height].join(','));</script></body></html>")
    out = subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage",
                          f"--user-data-dir={os.path.join(tmp, 'p')}", "--dump-dom", "file://" + html],
                         capture_output=True, text=True, timeout=60).stdout
    m = re.search(r'data-bbox="([-\d.,]+)"', out)
    x, y, w, h = [float(v) for v in m.group(1).split(",")]
m = a.margin
x, y, w, h = x - m, y - m, w + 2 * m, h + 2 * m
new = re.sub(r'viewBox="[^"]+"', f'viewBox="{x:.1f} {y:.1f} {w:.1f} {h:.1f}"', svg, count=1)
new = re.sub(r'width="\d+" height="\d+"', f'width="{w:.0f}" height="{h:.0f}"', new, count=1)
open(a.dst, "w", encoding="utf-8").write(new)
print(f"wrote {a.dst}  viewBox {x:.1f} {y:.1f} {w:.1f} {h:.1f}  (aspect {w / h:.2f})")
