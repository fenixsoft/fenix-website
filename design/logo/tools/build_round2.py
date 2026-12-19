#!/usr/bin/env python3
"""Round-2 symbol builds v3: carabiner (pictorial), trefoil knot with real under-cuts (abstract, evolution of
the current twisted ribbon), loop-through-spec interlock (abstract). Black, viewBox 256."""
import math
import os

OUT = os.path.join(os.path.dirname(__file__), "..", "concepts")
INK = "#111111"


def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def save(name, body, label):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" '
         f'role="img" aria-label="{label}"><title id="title">{label}</title>{body}</svg>')
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
        fh.write(s)
    print("wrote", name)


# ------------------------------------------------------------------ A: carabiner
def carabiner(x0=62, y0=22, x1=194, y1=234, r=44, band=32, seat=76, gate_top=100, gate_inset=3, bulge=9):
    """Tall frame (bowed spine on the left, straight gate side on the right). The gate is a bar of the same
    width as the band, inset slightly; its top is rounded and leaves a gap under the frame's seat."""
    xi0, xi1, yi0, yi1 = x0 + band, x1 - band, y0 + band, y1 - band
    ri = r - band
    cxm = (y0 + r + y1 - r) / 2
    frame = (f"M{x1} {seat}V{y0 + r}A{r} {r} 0 0 0 {x1 - r} {y0}H{x0 + r}A{r} {r} 0 0 0 {x0} {y0 + r}"
             f"Q{x0 - bulge} {cxm} {x0} {y1 - r}"
             f"A{r} {r} 0 0 0 {x0 + r} {y1}H{x1 - r}A{r} {r} 0 0 0 {x1} {y1 - r}"
             f"V{yi1 + ri}H{xi1}"
             f"V{yi1 - ri}A{ri} {ri} 0 0 1 {xi1 - ri} {yi1}H{xi0 + ri}A{ri} {ri} 0 0 1 {xi0} {yi1 - ri}"
             f"Q{xi0 - bulge} {cxm} {xi0} {yi0 + ri}"
             f"A{ri} {ri} 0 0 1 {xi0 + ri} {yi0}H{xi1 - ri}A{ri} {ri} 0 0 1 {xi1} {yi0 + ri}"
             f"V{seat}Z")
    gx0, gx1 = x1 - band + 2 * gate_inset, x1   # flush with the outer edge; the step is on the inner side (hinge block)
    gr = (gx1 - gx0) / 2
    gate = f"M{gx0} {gate_top + gr}A{gr} {gr} 0 0 1 {gx1} {gate_top + gr}V{yi1 + ri + 10}H{gx0}Z"
    return f'<path id="frame" fill="{INK}" d="{frame}"/><path id="gate" fill="{INK}" d="{gate}"/>'


save("a-carabiner-v3.svg", carabiner(), "Fenix Harness symbol: carabiner")

# ------------------------------------------------------------------ B: trefoil knot, one colour, real under-cuts
def trefoil_knot(scale=186, cx=128, cy=124, band=40, margin=7):
    """(2,3) torus-knot projection: three lobes, three crossings; under-strands are cut where they pass."""
    n = 2400
    P, Z = [], []
    for i in range(n):
        t = 2 * math.pi * i / n
        rr = 2 + math.cos(3 * t)
        P.append((rr * math.cos(2 * t), rr * math.sin(2 * t)))
        Z.append(math.sin(3 * t))   # depth: larger z is closer to the viewer
    xs = [p[0] for p in P]
    ys = [p[1] for p in P]
    s = scale / (max(xs) - min(xs))
    ox = cx - s * (max(xs) + min(xs)) / 2
    oy = cy - s * (max(ys) + min(ys)) / 2
    P = [(ox + s * x, oy + s * y) for x, y in P]

    def tangent(i):
        a, b = P[(i - 1) % n], P[(i + 1) % n]
        tx, ty = b[0] - a[0], b[1] - a[1]
        tl = math.hypot(tx, ty) or 1.0
        return tx / tl, ty / tl

    def normal(i):
        tx, ty = tangent(i)
        return -ty, tx

    # crossings: fine candidate search, cluster by crossing-centre position
    cand = []
    for i in range(0, n, 4):
        for j in range(i + n // 5, n, 4):
            if abs(P[i][0] - P[j][0]) < 5 and abs(P[i][1] - P[j][1]) < 5:
                cand.append((i, j))
    centres = []
    for i, j in cand:
        c = ((P[i][0] + P[j][0]) / 2, (P[i][1] + P[j][1]) / 2)
        for k, cl in enumerate(centres):
            if math.hypot(c[0] - cl[0], c[1] - cl[1]) < 10:
                cl[2].append((i, j))
                cl[0] = (cl[0] * (len(cl[2]) - 1) + c[0]) / len(cl[2])
                cl[1] = (cl[1] * (len(cl[2]) - 1) + c[1]) / len(cl[2])
                break
        else:
            centres.append([c[0], c[1], [(i, j)]])
    print("  crossings:", len(centres), [(round(c[0]), round(c[1])) for c in centres])
    cuts = []
    for C in centres:
        i, j = min(cand, key=lambda p: math.hypot(P[p[0]][0] - C[0], P[p[0]][1] - C[1]) + math.hypot(P[p[1]][0] - C[0], P[p[1]][1] - C[1]))
        io, iu = (i, j) if Z[i] > Z[j] else (j, i)
        No = normal(io)
        half = band / 2 + margin
        def cleared(k):
            nx, ny = normal(k)
            c1 = (P[k][0] + nx * band / 2 - C[0]) * No[0] + (P[k][1] + ny * band / 2 - C[1]) * No[1]
            c2 = (P[k][0] - nx * band / 2 - C[0]) * No[0] + (P[k][1] - ny * band / 2 - C[1]) * No[1]
            return abs(c1) > half and abs(c2) > half and (c1 > 0) == (c2 > 0)
        a = iu
        for _ in range(600):
            a = (a - 1) % n
            if cleared(a):
                break
        b = iu
        for _ in range(600):
            b = (b + 1) % n
            if cleared(b):
                break
        cuts.append((a, b))
    removed = [False] * n
    for a, b in cuts:
        k = (a + 1) % n
        while k != b:
            removed[k] = True
            k = (k + 1) % n
    runs, cur = [], []
    for k in range(n):
        if removed[k]:
            if len(cur) > 1:
                runs.append(cur)
            cur = []
        else:
            cur.append(k)
    if len(cur) > 1:
        runs.append(cur)
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == n - 1:
        runs[0] = runs[-1] + runs[0]
        runs.pop()
    print("  runs:", [(r[0], r[-1]) for r in runs])
    d = ""
    for run in runs:
        left, right = [], []
        for k in run:
            nx, ny = normal(k)
            left.append((P[k][0] + nx * band / 2, P[k][1] + ny * band / 2))
            right.append((P[k][0] - nx * band / 2, P[k][1] - ny * band / 2))
        d += "M" + "L".join(f"{f(x)} {f(y)}" for x, y in left + right[::-1]) + "Z"
    return f'<path id="band" fill="{INK}" d="{d}"/>'


save("b-trefoil-v3.svg", trefoil_knot(), "Fenix Harness symbol: trefoil knot loop")


# ------------------------------------------------------------------ C: loop linked through the spec (square)
def interlock():
    """Chain-link: the circle (loop) is threaded through the square's left wall (spec). The circle passes
    UNDER at the lower crossing (cut), the wall passes UNDER at the upper crossing (cut)."""
    sx0, sy0, side, sr, band = 65, 46, 164, 30, 24      # square ring
    sx1, sy1 = sx0 + side, sy0 + side
    ib, ri = band, sr - band
    ccx, ccy, R, cb = sx0 + band / 2, 128, 50, 26       # circle ring
    r_in = R - cb
    g = 8
    sq_outer = (f"M{sx0 + sr} {sy0}H{sx1 - sr}A{sr} {sr} 0 0 1 {sx1} {sy0 + sr}V{sy1 - sr}A{sr} {sr} 0 0 1 {sx1 - sr} {sy1}"
                f"H{sx0 + sr}A{sr} {sr} 0 0 1 {sx0} {sy1 - sr}V{sy0 + sr}A{sr} {sr} 0 0 1 {sx0 + sr} {sy0}Z")
    sq_inner = (f"M{sx0 + ib + ri} {sy0 + ib}H{sx1 - ib - ri}A{ri} {ri} 0 0 0 {sx1 - ib} {sy0 + ib + ri}V{sy1 - ib - ri}"
                f"A{ri} {ri} 0 0 0 {sx1 - ib - ri} {sy1 - ib}H{sx0 + ib + ri}A{ri} {ri} 0 0 0 {sx0 + ib} {sy1 - ib - ri}"
                f"V{sy0 + ib + ri}A{ri} {ri} 0 0 0 {sx0 + ib + ri} {sy0 + ib}Z")
    yt, yb = ccy - R - g, ccy - r_in + g
    cutter_s = f"M{sx0} {f(yt)}H{sx0 + band}V{f(yb)}H{sx0}Z"
    square = f'<path id="spec" fill="{INK}" fill-rule="evenodd" d="{sq_outer} {sq_inner} {cutter_s}"/>'
    c_outer = f"M{ccx - R} {ccy}A{R} {R} 0 1 0 {ccx + R} {ccy}A{R} {R} 0 1 0 {ccx - R} {ccy}Z"
    c_inner = f"M{ccx - r_in} {ccy}A{r_in} {r_in} 0 1 1 {ccx + r_in} {ccy}A{r_in} {r_in} 0 1 1 {ccx - r_in} {ccy}Z"
    xl, xr = sx0 - g, sx0 + band + g          # 57 .. 97 ; circle inner extent 52..88 -> clip
    xl = max(xl, ccx - r_in); xr = min(xr, ccx + r_in)
    n = 36
    def yo(x, r):
        return ccy + math.sqrt(max(0.0, r * r - (x - ccx) ** 2))
    outer_pts = [(xl + (xr - xl) * k / n, yo(xl + (xr - xl) * k / n, R)) for k in range(n + 1)]
    inner_pts = [(xr - (xr - xl) * k / n, yo(xr - (xr - xl) * k / n, r_in)) for k in range(n + 1)]
    cutter_c = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in outer_pts + inner_pts) + "Z"
    circle = f'<path id="loop" fill="{INK}" fill-rule="evenodd" d="{c_outer} {c_inner} {cutter_c}"/>'
    return square + circle


save("c-interlock-v3.svg", interlock(), "Fenix Harness symbol: loop linked through the spec")
