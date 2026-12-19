#!/usr/bin/env python3
"""Third sketch round: properly constructed d variants + two abstract candidates."""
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


def rounded_poly(pts, r, n=24):
    """Closed path around polygon pts with corner radius r (sampled)."""
    out = []
    N = len(pts)
    for i in range(N):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % N]
        # unit vectors
        def unit(a, b):
            d = math.hypot(b[0] - a[0], b[1] - a[1])
            return ((b[0] - a[0]) / d, (b[1] - a[1]) / d), d
        (u1, d1), (u2, d2) = unit(p1, p0), unit(p1, p2)
        # tangent length for radius r: t = r / tan(theta/2)
        cosang = max(-1, min(1, u1[0] * u2[0] + u1[1] * u2[1]))
        ang = math.acos(cosang)
        t = r / math.tan(ang / 2)
        t = min(t, d1 / 2, d2 / 2)
        rr = t * math.tan(ang / 2)
        a = (p1[0] + u1[0] * t, p1[1] + u1[1] * t)
        b = (p1[0] + u2[0] * t, p1[1] + u2[1] * t)
        # centre of the corner arc
        bis = (u1[0] + u2[0], u1[1] + u2[1])
        bl = math.hypot(*bis)
        bis = (bis[0] / bl, bis[1] / bl)
        dist = rr / math.sin(ang / 2)
        c = (p1[0] + bis[0] * dist, p1[1] + bis[1] * dist)
        a0 = math.atan2(a[1] - c[1], a[0] - c[0])
        a1 = math.atan2(b[1] - c[1], b[0] - c[0])
        # choose the short sweep
        da = a1 - a0
        while da > math.pi:
            da -= 2 * math.pi
        while da < -math.pi:
            da += 2 * math.pi
        for k in range(n + 1):
            aa = a0 + da * k / n
            out.append((c[0] + rr * math.cos(aa), c[1] + rr * math.sin(aa)))
    return "M" + "L".join(f"{fmt(x)} {fmt(y)}" for x, y in out) + "Z"


def reverse(d):
    nums = [t for t in d.replace("M", " ").replace("L", " ").split()]
    pts = list(zip(nums[0::2], nums[1::2]))[::-1]
    return "M" + "L".join(f"{x} {y}" for x, y in pts) + "Z"


# ---------- d, properly constructed: bowl circle centre (112,160) r80/40; stem x140..180
def d_path(counter):
    # outer contour (clockwise on screen): stem top-left -> across -> down right edge -> bottom -> notch -> bowl arc
    outer = ("M140 36H180V240H140 "
             "A80 80 0 1 1 140 85 Z")   # arc from (140,240)... needs explicit start point; fix below
    # explicit: from (140,240) arc the long way round (left+top) to (140,85)
    outer = ("M140 36H180V240H140 "
             "V235 "  # tiny step (to be tuned)
             "A80 80 0 1 1 140 85 "  # from (140,235) large arc, sweep=1 (ccw on screen) to (140,85)
             "L140 36Z")
    # NOTE: the circle centred (112,160) r80 passes (140,85) and (140,235): dx=28 -> dy=75.0 -> 160±75
    return outer + " " + counter


# round counter: inner circle r40 centred (112,160) clipped by stem at x=140 -> (140, 160±28.6)
round_counter = "M140 131.4 A40 40 0 0 0 140 188.6 Z"   # ccw arc on the left side (hole must wind opposite)
# square counter 60x60 rounded r10 centred (104,160) spans x74..134 y130..190
sq = rounded_poly([(74, 130), (134, 130), (134, 190), (74, 190)], 10)
sq_ccw = reverse(sq)

save("d-round-v0", f'<path fill="{INK}" d="{d_path(round_counter)}"/>')
save("d-spec-v0", f'<path fill="{INK}" d="{d_path(sq_ccw)}"/>')

# ---------- E1: flat ribbon loop — rounded rhombus band with a crease on the upper-left side
outer = rounded_poly([(128, 24), (232, 128), (128, 232), (24, 128)], 44)
inner = reverse(rounded_poly([(128, 74), (182, 128), (128, 182), (74, 128)], 22))
crease = '<path stroke="#fff" stroke-width="10" d="M52 96 L96 52"/>'  # perpendicular cut across the upper-left band
save("e1-ribbon", f'<path fill="{INK}" fill-rule="evenodd" d="{outer} {inner}"/>{crease}')
save("e1-ribbon-nocut", f'<path fill="{INK}" fill-rule="evenodd" d="{outer} {inner}"/>')

# ---------- E2: loop straddling the gate bar (bar through the lower part of the ring)
def ring(cx, cy, R, r):
    return (f"M{cx - R} {cy}A{R} {R} 0 1 0 {cx + R} {cy}A{R} {R} 0 1 0 {cx - R} {cy}Z "
            f"M{cx - r} {cy}A{r} {r} 0 1 1 {cx + r} {cy}A{r} {r} 0 1 1 {cx - r} {cy}Z")


# bar masks the ring: draw ring, then bar in white slightly wider, then bar in ink
save("e2-straddle", f'<path fill="{INK}" d="{ring(128, 118, 78, 40)}"/>'
                    f'<rect x="16" y="184" width="224" height="16" fill="#fff"/>'
                    f'<rect x="16" y="188" width="224" height="36" fill="{INK}"/>')
save("e3-sitting", f'<path fill="{INK}" d="{ring(128, 120, 78, 40)}"/><rect x="28" y="204" width="200" height="36" fill="{INK}"/>')
print("ok")
