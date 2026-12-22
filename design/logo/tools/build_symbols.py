#!/usr/bin/env python3
"""Build the three Fenix Harness symbol candidates (black, viewBox 256).

Construction (before the canvas shift): stroke = 40 everywhere.
  stem  : x 140..180, y 36..240 (ascender 204 = 1.275 × bowl 160)
  bowl  : circle centre (112,160), r 80; outer contour flattened to the baseline under the stem
  counter: round r40 / spec page 64×72 r14 flush with the stem / ember teardrop 44×66
"""
import math
import os

OUT = os.path.join(os.path.dirname(__file__), "..", "concepts")
INK = "#111111"
DX, DY = 24, -20   # footprint x 56..204 (L56/R52); y 16..220 — bowl mass optically centred


def f(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return s


def P(x, y):
    return f"{f(x + DX)} {f(y + DY)}"


def outer():
    # stem top-left -> right -> down -> baseline (flattened) -> big arc around bowl -> up stem's left edge
    return (f"M{P(140, 36)}H{f(180 + DX)}V{f(240 + DY)}H{f(112 + DX)}"
            f"A80 80 0 1 1 {P(140, 85.03)}Z")


def counter_round():
    return f"M{P(140, 131.4)}A40 40 0 1 0 {P(140, 188.6)}Z"


def counter_spec():
    r = 14
    return (f"M{P(140, 124)}H{f(90 + DX)}A{r} {r} 0 0 0 {P(76, 138)}V{f(182 + DY)}"
            f"A{r} {r} 0 0 0 {P(90, 196)}H{f(140 + DX)}Z")


def ember_pts():
    cx, tip_y, w, base_y = 112, 124, 48, 176   # tip 36 above centre, bottom 40 below: fits inside the bowl
    r = w / 2
    pts = []
    # left side: tip -> (cx-r, base_y), slightly concave (flame), not a spike
    p0, p1, p2, p3 = (cx, tip_y), (cx, 160), (cx - r + 8, 168), (cx - r, base_y)
    for i in range(25):
        t = i / 24
        mt = 1 - t
        pts.append((mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0],
                    mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1]))
    # bottom semicircle (screen coords: y grows downward, so sweep 180deg -> 0deg through +90deg)
    for a in range(180, -1, -6):
        pts.append((cx + r * math.cos(math.radians(a)), base_y + r * math.sin(math.radians(a))))
    # right side: (cx+r, base_y) -> tip (mirror)
    p0, p1, p2, p3 = (cx + r, base_y), (cx + r - 8, 168), (cx, 160), (cx, tip_y)
    for i in range(25):
        t = i / 24
        mt = 1 - t
        pts.append((mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0],
                    mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1]))
    return pts


def ember_path():
    """Teardrop flame as 2 cubics + 1 arc (8 anchors): tip -> left side -> bottom semicircle -> right side."""
    cx, tip_y, r, base_y = 112, 124, 24, 176
    # left side: (cx,tip) C (cx,160) (cx-r+8,168) (cx-r,base) ; bottom arc r to (cx+r,base) sweep 0 (ccw on screen)
    return (f"M{P(cx, tip_y)}C{P(cx, 160)} {P(cx - r + 8, 168)} {P(cx - r, base_y)}"
            f"A{r} {r} 0 0 0 {P(cx + r, base_y)}"
            f"C{P(cx + r - 8, 168)} {P(cx, 160)} {P(cx, tip_y)}Z")


def write(name, body, label):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" '
         f'role="img" aria-label="{label}"><title id="title">{label}</title>{body}</svg>')
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
        fh.write(s)
    print("wrote", name)


write("a-spec-loop-v1.svg", f'<path id="symbol" fill="{INK}" d="{outer()} {counter_spec()}"/>',
      "Fenix Harness symbol: the loop around the spec")
write("b-ember-loop-v1.svg", f'<path id="symbol" fill="{INK}" d="{outer()} {ember_path()}"/>',
      "Fenix Harness symbol: the loop with an ember")
write("c-daemon-loop-v1.svg", f'<path id="symbol" fill="{INK}" d="{outer()} {counter_round()}"/>',
      "Fenix Harness symbol: the daemon's loop")
