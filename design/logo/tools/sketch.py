#!/usr/bin/env python3
"""Quick black-only symbol sketches (viewBox 256) for judging ideas. Writes concepts/sketch-*.svg"""
import math
import os

OUT = os.path.join(os.path.dirname(__file__), "..", "concepts")
os.makedirs(OUT, exist_ok=True)
INK = "#111"


def circle(cx, cy, r, sweep=1):
    return f"M{cx - r:g} {cy:g}A{r:g} {r:g} 0 1 {sweep} {cx + r:g} {cy:g}A{r:g} {r:g} 0 1 {sweep} {cx - r:g} {cy:g}Z"


def save(name, body):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" '
         f'role="img" aria-label="{name}"><title>{name}</title>{body}</svg>')
    with open(os.path.join(OUT, f"sketch-{name}.svg"), "w", encoding="utf-8") as fh:
        fh.write(s)


# ---- A1: geometric d = ring + stem (nonzero union, opposite-wound hole)
# bowl ring r80/40 centred (100,160): spans x20..180 y80..240; stem x140..180, y24..240
save("a1-d", f'<path fill="{INK}" d="{circle(100, 160, 80, 1)} {circle(100, 160, 40, 0)} '
             f'M140 24H180V240H140Z"/>')

# ---- A2: d with squared lower bowl (flat gate line at the bottom) — bowl: semicircle top + straight sides
bowl = ("M20 160 A80 80 0 0 1 180 160 V240 H20 Z"        # outer: semicircle top + straight sides + flat bottom
        "M60 160 A40 40 0 0 1 140 160 V200 H60 Z")        # inner hole (opposite winding via sweep flag flip)
save("a2-d-flat", f'<path fill="{INK}" d="{bowl} M140 24H180V240H140Z"/>')

# ---- A4: heavy-stem d (stem 2x the bowl stroke = the gate is heavier than the loop)
save("a4-d-heavy", f'<path fill="{INK}" d="{circle(92, 160, 80, 1)} {circle(92, 160, 40, 0)} '
                   f'M132 24H212V240H132Z"/>')

# ---- B1: wing ring — ring with a tapered wing rising from the top-right
wing = ("M160 84 C176 52 200 28 238 18 C216 52 200 86 188 124 Z")
save("b1-wing-ring", f'<path fill="{INK}" d="{circle(128, 148, 80, 1)} {circle(128, 148, 40, 0)}"/>{wing.replace("<", "").replace("/>", "")}' if False else
     f'<path fill="{INK}" d="{circle(128, 148, 80, 1)} {circle(128, 148, 40, 0)}"/><path fill="{INK}" d="{wing}"/>')

# ---- B3: ouroboros — ring open at the top-right with a beak head (right end) and feather tail (left end)
# ring from 300deg (right end, head) counter-clockwise round to 250deg? we draw ring minus a 50deg gap at the top
def arc_path(cx, cy, r, a0, a1, sweep=1):
    x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
    large = 1 if abs(a1 - a0) > 180 else 0
    return f"M{x0:.1f} {y0:.1f}A{r} {r} 0 {large} {sweep} {x1:.1f} {y1:.1f}"


ring_open = arc_path(128, 140, 60, -50, 250, 1)   # r=60 stroke centre-line, gap at top (-50deg..-110deg)
head = "M166 94 L200 84 L176 118 Z"                # wedge beak pointing right/up
save("b3-ouroboros", f'<path fill="none" stroke="{INK}" stroke-width="40" stroke-linecap="butt" d="{ring_open}"/>'
                     f'<path fill="{INK}" d="{head}"/>')

# ---- C1: convergence spiral (stroke, 1.75 turns, thick)
pts = []
for i in range(0, 631):
    t = i / 630 * 1.75 * 2 * math.pi
    r = 14 + t / (1.75 * 2 * math.pi) * 84
    pts.append((128 + r * math.cos(t), 128 + r * math.sin(t)))
d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
save("c1-spiral", f'<path fill="none" stroke="{INK}" stroke-width="36" stroke-linecap="round" d="{d}"/>')

# ---- C2: sunrise gate — ring over a bar
save("c2-sunrise", f'<path fill="{INK}" d="{circle(128, 116, 80, 1)} {circle(128, 116, 40, 0)}"/>'
                   f'<rect x="24" y="208" width="208" height="36" fill="{INK}"/>')

# ---- C3: loop with one sharp corner (rounded-square ring, sharp bottom-right)
def rrect(x0, y0, x1, y1, r, sharp=(False, False, False, False)):
    # corners: tl, tr, br, bl ; sweep so that the shape is clockwise on screen
    parts = [f"M{x0 + r:g} {y0:g}H{x1 - r:g}"]
    parts.append(f"A{r:g} {r:g} 0 0 1 {x1:g} {y0 + r:g}" if not sharp[1] else f"L{x1:g} {y0:g}")
    parts.append(f"V{y1 - r:g}")
    parts.append(f"A{r:g} {r:g} 0 0 1 {x1 - r:g} {y1:g}" if not sharp[2] else f"L{x1:g} {y1:g}")
    parts.append(f"H{x0 + r:g}")
    parts.append(f"A{r:g} {r:g} 0 0 1 {x0:g} {y1 - r:g}" if not sharp[3] else f"L{x0:g} {y1:g}")
    parts.append(f"V{y0 + r:g}")
    parts.append(f"A{r:g} {r:g} 0 0 1 {x0 + r:g} {y0:g}" if not sharp[0] else f"L{x0:g} {y0:g}")
    return "".join(parts) + "Z"


outer = rrect(24, 24, 232, 232, 88, sharp=(False, False, True, False))
inner = rrect(64, 64, 192, 192, 48, sharp=(False, False, True, False))
# inner needs opposite winding for a hole under nonzero: reverse by drawing with sweep 0
def rrect_ccw(x0, y0, x1, y1, r, sharp=(False, False, False, False)):
    parts = [f"M{x0 + r:g} {y0:g}H{x1 - r:g}"]
    parts.append(f"A{r:g} {r:g} 0 0 0 {x1:g} {y0 + r:g}" if not sharp[1] else f"L{x1:g} {y0:g}")
    parts.append(f"V{y1 - r:g}")
    parts.append(f"A{r:g} {r:g} 0 0 0 {x1 - r:g} {y1:g}" if not sharp[2] else f"L{x1:g} {y1:g}")
    parts.append(f"H{x0 + r:g}")
    parts.append(f"A{r:g} {r:g} 0 0 0 {x0:g} {y1 - r:g}" if not sharp[3] else f"L{x0:g} {y1:g}")
    parts.append(f"V{y0 + r:g}")
    parts.append(f"A{r:g} {r:g} 0 0 0 {x0 + r:g} {y0:g}" if not sharp[0] else f"L{x0:g} {y0:g}")
    return "".join(parts) + "Z"


save("c3-one-corner", f'<path fill="{INK}" d="{outer} {rrect_ccw(64, 64, 192, 192, 48, sharp=(False, False, True, False))}"/>')
print("sketches written to", os.path.abspath(OUT))
