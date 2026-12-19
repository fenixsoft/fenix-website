#!/usr/bin/env python3
"""Trefoil knot, constructed: inner equilateral triangle P0P1P2 (radius c), three outer lobes as cubic
Béziers tangent-continuous with the sides; under-strands cut with a visible gap. Black, viewBox 256."""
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


def trefoil(c=0.56, a=1.05, band=0.30, margin=0.06, scale=100, cx=128, cy=126, inner_bow=0.0):
    # crossings (vertices of the inner triangle), apex up
    P = [(c * math.cos(math.radians(90 + 120 * k)), -c * math.sin(math.radians(90 + 120 * k))) for k in range(3)]  # y up
    d = []
    for k in range(3):
        p0, p1 = P[k], P[(k + 1) % 3]
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        d.append(((p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L))
    pts = []  # centreline (y up), in order: lobe0, inner1, lobe2, inner0, lobe1, inner2
    # strand order: start at P0 -> lobe0 -> P1 -> inner1 -> P2 -> lobe2 -> P0 -> inner0 -> P1 -> lobe1 -> P2 -> inner2 -> P0
    order = [("lobe", 0), ("inner", 1), ("lobe", 2), ("inner", 0), ("lobe", 1), ("inner", 2)]
    segs = []  # list of (points, is_under_at_end, is_under_at_start)
    for kind, k in order:
        if kind == "lobe":
            # from P[k] tangent d[k-1] to P[k+1] tangent d[k+1]
            pk, pk1 = P[k], P[(k + 1) % 3]
            dk_1, dk1 = d[(k - 1) % 3], d[(k + 1) % 3]
            c1 = (pk[0] + a * dk_1[0], pk[1] + a * dk_1[1])
            c2 = (pk1[0] - a * dk1[0], pk1[1] - a * dk1[1])
            n = 36
            seg = []
            for i in range(n + 1):
                t = i / n
                mt = 1 - t
                seg.append((mt**3 * pk[0] + 3 * mt * mt * t * c1[0] + 3 * mt * t * t * c2[0] + t**3 * pk1[0],
                            mt**3 * pk[1] + 3 * mt * mt * t * c1[1] + 3 * mt * t * t * c2[1] + t**3 * pk1[1]))
        else:
            # inner side P[k] -> P[k+1], optionally bowed toward the centre
            pk, pk1 = P[k], P[(k + 1) % 3]
            n = 10
            seg = []
            for i in range(n + 1):
                t = i / n
                x, y = pk[0] + (pk1[0] - pk[0]) * t, pk[1] + (pk1[1] - pk[1]) * t
                if inner_bow:
                    x *= (1 - inner_bow * math.sin(math.pi * t))
                    y *= (1 - inner_bow * math.sin(math.pi * t))
                seg.append((x, y))
        segs.append(seg)
    # build centreline: lobe0 starts at P0; do not duplicate the shared endpoints
    C = []
    for s in segs:
        if C:
            s = s[1:]
        C += s
    n = len(C)
    # mark crossings: lobe->inner transitions are OVER, inner->lobe are UNDER. The transition point is
    # the last point of a segment = first point of the next. Find the index of each transition in C.
    bounds = []
    idx = 0
    for s in segs:
        if bounds:
            idx += len(s) - 1
        else:
            idx += len(s)
        bounds.append(idx - 1)  # index in C of the segment's end (== next segment's start)
    # under transitions: at the end of an 'inner' segment (inner -> lobe)
    under_idx = [bounds[i] % n for i, (kind, k) in enumerate(order) if kind == "inner"]
    # tangent/normal helpers
    def tan(i):
        p0, p1 = C[(i - 1) % n], C[(i + 1) % n]
        tx, ty = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(tx, ty) or 1
        return tx / L, ty / L
    # for each under transition, the over strand direction there is d[k] (the side direction at that vertex);
    # the under strand direction is d[k-1]. Compute cut points by walking along C from the under index.
    removed = [False] * n
    for ui in under_idx:
        # over direction: the centreline point at the other visit of the same vertex = the lobe->inner transition
        # which is the end of the lobe that ends at the same point: find index j != ui with C[j] ~ C[ui]
        j = min((jj for jj in range(n) if jj != ui and math.hypot(C[jj][0] - C[ui][0], C[jj][1] - C[ui][1]) < 1e-6),
                key=lambda jj: abs(jj - ui))
        To = tan(j)
        No = (-To[1], To[0])
        half = band / 2 + margin
        def cleared(k):
            tk = tan(k)
            nk = (-tk[1], tk[0])
            c1 = (C[k][0] + nk[0] * band / 2 - C[ui][0]) * No[0] + (C[k][1] + nk[1] * band / 2 - C[ui][1]) * No[1]
            c2 = (C[k][0] - nk[0] * band / 2 - C[ui][0]) * No[0] + (C[k][1] - nk[1] * band / 2 - C[ui][1]) * No[1]
            return abs(c1) > half and abs(c2) > half and (c1 > 0) == (c2 > 0)
        def snap(idx, direction):
            # walk until cleared, then nudge +-4 samples toward a cut edge on a clean 15deg multiple
            for _ in range(200):
                idx = (idx + direction) % n
                if cleared(idx):
                    break
            best, bang = idx, 99
            for k in range(-4, 5):
                cand = (idx + k) % n
                if not cleared(cand):
                    continue
                tx, ty = tan(cand)
                ang = math.degrees(math.atan2(ty, tx)) % 90   # cut edge is perpendicular to the tangent
                off = min(abs(ang - round(ang / 15) * 15), 90 - ang)
                if off < bang:
                    best, bang = cand, off
            return best
        aa = snap(ui, -1)
        bb = snap(ui, +1)
        k = (aa + 1) % n
        while k != bb:
            removed[k] = True
            k = (k + 1) % n
    # runs -> band polygons (convert to screen coords: y down)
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
    def refine(k, outward):
        """Move a cut end outward (into the removed region) until the cut edge sits on a clean 15deg angle."""
        tx, ty = tan(k)
        ang = math.degrees(math.atan2(ty, tx))
        target = round(ang / 15) * 15
        k2 = (k + outward) % n
        tx2, ty2 = tan(k2)
        ang2 = math.degrees(math.atan2(ty2, tx2))
        # unwrap
        while ang2 - ang > 180: ang2 -= 360
        while ang2 - ang < -180: ang2 += 360
        if abs(ang2 - ang) < 1e-6 or not (min(ang, ang2) <= target <= max(ang, ang2)):
            return C[k], (tx, ty)
        t = (target - ang) / (ang2 - ang)
        x = C[k][0] + t * (C[k2][0] - C[k][0])
        y = C[k][1] + t * (C[k2][1] - C[k][1])
        a = math.radians(target)
        return (x, y), (math.cos(a), math.sin(a))
    dstr = ""
    for run in runs:
        left, right = [], []
        for i, k in enumerate(run):
            if i == 0 and removed[(k - 1) % n]:
                (x, y), (tx, ty) = refine(k, -1)
            elif i == len(run) - 1 and removed[(k + 1) % n]:
                (x, y), (tx, ty) = refine(k, +1)
            else:
                tx, ty = tan(k)
                x, y = C[k]
            nk = (-ty, tx)
            left.append((cx + scale * (x + nk[0] * band / 2), cy - scale * (y + nk[1] * band / 2)))
            right.append((cx + scale * (x - nk[0] * band / 2), cy - scale * (y - nk[1] * band / 2)))
        dstr += "M" + "L".join(f"{f(x)} {f(y)}" for x, y in left + right[::-1]) + "Z"
    xs = [p[0] for p in C]
    ys = [p[1] for p in C]
    print(f"  extent x {min(xs):.2f}..{max(xs):.2f} y {min(ys):.2f}..{max(ys):.2f}  runs {len(runs)}")
    return f'<path id="band" fill="{INK}" d="{dstr}"/>'


save("c-trefoil-v4.svg", trefoil(), "Fenix Harness symbol: interlaced trefoil loop")
save("c-trefoil-v4b.svg", trefoil(c=0.5, a=1.12, band=0.28, inner_bow=0.12), "Fenix Harness symbol: interlaced trefoil loop (rounder)")
