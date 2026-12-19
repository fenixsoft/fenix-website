#!/usr/bin/env python3
"""Second sketch round: d variants (spec counter), gate-corner loop, rise-wings."""
import math
import os

OUT = os.path.join(os.path.dirname(__file__), "..", "concepts")
INK = "#111"


def circle(cx, cy, r, sweep=1):
    return f"M{cx - r:g} {cy:g}A{r:g} {r:g} 0 1 {sweep} {cx + r:g} {cy:g}A{r:g} {r:g} 0 1 {sweep} {cx - r:g} {cy:g}Z"


def save(name, body, vb="0 0 256 256"):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="256" height="256" '
         f'role="img" aria-label="{name}"><title>{name}</title>{body}</svg>')
    with open(os.path.join(OUT, f"sketch-{name}.svg"), "w", encoding="utf-8") as fh:
        fh.write(s)


def rrect(x0, y0, x1, y1, r, sharp=(False, False, False, False), ccw=False):
    """Rounded rect path; sharp flags per corner (tl,tr,br,bl). ccw=True winds the other way."""
    pts = []  # (corner point, rounded?, radius)
    corners = [((x0, y0), (1, 0, 0, 1)), ((x1, y0), (-1, 0, 0, 1)), ((x1, y1), (-1, 0, 0, -1)), ((x0, y1), (1, 0, 0, -1))]
    # build a point list walking clockwise: top edge -> tr -> right edge -> br ...
    seq = [
        ("M", (x0 + r, y0)), ("H", (x1 - r, None)),
        ("A", (x1, y0 + r, r)) if not sharp[1] else ("L", (x1, y0)),
        ("V", (None, y1 - r)),
        ("A", (x1 - r, y1, r)) if not sharp[2] else ("L", (x1, y1)),
        ("H", (x0 + r, None)),
        ("A", (x0, y1 - r, r)) if not sharp[3] else ("L", (x0, y1)),
        ("V", (None, y0 + r)),
        ("A", (x0 + r, y0, r)) if not sharp[0] else ("L", (x0, y0)),
    ]
    if not ccw:
        out = []
        for c, p in seq:
            if c == "M":
                out.append(f"M{p[0]:g} {p[1]:g}")
            elif c == "H":
                out.append(f"H{p[0]:g}")
            elif c == "V":
                out.append(f"V{p[1]:g}")
            elif c == "L":
                out.append(f"L{p[0]:g} {p[1]:g}")
            else:
                out.append(f"A{p[2]:g} {p[2]:g} 0 0 1 {p[0]:g} {p[1]:g}")
        return "".join(out) + "Z"
    # ccw: reverse by sampling the clockwise outline (sketch precision is fine)
    n = 400
    # sample the cw path via simple evaluation of edges
    pts = []
    def edge(p0, p1, k=12):
        for i in range(k):
            t = i / k
            pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t))
    def arcq(c, a0, a1, k=14):
        for i in range(k):
            a = math.radians(a0 + (a1 - a0) * i / k)
            pts.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    # approximate: walk using arcs per corner (angles for y-down screen)
    # top edge
    edge((x0 + r, y0), (x1 - r, y0))
    if sharp[1]: edge((x1 - r, y0), (x1, y0)); edge((x1, y0), (x1, y0 + r))
    else: arcq((x1 - r, y0 + r), -90, 0)
    edge((x1, y0 + r), (x1, y1 - r))
    if sharp[2]: edge((x1, y1 - r), (x1, y1)); edge((x1, y1), (x1 - r, y1))
    else: arcq((x1 - r, y1 - r), 0, 90)
    edge((x1 - r, y1), (x0 + r, y1))
    if sharp[3]: edge((x0 + r, y1), (x0, y1)); edge((x0, y1), (x0, y1 - r))
    else: arcq((x0 + r, y1 - r), 90, 180)
    edge((x0, y1 - r), (x0, y0 + r))
    if sharp[0]: edge((x0, y0 + r), (x0, y0)); edge((x0, y0), (x0 + r, y0))
    else: arcq((x0 + r, y0 + r), 180, 270)
    pts.reverse()
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"


# ---- A5: d with a SQUARE (spec) counter: bowl ring with square hole (rounded corners)
stem_d = "M140 24H180V240H140Z"
save("a5-d-spec", f'<path fill="{INK}" d="{circle(100, 160, 80, 1)} '
                  f'{rrect(64, 124, 136, 196, 10, ccw=True)} {stem_d}"/>')
# ---- A6: d with a DIAMOND counter (continuity with the current mark's rhombus hole)
save("a6-d-gem", f'<path fill="{INK}" d="{circle(100, 160, 80, 1)} '
                 f'M100 118 L134 160 L100 202 L66 160 Z {stem_d}"/>')

# ---- B: gate-corner loop — rounded-square ring, one sharp corner (bottom-right)
outer = rrect(24, 24, 232, 232, 84, sharp=(False, False, True, False))
inner = rrect(64, 64, 192, 192, 44, sharp=(False, False, True, False), ccw=True)
save("b-gate-corner", f'<path fill="{INK}" d="{outer} {inner}"/>')

# ---- C: rise — open ring whose two ends taper into upward wing tips
def rise(tip_r_deg, tip_l_deg, R=64, w=40, cx=128, cy=146, poly=True):
    # outer edge from right tip (angle tip_r) increasing to left tip (tip_l + 360), then inner back
    def width(th):
        # taper to zero within 40deg of each tip
        d_r = th - tip_r_deg
        d_l = (tip_l_deg + 360) - th
        t = min(d_r / 40.0, d_l / 40.0, 1.0)
        return w * max(0.0, t) ** 0.9
    n = 240
    outer_pts, inner_pts = [], []
    for i in range(n + 1):
        th = tip_r_deg + ((tip_l_deg + 360) - tip_r_deg) * i / n
        a = math.radians(th)
        ww = width(th)
        outer_pts.append((cx + (R + ww / 2) * math.cos(a), cy + (R + ww / 2) * math.sin(a)))
        inner_pts.append((cx + (R - ww / 2) * math.cos(a), cy + (R - ww / 2) * math.sin(a)))
    pts = outer_pts + inner_pts[::-1]
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"


save("c-rise-a", f'<path fill="{INK}" d="{rise(-62, -118)}"/>')
save("c-rise-b", f'<path fill="{INK}" d="{rise(-35, -145)}"/>')
save("c-rise-c", f'<path fill="{INK}" d="{rise(-80, -100)}"/>')
print("ok")
