#!/usr/bin/env python3
"""Fifth sketch round: fx monogram, fixed ember counter, diamond counter, refined spec counter."""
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
    return f"{f:.2f}".rstrip("0").rstrip(".") if False else f"{v:.2f}".rstrip("0").rstrip(".")


D_OUTER = "M140 36H180V240H140 V235 A80 80 0 1 1 140 85 L140 36Z"


def teardrop(cx, cy, w, h):
    """Teardrop pointing up: tip at top, semicircle bottom (radius w/2), smooth bezier sides."""
    r = w / 2
    tip = (cx, cy - h / 2)
    bl = (cx - r, cy + h / 2 - r)   # left tangent point of the bottom semicircle
    br = (cx + r, cy + h / 2 - r)
    # side: from tip to bl, control points make a concave flame side
    def bez(p0, p1, p2, p3, n=24):
        out = []
        for i in range(n + 1):
            t = i / n
            mt = 1 - t
            out.append((mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0],
                        mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1]))
        return out
    left = bez(tip, (cx - r * 0.05, cy - h * 0.22), (cx - r, cy - h * 0.02), bl)
    bot = [(cx + r * math.cos(math.radians(a)), cy + h / 2 - r + r * math.sin(math.radians(a)))
           for a in range(180, 361, 8)]
    right = bez(br, (cx + r, cy - h * 0.02), (cx + r * 0.05, cy - h * 0.22), tip)
    pts = left + bot + right
    return "M" + "L".join(f"{fmt(x)} {fmt(y)}" for x, y in pts) + "Z"


save("d-ember-v2", f'<path fill="{INK}" d="{D_OUTER} {teardrop(112, 164, 46, 66)}"/>')
save("d-ember-v3", f'<path fill="{INK}" d="{D_OUTER} {teardrop(112, 166, 50, 76)}"/>')
# diamond counter (continuity with current mark's rhombus)
save("d-diamond", f'<path fill="{INK}" d="{D_OUTER} M112 124 L146 160 L112 196 L78 160 Z"/>')
# refined spec counter: 64x64, r14, right edge flush with stem (x=140), centred y=160 -> x 76..140
def rrect_pts(x0, y0, x1, y1, r, step=6):
    pts = []
    corners = [((x1 - r, y0 + r), -90, 0), ((x1 - r, y1 - r), 0, 90), ((x0 + r, y1 - r), 90, 180), ((x0 + r, y0 + r), 180, 270)]
    for (cx, cy), a0, a1 in corners:
        for a in range(a0, a1 + step, step):
            pts.append((cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))))
    return pts


sq1 = "M" + "L".join(f"{fmt(x)} {fmt(y)}" for x, y in rrect_pts(76, 128, 140, 192, 14)) + "Z"
sq2 = "M" + "L".join(f"{fmt(x)} {fmt(y)}" for x, y in rrect_pts(72, 124, 140, 196, 18)) + "Z"
save("d-spec-v1", f'<path fill="{INK}" d="{D_OUTER} {sq1}"/>')
save("d-spec-v2", f'<path fill="{INK}" d="{D_OUTER} {sq2}"/>')

# fx monogram: f stem + hook + crossbar flowing into the x's backslash; x slash crossing
fx = ("<path fill='%s' d='M56 240V64 A40 40 0 0 1 96 24 H136 V64 H96 V240 Z'/>"  # f: stem + square-ish top hook
      "<rect x='28' y='80' width='104' height='40' fill='%s'/>"                   # crossbar
      "<path fill='%s' d='M132 80 L172 80 L236 240 L196 240 Z'/>"                  # backslash (x)
      "<path fill='%s' d='M196 80 L236 80 L144 240 L104 240 Z'/>")                 # slash (x)
fx = fx % ((INK,) * 4)
save("fx-mono", fx)

# fx variant 2: cleaner geometric f with round hook, separate x
fx2 = ("<path fill='none' stroke='%s' stroke-width='40' stroke-linecap='butt' d='M76 240 V64 A40 40 0 0 1 116 24 H150'/>"
       "<path stroke='%s' stroke-width='40' d='M44 100 H136'/>"
       "<path stroke='%s' stroke-width='40' d='M150 80 L238 240 M238 80 L150 240'/>") % ((INK,) * 3)
save("fx-mono-2", fx2)
print("ok")
