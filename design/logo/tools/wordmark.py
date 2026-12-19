#!/usr/bin/env python3
"""Outline a wordmark from a font file (TTF/WOFF2) into SVG paths (baseline at y=0, x starts at 0).

usage: wordmark.py TEXT OUT.svg [--font brief/Archivo-regular-100_900.woff2] [--weight 650]
                                [--cap 100 | --xheight 100] [--tracking 0] [--fill '#111111']

Output SVG carries data-cap / data-xheight / data-bbox="xmin ymin xmax ymax" (SVG units, baseline y=0)
for lockup2.py. HarfBuzz shapes with real kerning; variable fonts are instanced at --weight.
"""
import argparse
import io
import json

import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ap = argparse.ArgumentParser()
ap.add_argument("text")
ap.add_argument("out")
ap.add_argument("--font", default="brief/Archivo-regular-100_900.woff2")
ap.add_argument("--weight", type=float, default=None)
ap.add_argument("--xheight", type=float, default=None, help="x-height in output units")
ap.add_argument("--cap", type=float, default=None, help="cap height in output units (overrides --xheight)")
ap.add_argument("--tracking", type=float, default=0, help="extra tracking in output units")
ap.add_argument("--fill", default="#111111")
a = ap.parse_args()

src = TTFont(a.font)
inst = instantiateVariableFont(src, {"wght": a.weight}, inplace=False) if a.weight is not None and "fvar" in src else src
inst.flavor = None
buf = io.BytesIO()
inst.save(buf)
data = buf.getvalue()

os2 = inst["OS/2"]
cap_font = os2.sCapHeight or 700
xh_font = os2.sxHeight or 500
if a.cap:
    s = a.cap / cap_font
elif a.xheight:
    s = a.xheight / xh_font
else:
    s = a.cap if a.cap else 100.0 / cap_font

face = hb.Face(data)
font = hb.Font(face)
buf = hb.Buffer()
buf.add_str(a.text)
buf.guess_segment_properties()
hb.shape(font, buf, {"kern": True, "liga": True})

glyph_set = inst.getGlyphSet()
glyph_order = inst.getGlyphOrder()
track = a.tracking / s
ntos = lambda v: ("%.1f" % v).rstrip("0").rstrip(".")
paths = []
pen_x = 0.0
xmin = ymin = ymax = None
infos = buf.glyph_infos
for i, (info, pos) in enumerate(zip(infos, buf.glyph_positions)):
    gname = glyph_order[info.codepoint]
    adv = pos.x_advance + (track if i < len(infos) - 1 else 0)
    g = glyph_set[gname]
    bp = BoundsPen(glyph_set)
    g.draw(bp)
    if bp.bounds:
        x0, y0, x1, y1 = bp.bounds
        X0 = (pen_x + pos.x_offset + x0) * s
        X1 = (pen_x + pos.x_offset + x1) * s
        Y0, Y1 = -y1 * s, -y0 * s
        xmin = X0 if xmin is None else min(xmin, X0)
        ymax = Y1 if ymax is None else max(ymax, Y1)
        ymin = Y0 if ymin is None else min(ymin, Y0)
    sp = SVGPathPen(glyph_set, ntos=ntos)
    tp = TransformPen(sp, (s, 0, 0, -s, (pen_x + pos.x_offset) * s, 0))
    g.draw(tp)
    d = sp.getCommands()
    if d:
        paths.append(f'<path d="{d}"/>')
    pen_x += adv

W = pen_x * s
top = ymin
bot = max(0.0, ymax)
H = -top + bot
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {top:.1f} {W:.1f} {H:.1f}" '
       f'width="{W:.0f}" height="{H:.0f}" data-cap="{cap_font * s:.1f}" data-xheight="{xh_font * s:.1f}" '
       f'data-bbox="{xmin:.1f} {ymin:.1f} {W:.1f} {ymax:.1f}"><g id="wordmark" fill="{a.fill}">'
       + "".join(paths) + "</g></svg>")
with open(a.out, "w", encoding="utf-8") as fh:
    fh.write(svg)
print(f"wrote {a.out}  width {W:.1f}  cap {cap_font * s:.1f}  xh {xh_font * s:.1f}  bbox {xmin:.1f} {ymin:.1f} {W:.1f} {ymax:.1f}")
