#!/usr/bin/env python3
"""Fourth sketch round."""
import math
import os

OUT = os.path.join(os.path.dirname(__file__), "..", "concepts")
INK = "#111"


def save(name, body, vb="0 0 256 256"):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="256" height="256" '
         f'role="img" aria-label="{name}"><title>{name}</title>{body}</svg>')
    with open(os.path.join(OUT, f"sketch-{name}.svg"), "w", encoding="utf-8") as fh:
        fh.write(s)


def fmt(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def poly(pts):
    return "M" + "L".join(f"{fmt(x)} {fmt(y)}" for x, y in pts) + "Z"


def bezier_pts(p0, p1, p2, p3, n=20):
    out = []
    for i in range(n + 1):
        t = i / n
        mt = 1 - t
        out.append((mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0],
                    mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1]))
    return out


D_OUTER = "M140 36H180V240H140 V235 A80 80 0 1 1 140 85 L140 36Z"
ROUND_COUNTER = "M140 131.4 A40 40 0 1 0 140 188.6 Z"

save("d-round-v1", f'<path fill="{INK}" d="{D_OUTER} {ROUND_COUNTER}"/>')

# flame/ember counter: teardrop pointing up, centred (110,162), width 44, height 66
def teardrop(cx, cy, w, h):
    # tip at (cx, cy - h/2); round bottom of radius w/2
    r = w / 2
    top = (cx, cy - h / 2)
    bl = (cx - r, cy + h / 2 - r)
    br = (cx + r, cy + h / 2 - r)
    bb = (cx, cy + h / 2)
    left = bezier_pts(top, (cx - r * 0.15, cy - h * 0.1), (cx - r, cy + h * 0.08), bl, 16)
    bot = [(cx + r * math.cos(math.radians(a)), cy + h / 2 - r + r * math.sin(math.radians(a)))
           for a in range(180, 361, 10)]
    right = bezier_pts(br, (cx + r, cy + h * 0.08), (cx + r * 0.15, cy - h * 0.1), top, 16)
    return poly(left + bot + right)


save("d-ember-v0", f'<path fill="{INK}" d="{D_OUTER} {teardrop(110, 164, 44, 64)}"/>')
save("d-ember-v1", f'<path fill="{INK}" d="{D_OUTER} {teardrop(112, 160, 48, 72)}"/>')

# spiral with straight baseline exit (stroke)
def spiral(cx, cy, turns, r0, r1, n=400, a0=90):
    pts = []
    for i in range(n + 1):
        t = i / n
        ang = math.radians(a0 + 360 * turns * t)
        r = r0 + (r1 - r0) * t
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


# outer end at angle 90 (bottom) -> extend straight to the right? build: start at right end going left
pts = spiral(128, 118, 1.6, 10, 62, a0=0)[::-1]  # from outside inward, start angle 0 (right)
d = "M" + "L".join(f"{fmt(x)} {fmt(y)}" for x, y in pts)
save("s-spiral-a", f'<path fill="none" stroke="{INK}" stroke-width="34" stroke-linecap="round" d="{d}"/>')
# with baseline: outer end continues horizontally to the left from the start point
pts2 = [(28, 118)] + pts
d2 = "M" + "L".join(f"{fmt(x)} {fmt(y)}" for x, y in pts2)
save("s-spiral-b", f'<path fill="none" stroke="{INK}" stroke-width="34" stroke-linecap="butt" stroke-linejoin="round" d="{d2}"/>')

# over-under knot loop: ring band + crossing tail (sketch with strokes and a white gap)
save("k-knot", f'<circle cx="128" cy="116" r="62" fill="none" stroke="{INK}" stroke-width="34"/>'
               f'<path d="M54 220 L128 178 L202 220" fill="none" stroke="#fff" stroke-width="50" stroke-linejoin="round" stroke-linecap="butt"/>'
               f'<path d="M54 220 L128 178 L202 220" fill="none" stroke="{INK}" stroke-width="34" stroke-linejoin="round"/>')
print("ok")
