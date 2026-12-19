#!/usr/bin/env python3
"""Rebuild the uploaded 'FENIX' techno lettering as clean vector polygons.

Reference measured from the 512px upload (ink bbox 286x70): stems 18 wide, top bar 16, mid/bottom bars 15,
all cuts at 45deg leaning like '/', rounded F corner r26, E bottom-left round r18, N shoulder r9,
X = full '\\' stroke + '/' stroke broken by a 6px band parallel to the '\\' stroke's right edge.
Coordinates: 286x70 box, y down, baseline y=69.
"""
import os

OUT = os.path.join(os.path.dirname(__file__))
INK = "#111111"


def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


# ---- F: stem + top bar (one outline), top-left round r26, inner fillet r5, slanted end
F = ("M0 26V69H17V20A5 5 0 0 0 22 15H110L125 0H26A26 26 0 0 0 0 26Z")
# ---- F middle arm (parallelogram, '/' cuts) + thin speed slash
F_ARM = "M34 28H53L39 42H20Z"
SLASH = "M59 28H62L48 42H45Z"
# ---- E: middle bar + bottom-left piece + bottom bar (one outline), outer round r18
E = ("M66 28H115L101 42H74V54H137V69H76A18 18 0 0 1 58 51V42Z")
# ---- N: left stem with shoulder round r9, diagonal (separated from the stem by a widening slit), right stem
N_STEM = "M121 69V9A9 9 0 0 1 130 0H137V69Z"
N_DIAG = "M137 0L172 44.5V69H171L137 24Z"
N_RIGHT = "M172 0H189V69H172Z"
# ---- I
I_BAR = "M195 0H212V69H195Z"
# ---- X: '\\' stroke, '/' arm (detached), '/' body
X_BACK = "M215 0H235L285 69H266Z"
X_ARM = "M266 0H285L263 28.7L253.2 16.7Z"
X_BODY = "M250 20.7L213 69H232L259.2 33.3Z"

d = " ".join([F, F_ARM, SLASH, E, N_STEM, N_DIAG, N_RIGHT, I_BAR, X_BACK, X_ARM, X_BODY])
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 286 70" width="286" height="70" '
       f'role="img" aria-label="FENIX"><title>FENIX</title>'
       f'<path id="fenix" fill="{INK}" d="{d}"/></svg>')
open(os.path.join(OUT, "fenix-display.svg"), "w", encoding="utf-8").write(svg)
print("wrote fenix-display.svg", len(d), "chars")
