#!/usr/bin/env python3
"""In-context mockup: swap only the lockup SVG text block inside the real prototype header/footer.
usage: mock.py OUT.png  -> rows: current | new (pill) | new (stacked)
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
OUT = sys.argv[1] if len(sys.argv) > 1 else "header-mockup.png"
src = open(PROTO, encoding="utf-8").read().replace('src="logo-64.png"', f'src="file://{LOGO}"')

head_new = open(os.path.join(HERE, "lockup-header.svg"), encoding="utf-8").read()
head_stack = open(os.path.join(HERE, "lockup-nopill-header.svg"), encoding="utf-8").read()
import re as _re
foot_new = _re.sub(r'width="(\d+)" height="59"', lambda m: f'width="{int(int(m.group(1)) / 1.4)}" height="40"', open(os.path.join(HERE, "lockup-footer.svg"), encoding="utf-8").read())
foot_stack = _re.sub(r'width="(\d+)" height="59"', lambda m: f'width="{int(int(m.group(1)) / 1.4)}" height="40"', open(os.path.join(HERE, "lockup-nopill-footer.svg"), encoding="utf-8").read())

HEAD_RE = r'<svg class="logo-lockup" width="174" height="59" viewBox="0 0 124 40"[^>]*>.*?</svg>'
FOOT_RE = r'<svg class="logo-lockup" width="124" height="38" viewBox="0 0 124 38"[^>]*>.*?</svg>'
assert len(re.findall(HEAD_RE, src, flags=re.S)) == 1 and len(re.findall(FOOT_RE, src, flags=re.S)) == 1

ROWS = [("current · 现状", None), ("new · 左半 FENIX，右半 HARNESS 胶囊 + 下行 AI-NATIVE SDLC（与上行等宽）", "pill"), ("alt · 同排布，HARNESS 不带胶囊", "stack")]
shots = []
with tempfile.TemporaryDirectory() as tmp:
    for i, (label, key) in enumerate(ROWS):
        html = src
        if key == "pill":
            html = re.sub(HEAD_RE, lambda m: head_new, html, count=1, flags=re.S)
            html = re.sub(FOOT_RE, lambda m: foot_new, html, count=1, flags=re.S)
        elif key == "stack":
            html = re.sub(HEAD_RE, lambda m: head_stack, html, count=1, flags=re.S)
            html = re.sub(FOOT_RE, lambda m: foot_stack, html, count=1, flags=re.S)
        html = html.replace("</head>", "<style>body>*:not(header):not(footer){display:none!important}"
                            "footer{margin:0!important}header{position:static!important}</style></head>")
        p = os.path.join(tmp, f"row{i}.html")
        open(p, "w", encoding="utf-8").write(html)
        shot = os.path.join(tmp, f"row{i}.png")
        subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu", "--hide-scrollbars",
                        "--no-first-run", "--disable-extensions", "--force-device-scale-factor=2", "--window-size=1280,470",
                        f"--user-data-dir={os.path.join(tmp, 'prof' + str(i))}", f"--screenshot={shot}", "file://" + p],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60, check=True)
        crop = os.path.join(tmp, f"crop{i}.png")
        subprocess.run(["convert", shot, "-crop", "2560x940+0+0", "+repage", "-resize", "62.5%", crop],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        lab = os.path.join(tmp, f"lab{i}.png")
        subprocess.run(["convert", "-size", "1600x36", "xc:#0f172a", "-font", "Microsoft-YaHei-Bold", "-pointsize", "20",
                        "-fill", "white", "-annotate", "+20+26", label, lab], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        row = os.path.join(tmp, f"row{i}-full.png")
        subprocess.run(["convert", lab, crop, "-append", row], check=True)
        shots.append(row)
    subprocess.run(["convert", *shots, "-append", OUT], check=True)
print("wrote", OUT)
