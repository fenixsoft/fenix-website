#!/usr/bin/env python3
"""Compose a horizontal lockup from a symbol and one or more outlined wordmark pieces.

usage: lockup2.py SYMBOL OUT.svg --pieces a.svg [b.svg ...] [--cap 56] [--sep 24] [--gap 56]
                                [--sym-h 150] [--color '#111'] [--sym-color '#B8409A']
                                [--pill N --pill-pad-x 20 --pill-pad-y 12 --pill-radius 10 --pill-fill '#111' --pill-text '#fff']
                                [--tagline tag.svg --tag-cap 13 --tag-gap 14]
                                [--sym-cy 128] [--pad 24]
Pieces are scaled to a common cap height, baseline-aligned, separated by --sep (in canvas units).
Canvas height 256; the symbol's optical centre (sym-cy) is aligned to the middle of the cap band.
"""
import argparse
import re

ap = argparse.ArgumentParser()
ap.add_argument("symbol")
ap.add_argument("out")
ap.add_argument("--pieces", nargs="+", required=True)
ap.add_argument("--cap", type=float, default=56)
ap.add_argument("--sep", type=float, default=26)
ap.add_argument("--gap", type=float, default=56)
ap.add_argument("--sym-h", type=float, default=150)
ap.add_argument("--color", default="#111111")
ap.add_argument("--sym-color", default=None)
ap.add_argument("--pill", type=int, default=-1, help="1-based index of the piece to wrap in a pill")
ap.add_argument("--pill-pad-x", type=float, default=22)
ap.add_argument("--pill-pad-y", type=float, default=12)
ap.add_argument("--pill-radius", type=float, default=12)
ap.add_argument("--pill-fill", default="#111111")
ap.add_argument("--pill-text", default="#ffffff")
ap.add_argument("--tagline", default=None)
ap.add_argument("--tag-gap", type=float, default=16)
ap.add_argument("--tag-cap", type=float, default=13)
ap.add_argument("--sym-cy", type=float, default=128)
ap.add_argument("--pad", type=float, default=24)
ap.add_argument("--text-y", type=float, default=0, help="shift text block down (+) / up (-)")
a = ap.parse_args()


def inner(path):
    s = open(path, encoding="utf-8").read()
    s = re.sub(r"<title[^>]*>.*?</title>", "", s, flags=re.S)
    m = re.search(r"<svg([^>]*)>(.*)</svg>", s, flags=re.S)
    attrs, body = m.group(1), m.group(2)
    vb = re.search(r'viewBox="\s*([-\d.]+)[ ,]+([-\d.]+)[ ,]+([-\d.]+)[ ,]+([-\d.]+)"', attrs)
    cap = re.search(r'data-cap="([\d.]+)"', attrs)
    return [float(v) for v in vb.groups()], body, (float(cap.group(1)) if cap else None)


def strip_colors(body):
    body = re.sub(r'\sfill="#[0-9a-fA-F]{3,8}"', "", body)
    body = re.sub(r'\sstroke="#[0-9a-fA-F]{3,8}"', "", body)
    return body


sv, sb, _ = inner(a.symbol)
sb = strip_colors(sb)
H = 256
sym_scale = a.sym_h / sv[3]
sym_w = sv[2] * sym_scale
sym_x = a.pad
sym_y = (H / 2 - (a.sym_cy - sv[1]) * sym_scale) - a.sym_h / 2 + a.text_y * 0  # symbol centred on canvas

pieces = []
for p in a.pieces:
    vb, body, cap = inner(p)
    body = strip_colors(body)
    sc = a.cap / cap
    pieces.append((vb, body, sc, vb[2] * sc))

text_x = sym_x + sym_w + a.gap
cap_cy = H / 2 + a.text_y  # centre of the cap band
baseline = cap_cy + a.cap / 2
x = text_x
els = []
pill_rect = None
for i, (vb, body, sc, w) in enumerate(pieces):
    fill = a.pill_text if i == a.pill - 1 else a.color
    els.append(f'<g transform="translate({x:.2f},{baseline:.2f}) scale({sc:.5f})" fill="{fill}">{body}</g>')
    if i == a.pill - 1:
        m = re.search(r'data-bbox="([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+)"', open(p, encoding="utf-8").read())
        bx0, by0, bx1, by1 = [float(v) * sc for v in m.groups()]
        pill_rect = (x + bx0 - a.pill_pad_x, baseline + by0 - a.pill_pad_y,
                     (bx1 - bx0) + 2 * a.pill_pad_x, (by1 - by0) + 2 * a.pill_pad_y)
    x += w + a.sep
text_w = x - a.sep - text_x
W = text_x + text_w + a.pad

tag_el = ""
if a.tagline:
    vb, body, cap = inner(a.tagline)
    body = strip_colors(body)
    sc = a.tag_cap / cap if cap else 1.0
    tag_baseline = baseline + a.tag_gap + a.tag_cap
    tag_el = (f'<g transform="translate({text_x:.2f},{tag_baseline:.2f}) scale({sc:.5f})" '
              f'fill="{a.color}" opacity="0.72">{body}</g>')
    # if a tagline exists, lift the whole text block so cap-band + tagline are centred on the symbol
    # (handled by caller via --text-y)

sym_fill = a.sym_color or a.color
pill = ""
if pill_rect:
    rx, ry, rw, rh = pill_rect
    pill = f'<rect x="{rx:.2f}" y="{ry:.2f}" width="{rw:.2f}" height="{rh:.2f}" rx="{a.pill_radius}" fill="{a.pill_fill}"/>'
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} 256" width="{W:.0f}" height="256">'
       f'<g id="symbol" transform="translate({sym_x:.2f},{sym_y:.2f}) scale({sym_scale:.5f})" fill="{sym_fill}">{sb}</g>'
       f'{pill}{"".join(els)}{tag_el}</svg>')
with open(a.out, "w", encoding="utf-8") as fh:
    fh.write(svg)
print(f"wrote {a.out}  {W:.0f}×256  symbol {sym_w:.0f}×{a.sym_h:.0f}  gap {a.gap:.0f}  cap {a.cap:.0f}")
