#!/usr/bin/env python3
"""Compose a horizontal lockup: SYMBOL (square SVG) + WORDMARK (outlined SVG) on a 256-high canvas.

usage: lockup.py SYMBOL.svg WORDMARK.svg OUT.svg [--gap 56] [--sym 150] [--xh 62] [--color '#111111']
                                       [--sym-color ...] [--offset-y 0] [--tagline 'TEXT' | --tagline-svg file]
"""
import argparse
import re

ap = argparse.ArgumentParser()
ap.add_argument("symbol")
ap.add_argument("wordmark")
ap.add_argument("out")
ap.add_argument("--gap", type=float, default=56)
ap.add_argument("--sym", type=float, default=150, help="symbol height in canvas units")
ap.add_argument("--xh", type=float, default=62, help="wordmark x-height in canvas units")
ap.add_argument("--color", default="#111111")
ap.add_argument("--sym-color", default=None)
ap.add_argument("--text-y", type=float, default=0, help="extra vertical offset of the wordmark (+down)")
ap.add_argument("--pad", type=float, default=24)
a = ap.parse_args()


def inner(path):
    s = open(path, encoding="utf-8").read()
    s = re.sub(r"<title[^>]*>.*?</title>", "", s, flags=re.S)
    m = re.search(r"<svg([^>]*)>(.*)</svg>", s, flags=re.S)
    attrs, body = m.group(1), m.group(2)
    vb = re.search(r'viewBox="\s*([-\d.]+)[ ,]+([-\d.]+)[ ,]+([-\d.]+)[ ,]+([-\d.]+)"', attrs)
    return [float(v) for v in vb.groups()], body


def strip_colors(body):
    body = re.sub(r'\sfill="#[0-9a-fA-F]{3,8}"', "", body)
    body = re.sub(r'\sstroke="#[0-9a-fA-F]{3,8}"', "", body)
    return body


sv, sb = inner(a.symbol)
wv, wb = inner(a.wordmark)
sb, wb = strip_colors(sb), strip_colors(wb)

H = 256
sym_scale = a.sym / sv[3]
sym_w = sv[2] * sym_scale
sym_x = a.pad
sym_y = (H - a.sym) / 2 - 4  # optical centre: slightly above geometric centre

# wordmark: scale so that its x-height (given by the wordmark file's own x-height, reported via
# the height of its 'e' glyph is not known here) matches --xh. We detect x-height from a
# data attribute if present, else assume the file's x-height is 100 (tools/wordmark.py default).
wm_xh = 100.0
mx = re.search(r'data-xheight="([\d.]+)"', open(a.wordmark, encoding="utf-8").read())
if mx:
    wm_xh = float(mx.group(1))
ts = a.xh / wm_xh
text_w = wv[2] * ts
text_x = sym_x + sym_w + a.gap
# baseline position: centre the x-height band on the symbol's optical centre
cy = sym_y + a.sym / 2 + a.text_y
baseline = cy + a.xh / 2

W = text_x + text_w + a.pad
sym_fill = a.sym_color or a.color
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} 256" width="{W:.0f}" height="256">'
       f'<g id="symbol" transform="translate({sym_x:.2f},{sym_y:.2f}) scale({sym_scale:.5f})" fill="{sym_fill}">{sb}</g>'
       f'<g id="wordmark" transform="translate({text_x:.2f},{baseline:.2f}) scale({ts:.5f})" fill="{a.color}">{wb}</g>'
       f'</svg>')
with open(a.out, "w", encoding="utf-8") as fh:
    fh.write(svg)
print(f"wrote {a.out}  {W:.0f}×256  symbol {sym_w:.0f}×{a.sym:.0f}  gap {a.gap:.0f}  text x-height {a.xh:.0f}")
