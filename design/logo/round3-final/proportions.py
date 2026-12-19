#!/usr/bin/env python3
"""Proportion study for the LIGHT header: mark size vs title size. Dark footer stays as approved.
usage: proportions.py OUT.png  -> rows: current 32.5/174 | A 38/160 | B 40/150 | C 42/158 (mark px / title width px)
"""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
PROTO = os.path.join(ROOT, "specs", "website-home-primary-pages", "prototype", "index.html")
LOGO = os.path.join(os.path.dirname(PROTO), "logo-64.png")
OUT = sys.argv[1] if len(sys.argv) > 1 else "proportions.png"
src = open(PROTO, encoding="utf-8").read().replace('src="logo-64.png"', f'src="file://{LOGO}"')
head_new = open(os.path.join(HERE, "lockup-header.svg"), encoding="utf-8").read()
HEAD_RE = r'<svg class="logo-lockup" width="174" height="59" viewBox="0 0 124 40"[^>]*>.*?</svg>'
assert len(re.findall(HEAD_RE, src, flags=re.S)) == 1

ROWS = [("current · 现状：logo 32.5px，标题 174px", None, None),
        ("A · logo 38px，标题 158px（-9%）", 38, 158),
        ("B · logo 40px，标题 150px（-14%）", 40, 150),
        ("C · logo 42px，标题 158px", 42, 158)]
shots = []
with tempfile.TemporaryDirectory() as tmp:
    for i, (label, mark_px, title_px) in enumerate(ROWS):
        html = src
        if mark_px:
            html = re.sub(HEAD_RE, lambda m: head_new, html, count=1, flags=re.S)
            html = html.replace("</head>", "<style>header.site .brand .logo-mark{width:%dpx!important;height:%dpx!important}"
                                "header.site .brand .logo-lockup{width:%dpx!important;height:auto!important}</style></head>" % (mark_px, mark_px, title_px))
        html = html.replace("</head>", "<style>body>*:not(header){display:none!important}header{position:static!important}</style></head>")
        p = os.path.join(tmp, f"row{i}.html")
        open(p, "w", encoding="utf-8").write(html)
        shot = os.path.join(tmp, f"row{i}.png")
        subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu", "--hide-scrollbars",
                        "--no-first-run", "--disable-extensions", "--force-device-scale-factor=2", "--window-size=1280,72",
                        f"--user-data-dir={os.path.join(tmp, 'prof' + str(i))}", f"--screenshot={shot}", "file://" + p],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60, check=True)
        # keep the brand zone only (left 560 css px), at 2x
        crop = os.path.join(tmp, f"crop{i}.png")
        subprocess.run(["convert", shot, "-crop", "1120x128+0+0", "+repage", crop], check=True)
        lab = os.path.join(tmp, f"lab{i}.png")
        subprocess.run(["convert", "-size", "1120x36", "xc:#0f172a", "-font", "Microsoft-YaHei-Bold", "-pointsize", "20",
                        "-fill", "white", "-annotate", "+20+26", label, lab], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        row = os.path.join(tmp, f"row{i}-full.png")
        subprocess.run(["convert", lab, crop, "-append", row], check=True)
        shots.append(row)
    subprocess.run(["convert", *shots, "-append", OUT], check=True)
print("wrote", OUT)
