#!/usr/bin/env python3
"""Round-2 sketches: non-letterform candidates (carabiner, trefoil band, circle+square interlock)."""
import math
import os

OUT = os.path.join(os.path.dirname(__file__), "..", "concepts")
INK = "#111"


def save(name, body, vb="0 0 256 256"):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="256" height="256" '
         f'role="img" aria-label="{name}"><title>{name}</title>{body}</svg>')
    with open(os.path.join(OUT, f"sketch-{name}.svg"), "w", encoding="utf-8") as fh:
        fh.write(s)


# ---------------- K1: carabiner (D ring, diagonal gate cut at the top-right)
def d_ring(cx, cy, R, band, xr, corner):
    """D ring: left semicircle radius R centred (cx,cy); straight right side at x=xr; corner radius."""
    y0, y1 = cy - R, cy + R
    xi = xr - band
    ri = R - band
    ci = corner - band
    outer = (f"M{cx} {y0}H{xr - corner}A{corner} {corner} 0 0 1 {xr} {y0 + corner}V{y1 - corner}"
             f"A{corner} {corner} 0 0 1 {xr - corner} {y1}H{cx}A{R} {R} 0 0 1 {cx} {y0}Z")
    # inner contour counter-clockwise: bottom edge rightward, up the right, top edge leftward, down the left
    inner = (f"M{cx} {cy + ri}H{xr - ci}A{ci} {ci} 0 0 0 {xi} {cy + ri - ci}V{cy - ri + ci}"
             f"A{ci} {ci} 0 0 0 {xr - ci} {cy - ri}H{cx}A{ri} {ri} 0 0 0 {cx} {cy + ri}Z")
    return outer + " " + inner


def k1():
    cx, cy, R, band, xr, corner = 118, 128, 104, 32, 206, 56
    ring = d_ring(cx, cy, R, band, xr, corner)
    xi = xr - band
    # diagonal gate cut on the straight right side: from inner (xi, 118) to outer (xr, 96), thickness 14
    cut = f"M{xi} 118L{xr} 96V82L{xi} 104Z"
    return f'<path fill="{INK}" fill-rule="evenodd" d="{ring} {cut}"/>'


save("k1-carabiner", k1())


# K2: oval carabiner (symmetric-ish oval, straight gate on the right, horizontal gap at the gate top)
def k2():
    cx, cy, rx, ry, band = 128, 128, 84, 108, 32
    outer = (f"M{cx} {cy - ry}A{rx} {ry} 0 1 0 {cx} {cy + ry}A{rx} {ry} 0 1 0 {cx} {cy - ry}Z")
    inner = (f"M{cx} {cy - ry + band}A{rx - band} {ry - band} 0 1 1 {cx} {cy + ry - band}"
             f"A{rx - band} {ry - band} 0 1 1 {cx} {cy - ry + band}Z")
    # gate: straight vertical bar replacing the right side: cut the ellipse's right side and draw a bar
    # simpler sketch: ellipse ring + a horizontal gap cut at the upper right where the gate meets the frame
    cut = f"M{cx + 10} 60H{cx + rx + 4}V74H{cx + 10}Z"
    bar = f'<rect x="{cx + rx - band - 6}" y="78" width="{band}" height="{2 * (ry - band) - 14}" rx="4" fill="{INK}"/>'
    return f'<path fill="{INK}" fill-rule="evenodd" d="{outer} {inner} {cut}"/><rect x="{cx + rx - band}" y="74" width="{band}" height="{2 * ry - 2 * band - 8}" fill="#fff"/>' + bar


save("k2-oval-carabiner", k2())


# ---------------- T1: flat trefoil band with over-under weave (stroke-based sketch)
def trefoil(gap, stroke):
    n = 1500
    pts = []
    for i in range(n + 1):
        t = 2 * math.pi * i / n
        x = math.sin(t) + 2 * math.sin(2 * t)
        y = math.cos(t) - 2 * math.cos(2 * t)
        z = -math.sin(3 * t)
        pts.append((x, y, z, t))
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    s = 196 / (max(xs) - min(xs))
    ox = 128 - s * (max(xs) + min(xs)) / 2
    oy = 128 - s * (max(ys) + min(ys)) / 2
    P = [(ox + s * x, oy + s * y, z, t) for x, y, z, t in pts]
    # find crossings: pairs (i,j) far apart in t with close xy
    cross = []
    for i in range(0, n, 3):
        xi, yi = P[i][0], P[i][1]
        for j in range(i + n // 6, n, 3):
            if abs(P[j][0] - xi) < 3 and abs(P[j][1] - yi) < 3:
                cross.append((i, j))
    # cluster
    clusters = []
    for i, j in cross:
        for c in clusters:
            if abs(c[0][0] - i) < 60:
                c.append((i, j))
                break
        else:
            clusters.append([(i, j)])
    cut = [False] * (n + 1)
    for c in clusters:
        i, j = c[len(c) // 2]
        under = i if P[i][2] < P[j][2] else j
        for k in range(n + 1):
            dk = min(abs(k - under), n - abs(k - under))
            if dk * (2 * math.pi / n) * 2.3 * s < gap / 2:   # arc-length approx
                cut[k] = True
    # build polylines of uncut samples
    segs, cur = [], []
    for k in range(n + 1):
        if cut[k]:
            if len(cur) > 1:
                segs.append(cur)
            cur = []
        else:
            cur.append((P[k][0], P[k][1]))
    if len(cur) > 1:
        segs.append(cur)
    d = "".join("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in seg) for seg in segs)
    return f'<path fill="none" stroke="{INK}" stroke-width="{stroke}" stroke-linecap="butt" stroke-linejoin="round" d="{d}"/>'


save("t1-trefoil", trefoil(gap=22, stroke=34))
save("t1b-trefoil-wide", trefoil(gap=28, stroke=40))


# ---------------- G1: circle (loop) interlocked with rounded square (spec/gate), over-under
def g1():
    ccx, ccy, cR, band = 84, 128, 80, 32   # circle ring outer R
    sx0, sy0, sx1, sy1, sr = 150, 60, 232, 196, 34  # square ring outer box
    sq_outer = (f"M{sx0 + sr} {sy0}H{sx1 - sr}A{sr} {sr} 0 0 1 {sx1} {sy0 + sr}V{sy1 - sr}A{sr} {sr} 0 0 1 {sx1 - sr} {sy1}"
                f"H{sx0 + sr}A{sr} {sr} 0 0 1 {sx0} {sy1 - sr}V{sy0 + sr}A{sr} {sr} 0 0 1 {sx0 + sr} {sy0}Z")
    bi, ri = band, sr - band
    sq_inner = (f"M{sx0 + bi + ri} {sy0 + bi}H{sx1 - bi - ri}A{ri} {ri} 0 0 0 {sx1 - bi} {sy0 + bi + ri}V{sy1 - bi - ri}"
                f"A{ri} {ri} 0 0 0 {sx1 - bi - ri} {sy1 - bi}H{sx0 + bi + ri}A{ri} {ri} 0 0 0 {sx0 + bi} {sy1 - bi - ri}"
                f"V{sy0 + bi + ri}A{ri} {ri} 0 0 0 {sx0 + bi + ri} {sy0 + bi}Z")
    sq = sq_outer + " " + sq_inner
    c_outer = f"M{ccx - cR} {ccy}A{cR} {cR} 0 1 0 {ccx + cR} {ccy}A{cR} {cR} 0 1 0 {ccx - cR} {ccy}Z"
    ci = cR - band
    c_inner = (f"M{ccx - ci} {ccy}A{ci} {ci} 0 1 1 {ccx + ci} {ccy}A{ci} {ci} 0 1 1 {ccx - ci} {ccy}Z")
    circle = c_outer + " " + c_inner
    # crossings: the square's left side band is x in [sx0, sx0+band]; circle band crosses it at y = ccy +- ~
    # circle passes UNDER at the lower crossing -> cut the circle band there with an annular-sector cutter (ccw)
    # square passes UNDER at the upper crossing -> cut the square's left band there with a rect cutter
    def annular_sector(r0, r1, a0, a1, n=24):
        pts = [(ccx + r1 * math.cos(math.radians(a)), ccy + r1 * math.sin(math.radians(a))) for a in range(a0, a1 + 1, n)]
        pts += [(ccx + r0 * math.cos(math.radians(a)), ccy + r0 * math.sin(math.radians(a))) for a in range(a1, a0 - 1, -n)]
        return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"
    # angles where circle band crosses x = sx0 .. sx0+band: around +/-(35..60) deg
    cut_circle = annular_sector(ci - 1, cR + 1, 28, 62)           # lower-right (screen y down => positive angle)
    cut_square = f"M{sx0 - 1} {70}H{sx0 + band + 1}V{104}H{sx0 - 1}Z"
    return (f'<path fill="{INK}" d="{circle}"/>{cut_circle and ""}'
            f'<path fill="{INK}" d="{sq}"/>'
            f'<path fill="{INK}" fill-rule="evenodd" d="{circle} {cut_circle}"/>'
            )


# simpler robust approach: draw with white cutters (sketch only)
def g1b():
    ccx, ccy, cR, band = 84, 128, 80, 32
    sx0, sy0, sx1, sy1, sr = 150, 60, 232, 196, 34
    sq = (f'<rect x="{sx0}" y="{sy0}" width="{sx1 - sx0}" height="{sy1 - sy0}" rx="{sr}" fill="none" stroke="{INK}" stroke-width="{band}"/>')
    circ = f'<circle cx="{ccx}" cy="{ccy}" r="{cR - band / 2}" fill="none" stroke="{INK}" stroke-width="{band}"/>'
    # under-strand gaps drawn as white: circle under square at the LOWER crossing: white rect over the circle's band there, then redraw square band
    gap_c = f'<rect x="{sx0 - 4}" y="150" width="{band + 8}" height="50" fill="#fff"/>'
    gap_s = f'<rect x="{sx0 - 4}" y="60" width="{band + 8}" height="36" fill="#fff"/>'
    return (circ + sq + gap_c + gap_s + f'<path fill="none" stroke="{INK}" stroke-width="{band}" d="M{sx0 + band / 2} {150}V{196 - sr}"/>'
            + f'<path fill="none" stroke="{INK}" stroke-width="{band}" d="M{ccx + (cR - band / 2) * math.cos(math.radians(-40)):.1f} {ccy + (cR - band / 2) * math.sin(math.radians(-40)):.1f} A{cR - band / 2} {cR - band / 2} 0 0 1 {ccx + (cR - band / 2) * math.cos(math.radians(-22)):.1f} {ccy + (cR - band / 2) * math.sin(math.radians(-22)):.1f}"/>')


save("g1-interlock", g1b())
print("ok")
