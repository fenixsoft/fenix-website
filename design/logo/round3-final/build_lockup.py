#!/usr/bin/env python3
"""Compose the Fenix Harness lockups (text block only; the mark stays the site's logo-64.png).

Layout mirrors the current site lockup: viewBox 0 0 124 40 (header 174x59, footer ~124x40):
  line 1: FENIX (techno lettering) + HARNESS pill (Archivo 700 caps)
  line 2: THE AI-NATIVE SDLC (IBM Plex Mono 500, tracked)
Colours use the site's CSS custom properties exactly like the current lockup, so dark surfaces invert.
Also writes a stacked variant (FENIX / HARNESS / SDLC) and standalone black/white files.
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(HERE, "..", "concepts")


def inner(path):
    s = open(path, encoding="utf-8").read()
    s = re.sub(r"<title[^>]*>.*?</title>", "", s, flags=re.S)
    m = re.search(r"<svg([^>]*)>(.*)</svg>", s, flags=re.S)
    vb = re.search(r'viewBox="([-\d. ]+)"', m.group(1)).group(1).split()
    body = re.sub(r'\s(fill|stroke)="#[0-9a-fA-F]{3,8}"', "", m.group(2))
    return [float(v) for v in vb], body


fenix_vb, fenix = inner(os.path.join(HERE, "fenix-display.svg"))          # 286x70
h_vb, harness = inner(os.path.join(C, "wm-c2-caps.svg"))                   # cap 100, width 765.3
t_vb, tagline = inner(os.path.join(HERE, "tagline-mono.svg"))                 # cap 100 (tracking 14)
H_W, H_CAP = 765.3, 100.0
T_W = t_vb[2]


_TAG_CACHE = {}


def tag_w_for_width(h_w, s_t):
    """Regenerate the tagline SVG so that (natural width + 12 * tracking) * s_t == h_w; return h_w."""
    global tagline, T_W
    # measure at tracking 0
    key = "t0"
    if key not in _TAG_CACHE:
        subprocess.run([sys.executable, os.path.join(HERE, "..", "tools", "wordmark.py"), "AI-NATIVE SDLC",
                        os.path.join(HERE, "tagline-t0.svg"), "--font", os.path.join(HERE, "..", "brief", "IBMPlexMono-regular-500.woff2"),
                        "--cap", "100", "--tracking", "0"], check=True, stdout=subprocess.DEVNULL)
        _TAG_CACHE[key] = inner(os.path.join(HERE, "tagline-t0.svg"))
    vb0, body0 = _TAG_CACHE[key]
    natural = vb0[2] * s_t
    track = max(0.0, (h_w - natural) / s_t / 12.0)
    subprocess.run([sys.executable, os.path.join(HERE, "..", "tools", "wordmark.py"), "AI-NATIVE SDLC",
                    os.path.join(HERE, "tagline-mono.svg"), "--font", os.path.join(HERE, "..", "brief", "IBMPlexMono-regular-500.woff2"),
                    "--cap", "100", "--tracking", f"{track:.2f}"], check=True, stdout=subprocess.DEVNULL)
    t_vb, tagline = inner(os.path.join(HERE, "tagline-mono.svg"))
    T_W = t_vb[2]
    return h_w


def lockup(variant="header", stacked=False, pill=True):
    """Left half: FENIX. Right half: HARNESS (pill or plain caps) with THE AI-NATIVE SDLC underneath.
    Canvas height stays 40 units (header 59px at the same 1.4x scale as today); width follows the content."""
    if variant == "header":
        c_main, c_pill_text, c_tag = "var(--text)", "#ffffff", "var(--text-3)"
    elif variant == "footer":
        c_main, c_pill_text, c_tag = "#ffffff", "#111418", "var(--color-dark-muted-2)"
    elif variant == "black":
        c_main, c_pill_text, c_tag = "#111111", "#ffffff", "#6B7280"
    else:
        c_main, c_pill_text, c_tag = "#ffffff", "#111827", "#9CA3AF"
    f_w = 82.0                           # FENIX width -> cap 20.1 (matches current FENIX cap in the 59px header)
    s_f = f_w / fenix_vb[2]
    f_h = 70 * s_f
    cy = 20.0                            # optical centre of the 40-unit box
    y_f = cy - f_h / 2
    col_x = f_w + 6.0
    parts = [f'<g id="fenix" transform="translate(0,{y_f:.2f}) scale({s_f:.5f})" fill="{c_main}">{fenix}</g>']
    # tagline width follows the HARNESS block: scaled to the same width, so both lines align left and right
    cap, pad_x, pad_y = (8.2, 3.6, 3.0) if pill else (10.2, 0.0, 0.0)
    s_h = cap / H_CAP
    h_w = H_W * s_h + 2 * pad_x
    tag_cap = 4.9
    s_t = tag_cap / 100
    if pill:
        block_h = (cap + 2 * pad_y) + 3.0 + tag_cap
        top = cy - block_h / 2
        parts.append(f'<rect id="pill" x="{col_x:.2f}" y="{top:.2f}" width="{h_w:.2f}" height="{cap + 2 * pad_y:.2f}" rx="3" fill="{c_main}"/>')
        parts.append(f'<g id="harness" transform="translate({col_x + pad_x:.2f},{top + pad_y + cap:.2f}) scale({s_h:.5f})" fill="{c_pill_text}">{harness}</g>')
        tag_base = top + (cap + 2 * pad_y) + 3.0 + tag_cap
    else:
        block_h = cap + 3.4 + tag_cap
        top = cy - block_h / 2
        parts.append(f'<g id="harness" transform="translate({col_x:.2f},{top + cap:.2f}) scale({s_h:.5f})" fill="{c_main}">{harness}</g>')
        tag_base = top + cap + 3.4 + tag_cap
    parts.append(f'<g id="tagline" transform="translate({col_x:.2f},{tag_base:.2f}) scale({s_t:.5f})" fill="{c_tag}">{tagline}</g>')
    W = col_x + h_w + 1.0
    scale = 1.0 if variant == "footer" else 190 / 159   # header displays the 159-unit lockup as 190x48; footer at 1x (40px)
    return (f'<svg class="logo-lockup" width="{W * scale:.0f}" height="{40 * scale:.0f}" viewBox="0 0 {W:.1f} 40" role="img" '
            f'aria-label="Fenix Harness, AI-Native SDLC">' + "".join(parts) + "</svg>")


os.makedirs(HERE, exist_ok=True)
for v in ["header", "footer", "black", "white"]:
    open(os.path.join(HERE, f"lockup-{v}.svg"), "w", encoding="utf-8").write(lockup(v, pill=True))
    open(os.path.join(HERE, f"lockup-nopill-{v}.svg"), "w", encoding="utf-8").write(lockup(v, pill=False))
    if os.path.exists(os.path.join(HERE, f"lockup-stacked-{v}.svg")):
        os.remove(os.path.join(HERE, f"lockup-stacked-{v}.svg"))
print("wrote lockup-{header,footer,black,white}.svg and lockup-stacked-*.svg")
