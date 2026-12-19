#!/usr/bin/env python3
"""Lay out the Fenix Harness lockup for a fixed canvas height H and a TARGET total width W.

Same rule as the website: FENIX on the left (height-bound), right column of width C where the HARNESS pill
spans C exactly and AI-NATIVE SDLC spans C exactly via letter tracking (natural width must be <= C).
Unknowns: FENIX width fw (<= height-bound max), column width C. Given W, we pick the FENIX/column split
that keeps FENIX as large as the height allows and gives the remainder to the column; then the HARNESS cap
is solved from C (pill width = cap*H_W/100 + 2*pad_x), and the tag cap is solved so that its natural width
(with tracking 0) equals C*0.93 (a little slack, then tracking fills to C).
"""
import json
import os
import re
import subprocess
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
BRIEF = os.path.join(TOOLS, "..", "brief")  # design/logo/brief
H_W = 765.3          # HARNESS outline width at cap 100 (wm-c2-caps.svg)
F_VB = (286.0, 70.0)  # fenix-display.svg
PILL_RX_PER_K = 3.0 / 8.2
PAD_X_PER_K = 3.6 / 8.2
PAD_Y_PER_K = 3.0 / 8.2
GAP_PER_K = 6.0 / 8.2
LINE_GAP_PER_K = 3.0 / 8.2
TAG_CAP_PER_K = 4.9 / 8.2




def fenix_paths():
    s = open(os.path.join(TOOLS, "..", "round3-final", "fenix-display.svg"), encoding="utf-8").read()
    return re.findall(r'<path[^>]*\sd="([^"]+)"', s)


def harness_paths():
    s = open(os.path.join(TOOLS, "..", "concepts", "wm-c2-caps.svg"), encoding="utf-8").read()
    return re.findall(r'<path[^>]*\sd="([^"]+)"', s)


def tag_outline(cap, track, out):
    """Emit the tagline at cap 100 (caller scales by cap/100 like the other glyphs); tracking in canvas units."""
    subprocess.run([sys.executable, os.path.join(TOOLS, "wordmark.py"), "AI-NATIVE SDLC", out, "--font",
                    os.path.join(BRIEF, "IBMPlexMono-regular-500.woff2"), "--cap", "100",
                    "--tracking", f"{track * 100 / cap:.4f}"], check=True, stdout=subprocess.DEVNULL)
    s = open(out, encoding="utf-8").read()
    vb = [float(v) for v in re.search(r'viewBox="([-\d. ]+)"', s).group(1).split()]
    return vb[2] * cap / 100, re.findall(r'<path[^>]*\sd="([^"]+)"', s)


def build(H, W, out_json, tag_out):
    f_paths, h_paths = fenix_paths(), harness_paths()
    # FENIX: cap height ~ H*0.58 (same ratio as the 24 version: 70*0.172=12.04 of 24 => 0.50); keep 0.50
    f_h = 0.50 * H
    s_f = f_h / F_VB[1]
    f_w = F_VB[0] * s_f
    # column: remainder minus gap (gap scales with cap; iterate twice)
    C = W - f_w - 6.0
    for _ in range(3):
        cap = C / (H_W / 100 + 2 * PAD_X_PER_K)   # pill width = C  (pad_x = PAD_X_PER_K*cap)
        gap = GAP_PER_K * cap
        C = W - f_w - gap - 1.0 * cap / 8.2
    k = cap / 8.2
    pad_x, pad_y = PAD_X_PER_K * cap, PAD_Y_PER_K * cap
    tag_cap = TAG_CAP_PER_K * cap
    nat, _ = tag_outline(tag_cap, 0, "/tmp/tag-nat.svg")
    track = max(0.0, (C - nat) / 12.0)
    tw, t_paths = tag_outline(tag_cap, track, tag_out)
    cy = H / 2
    col_x = f_w + gap
    block_h = (cap + 2 * pad_y) + LINE_GAP_PER_K * cap + tag_cap
    top = cy - block_h / 2
    tag_base = top + (cap + 2 * pad_y) + LINE_GAP_PER_K * cap + tag_cap
    data = {"width": round(W, 2), "height": H,
            "fenix": {"x": 0.0, "y": round(cy - f_h / 2, 3), "scale": round(s_f, 6), "paths": f_paths},
            "pill": {"x": round(col_x, 3), "y": round(top, 3), "w": round(C, 3), "h": round(cap + 2 * pad_y, 3), "rx": round(PILL_RX_PER_K * cap, 3)},
            "harness": {"x": round(col_x + pad_x, 3), "y": round(top + pad_y + cap, 3), "scale": round(cap / 100, 6), "paths": h_paths},
            "tagline": {"x": round(col_x, 3), "y": round(tag_base, 3), "scale": round(tag_cap / 100, 6), "paths": t_paths},
            "_meta": {"fenix_w": round(f_w, 2), "col_w": round(C, 2), "harness_cap": round(cap, 2), "tag_cap": round(tag_cap, 2), "tag_track": round(track, 2)}}
    json.dump(data, open(out_json, "w"), indent=1)
    return data


if __name__ == "__main__":
    H = float(sys.argv[1]); W = float(sys.argv[2])
    d = build(H, W, sys.argv[3], sys.argv[4])
    print(json.dumps(d["_meta"]), "| block height", round(d["pill"]["h"] + 3.0 / 8.2 * d["_meta"]["harness_cap"] + d["_meta"]["tag_cap"], 2))
