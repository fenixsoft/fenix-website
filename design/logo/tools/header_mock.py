#!/usr/bin/env python3
"""In-context mockup: load the real prototype page with each candidate lockup swapped into the
header (ink) and footer (white), screenshot header+footer, and stack the rows with labels.

usage: header_mock.py OUT.png   (expects concepts/*-lockup-tight.svg and *-lockup-white-tight.svg)
"""
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PROTO = os.path.join(ROOT, "specs", "website-home-primary-pages", "prototype", "index.html")
HERE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(HERE, "..", "concepts")
OUT = sys.argv[1] if len(sys.argv) > 1 else "header-mockup.png"

ROWS = [("current · 现状", None, 42), ("A · Carabiner 登山扣 + 宽字距大写", "a", 46), ("B · Loop & Spec 环扣方 + 衬线", "b", 56), ("C · Trefoil 三叶结 + 胶囊/等宽标语", "c", 64)]
src = open(PROTO, encoding="utf-8").read()

shots = []
with tempfile.TemporaryDirectory() as tmp:
    for i, (label, key, hh) in enumerate(ROWS):
        html = src.replace('src="logo-64.png"', f'src="file://{os.path.join(os.path.dirname(PROTO), "logo-64.png")}"')
        if key:
            ink = os.path.abspath(os.path.join(C, f"{key}-lockup-tight-r2.svg"))
            white = os.path.abspath(os.path.join(C, f"{key}-lockup-white-tight-r2.svg"))
            head_brand = (f'<a class="brand" href="#" aria-label="Fenix Harness">'
                          f'<img class="lk-new" src="file://{ink}" alt="Fenix Harness" style="height:{hh}px;width:auto;display:block"></a>')
            foot_brand = (f'<a class="brand" href="#">'
                          f'<img class="lk-new" src="file://{white}" alt="Fenix Harness" style="height:{max(34, hh - 8)}px;width:auto;display:block"></a>')
            # header brand (with aria-label) and footer brand (without)
            html, n1 = re.subn(r'<a class="brand" href="#" aria-label="Fenix Harness">.*?</a>', head_brand, html, count=1, flags=re.S)
            html, n2 = re.subn(r'<a class="brand" href="#">.*?</a>', foot_brand, html, count=1, flags=re.S)
            assert n1 == 1 and n2 == 1, (n1, n2)
        # keep only header + footer visible, stack them at the top
        html = html.replace("</head>", "<style>body>*:not(header):not(footer){display:none!important}"
                            "footer{margin:0!important}header{position:static!important}</style></head>")
        p = os.path.join(tmp, f"row{i}.html")
        open(p, "w", encoding="utf-8").write(html)
        shot = os.path.join(tmp, f"row{i}.png")
        subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                        "--disable-extensions", "--force-device-scale-factor=2", "--window-size=1280,470",
                        f"--user-data-dir={os.path.join(tmp, 'prof' + str(i))}", f"--screenshot={shot}",
                        "file://" + p], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60, check=True)
        # crop: header band 0..64 and footer brand area. We keep the top 150px (header + first footer rows)
        crop = os.path.join(tmp, f"crop{i}.png")
        subprocess.run(["convert", shot, "-crop", "2560x940+0+0", "+repage", "-resize", "62.5%", crop],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        # label bar (1600 wide, CJK-capable font)
        lab = os.path.join(tmp, f"lab{i}.png")
        subprocess.run(["convert", "-size", "1600x36", "xc:#0f172a", "-font", "Microsoft-YaHei-Bold", "-pointsize", "20",
                        "-fill", "white", "-annotate", "+20+26", label, lab], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        row = os.path.join(tmp, f"row{i}-full.png")
        subprocess.run(["convert", lab, crop, "-append", row], check=True)
        shots.append(row)
    subprocess.run(["convert", *shots, "-append", OUT], check=True)
print("wrote", OUT)
