#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_carousel.py · 首页「02 · 机制」区块 · Fenix SDLC 闭环轮播（原型生成器）

基座：specs/website-home-primary-pages/prototype/index.html（UI 真相源，BMAD paper/ink/blue token）
输出：.fenix/prototypes/home-sdlc-loop-carousel/index.html
      = 基座 + 注入 .sdlc 轮播（CSS / HTML / 内联 SVG 架构图 / zh-en i18n / JS）+ 仿样横幅
用法：python3 generator/build_carousel.py

轮播 6 页（PPT 16:9 演示页）：00 总图（参考帮助文档图-1）+ 步骤 01–05 子图
（意图→需求文档 / 需求→详细设计 / 设计→代码实现 / 实现→验证报告 / 报告→工业产品）。
架构图全部由代码绘制：hero 右侧动态图同款语法（细黑线、方形节点、mono 题注、
蓝色打回虚线、animateMotion 沿主流程运动的点）。
"""
import html as H
import json
import math
import pathlib
import re

HERE = pathlib.Path(__file__).resolve()
ROOT = HERE.parents[4]
BASE = ROOT / "specs/website-home-primary-pages/prototype/index.html"
OUT_DIR = ROOT / ".fenix/prototypes/home-sdlc-fix-loop"
OUT = OUT_DIR / "index.html"

# ------------------------------------------------------------------ i18n registry
I18N = {"zh": {}, "en": {}}


def L(zh, en):
    return {"zh": zh, "en": en}


def reg(key, bi):
    if key in I18N["zh"] and I18N["zh"][key] != bi["zh"]:
        raise SystemExit(f"i18n key collision: {key!r} -> {I18N['zh'][key]!r} vs {bi['zh']!r}")
    I18N["zh"][key] = bi["zh"]
    I18N["en"][key] = bi["en"]
    return key


def T(key, bi, x, y, cls="s", anchor=None, extra=""):
    """SVG <text> with data-i18n (textContent swap)."""
    reg(key, bi)
    a = [f'data-i18n="{key}"', f'x="{x}"', f'y="{y}"']
    if cls:
        a.append(f'class="{cls}"')
    if anchor:
        a.append(f'text-anchor="{anchor}"')
    if extra:
        a.append(extra)
    return f'<text {" ".join(a)}>{H.escape(bi["zh"])}</text>'


def E(tag, key, bi, cls="", attrs="", as_html=False):
    """HTML element with data-i18n / data-i18n-html."""
    reg(key, bi)
    a = [f'data-i18n{"-html" if as_html else ""}="{key}"']
    if cls:
        a.append(f'class="{cls}"')
    if attrs:
        a.append(attrs)
    body = bi["zh"] if as_html else H.escape(bi["zh"])
    return f'<{tag} {" ".join(a)}>{body}</{tag}>'


# ------------------------------------------------------------------ svg helpers
def head(x, y, angle, cls=""):
    # 10px long, 8px wide; tip at the anchor point (x,y), base 10px back along the shaft
    return (f'<path class="ah {cls}" d="M-10,-4 L0,0 L-10,4 Z" '
            f'transform="translate({x},{y}) rotate({angle})"/>')


def _short(x1, y1, x2, y2, b=10):
    """Pull the endpoint back along the segment by b (= head length, 10px by default):
    the tip stays at (x2,y2) on the box border, the shaft stops at the head's base, so
    nothing is drawn inside the box."""
    d = math.hypot(x2 - x1, y2 - y1) or 1
    return x2 - (x2 - x1) / d * b, y2 - (y2 - y1) / d * b


def arrow(x1, y1, x2, y2, cls="e", hcls=None):
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    ex, ey = _short(x1, y1, x2, y2)
    if hcls is None:
        hcls = "hot" if "hot" in cls else ("fb" if "fb" in cls else "ink")
    return f'<path class="{cls}" d="M{x1},{y1} L{ex:.1f},{ey:.1f}"/>' + head(x2, y2, ang, hcls)


def poly(pts, cls="e", hcls=None, head_on=True):
    (xa, ya), (xb, yb) = pts[-2], pts[-1]
    ang = math.degrees(math.atan2(yb - ya, xb - xa))
    if head_on:
        ex, ey = _short(xa, ya, xb, yb)
    else:
        ex, ey = xb, yb
    d = "M" + " L".join(f"{x},{y}" for x, y in pts[:-1]) + f" L{ex:.1f},{ey:.1f}"
    if not head_on:
        return f'<path class="{cls}" d="{d}"/>'
    if hcls is None:
        hcls = "hot" if "hot" in cls else ("fb" if "fb" in cls else "ink")
    return f'<path class="{cls}" d="{d}"/>' + head(xb, yb, ang, hcls)


class SVG:
    """Accumulates an inline SVG in hero-diagram grammar."""

    def __init__(self, vb_w, vb_h, label_key, label, nd_step=1.1, vb_y=0):
        self.w, self.h, self.vb_y = vb_w, vb_h, vb_y
        self.parts = []
        self.nd = 0
        self.nd_step = nd_step
        self.label = reg(label_key, label)

    def add(self, s):
        self.parts.append(s)
        return self

    def text(self, key, bi, x, y, cls="s", anchor=None, extra=""):
        return self.add(T(key, bi, x, y, cls, anchor, extra))

    def rect(self, x, y, w, h, cls="node", rx=2, extra=""):
        return self.add(f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" {extra}/>')

    def kicker(self, key, bi, x, y, anchor=None):
        return self.text(key, bi, x, y, "k", anchor)

    def marker(self, x, y, size=8):
        """hero-style phase square (pulses in sequence)."""
        self.add(f'<rect class="pn" x="{x}" y="{y}" width="{size}" height="{size}" style="--nd:{self.nd * self.nd_step:.1f}s"/>')
        self.nd += 1

    def node(self, kp, x, y, w, h, title, subs=(), cls="node", marker=True):
        """Card node: title (sans 600) + mono sub lines. subs: [(bi, cls?), ...]"""
        self.rect(x, y, w, h, cls)
        dark = "dark" in cls
        if marker and not dark:
            self.marker(x + 9, y + 9)
        n = len(subs)
        top = y + (h - (16 + n * 14)) / 2 + 12
        self.text(kp + ".t", title, x + w / 2, top, "n w" if dark else "n", "middle")
        for i, s in enumerate(subs):
            sbi, scls = (s, "") if isinstance(s, dict) else s
            base = "m w" if dark else "s"
            self.text(f"{kp}.s{i}", sbi, x + w / 2, top + 14 * (i + 1), (scls or base), "middle")

    def chip(self, kp, bi, x, y, w, h, cls="node paper", tcls="s"):
        self.rect(x, y, w, h, cls)
        self.text(kp, bi, x + w / 2, y + h / 2 + 3.5, tcls, "middle")

    def panel(self, x, y, w, h, cls="node paper"):
        return self.rect(x, y, w, h, cls)

    def box(self, kp, bi, x, y, w, h, nd=None):
        """artifact box above a node; glow class = sequential blue highlight."""
        cls = "ab glow" if nd is not None else "ab"
        style = f' style="--nd:{nd:.1f}s"' if nd is not None else ""
        self.add(f'<g class="{cls}"{style}><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2"/>'
                 + T(kp, bi, x + w / 2, y + h / 2 + 3.5, "", "middle") + '</g>')

    def stchip(self, kp, bi, x, y, w, h=22, nd=None, term=False):
        """state chip in the .sdlc-state idiom; term = pushed (dark)."""
        cls = "st glow" + (" term" if term else "")
        style = f' style="--nd:{nd:.1f}s"' if nd is not None else ""
        self.add(f'<g class="{cls}"{style}><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2"/>'
                 + T(kp, bi, x + w / 2, y + h / 2 + 3.5, "", "middle") + '</g>')

    def mono_lines(self, kp, x, y, lines, step=19, cls="m"):
        """lines: [(bi, cls?), ...]; empty bi renders nothing (spacer)."""
        for i, ln in enumerate(lines):
            if not ln:
                continue
            if isinstance(ln, dict):
                sbi, scls = ln, cls
            elif isinstance(ln, tuple):
                sbi, scls = ln
            else:
                sbi, scls = ln, cls or "m"
            self.text(f"{kp}.l{i}", sbi, x, y + step * i, scls)

    def dot(self, path, dur=6.0, key_points=None, key_times=None):
        """hero-style travelling dot; begin=indefinite, JS starts it per active slide.
        key_points/key_times: optional SMIL pacing (e.g. dwell on the last node)."""
        kp = f' calcMode="linear" keyPoints="{key_points}" keyTimes="{key_times}"' if key_points else ""
        self.add(f'<circle class="dot" r="3.4"><animateMotion begin="indefinite" dur="{dur}s"{kp} '
                 f'repeatCount="indefinite" path="{path}"/></circle>')

    def render(self, extra=""):
        return (f'<svg class="sdlc-svg" viewBox="0 {self.vb_y} {self.w} {self.h}" role="img" '
                f'aria-labelledby="{self.label}-t" preserveAspectRatio="xMidYMid meet" {extra}>'
                f'<title id="{self.label}-t" data-i18n="{self.label}">{H.escape(I18N["zh"][self.label])}</title>'
                + "".join(self.parts) + "</svg>")


R2, R2H = 138, 204   # step slides: row-2 top / height; content spans y≈4..342
VB_W, VB_H, VB_Y = 800, 350, -2   # symmetric top/bottom margins (≈6px each)


# ================================================================== 00 OVERVIEW
def svg_overview():
    # one 8.4s cycle: the dot reaches node i at i*1.2s; node pulse, artifact-box glow and
    # state-chip glow all share --cyc / --nd so they fire in sync.
    CYC, STEP = 8.4, 1.2
    s = SVG(1136, 466, "sdlc.o.aria", L("Fenix 闭环五步总图", "Overview of the Fenix five-step loop"), nd_step=STEP, vb_y=-4)
    s.kicker("sdlc.o.k1", L("FENIX 闭环五步 · FIVE-STEP LOOP", "FENIX LOOP · FIVE STEPS"), 0, 12)
    s.kicker("sdlc.o.k2", L("INTENT → ARTIFACT", "INTENT → ARTIFACT"), 1136, 12, "end")
    s.dot("M79,148 H1049", CYC, key_points="0;0.2;0.4;0.6;0.8;1;1", key_times="0;0.143;0.286;0.429;0.571;0.714;1")
    xs = [0, 194, 388, 582, 776, 970]
    W, Y, Hh = 158, 112, 72
    # artifact boxes: box 0 is the input (arrow down into 需求); the rest are products (arrow up from the node)
    boxes = [L("一句想法", "An idea"), L("一份 SPEC", "A SPEC"), L("一个 worktree", "A worktree"),
             L("一份报告", "A report"), L("一个软件制品", "A software artifact"), L("知识文档", "Knowledge docs")]
    for i, b in enumerate(boxes):
        cx = xs[i] + W / 2
        s.box(f"sdlc.o.e{i}", b, cx - 64, 34, 128, 26, nd=(i * STEP if i >= 1 else None))
        if i == 0:
            s.add(arrow(cx, 60, cx, Y, "e hot"))
        else:
            s.add(arrow(cx, Y, cx, 60, "e ink"))
    nodes = [
        ("sdlc.o.n0", L("需求", "Specify"), [L("说清楚要做什么", "what to build")], "node agent"),
        ("sdlc.o.n1", L("设计", "Design"), [L("写 SPEC 与计划", "SPEC & plan")], "node agent"),
        ("sdlc.o.n2", L("实现", "Implement"), [L("在 worktree 改代码", "code in a worktree")], "node agent"),
        ("sdlc.o.n3", L("测试", "Test"), [L("跑场景收证据", "scenarios + evidence")], "node agent"),
        ("sdlc.o.n4", L("验收", "Accept"), [L("门禁裁决 · 出软件制品", "verdict · artifact")], "node dash"),
        ("sdlc.o.n5", L("推送", "Push"), [L("合并入主干", "merge into main")], "node dark"),
    ]
    for i, (kp, t, subs, cls) in enumerate(nodes):
        s.node(kp, xs[i], Y, W, Hh, t, subs, cls, marker=(i < 5))
        if i < 5:
            s.add(arrow(xs[i] + W, 148, xs[i + 1], 148, "e ink"))
    # artifact band
    s.rect(0, 214, 1136, 98, "node paper")
    s.kicker("sdlc.o.band", L("产物 · ARTIFACTS", "ARTIFACTS"), 16, 236)
    arts = [L("proposal / design / tasks", "proposal / design / tasks"), L("实现分支", "implementation branch"),
            L("验证报告", "verification report"), L("软件制品", "software artifact"), L("知识文档", "knowledge docs")]
    for i, a in enumerate(arts):
        s.chip(f"sdlc.o.a{i}", a, 16 + i * 224, 254, 200, 36, tcls="m")
    # state axis: six dashed phase frames (label on top, chips below) on one row,
    # sized by content, with equal-length connectors between frames.
    groups = [([("drafted", "drafted")], "需求", "Specify"), ([("reviewing", "reviewing"), ("ready", "ready")], "设计", "Design"),
              ([("implementing", "implementing"), ("implemented", "implemented")], "实现", "Implement"),
              ([("testing", "testing"), ("verified", "verified")], "测试", "Test"),
              ([("done", "done")], "验收", "Accept"), ([("pushed", "pushed")], "推送", "Push")]
    FY, FH, SY, SH = 350, 64, 378, 26
    cw = lambda t: len(t) * 6.6 + 20          # chip width at 11px mono
    frames = []
    for chips, zh, en in groups:
        ws = [cw(t) for t, _ in chips]
        frames.append((chips, zh, en, ws))
    AL = 30                                   # one arrow length for the whole axis
    inner_w = lambda ws: sum(ws) + AL * (len(ws) - 1)      # chips + in-frame arrows
    pad = lambda ws: 14 if len(ws) > 1 else 11             # frame side padding (single chips get a bit less)
    fws = [inner_w(ws) + 2 * pad(ws) for _, _, _, ws in frames]
    gap = (1136 - 32 - sum(fws)) / (len(frames) - 1)
    assert gap > AL + 8, gap
    x = 16
    edges = []
    for g, ((chips, zh, en, ws), fw) in enumerate(zip(frames, fws)):
        cx = x + fw / 2
        pd = pad(ws)
        inner = []
        xx = x + pd
        for k, ((t, ten), w) in enumerate(zip(chips, ws)):
            end = " end" if t == "pushed" else ""
            inner.append(f'<g class="st glow{end}" style="--nd:{g * STEP:.1f}s"><rect x="{xx:.1f}" y="{SY}" width="{w:.1f}" height="{SH}" rx="2"/>'
                         + T(f"sdlc.o.st{g}{k}", L(t, ten), xx + w / 2, SY + SH / 2 + 4, "", "middle") + '</g>')
            if k < len(ws) - 1:
                inner.append(arrow(xx + w + 3, SY + SH / 2, xx + w + AL - 3, SY + SH / 2, "e", hcls=""))
            xx += w + AL
        s.add(f'<g class="stg glow" style="--nd:{g * STEP:.1f}s"><rect x="{x:.1f}" y="{FY}" width="{fw:.1f}" height="{FH}" rx="2"/>'
              + T(f"sdlc.o.g{g}", L(zh, en), cx, FY + 19, "", "middle") + "".join(inner) + '</g>')
        edges.append((x, x + fw))
        x += fw + gap
    # between frames: centred arrows of the same length AL inside the gap
    for g in range(len(frames) - 1):
        gx0 = edges[g][1] + (gap - AL) / 2
        s.add(arrow(gx0, SY + SH / 2, gx0 + AL, SY + SH / 2, "e", hcls=""))
    # two send-back arcs under the axis (hero-style dashed blue): reviewing ✗ → drafted, testing ✗ → implementing
    BY = FY + FH + 30                                  # both arcs share this baseline (the former taller one)
    cx_of = lambda g: edges[g][0] + (edges[g][1] - edges[g][0]) / 2
    s.add(poly([(cx_of(1), FY + FH), (cx_of(1), BY), (cx_of(0), BY), (cx_of(0), FY + FH)], "e fb"))
    s.text("sdlc.o.rb1", L("评审否决，打回草稿", "review rejected → back to draft"), (cx_of(0) + cx_of(1)) / 2, BY + 13, "s b", "middle")
    s.add(poly([(cx_of(3), FY + FH), (cx_of(3), BY), (cx_of(2), BY), (cx_of(2), FY + FH)], "e fb"))
    s.text("sdlc.o.rb2", L("测试发现缺陷，打回修改", "test finds a defect → send back"), (cx_of(2) + cx_of(3)) / 2, BY + 13, "s b", "middle")
    return s.render(extra='style="--cyc:8.4s"')

# ================================================================== STEP 01
def svg_s1():
    s = SVG(VB_W, VB_H, "sdlc.s1.aria", L("步骤 01 子图：一句意图经 /fenix-new 与 planner-plan 澄清，沉淀为 SPEC 三件套", "Step 1: an intent becomes a SPEC via /fenix-new and planner-plan"))
    s.kicker("sdlc.s1.k", L("INTENT → SPEC · /fenix-new", "INTENT → SPEC · /fenix-new"), 0, 12)
    s.dot("M75,66 H635", 5)
    for key, bi, x in [("k1", L("INPUT", "INPUT"), 75), ("k2", L("AGENT", "AGENT"), 310), ("k3", L("OUTPUT", "OUTPUT"), 635)]:
        s.kicker(f"sdlc.s1.{key}", bi, x, 26, "middle")
    s.node("sdlc.s1.n1", 0, 30, 150, 72, L("一句想法", "An idea"), [L("用户意图 · 自然语言", "plain-language intent")])
    s.add(arrow(150, 66, 210, 66, "e ink"))
    s.node("sdlc.s1.n2", 210, 30, 200, 72, L("planner-plan", "planner-plan"),
           [L("追问 · 边界 · 验收口径", "asks: scope, edges, acceptance")], "node agent")
    s.add(arrow(410, 66, 470, 66, "e ink"))
    s.node("sdlc.s1.n3", 470, 30, 330, 72, L("SPEC 三件套", "SPEC, three files"),
           [L("proposal.md · design.md · tasks.md", "proposal.md · design.md · tasks.md"), L("spec/changes/<name>/", "spec/changes/<name>/")])
    s.add(arrow(310, 102, 310, R2, "e"))
    s.add(arrow(635, 102, 635, R2, "e"))
    # mini terminal (site .term grammar)
    s.rect(0, R2, 380, R2H, "term")
    s.add(f'<path class="e darkline" d="M0,{R2+22} H380"/>')
    s.add(f'<circle cx="12" cy="{R2+11}" r="3" fill="#404854"/><circle cx="22" cy="{R2+11}" r="3" fill="#404854"/><circle cx="32" cy="{R2+11}" r="3" fill="#404854"/>')
    s.text("sdlc.s1.tb", L("FENIX · /FENIX-NEW · 澄清对话", "FENIX · /FENIX-NEW · clarification"), 44, R2 + 15, "m d")
    s.mono_lines("sdlc.s1.t", 14, R2 + 48, [
        (L("$ /fenix-new 给书签墙加按标签筛选", "$ /fenix-new add tag filter to the bookmark wall"), "m w"),
        (L("> Q1 标签筛选是单选还是多选？   用户：单选", "> Q1 single or multi tag?   user: single"), "m d"),
        (L("> Q2 没有结果时怎么展示？       用户：空态", "> Q2 empty result?          user: empty state"), "m d"),
        (L("✓ SPEC 已生成 · proposal / design / tasks", "✓ SPEC written · proposal / design / tasks"), "m g"),
        (L("✓ 建议执行模式 full · 14 tasks · 6 验收场景", "✓ suggests mode full · 14 tasks · 6 scenarios"), "m g"),
        (L("STATE  drafted → reviewing", "STATE  drafted → reviewing"), "m b"),
    ], step=20)
    s.panel(410, R2, 390, R2H)
    s.kicker("sdlc.s1.pk", L("产物 · ARTIFACTS", "ARTIFACTS"), 426, R2 + 24)
    s.mono_lines("sdlc.s1.f", 426, R2 + 46, [
        L("spec/changes/bookmark-tag-filter/", "spec/changes/bookmark-tag-filter/"),
        L("├─ proposal.md    为什么做 · 验收口径", "├─ proposal.md    why · acceptance"),
        L("├─ design.md      怎么做 · 接口 · 数据", "├─ design.md      how · API · data"),
        L("├─ specs/         验收场景与断言", "├─ specs/         scenarios & assertions"),
        L("└─ tasks.md       分步任务清单", "└─ tasks.md       step-by-step tasks"),
        L(".fenix/STATE.md  drafted → reviewing", ".fenix/STATE.md  drafted → reviewing"),
    ], step=20)
    return s.render()

# ================================================================== STEP 02
def svg_s2():
    s = SVG(VB_W, VB_H, "sdlc.s2.aria", L("步骤 02 子图：SPEC 经设计落成 design.md 与 verify.yaml，spec-review 评审后晋升 ready", "Step 2: SPEC becomes design.md and verify.yaml; spec-review approves it to ready"))
    s.kicker("sdlc.s2.k", L("SPEC → DESIGN · spec-review", "SPEC → DESIGN · spec-review"), 0, 12)
    s.dot(f"M85,66 H585 V{R2+16}", 6)
    for key, bi, x in [("k1", L("INPUT", "INPUT"), 85), ("k2", L("DESIGN", "DESIGN"), 340), ("k3", L("AGENT", "AGENT"), 655)]:
        s.kicker(f"sdlc.s2.{key}", bi, x, 26, "middle")
    s.node("sdlc.s2.n1", 0, 30, 170, 72, L("SPEC 三件套", "SPEC, three files"), [L("drafted · 待评审", "drafted · awaiting review")])
    s.add(arrow(170, 66, 230, 66, "e ink"))
    s.node("sdlc.s2.n2", 230, 30, 220, 72, L("design.md", "design.md"),
           [L("接口契约 · 数据模型", "API contracts · data model"), L("验收场景 verify.yaml", "scenarios in verify.yaml")])
    s.add(arrow(450, 66, 510, 66, "e ink"))
    s.node("sdlc.s2.n3", 510, 30, 290, 72, L("spec-review", "spec-review"),
           [L("独立评审 · 只读 · 单轮", "independent · read-only · one pass")], "node agent")
    s.add(arrow(585, 102, 585, R2, "e"))
    s.text("sdlc.s2.v1", L("approved / repaired", "approved / repaired"), 585, 120, "s g", "middle")
    s.add(arrow(725, 102, 725, R2, "e"))
    s.text("sdlc.s2.v2", L("rejected", "rejected"), 725, 120, "s r", "middle")
    s.chip("sdlc.s2.c1", L("ready · 就绪", "ready · queued"), 521, R2, 128, 32, "node ok", "s")
    s.chip("sdlc.s2.c2", L("blocked · 等人工", "blocked · needs you"), 661, R2, 128, 32, "node sig", "s")
    s.text("sdlc.s2.n1t", L("晋升后进入 PM Engine 调度池", "queued for the PM Engine"), 521, R2 + 62, "s")
    s.text("sdlc.s2.n2t", L("gates.promote_mode = manual 时", "when gates.promote_mode = manual"), 521, R2 + 82, "s")
    s.text("sdlc.s2.n3t", L("由你在 Dashboard 点「晋升 ready」", "you click “Promote to ready” in the Dashboard"), 521, R2 + 102, "s")
    s.add(arrow(340, 102, 340, R2, "e"))
    s.panel(0, R2, 470, R2H)
    s.kicker("sdlc.s2.pk", L("设计产物 · DESIGN OUTPUTS", "DESIGN OUTPUTS"), 16, R2 + 24)
    s.mono_lines("sdlc.s2.d", 16, R2 + 46, [
        L("design.md", "design.md"),
        L("├─ 架构决策与取舍", "├─ decisions & trade-offs"),
        L("├─ 接口契约 API / 事件", "├─ API / event contracts"),
        L("├─ 数据模型与迁移", "├─ data model & migration"),
        L("└─ 非功能目标", "└─ non-functional goals"),
        L("verify.yaml · 场景 web / api / cli", "verify.yaml · web / api / cli"),
    ], step=20)
    s.add(f'<path class="e" d="M262,{R2+36} V{R2+R2H-16}"/>')
    s.text("sdlc.s2.pq", L("涉及界面？先出原型", "UI involved? prototype first"), 278, R2 + 46, "s b")
    s.chip("sdlc.s2.pr1", L("fenix-prototype 原型", "fenix-prototype"), 278, R2 + 58, 176, 26)
    s.add(arrow(366, R2 + 84, 366, R2 + 98, "e"))
    s.chip("sdlc.s2.pr2", L("浏览器批注 · 迭代", "annotate · iterate"), 278, R2 + 98, 176, 26)
    s.add(arrow(366, R2 + 124, 366, R2 + 138, "e"))
    s.chip("sdlc.s2.pr3", L("认可 → 回填 SPEC", "approved → back into SPEC"), 278, R2 + 138, 176, 26, "node", "s")
    s.text("sdlc.s2.pn", L("原型入库 = UI 真相源", "prototype = UI truth"), 278, R2 + R2H - 14, "s")
    return s.render()

# ================================================================== STEP 03
def svg_s3():
    s = SVG(VB_W, VB_H, "sdlc.s3.aria", L("步骤 03 子图：ready 的 SPEC 被 PM Engine 派发到独立 worktree，implementer 逐任务实现并合并回主干", "Step 3: a ready SPEC is dispatched into an isolated worktree; the implementer lands tasks and merges back"))
    s.kicker("sdlc.s3.k", L("DESIGN → CODE · implementer · worktree", "DESIGN → CODE · implementer · worktree"), 0, 12)
    s.dot("M65,66 H625", 5)
    for key, bi, x in [("k1", L("STATE", "STATE"), 65), ("k2", L("ISOLATION", "ISOLATION"), 290), ("k3", L("AGENT", "AGENT"), 625)]:
        s.kicker(f"sdlc.s3.{key}", bi, x, 26, "middle")
    s.node("sdlc.s3.n1", 0, 30, 130, 72, L("ready", "ready"), [L("就绪 · 调度池", "queued for dispatch")])
    s.add(arrow(130, 66, 200, 66, "e ink"))
    s.text("sdlc.s3.a1", L("调度派发", "dispatch"), 165, 58, "s", "middle")
    s.node("sdlc.s3.n2", 200, 30, 180, 72, L("git worktree", "git worktree"),
           [L("spec/<name> · 独立工作区", "spec/<name> · isolated")])
    s.add(arrow(380, 66, 450, 66, "e ink"))
    s.node("sdlc.s3.n3", 450, 30, 350, 72, L("implementer", "implementer"),
           [L("逐任务实现 · 逐项勾选 tasks.md", "lands tasks · ticks tasks.md"), L("commit → merge-back 主干", "commit → merge-back to main")], "node agent")
    s.add(arrow(290, 102, 290, R2, "e"))
    s.add(arrow(625, 102, 625, R2, "e"))
    s.panel(0, R2, 380, R2H, "node")
    s.kicker("sdlc.s3.pk", L("WORKTREE 隔离 · 并行 SPEC 互不污染", "WORKTREE ISOLATION · parallel SPECs never touch"), 12, R2 + 24)
    main_y = R2 + R2H - 26
    s.add(f'<path class="e ink thick" d="M16,{main_y} H364"/>')
    s.text("sdlc.s3.main", L("main · 主干", "main"), 364, main_y + 18, "s", "end")
    lanes = [("a", 40, 130, main_y - 100, L("spec-a", "spec-a")), ("b", 150, 250, main_y - 70, L("spec-b", "spec-b")), ("c", 270, 350, main_y - 40, L("spec-c", "spec-c"))]
    for i, (_, x0, x1, y, lab) in enumerate(lanes):
        s.add(poly([(x0, main_y), (x0, y), (x1, y), (x1, main_y)], "e", head_on=False))
        s.marker(x0 - 4, y - 4)
        s.text(f"sdlc.s3.l{i}", lab, x0 + 10, y - 8, "s")
        s.text(f"sdlc.s3.m{i}", L("merge-back", "merge-back"), x1 - 8, main_y - 8, "s", "end")
    s.panel(410, R2, 390, R2H)
    s.text("sdlc.s3.tk", L("tasks.md · 进度 11 / 14", "tasks.md · progress 11 / 14"), 426, R2 + 24, "m")
    s.rect(426, R2 + 32, 358, 4, "bar")
    s.rect(426, R2 + 32, 281, 4, "bar fill")
    s.mono_lines("sdlc.s3.t", 426, R2 + 56, [
        (L("[x] 1.1 数据模型 Bookmark.tag", "[x] 1.1 data model Bookmark.tag"), "m"),
        (L("[x] 1.2 GET /api/bookmarks?tag=", "[x] 1.2 GET /api/bookmarks?tag="), "m"),
        (L("[x] 1.3 前端标签 chips 与筛选", "[x] 1.3 tag chips & filter UI"), "m"),
        (L("[ ] 1.4 空态与错误态", "[ ] 1.4 empty & error states"), "m"),
        (L("[ ] 1.5 回归场景补进 verify.yaml", "[ ] 1.5 add regression scenarios"), "m"),
        (L("→ commit  feat(bookmark): tag filter", "→ commit  feat(bookmark): tag filter"), "m lb"),
    ], step=20)
    return s.render()

# ================================================================== STEP 04
def svg_s4():
    s = SVG(VB_W, VB_H, "sdlc.s4.aria", L("步骤 04 子图：verifier 启动实例执行 web/api/cli 场景产出验证报告，planner-judge 门禁裁决，通过 verified、缺陷打回", "Step 4: the verifier runs web/api/cli scenarios into a report; planner-judge gates it: verified, or bug-found and sent back"))
    s.kicker("sdlc.s4.k", L("CODE → VERIFY · verifier · planner-judge", "CODE → VERIFY · verifier · planner-judge"), 0, 12)
    s.dot(f"M65,66 H620 V{R2+2}", 6)
    for key, bi, x in [("k1", L("STATE", "STATE"), 65), ("k2", L("AGENT", "AGENT"), 300), ("k3", L("OUTPUT", "OUTPUT"), 620)]:
        s.kicker(f"sdlc.s4.{key}", bi, x, 26, "middle")
    s.node("sdlc.s4.n1", 0, 30, 130, 72, L("implemented", "implemented"), [L("已实现 · 启动验证", "built · verify next")])
    s.add(arrow(130, 66, 200, 66, "e ink"))
    s.text("sdlc.s4.a1", L("启动实例", "boot"), 165, 58, "s", "middle")
    s.node("sdlc.s4.n2", 200, 30, 200, 72, L("verifier", "verifier"),
           [L("web · api · cli 场景逐条执行", "web · api · cli scenarios"), L("证据落盘 · BASE_URL", "evidence saved · BASE_URL")], "node agent")
    s.add(arrow(400, 66, 440, 66, "e ink"))
    s.node("sdlc.s4.n3", 440, 30, 360, 72, L("验证报告", "verification report"),
           [L("场景结果 · 截图 · 日志", "scenario results · shots · logs"), L("report.md + evidence/", "report.md + evidence/")])
    s.add(arrow(620, 102, 620, R2, "e"))
    # gate panel
    s.panel(0, R2, 380, R2H, "node")
    s.kicker("sdlc.s4.gk", L("PLANNER-JUDGE · 零 LLM 门禁", "PLANNER-JUDGE · 0-LLM gate"), 12, R2 + 24)
    gy = R2 + 62
    s.add(arrow(410, gy, 270, gy, "e ink"))
    s.rect(110, R2 + 40, 160, 44, "node agent")
    s.text("sdlc.s4.g.t", L("planner-judge", "planner-judge"), 190, R2 + 59, "n", "middle")
    s.text("sdlc.s4.g.s", L("只认证据 · 二元裁决", "evidence only · binary"), 190, R2 + 74, "s", "middle")
    s.add(poly([(190, R2 + 84), (190, R2 + 100), (110, R2 + 100), (110, R2 + 116)], "e"))
    s.add(poly([(190, R2 + 84), (190, R2 + 100), (290, R2 + 100), (290, R2 + 116)], "e"))
    s.chip("sdlc.s4.c1", L("✓ verified · 门禁通过", "✓ verified · passed"), 40, R2 + 116, 140, 32, "node ok", "s")
    s.chip("sdlc.s4.c2", L("✗ bug-found · 打回修复", "✗ bug-found · back"), 220, R2 + 116, 140, 32, "node sig", "s")
    # feedback to implementing — hero-style dashed blue
    fy = R2 + R2H - 28
    s.add(poly([(290, R2 + 148), (290, fy), (20, fy), (20, 102)], "e fb"))
    s.text("sdlc.s4.fb", L("修复重派 · 计入预算与熔断", "re-dispatch · budget & breaker"), 160, fy - 9, "s b")
    # report preview
    s.panel(410, R2, 390, R2H)
    s.text("sdlc.s4.rp", L("report.md · bookmark-tag-filter", "report.md · bookmark-tag-filter"), 426, R2 + 24, "m")
    s.mono_lines("sdlc.s4.r", 426, R2 + 46, [
        (L("✓ web   列表按标签筛选生效 · s3-page-filtered.png", "✓ web   list filters by tag · s3-page-filtered.png"), "m lg"),
        (L("✓ api   GET /api/bookmarks?tag=x → 200 · 3 items", "✓ api   GET /api/bookmarks?tag=x → 200 · 3 items"), "m lg"),
        (L("✓ cli   重复链接拒绝 · exit 1", "✓ cli   duplicate link rejected · exit 1"), "m lg"),
        (L("✗ api   空标签参数 → 500 · 期望 200", "✗ api   empty tag → 500 · expected 200"), "m lr"),
        None,
        (L("预算 attempts 2 / 5 · 连续失败 1 / 3 · 未熔断", "budget attempts 2 / 5 · streak 1 / 3 · breaker closed"), "m lb"),
    ], step=20)
    return s.render()

# ================================================================== STEP 05
def svg_s5():
    s = SVG(VB_W, VB_H, "sdlc.s6.aria", L("步骤 06 子图：验证通过的 SPEC 经 /fenix-approve 唯一人工门推送入主干并发布为软件制品，验收断言与决策回沉为仓库知识", "Step 6: a done SPEC passes the only human gate /fenix-approve, is pushed and released; assertions and decisions distil into knowledge"))
    s.kicker("sdlc.s6.k", L("VERIFIED → ARTIFACT · /fenix-approve", "VERIFIED → ARTIFACT · /fenix-approve"), 0, 12)
    s.dot(f"M70,66 H620 V{R2+2}", 6)
    for key, bi, x in [("k1", L("STATE", "STATE"), 70), ("k2", L("HUMAN GATE", "HUMAN GATE"), 300), ("k3", L("TERMINAL", "TERMINAL"), 620)]:
        s.kicker(f"sdlc.s6.{key}", bi, x, 26, "middle")
    s.node("sdlc.s6.n1", 0, 30, 140, 72, L("done", "done"), [L("待审批 · 验证全绿", "all green · awaits you")])
    s.add(arrow(140, 66, 200, 66, "e ink"))
    s.text("sdlc.s6.a1", L("审阅改动", "review"), 170, 58, "s", "middle")
    s.node("sdlc.s6.n2", 200, 30, 200, 72, L("/fenix-approve", "/fenix-approve"),
           [L("唯一人工门禁 · 你来拍板", "only human gate · your call")], "node agent")
    s.add(arrow(400, 66, 440, 66, "e ink"))
    s.text("sdlc.s6.a2", L("push", "push"), 420, 58, "s", "middle")
    s.node("sdlc.s6.n3", 440, 30, 360, 72, L("pushed", "pushed"),
           [L("推送远端 · 合并入主干", "pushed to remote · merged into main")], "node dark", marker=False)
    s.add(poly([(470, 102), (470, 118), (190, 118), (190, R2)], "e"))
    s.add(arrow(620, 102, 620, R2, "e"))
    # release chain
    s.panel(0, R2, 380, R2H, "node")
    s.kicker("sdlc.s6.relk", L("发布链路 · RELEASE", "RELEASE"), 12, R2 + 24)
    by = R2 + 38
    s.node("sdlc.s6.b1", 16, by, 96, 56, L("git push", "git push"), [L("远端分支", "remote branch")], marker=False)
    s.node("sdlc.s6.b2", 142, by, 96, 56, L("CI 流水线", "CI pipeline"), [L("你现有的", "yours, as-is")], marker=False)
    s.node("sdlc.s6.b3", 268, by, 96, 56, L("生产发布", "production"), [L("工业产品", "production-ready")], "node dark", marker=False)
    s.add(arrow(112, by + 28, 142, by + 28, "e ink"))
    s.add(arrow(238, by + 28, 268, by + 28, "e ink"))
    s.kicker("sdlc.s6.wk", L("收尾 · WRAP-UP", "WRAP-UP"), 12, R2 + 122)
    s.chip("sdlc.s6.w1", L("archived · /fenix-archive", "archived · /fenix-archive"), 12, R2 + 132, 176, 26)
    s.chip("sdlc.s6.w2", L("reflow 回炉 · 任务未勾选", "reflow · unticked tasks"), 196, R2 + 132, 172, 26)
    s.text("sdlc.s6.w3", L("冻结 / 取消保持 / 告警处置：随时人工介入", "freeze / cancel-hold / alerts: step in any time"), 12, R2 + R2H - 16, "s")
    # knowledge distillation
    s.panel(410, R2, 390, R2H)
    s.kicker("sdlc.s6.dk", L("知识蒸馏 · DISTILL", "DISTILL"), 426, R2 + 24)
    inputs = [L("验收断言", "assertions"), L("架构决策", "decisions"), L("评审意见", "review notes")]
    xs = [426, 548, 670]
    for i, (x, lab) in enumerate(zip(xs, inputs)):
        s.chip(f"sdlc.s6.i{i}", lab, x, R2 + 34, 114, 24)
        s.add(f'<path class="e" d="M{x+57},{R2+58} V{R2+70}"/>')
    s.add(f'<path class="e" d="M483,{R2+70} H727"/>')
    s.add(arrow(605, R2 + 70, 605, R2 + 86, "e ink"))
    s.rect(446, R2 + 86, 320, 40, "node")
    s.text("sdlc.s6.at.t", L("Knowledge Atlas", "Knowledge Atlas"), 606, R2 + 104, "n", "middle")
    s.text("sdlc.s6.at.s", L("仓库知识 · 规则库随迭代增强", "repo knowledge · rules grow per iteration"), 606, R2 + 118, "s", "middle")
    s.add(arrow(606, R2 + 126, 606, R2 + 146, "e"))
    s.text("sdlc.s6.next", L("下一个 SPEC 直接继承 → 越用越懂你的项目", "the next SPEC inherits it → learns your project"), 606, R2 + 166, "s b", "middle")
    return s.render()

# ================================================================== STEP 05 · FIX LOOP (bug-found)
def svg_s5fix():
    R2, R2H = 186, 204   # local: cards sit 48px lower; the taller return arc + caption own the band above them
    s = SVG(VB_W, VB_H + 48, "sdlc.s5.aria", L("步骤 05 子图：门禁判定缺陷后 SPEC 进入 bug-found，派发 fix-<name> 修复分支给 implementer 原地修复，修完回到 implemented 重新验证；修复轮次、fix 族谱深度宽度与实现尝试预算三道护栏防止无限派生，越界转 blocked 交人工",
                                          "Step 5: when the gate finds a defect the SPEC enters bug-found; a fix-<name> branch is dispatched to the implementer for an in-place fix, then the SPEC returns to implemented for re-verification. Three guardrails, the fix-round budget, fix-family depth and width, and the implementation attempt budget, stop endless derivation; breaching them parks the SPEC in blocked for a human"))
    s.kicker("sdlc.s5.k", L("FAIL → FIX · bug-found · fix-<name>", "FAIL → FIX · bug-found · fix-<name>"), 0, 12)
    s.dot("M95,66 H705", 5)
    for key, bi, x in [("k1", L("STATE", "STATE"), 95), ("k2", L("SIGNAL", "SIGNAL"), 400), ("k3", L("AGENT", "AGENT"), 705)]:
        s.kicker(f"sdlc.s5.{key}", bi, x, 26, "middle")
    # main row: testing (gate) → bug-found (signal) → fix branch (agent); the return to implemented is the loop below
    s.node("sdlc.s5.n1", 0, 30, 190, 72, L("testing", "testing"), [L("门禁：fail + 报告完整", "gate: fail + full report")], "node agent")
    s.add(arrow(190, 66, 285, 66, "e ink"))
    s.text("sdlc.s5.a1", L("判缺陷", "defect"), 237, 56, "s", "middle")
    s.node("sdlc.s5.n2", 285, 30, 230, 72, L("bug-found", "bug-found"), [L("发现缺陷 · 进入修复循环", "defect found · fix loop")], "node sig")
    s.add(arrow(515, 66, 610, 66, "e ink"))
    s.text("sdlc.s5.a2", L("派发 fix 分支", "dispatch fix"), 562, 56, "s", "middle")
    s.node("sdlc.s5.n3", 610, 30, 190, 72, L("fix-<name>", "fix-<name>"), [L("implementer 原地修复", "implementer, in place")], "node agent")
    # loop home: fix branch → implemented → testing (hero-style dashed blue), drawn under the row
    # return path: fix branch → implemented → testing; the "implemented" node sits ON the return line,
    # the caption sits under the testing→bug-found gap (clear of the two drop arrows at x=250 / x=550)
    RY = 134                                               # return baseline (arc is now 32px tall)
    s.add(poly([(705, 102), (705, RY), (456, RY)], "e fb", head_on=False))
    s.add(poly([(344, RY), (95, RY), (95, 102)], "e fb"))
    s.chip("sdlc.s5.lc", L("implemented · 重验", "implemented · retest"), 344, RY - 12, 112, 24, "node paper", "s b")
    s.text("sdlc.s5.fb", L("通过 → verified · 再发现缺陷 → 再入 bug-found", "pass → verified · defect again → bug-found"), 400, RY + 28, "s b", "middle")
    # lead-ins into the two cards: they start at the return baseline (a visible origin), not mid-air
    s.add(arrow(190, RY, 190, R2, "e"))
    s.add(arrow(610, RY, 610, R2, "e"))
    # left panel: the verdict table — what counts as bug-found and what does not
    s.panel(0, R2, 380, R2H, "node")
    s.kicker("sdlc.s5.vk", L("门禁裁决 · 只认证据", "GATE VERDICT · EVIDENCE ONLY"), 12, R2 + 24)
    rows = [
        ("pass", "场景全部通过", "all scenarios pass", "→ verified", "g"),
        ("fail", "场景失败 + 报告有证据", "fail + full report", "→ bug-found", "b"),
        ("blocked-env", "环境不可达 / 构建失败", "env down / build failed", "≠ bug-found", "d"),
    ]
    for i, (tag, zh, en, dest, col) in enumerate(rows):
        y = R2 + 38 + i * 30
        s.chip(f"sdlc.s5.v{i}", L(tag, tag), 12, y, 104, 22, "node", "s")
        s.text(f"sdlc.s5.vt{i}", L(zh, en), 126, y + 15, "s")
        s.text(f"sdlc.s5.vd{i}", L(dest, dest), 368, y + 15, "s " + col, "end")
    s.text("sdlc.s5.vn", L("验证没发生 ≠ 发现了缺陷：不派生伪 fix", "no verification ≠ no defect: never a fake fix"), 12, R2 + R2H - 14, "s r")
    # right panel: three guardrails (title on one line, sub on the next)
    s.panel(410, R2, 390, R2H)
    s.kicker("sdlc.s5.gk", L("收敛护栏 · 修不好就停下交人", "GUARDRAILS · stop and escalate"), 426, R2 + 24)
    guards = [
        ("修复轮次预算", "同一失败链最多 2 轮，超限回落常规重派", "fix-round budget", "max 2 rounds per failure chain"),
        ("fix 族谱深度 × 宽度", "fix-x → fix-fix-x … 深度 ≤ 3 · 宽度 ≤ 2", "fix family", "fix-x → fix-fix-x … depth ≤ 3 · width ≤ 2"),
        ("实现尝试预算", "agents.impl_run_budget 耗尽 → blocked", "impl attempt budget", "agents.impl_run_budget → blocked"),
    ]
    for i, (zh_t, zh_s, en_t, en_s) in enumerate(guards):
        y = R2 + 36 + i * 44
        s.rect(426, y, 358, 38, "node")
        s.text(f"sdlc.s5.gt{i}", L(zh_t, en_t), 438, y + 16, "n sm")
        s.text(f"sdlc.s5.gs{i}", L(zh_s, en_s), 438, y + 31, "s")
    s.text("sdlc.s5.gn", L("越界 → family_explosion → administrator 处置 → 失败则告警转人工", "breach → family_explosion → admin → else alert you"), 426, R2 + R2H - 14, "s b")
    return s.render()

# ================================================================== HTML assembly
STATES = ["drafted", "reviewing", "ready", "implementing", "implemented", "testing", "verified", "done", "pushed"]
ACTIVE = {
    1: {"drafted", "reviewing"},
    2: {"reviewing", "ready"},
    3: {"ready", "implementing", "implemented"},
    4: {"implemented", "testing", "verified"},
    5: {"testing", "bug-found", "implementing", "implemented"},
    6: {"verified", "done", "pushed"},
}

TABS = [
    L("总图", "Overview"),
    L("意图→需求", "Intent→SPEC"),
    L("需求→设计", "SPEC→Design"),
    L("设计→实现", "Design→Code"),
    L("实现→验证", "Code→Verify"),
    L("失败→修复", "Fail→Fix"),
    L("通过→制品", "Pass→Artifact"),
]


def states_strip(n):
    out = ['<div class="sdlc-states" aria-hidden="true">']
    for i, st in enumerate(STATES):
        if i:
            out.append('<span class="sep">→</span>')
        cls = "sdlc-state" + (" on" if st in ACTIVE[n] else "") + (" end" if st == "pushed" else "")
        out.append(f'<span class="{cls}">{st}</span>')
    out.append("</div>")
    return "".join(out)


def rail(n, kicker, title, lede, arts, actors, states):
    arr = '<span class="arr">→</span>'
    parts = [f'<div class="sdlc-rail" data-proto-id="home-sdlc-slide-{n}-rail">']
    parts.append(E("div", f"sdlc.s{n}.rk", kicker, "sdlc-k"))
    zh, en = title["zh"], title["en"]
    zt, et = zh.split("→", 1) if "→" in zh else (zh, "")
    ot, oe = en.split("→", 1) if "→" in en else (en, "")
    parts.append(E("h3", f"sdlc.s{n}.title", L(zt + arr + et, ot + arr + oe), as_html=True))
    parts.append(E("p", f"sdlc.s{n}.lede", lede))
    parts.append(E("div", f"sdlc.s{n}.artk", L("产物 · ARTIFACTS", "ARTIFACTS"), "sdlc-lbl first"))
    parts.append('<div class="sdlc-chips">' + "".join(E("span", f"sdlc.s{n}.art{i}", a, "sdlc-chip") for i, a in enumerate(arts)) + "</div>")
    parts.append(E("div", f"sdlc.s{n}.actk", L("参与者 · ACTORS", "ACTORS"), "sdlc-lbl"))
    parts.append('<div class="sdlc-chips">' + "".join(E("span", f"sdlc.s{n}.act{i}", a, "sdlc-chip blue") for i, a in enumerate(actors)) + "</div>")
    parts.append(E("div", f"sdlc.s{n}.stk", L("状态 · STATES", "STATES"), "sdlc-lbl"))
    parts.append('<div class="sdlc-chips">' + "".join(E("span", f"sdlc.s{n}.st{i}", a, "sdlc-chip st") for i, a in enumerate(states)) + "</div>")
    parts.append("</div>")
    return "".join(parts)


def points(n, items):
    return '<ul class="sdlc-points" data-proto-id="home-sdlc-slide-%d-points">%s</ul>' % (
        n, "".join(E("li", f"sdlc.s{n}.p{i}", it, as_html=True) for i, it in enumerate(items)))


def shot(n, k, src, cap_key, cap, alt):
    """k = 1-based index of the shot within the slide (anchor suffix for 2nd+)."""
    reg(cap_key, cap)
    reg(f"{cap_key}.alt", alt)
    suffix = "" if k == 1 else f"-{k}"
    return (f'<figure class="sdlc-shot" data-proto-id="home-sdlc-slide-{n}-shot{suffix}">'
            f'<div class="imgwrap"><img src="{src}" loading="lazy" data-lb="{cap_key}" alt="{H.escape(alt["zh"])}"></div>'
            f'<figcaption class="cap" data-i18n="{cap_key}">{H.escape(cap["zh"])}</figcaption></figure>')


def evidence(n, items=None, images=()):
    """images: list of (src, cap_key, cap, alt). items: bullet points (optional)."""
    shots = "".join(shot(n, k + 1, *im) for k, im in enumerate(images))
    pts = points(n, items) if items else ""
    if images and items:
        cls = "sdlc-evidence"
    elif images:
        cls = "sdlc-evidence shots"
    else:
        cls = "sdlc-evidence noimg"
    style = f' style="--n:{len(images)}"' if images and not items else ""
    return f'<div class="{cls}"{style} data-proto-id="home-sdlc-slide-{n}-evidence">{shots}{pts}</div>'


def step_slide(n, svg, rail_html, evidence_html):
    return (f'<div class="sdlc-slide step" role="group" aria-roledescription="slide" aria-hidden="true" data-proto-id="home-sdlc-slide-{n}">'
            f'{rail_html}<div class="sdlc-main">{states_strip(n)}'
            f'<div class="sdlc-diagram" data-proto-id="home-sdlc-slide-{n}-diagram">{svg}</div>'
            f'{evidence_html}</div></div>')


def build_html():
    slides = []
    # ---- 00 overview
    o_head = (
        '<div class="sdlc-ohead"><div>'
        + E("div", "sdlc.o.hk", L("OVERVIEW · 五步闭环", "OVERVIEW · FIVE-STEP LOOP"), "sdlc-k")
        + E("h3", "sdlc.o.title", L("从用户意图到可上线生产的软件制品", "From user intent to a production-ready software artifact"))
        + "</div>"
        + E("p", "sdlc.o.lede", L("Fenix 是一套 AI 软件工厂，把软件开发建模为一条可回放的闭环：需求、设计、实现、测试、验收五步均由 AI 自动推进。质量门禁在任何一步发现缺陷，都沿打回环回到实现重做，最终产生稳定的生产制品。",
                                 "Fenix is an AI software factory that models development as a replayable loop: specify, design, implement, test and accept, all five steps driven by AI. Whenever a quality gate finds a defect it is sent back to implementation, and what comes out is a stable production artifact."), "sdlc-olede")
        + "</div>"
    )
    slides.append(
        '<div class="sdlc-slide overview" role="group" aria-roledescription="slide" aria-hidden="false" data-proto-id="home-sdlc-slide-0">'
        + o_head + f'<div class="sdlc-diagram" data-proto-id="home-sdlc-slide-0-diagram">{svg_overview()}</div></div>')
    # ---- 01
    slides.append(step_slide(1, svg_s1(),
        rail(1, L("STEP 01 / 06", "STEP 01 / 06"),
             L("意图→需求文档", "Intent→SPEC"),
             L("用 /fenix-new 说出一句话需求，planner-plan 追问澄清边界与验收口径，把口头意图沉淀为 proposal、design、tasks 三份文档。架构决策第一次被写下来，而不是漂在聊天记录里。",
               "Say it in one sentence with /fenix-new. planner-plan asks back about scope, edges and acceptance, then writes the intent down as proposal, design and tasks. Architecture decisions get recorded instead of drifting through chat logs."),
             [L("proposal.md", "proposal.md"), L("design.md", "design.md"), L("tasks.md", "tasks.md")],
             [L("planner-plan", "planner-plan"), L("PM Engine", "PM Engine")],
             [L("drafted", "drafted"), L("reviewing", "reviewing"), L("ready", "ready")]),
        evidence(1, images=[
            ("assets/dash-project-specs.png", "sdlc.s1.shot",
             L("FIG · SPEC 账本 · Dashboard 截图", "FIG · SPEC ledger · Dashboard shot"),
             L("Dashboard 项目 SPEC 列表截图", "Dashboard project SPEC list screenshot")),
            ("assets/dash-spec-doc-proposal.png", "sdlc.s1.shot2",
             L("FIG · SPEC 详情 · Document 弹窗 · Proposal", "FIG · SPEC detail · Document modal · Proposal"),
             L("SPEC 详情页点开 Document 后的 Proposal 文档弹窗截图", "SPEC detail page, Document modal showing the proposal")),
        ])))
    # ---- 02
    slides.append(step_slide(2, svg_s2(),
        rail(2, L("STEP 02 / 06", "STEP 02 / 06"),
             L("需求→详细设计", "SPEC→Design"),
             L("设计阶段把需求落成可执行的方案：接口契约、数据模型、验收场景一次写清；涉及界面时先出高保真原型，经浏览器批注确认后回填 SPEC。spec-review 独立评审方案的目的适配、漏洞与回归风险，通过即晋升 ready。",
               "Design turns the request into an executable plan: API contracts, data model and acceptance scenarios in one pass. If a UI is involved, a high-fidelity prototype is confirmed by browser annotation first. spec-review then checks goal-fit, holes and regression risk; approved means ready."),
             [L("design.md", "design.md"), L("verify.yaml", "verify.yaml"), L("原型 HTML", "prototype HTML")],
             [L("spec-review", "spec-review"), L("fenix-prototype", "fenix-prototype"), L("你 · 晋升 ready", "you · promote to ready")],
             [L("reviewing", "reviewing"), L("ready", "ready"), L("blocked", "blocked")]),
        evidence(2, images=[
            ("assets/dash-spec-doc-design.png", "sdlc.s2.shot1",
             L("FIG · Document 弹窗 · design.md", "FIG · Document modal · design.md"),
             L("SPEC 文档弹窗中选中 design.md 的截图", "SPEC document modal with design.md selected")),
            ("assets/dash-spec-timeline-review.png", "sdlc.s2.shot2",
             L("FIG · Run timeline · Spec review 输出", "FIG · Run timeline · spec-review output"),
             L("运行时间轴中 Spec review Agent 节点及其评审输出", "Run timeline: the Spec review Agent node and its output")),
            ("assets/proto-annotate.png", "sdlc.s2.shot3",
             L("FIG · 原型页面 · 浏览器批注", "FIG · prototype page · browser annotation"),
             L("高保真原型页面与批注面板截图", "High-fidelity prototype page with the annotation panel")),
        ])))
    # ---- 03
    slides.append(step_slide(3, svg_s3(),
        rail(3, L("STEP 03 / 06", "STEP 03 / 06"),
             L("设计→代码实现", "Design→Code"),
             L("daemon 按文件变化唤醒，通常几秒内由 PM Engine 派发；implementer 在独立 git worktree 里逐任务实现、逐项勾选 tasks.md。并行的 SPEC 各改各的工作区互不污染，完成后 merge-back 合并回主树，run 结束 worktree 自动清理。",
               "The daemon wakes on file changes and the PM Engine dispatches within seconds. The implementer lands tasks one by one inside an isolated git worktree, ticking tasks.md as it goes. Parallel SPECs never touch each other; merge-back lands on the main tree and the worktree cleans itself up."),
             [L("实现分支", "implementation branch"), L("commits", "commits"), L("tasks.md ✓", "tasks.md ✓")],
             [L("implementer", "implementer"), L("code-review", "code-review"), L("repair", "repair")],
             [L("ready", "ready"), L("implementing", "implementing"), L("implemented", "implemented")]),
        evidence(3, images=[
            ("assets/dash-activities.png", "sdlc.s3.shot",
             L("FIG · Operations 活动列表 · Dashboard 截图", "FIG · Operations activity list · Dashboard shot"),
             L("Dashboard Operations 活动列表截图", "Dashboard Operations activity list screenshot")),
            ("assets/dash-spec-tasks.png", "sdlc.s3.shot2",
             L("FIG · SPEC 详情 · Task list 任务进度", "FIG · SPEC detail · Task list progress"),
             L("SPEC 详情页 Task list 任务进度区：完成率、进度条与分组勾选的任务清单（add-english-titles-for-active-specs）", "SPEC detail Task list: completion, progress bar and grouped ticked tasks (add-english-titles-for-active-specs)")),
            ("assets/dash-spec-timeline-dev.png", "sdlc.s3.shot3",
             L("FIG · Run timeline · Dev Agent 输出", "FIG · Run timeline · Dev Agent output"),
             L("运行时间轴中 Dev Agent 节点及其交付摘要", "Run timeline: the Dev Agent node and its delivery summary")),
        ])))
    # ---- 04
    slides.append(step_slide(4, svg_s4(),
        rail(4, L("STEP 04 / 06", "STEP 04 / 06"),
             L("实现→验证报告", "Code→Verify"),
             L("verifier 启动被测实例，按 verify.yaml 逐条执行 web / api / cli 场景并留存证据，产出验证报告；planner-judge 只读报告给出二元裁决，零 LLM 门禁不依赖模型自觉。通过进入 verified，发现缺陷则 bug-found 打回实现，预算与熔断约束轮次。",
               "The verifier boots the instance under test, runs every web / api / cli scenario from verify.yaml and keeps the evidence in a report. planner-judge reads only the report and returns a binary verdict: a 0-LLM gate that does not trust the model. Pass means verified; a defect means bug-found and a trip back to implementation, bounded by budget and the circuit breaker."),
             [L("验证报告", "verification report"), L("evidence/", "evidence/"), L("verdict", "verdict")],
             [L("verifier", "verifier"), L("planner-judge", "planner-judge"), L("code-fix", "code-fix")],
             [L("implemented", "implemented"), L("testing", "testing"), L("verified", "verified"), L("bug-found", "bug-found")]),
        evidence(4, images=[
            ("assets/dash-spec-detail.png", "sdlc.s4.shot",
             L("FIG · SPEC 详情 · Quality gates 6 / 6 · Dashboard 截图", "FIG · SPEC detail · quality gates 6 / 6 · Dashboard shot"),
             L("Dashboard SPEC 详情页截图，任务与质量门进度", "Dashboard SPEC detail screenshot with task and gate progress")),
            ("assets/dash-spec-scenarios.png", "sdlc.s4.shot2",
             L("FIG · SPEC 详情 · Scenario results 页签", "FIG · SPEC detail · Scenario results tab"),
             L("SPEC 详情页 Scenario results 页签，逐场景逐断言的通过/失败结果", "SPEC detail, Scenario results tab: pass/fail per scenario and assertion")),
            ("assets/dash-spec-bugs.png", "sdlc.s4.shot3",
             L("FIG · SPEC 详情 · Bug list 页签", "FIG · SPEC detail · Bug list tab"),
             L("SPEC 详情页 Bug list 页签，缺陷记录含关联场景、断言类型与证据截图", "SPEC detail, Bug list tab: defects with related scenario, assertion type and evidence")),
        ])))
    # ---- 05 · fix loop (bug-found)
    slides.append(step_slide(5, svg_s5fix(),
        rail(5, L("STEP 05 / 06", "STEP 05 / 06"),
             L("失败→修复", "Fail→Fix"),
             L("门禁判定 fail 且报告有证据时，SPEC 进入 bug-found，开始修复循环：派发 fix-<name> 修复分支给 implementer 原地修复，修完回到 implemented 重新走验证流水线；通过转 verified，再发现缺陷则再入 bug-found。修复轮次预算、fix 族谱深度宽度与实现尝试预算三道护栏防止无限派生，越界转 blocked 等你处理。",
               "When the gate rules fail with evidence the SPEC enters bug-found and the fix loop starts: a fix-<name> branch goes to the implementer for an in-place fix, then the SPEC returns to implemented and re-runs verification. A pass moves it to verified; another defect sends it back. Three guardrails, fix-round budget, fix-family depth and width, and the attempt budget, stop endless derivation and park it in blocked for you."),
             [L("验证报告", "verification report"), L("fix-<name> 分支", "fix-<name> branch"), L("修复提交", "fix commit")],
             [L("planner-judge", "planner-judge"), L("implementer", "implementer"), L("administrator", "administrator")],
             [L("testing", "testing"), L("bug-found", "bug-found"), L("implementing", "implementing"), L("implemented", "implemented"), L("blocked", "blocked")]),
        evidence(5, [
            L("<b>自动维护测试环境</b>：环境构建、编译、部署运行全部由 AI 自动处理。当环境不可达、构建失败或证据不足不判 bug-found，由 administrator 自动处置后重验或升级停车。", "<b>Test environment, maintained by AI</b>: environment build, compile, deploy and run are all handled automatically. An unreachable environment, a failed build or thin evidence never counts as bug-found; administrator disposes it, then the SPEC re-verifies or parks."),
            L("<b>人工裁决通道</b>：在轮次、预算、命中 AI 无法处理的缺陷族谱，则自动转为 blocked 并发出告警，通知人类进行裁决。人类可通过裁决选项，决定下一步修复方向。", "<b>Human arbitration channel</b>: when rounds, budget or a defect family the AI cannot handle are hit, the SPEC turns blocked and raises an alert for a human ruling, who picks the next repair direction."),
        ])))
    # ---- 06
    slides.append(step_slide(6, svg_s5(),
        rail(6, L("STEP 06 / 06", "STEP 06 / 06"),
             L("通过→软件制品", "Pass→Artifact"),
             L("验证全绿的 SPEC 停在 done，等你用 /fenix-approve 审阅改动并推送，这是全流程唯一的人工门禁；推送后合并入主干，交给你现有的发布流水线上线。验收断言与架构决策同时回沉为仓库知识，供下一个 SPEC 直接继承。",
               "An all-green SPEC parks in done until you run /fenix-approve, review the diff and push: the only human gate in the whole loop. From there it merges into main and your existing release pipeline ships it. Acceptance assertions and architecture decisions distil into repo knowledge for the next SPEC to inherit."),
             [L("push", "push"), L("main", "main"), L("Knowledge Atlas", "Knowledge Atlas")],
             [L("你 · /fenix-approve", "you · /fenix-approve"), L("CI / CD", "CI / CD"), L("知识蒸馏", "knowledge distillation")],
             [L("verified", "verified"), L("done", "done"), L("pushed", "pushed"), L("archived", "archived")]),
        evidence(6, [
            L("<b>/fenix-approve</b> 全流程唯一人工门禁：审阅改动、一键推送，或设 gates.approve_mode = auto", "<b>/fenix-approve</b> is the only human gate: review the diff and push, or set gates.approve_mode = auto"),
            L("<b>合并入主干、交给现有流水线</b>发布，Fenix 不接管你的部署", "<b>Merged into main, shipped by your own pipeline</b>; Fenix never takes over deployment"),
            L("<b>知识回沉</b>：验收断言与架构决策进入 Knowledge Atlas，下一个 SPEC 越用越懂项目", "<b>Knowledge distil</b>led into the Knowledge Atlas, so each SPEC starts smarter"),
        ], images=[("assets/dash-knowledge.png", "sdlc.s6.shot",
                  L("FIG · Knowledge Atlas 知识库 · Dashboard 截图", "FIG · Knowledge Atlas · Dashboard shot"),
                  L("Dashboard 知识库页面截图", "Dashboard knowledge atlas screenshot"))])))

    tabs = []
    for i, t in enumerate(TABS):
        on = " on" if i == 0 else ""
        sel = "true" if i == 0 else "false"
        tabs.append(f'<button class="sdlc-tab{on}" type="button" role="tab" aria-selected="{sel}" data-sdlc-go="{i}">'
                    f'<span class="num">{i:02d}</span><span data-i18n="sdlc.tab{i}">{H.escape(t["zh"])}</span></button>')
        reg(f"sdlc.tab{i}", t)
    ic = lambda d: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + d + '</svg>'
    i_pause = ic('<rect x="6" y="4" width="4" height="16"/><rect x="14" y="4" width="4" height="16"/>')
    i_play = ic('<polygon points="6 3 20 12 6 21 6 3"/>')
    i_prev = ic('<polyline points="15 18 9 12 15 6"/>')
    i_next = ic('<polyline points="9 18 15 12 9 6"/>')
    i_max = ic('<path d="M8 3H5a2 2 0 0 0-2 2v3"/><path d="M21 8V5a2 2 0 0 0-2-2h-3"/><path d="M3 16v3a2 2 0 0 0 2 2h3"/><path d="M16 21h3a2 2 0 0 0 2-2v-3"/>')
    i_min = ic('<path d="M8 3v3a2 2 0 0 1-2 2H3"/><path d="M21 8h-3a2 2 0 0 1-2-2V3"/><path d="M3 16h3a2 2 0 0 1 2 2v3"/><path d="M16 21v-3a2 2 0 0 1 2-2h3"/>')
    segs = "".join('<span class="sdlc-seg"><i></i></span>' for _ in TABS)
    ctrl = (
        '<div class="sdlc-ctrl" data-proto-id="home-sdlc-carousel-controls">'
        + '<div class="sdlc-tabs" role="tablist">' + "".join(tabs) + '</div>'
        + '<div class="sdlc-arrows">'
        + '<span class="sdlc-cap" aria-hidden="true">' + H.escape(TABS[0]["zh"]) + '</span>'
        + '<span class="sdlc-count">01 / ' + f'{len(TABS):02d}' + '</span>'
        + '<button class="sdlc-btn" type="button" data-sdlc-play aria-pressed="false"><span class="ic-pause">' + i_pause + '</span><span class="ic-play">' + i_play + '</span></button>'
        + '<button class="sdlc-btn" type="button" data-sdlc-prev>' + i_prev + '</button>'
        + '<button class="sdlc-btn" type="button" data-sdlc-next>' + i_next + '</button>'
        + '</div></div>')
    figure = (
        '<figure class="sdlc rv" id="sdlc" data-proto-id="home-sdlc-carousel" role="region" aria-roledescription="carousel">'
        '<div class="sdlc-top" data-proto-id="home-sdlc-carousel-topbar">'
        + E("b", "sdlc.top.k", L("FENIX SDLC LOOP · 五步闭环 · 从意图到软件制品", "FENIX SDLC LOOP · FIVE STEPS · INTENT TO ARTIFACT"))
        + '<span class="sdlc-top-r"><span class="sdlc-live"><i class="dot"></i>LIVE</span>'
        + '<button class="sdlc-btn sdlc-btn-sm" type="button" data-sdlc-fs data-sdlc-k="sdlc.ctrl.fs" aria-pressed="false"><span class="ic-max">' + i_max + '</span><span class="ic-min">' + i_min + '</span></button></span></div>'
        f'<div class="sdlc-viewport" data-proto-id="home-sdlc-carousel-stage"><div class="sdlc-stage"><button class="sdlc-restore" type="button" data-sdlc-restore data-sdlc-k="sdlc.ctrl.restore" aria-label="退出全屏" title="退出全屏"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3v3a2 2 0 0 1-2 2H3"/><path d="M21 8h-3a2 2 0 0 1-2-2V3"/><path d="M3 16h3a2 2 0 0 1 2 2v3"/><path d="M16 21v-3a2 2 0 0 1 2-2h3"/></svg></button>'
        f'<div class="sdlc-segs" aria-hidden="true">{segs}</div>'
        f'<div class="sdlc-track">{"".join(slides)}</div></div></div>'
        + ctrl + '</figure>')
    return figure


# ================================================================== CSS / JS
CSS = r"""
/* ============ SDLC loop carousel (home-mechanisms) ============ */
.sdlc{position:relative;margin:0;background:#fff;border:1px solid var(--color-line-2);border-bottom:0;border-radius:var(--radius);overflow:hidden}
.sdlc-top{display:flex;justify-content:space-between;align-items:center;gap:1rem;padding:calc(.5rem + 2px) .9rem 0;border-bottom:0;font-family:var(--font-mono);font-size:12px;line-height:1.5;letter-spacing:0;color:var(--color-muted-ink-2);text-transform:uppercase}
.sdlc-top b{font-weight:500;color:var(--color-ink-2)}
.sdlc-top-r{display:inline-flex;align-items:center;gap:.7rem}
.sdlc-live{display:inline-flex;align-items:center;gap:.45rem;color:var(--color-ink)}
.sdlc-live .dot{width:6px;height:6px;border-radius:50%;background:var(--color-blue);animation:sdlcBlink 1.5s ease-in-out infinite}
@keyframes sdlcBlink{0%,100%{opacity:1}50%{opacity:.25}}
.sdlc-viewport{position:relative;overflow:hidden;background:#fff}
.sdlc-stage{position:relative;aspect-ratio:16/9}
.sdlc-segs{position:absolute;top:0;left:0;right:0;display:flex;gap:4px;padding:10px 12px 0;z-index:3;pointer-events:none}
.sdlc-seg{flex:1;height:2px;background:var(--color-line);position:relative;overflow:hidden}
.sdlc-seg i{position:absolute;left:0;top:0;bottom:0;width:0;background:var(--color-blue);display:block}
.sdlc-seg.on{background:rgba(15,53,224,.28)}
.sdlc-track{display:flex;height:100%;transition:transform .55s var(--ease)}
.sdlc-slide{flex:0 0 100%;min-width:0;height:100%;padding:34px 32px 28px;display:grid;grid-template-columns:300px minmax(0,1fr);gap:28px}
.sdlc-slide.overview{grid-template-columns:1fr;grid-template-rows:auto minmax(0,1fr);gap:18px;padding-top:40px}
.sdlc-ohead{display:grid;grid-template-columns:minmax(0,1fr);gap:.55rem;align-items:start}
.sdlc-ohead h3{font-size:clamp(1.5rem,2.4vw,2rem);font-weight:600;letter-spacing:-.025em;line-height:1.12;margin-top:.35rem}
.sdlc-olede{font-size:15px;line-height:1.6;color:var(--color-muted-ink);letter-spacing:0}
.sdlc-k{font-family:var(--font-mono);font-size:12px;line-height:1.5;color:var(--color-blue);text-transform:uppercase;letter-spacing:0}
.sdlc-rail{display:flex;flex-direction:column;min-width:0}
.sdlc-rail h3{font-size:clamp(1.35rem,2.1vw,1.7rem);font-weight:600;letter-spacing:-.02em;line-height:1.15;margin:.55rem 0 .75rem}
.sdlc-rail h3 .arr{color:var(--color-blue);padding:0 .12em}
.sdlc-rail p{font-size:14px;line-height:1.65;color:var(--color-muted-ink);letter-spacing:0}
.sdlc-lbl{font-family:var(--font-mono);font-size:12px;line-height:1.5;color:var(--color-muted-ink-2);margin:1rem 0 .35rem}
.sdlc-rail .sdlc-lbl.first{margin-top:auto;padding-top:1rem}
.sdlc-chips{display:flex;flex-wrap:wrap;gap:.35rem}
.sdlc-chip{font-family:var(--font-mono);font-size:12px;line-height:1.5;border:1px solid var(--color-line-2);padding:.12rem .5rem;color:var(--color-ink-2);background:var(--color-paper);border-radius:var(--radius);white-space:nowrap}
.sdlc-chip.blue{color:var(--color-blue);border-color:#b8c4f0;background:#eef1fb}
.sdlc-chip.st{background:#fff}
.sdlc-main{display:flex;flex-direction:column;gap:12px;min-width:0;min-height:0}
.sdlc-states{display:flex;align-items:center;gap:.3rem;flex-wrap:nowrap;overflow:hidden;flex:0 0 auto}
.sdlc-state{font-family:var(--font-mono);font-size:11px;line-height:1.5;padding:.08rem .42rem;border:1px solid var(--color-line);color:var(--color-muted-ink-2);background:#fff;border-radius:var(--radius);white-space:nowrap}
.sdlc-state.on{color:var(--color-blue);border-color:var(--color-blue);background:#eef1fb}
.sdlc-state.end{color:#fff;background:var(--color-ink);border-color:var(--color-ink)}
.sdlc-states .sep{color:var(--color-line-2);font-size:10px}
.sdlc-diagram{flex:1;min-height:0;border:0;background:#fff;border-radius:0;padding:4px 6px;display:flex;align-items:center;justify-content:center}
/* slide 5's diagram carries taller cards; pin its SVG to the viewBox aspect so `meet` is width-limited and the drawn panels span the full inner width */
/* slide 5: the diagram owns a fixed aspect band (800:398) and is never height-clamped, so `meet` is
   width-limited and the drawn panels span the full inner width; the takeaway cards then mirror them exactly. */
.sdlc-slide[data-proto-id="home-sdlc-slide-5"] .sdlc-diagram{flex:0 0 auto;aspect-ratio:800/398;width:100%}
.sdlc-slide[data-proto-id="home-sdlc-slide-5"] .sdlc-diagram svg{width:100%;height:100%;max-height:none}
.sdlc-diagram svg{width:100%;height:100%;display:block}
.sdlc-evidence{display:grid;grid-template-columns:284px minmax(0,1fr);gap:16px;height:180px}
.sdlc-evidence.shots{grid-template-columns:repeat(var(--n,2),minmax(0,1fr));gap:12px}
.sdlc-evidence.noimg{display:grid;grid-template-columns:calc(100% * 380 / 800) calc(100% * 390 / 800);column-gap:calc(100% * 30 / 800);align-items:stretch;width:calc(100% - 12px);margin:0 6px;box-sizing:border-box}   /* mirrors the SVG box (diagram minus its 6px padding) */   /* mirrors the SVG panels (0–380, 410–800 of the 800-wide viewBox) inside the diagram's 6px padding */
.sdlc-evidence.noimg .sdlc-points{display:contents}
.sdlc-evidence.noimg .sdlc-points li{min-width:0;border:1px solid var(--color-line);background:var(--color-paper);padding:.85rem 1rem calc(.85rem + 2.6em) 2rem;font-size:13.5px}
.sdlc-evidence.noimg .sdlc-points li::before{top:1rem;left:.95rem}
.sdlc-shot{margin:0;border:0;background:#fff;border-radius:0;overflow:hidden;display:flex;flex-direction:column;min-width:0}
.sdlc-shot .imgwrap{flex:1;min-height:0;overflow:hidden;cursor:zoom-in;position:relative}
.sdlc-shot img{width:100%;height:100%;object-fit:cover;object-position:50% 0;display:block;transition:transform .6s var(--ease)}
.sdlc-shot:hover img{transform:scale(1.03)}
.sdlc-shot .cap{font-family:var(--font-mono);font-size:12px;line-height:1.5;color:var(--color-muted-ink-2);border-top:0;padding:.3rem .1rem 0;background:transparent;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sdlc-points{list-style:none;display:flex;flex-direction:column;gap:.55rem;min-width:0;margin:0;padding:.15rem 0}
.sdlc-points li{position:relative;padding-left:1.15rem;font-size:13.5px;line-height:1.55;color:var(--color-ink-2);letter-spacing:0}
.sdlc-points li::before{content:"";position:absolute;left:0;top:.55em;width:7px;height:7px;background:var(--color-blue)}
.sdlc-points li b{font-weight:600;color:var(--color-ink)}
.sdlc-ctrl{display:flex;align-items:center;gap:.75rem;border-top:1px solid var(--color-line);padding:.5rem .6rem .5rem .9rem;background:var(--color-paper);min-width:0}
.sdlc-tabs{flex:1 1 auto;min-width:0;overflow-x:auto;scrollbar-width:none}
.sdlc-arrows{flex:none;flex-shrink:0}
html[lang="en"] .sdlc-tab{font-size:10.5px;padding:.35rem .45rem;gap:.3rem}
html[lang="en"] .sdlc-cap{display:none}
.sdlc-tabs{display:flex;gap:.2rem;align-items:center}
.sdlc-tabs::-webkit-scrollbar{display:none}
.sdlc-tab{display:inline-flex;align-items:center;gap:.4rem;font-family:var(--font-mono);font-size:11px;line-height:1.5;padding:.4rem .55rem;border:1px solid transparent;border-radius:var(--radius);color:var(--color-muted-ink);background:transparent;white-space:nowrap;cursor:pointer;transition:color .18s var(--ease),border-color .18s var(--ease),background-color .18s var(--ease)}
.sdlc-tab .num{color:var(--color-blue)}
.sdlc-tab:hover{color:var(--color-ink);border-color:var(--color-line-2)}
.sdlc-tab.on{color:var(--color-ink);background:#fff;border-color:var(--color-ink)}
.sdlc-arrows{display:flex;align-items:center;gap:.35rem;flex:none}
.sdlc-cap{font-family:var(--font-mono);font-size:12px;line-height:1.5;color:var(--color-ink-2);margin-right:.5rem;white-space:nowrap}
.sdlc-count{font-family:var(--font-mono);font-size:12px;line-height:1.5;color:var(--color-muted-ink);min-width:5.5ch;text-align:center;font-variant-numeric:tabular-nums;margin-right:.25rem}
.sdlc-btn{width:34px;height:34px;display:inline-flex;align-items:center;justify-content:center;border:1px solid var(--color-line-2);background:#fff;border-radius:var(--radius);color:var(--color-ink);cursor:pointer;transition:border-color .18s var(--ease),background-color .18s var(--ease);padding:0}
.sdlc-btn:hover{border-color:var(--color-ink)}
.sdlc-btn:focus-visible,.sdlc-tab:focus-visible{outline:2px solid var(--color-blue);outline-offset:2px}
.sdlc-btn svg{width:16px;height:16px}
.sdlc-btn.sdlc-btn-sm{width:28px;height:28px;border-color:var(--color-line)}
.sdlc-btn.sdlc-btn-sm svg{width:15px;height:15px}
.sdlc-btn .ic-min{display:none}
.sdlc-btn[aria-pressed="true"] .ic-max{display:none}
.sdlc-btn[aria-pressed="true"] .ic-min{display:inline-flex}
/* PPT mode: stage only, scaled proportionally from its 1280x720 design box */
.sdlc:fullscreen,.sdlc.fs{background:#fff;border:0;border-radius:0;margin:0;display:flex;align-items:center;justify-content:center;overflow:hidden}
.sdlc.fs{position:fixed;inset:0;z-index:1000}
body.sdlc-fs .lb{z-index:1100!important}
.sdlc:fullscreen .sdlc-top,.sdlc:fullscreen .sdlc-ctrl,.sdlc.fs .sdlc-top,.sdlc.fs .sdlc-ctrl{display:none}
.sdlc:fullscreen .sdlc-viewport,.sdlc.fs .sdlc-viewport{width:var(--fsw,100vw);height:var(--fsh,56.25vw)}
.sdlc:fullscreen .sdlc-stage,.sdlc.fs .sdlc-stage{width:1280px;height:720px;aspect-ratio:auto;transform:scale(var(--fsz,1));transform-origin:top left}
/* PPT 模式右上角「退出全屏」：纯图标，仅全屏时显示 */
.sdlc-restore{display:none;position:absolute;top:14px;right:14px;z-index:4;width:34px;height:34px;align-items:center;justify-content:center;border:1px solid var(--color-line-2);border-radius:var(--radius);background:rgba(255,255,255,.92);color:var(--color-ink);cursor:pointer;padding:0}
.sdlc-restore svg{width:16px;height:16px}
.sdlc-restore:hover{border-color:var(--color-ink)}
.sdlc:fullscreen .sdlc-restore,.sdlc.fs .sdlc-restore{display:inline-flex}
.sdlc-btn .ic-play{display:none}
.sdlc-btn[aria-pressed="true"] .ic-play{display:inline-flex}
.sdlc-btn[aria-pressed="true"] .ic-pause{display:none}
.sdlc-btn[aria-pressed="true"]{background:var(--color-ink);color:#fff;border-color:var(--color-ink)}
/* svg grammar (hero-diagram style) */
.sdlc-svg text{font-family:var(--font-sans)}
.sdlc-svg .k{font-family:var(--font-mono);font-size:10px;letter-spacing:.08em;fill:var(--color-muted-ink-2);text-transform:uppercase}
.sdlc-svg .n{font-size:14px;font-weight:600;fill:var(--color-ink)}
.sdlc-svg .n.sm{font-size:13px}
.sdlc-svg .n.w{fill:#fff}
.sdlc-svg .s{font-family:var(--font-mono);font-size:10px;fill:var(--color-muted-ink-2)}
.sdlc-svg .s.b{fill:var(--color-blue)}.sdlc-svg .s.g{fill:var(--color-verified)}.sdlc-svg .s.r{fill:var(--color-signal)}
.sdlc-svg .m{font-family:var(--font-mono);font-size:10.5px;fill:var(--color-ink-2)}
.sdlc-svg .m.w{fill:#fff}.sdlc-svg .m.d{fill:var(--color-dark-muted)}.sdlc-svg .m.g{fill:#86efac}.sdlc-svg .m.b{fill:var(--color-dark-blue)}.sdlc-svg .m.r{fill:#fca5a5}
.sdlc-svg .m.lg{fill:var(--color-verified)}.sdlc-svg .m.lr{fill:var(--color-signal)}.sdlc-svg .m.lb{fill:var(--color-blue)}
.sdlc-svg .node{fill:#fff;stroke:var(--color-ink-2);stroke-width:1.25}
.sdlc-svg .node.hot,.sdlc-svg .node.agent{stroke:var(--color-blue);stroke-width:2}
.sdlc-svg .node.agent .pn{stroke:var(--color-ink-2)}
.sdlc-svg .node.dark{fill:var(--color-ink);stroke:var(--color-ink)}
.sdlc-svg .node.paper{fill:var(--color-paper-2);stroke:var(--color-line-2)}
.sdlc-svg .node.ok{stroke:var(--color-verified);stroke-width:1.5}
.sdlc-svg .node.sig{stroke:var(--color-signal);stroke-width:1.5}
.sdlc-svg .term{fill:var(--color-dark-2);stroke:var(--color-dark-line-2);stroke-width:1}
.sdlc-svg .bar{fill:var(--color-line)}.sdlc-svg .bar.fill{fill:var(--color-blue)}
.sdlc-svg .e{fill:none;stroke:var(--color-line-2);stroke-width:1.25}
.sdlc-svg .e.ink{stroke:var(--color-ink-2)}
.sdlc-svg .e.thick{stroke-width:2}
.sdlc-svg .e.hot{stroke:var(--color-blue);stroke-width:1.75}
.sdlc-svg .e.dash{stroke-dasharray:3 4}
.sdlc-svg .e.fb{stroke:var(--color-blue);stroke-dasharray:3 4;animation:sdlcDash 1.6s linear infinite}
.sdlc-svg .e.darkline{stroke:var(--color-dark-line)}
.sdlc-svg .ah{fill:var(--color-line-2)}
.sdlc-svg .ah.ink{fill:var(--color-ink-2)}.sdlc-svg .ah.hot,.sdlc-svg .ah.fb{fill:var(--color-blue)}
.sdlc-svg .pn{fill:#fff;stroke:var(--color-ink-2);stroke-width:1.25;transition:fill .34s var(--ease),stroke .34s var(--ease)}
.sdlc-svg .pn.dark{fill:var(--color-ink)}
.sdlc.is-live .sdlc-slide.on .pn{animation:sdlcPulse var(--cyc,6.4s) var(--ease) infinite;animation-delay:var(--nd,0s)}
.sdlc-svg .node.dash{stroke:var(--color-ink-2);stroke-width:1.25;stroke-dasharray:4 3}
/* artifact boxes above nodes & state chips: sequential blue highlight synced to the travelling dot */
.sdlc-svg .ab{color:var(--color-line-2)}
.sdlc-svg .ab rect{fill:var(--color-paper-2);stroke:currentColor;stroke-width:1}
.sdlc-svg .ab text{font-family:var(--font-mono);font-size:10px;fill:var(--color-muted-ink)}
.sdlc.is-live .sdlc-slide.on .ab.glow{animation:sdlcGlowColor var(--cyc,6.4s) infinite;animation-delay:var(--nd,0s)}
.sdlc.is-live .sdlc-slide.on .ab.glow text{animation:sdlcGlowText var(--cyc,6.4s) infinite;animation-delay:var(--nd,0s)}
.sdlc-svg .st{color:var(--color-line-2)}
.sdlc-svg .st rect{fill:#fff;stroke:currentColor;stroke-width:1}
.sdlc-svg .st text{font-family:var(--font-mono);font-size:11px;fill:var(--color-muted-ink)}
.sdlc-svg .st.end text{fill:#fff;font-weight:600}
.sdlc-svg .st.end{color:var(--color-ink)}
.sdlc-svg .st.end rect{fill:var(--color-ink)}
.sdlc-svg .st.end text{fill:#fff}
.sdlc.is-live .sdlc-slide.on .st.glow{animation:sdlcGlowColor var(--cyc,6.4s) infinite;animation-delay:var(--nd,0s)}
.sdlc.is-live .sdlc-slide.on .st.glow:not(.end) text{animation:sdlcGlowText var(--cyc,6.4s) infinite;animation-delay:var(--nd,0s)}
.sdlc-svg .stg{color:var(--color-line-2)}
.sdlc-svg .stg > rect{fill:none;stroke:currentColor;stroke-width:1;stroke-dasharray:3 3}
.sdlc-svg .stg > text{font-family:var(--font-mono);font-size:11px;letter-spacing:.08em;fill:var(--color-muted-ink)}
.sdlc.is-live .sdlc-slide.on .stg.glow{animation:sdlcGlowColor var(--cyc,6.4s) infinite;animation-delay:var(--nd,0s)}
.sdlc.is-live .sdlc-slide.on .stg.glow > text{animation:sdlcGlowText var(--cyc,6.4s) infinite;animation-delay:var(--nd,0s)}
.sdlc.is-live .sdlc-slide.on .st.glow:not(.end) rect{animation:sdlcGlowFill var(--cyc,6.4s) infinite;animation-delay:var(--nd,0s)}
@keyframes sdlcGlowColor{0%,14%{color:var(--color-blue)}22%,100%{color:var(--color-line-2)}}
@keyframes sdlcGlowText{0%,14%{fill:var(--color-blue)}22%,100%{fill:var(--color-muted-ink)}}
@keyframes sdlcGlowFill{0%,14%{fill:#eef1fb}22%,100%{fill:#fff}}
.sdlc.is-live .sdlc-slide.on .pn.dark{animation:none}
@keyframes sdlcPulse{0%,16%,100%{fill:#fff;stroke:var(--color-ink-2)}8%{fill:var(--color-blue);stroke:var(--color-blue)}}
@keyframes sdlcDash{to{stroke-dashoffset:-14}}
.sdlc-svg .dot{fill:var(--color-blue);opacity:0;transition:opacity .3s}
.sdlc-slide.on.motion .sdlc-svg .dot{opacity:1}
.sdlc-slide:not(.on) *{animation-play-state:paused!important}
@media (max-width:1100px){.sdlc-slide{grid-template-columns:250px minmax(0,1fr);gap:20px;padding:28px 24px 22px}.sdlc-slide.overview{padding-top:36px}.sdlc-evidence{grid-template-columns:230px minmax(0,1fr)}.sdlc-ohead{grid-template-columns:1fr;gap:.6rem;align-items:start}}
@media (max-width:760px){
  .sdlc-stage{aspect-ratio:auto}
  .sdlc-slide,.sdlc-slide.overview{grid-template-columns:1fr;grid-template-rows:none;gap:14px;padding:24px 16px 18px}
  .sdlc-main{gap:10px}
  .sdlc-states{flex-wrap:wrap}
  .sdlc-diagram{overflow-x:auto;justify-content:flex-start;padding:6px}
  .sdlc-diagram svg{min-width:640px;height:auto}
  .sdlc-evidence,.sdlc-evidence.shots{grid-template-columns:1fr;height:auto}
  .sdlc-evidence.noimg{flex-direction:column}
  .sdlc-rail .sdlc-lbl.first{margin-top:1rem}
  .sdlc-shot{height:190px}
  .sdlc-ctrl{flex-wrap:wrap;gap:.5rem .75rem}
  .sdlc-tabs{order:2;flex-basis:100%}
  .sdlc-arrows{order:1;margin-left:auto}
  .sdlc-cap{display:none}
  .sdlc-top{font-size:11px}
}
/* plain-level banner (prototype only) */
.proto-plain-banner{position:relative;z-index:101;background:var(--color-ink);color:#fff;font-family:var(--font-mono);font-size:12px;line-height:1.5;letter-spacing:.04em;padding:.42rem 1rem;text-align:center}
.proto-plain-banner span{color:var(--color-dark-muted);margin-left:.75rem}
@media (prefers-reduced-motion:reduce){.sdlc-track{transition:none}.sdlc-svg .e.fb{animation:none}}
"""

JS = r"""
/* ============ SDLC loop carousel ============ */
(function(){
  var root=document.getElementById('sdlc'); if(!root) return;
  var reduced=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var slides=[].slice.call(root.querySelectorAll('.sdlc-slide'));
  var tabs=[].slice.call(root.querySelectorAll('.sdlc-tab'));
  var fills=[].slice.call(root.querySelectorAll('.sdlc-seg i'));
  var track=root.querySelector('.sdlc-track');
  var prev=root.querySelector('[data-sdlc-prev]'), next=root.querySelector('[data-sdlc-next]'), pp=root.querySelector('[data-sdlc-play]');
  var count=root.querySelector('.sdlc-count'), cap=root.querySelector('.sdlc-cap');
  var DUR=7000, i=0, elapsed=0, hovering=false, focused=false, inView=false, userPaused=false;
  var auto=!reduced;
  if(reduced){ root.querySelectorAll('animateMotion').forEach(function(a){a.parentNode&&a.parentNode.removeChild(a);}); }
  function dict(){ return (window.PROTO_I18N||{})[window.__lang||'zh']||{}; }
  function motion(slide,on){ if(reduced) return; slide.querySelectorAll('animateMotion').forEach(function(a){ try{ on?a.beginElement():a.endElement(); }catch(e){} }); if(on) slide.classList.add('motion'); }
  function live(on){ if(reduced) return; slides[i].querySelectorAll('animateMotion').forEach(function(a){ try{ on?a.beginElement():a.endElement(); }catch(e){} }); slides[i].classList.toggle('motion',!!on); }
  function active(){ return auto && inView && !hovering && !focused && !userPaused && !document.hidden; }
  function resume(){
    var f=fills[i]; if(!f) return;
    if(!active()){ if(!auto){ f.style.transition='none'; f.style.width='100%'; } return; }
    if(elapsed>=99.5) elapsed=0;
    var rem=Math.max(400, DUR*(1-elapsed/100));
    f.style.transition='none'; f.style.width=elapsed+'%'; void f.offsetWidth;
    f.style.transition='width '+rem+'ms linear'; f.style.width='100%';
    live(true);
  }
  function pause(reset){
    var f=fills[i]; if(!f) return;
    if(!auto){ f.style.transition='none'; f.style.width='100%'; return; }
    if(reset){ elapsed=0; }
    else { try{ var w=f.getBoundingClientRect().width, pw=f.parentElement.getBoundingClientRect().width; if(pw>0) elapsed=Math.min(99, w/pw*100); }catch(e){} }
    f.style.transition='none'; f.style.width=(reset?0:elapsed)+'%';
    live(false);
  }
  function a11y(){
    var d=dict(), n=i+1, t=slides.length;
    root.setAttribute('aria-label', d['sdlc.a11y.region']||'Fenix SDLC loop');
    slides.forEach(function(s,k){ s.setAttribute('aria-label', (d['sdlc.a11y.slide']||'Slide {n} of {t}').replace('{n}',k+1).replace('{t}',t)); });
    [prev,next,pp,root.querySelector('[data-sdlc-fs]'),root.querySelector('[data-sdlc-restore]')].forEach(function(b){ if(!b) return; var k=b.getAttribute('data-sdlk')||b.getAttribute('data-sdlc-k'); if(k&&d[k]){ b.setAttribute('aria-label',d[k]); b.title=d[k]; } });
    if(pp) pp.setAttribute('aria-pressed', userPaused?'true':'false');
    if(cap) cap.textContent=tabs[i]?tabs[i].textContent.trim():'';
  }
  function paint(){
    track.style.transform='translateX(-'+(i*100)+'%)';
    slides.forEach(function(s,k){ var on=k===i; s.classList.toggle('on',on); s.setAttribute('aria-hidden',on?'false':'true'); if(!on){ motion(s,false); s.classList.remove('motion'); } });
    tabs.forEach(function(t,k){ var on=k===i; t.classList.toggle('on',on); t.setAttribute('aria-selected',on?'true':'false'); t.tabIndex=on?0:-1; if(on){ var tc=t.parentElement; try{ var tr=t.getBoundingClientRect(), tcr=tc.getBoundingClientRect(); tc.scrollTo({left:tr.left-tcr.left+tc.scrollLeft-(tc.clientWidth-tr.width)/2, behavior:reduced?'auto':'smooth'}); }catch(e){} } });
    fills.forEach(function(f,k){ f.style.transition='none'; f.style.width='0%'; f.parentElement.classList.toggle('on',k===i); });
    if(count) count.textContent=(i+1<10?'0':'')+(i+1)+' / '+(slides.length<10?'0':'')+slides.length;
    a11y(); resume();
  }
  function go(n,user){ pause(true); i=((n%slides.length)+slides.length)%slides.length; paint(); }
  fills.forEach(function(f){ f.addEventListener('transitionend',function(e){ if(e.propertyName!=='width'||f!==fills[i]) return; if(active()) go(i+1); }); });
  if(next) next.addEventListener('click',function(){ go(i+1,true); });
  if(prev) prev.addEventListener('click',function(){ go(i-1,true); });
  tabs.forEach(function(t,k){ t.addEventListener('click',function(){ go(k,true); }); t.addEventListener('keydown',function(e){ if(e.key==='ArrowRight'){ go(i+1,true); tabs[i].focus(); } else if(e.key==='ArrowLeft'){ go(i-1,true); tabs[i].focus(); } else if(e.key==='Home'){ go(0,true); tabs[i].focus(); } else if(e.key==='End'){ go(slides.length-1,true); tabs[i].focus(); } e.stopPropagation(); }); });
  if(pp) pp.addEventListener('click',function(){ userPaused=!userPaused; a11y(); if(userPaused) pause(false); else resume(); });
  root.addEventListener('mouseenter',function(){ hovering=true; pause(false); });
  root.addEventListener('mouseleave',function(){ hovering=false; resume(); });
  root.addEventListener('focusin',function(){ focused=true; pause(false); });
  root.addEventListener('focusout',function(){ focused=false; setTimeout(function(){ if(!root.contains(document.activeElement)) resume(); },0); });
  document.addEventListener('visibilitychange',function(){ if(document.hidden) pause(false); else resume(); });
  /* keyboard: inside the carousel normally; anywhere while in PPT (fullscreen) mode */
  document.addEventListener('keydown',function(e){
    if(!fsOn() && !root.contains(e.target)) return;
    if(e.key==='ArrowRight'||(fsOn()&&(e.key==='PageDown'||e.key===' '))){ go(i+1,true); e.preventDefault(); }
    else if(e.key==='ArrowLeft'||(fsOn()&&e.key==='PageUp')){ go(i-1,true); e.preventDefault(); }
    else if(e.key==='Escape'&&root.classList.contains('fs')){ fsExit(); }
  });
  /* PPT (fullscreen) mode: proportional scaling from the 1280x720 design box; wheel flips pages */
  var fsBtn=root.querySelector('[data-sdlc-fs]');
  function fsOn(){ return document.fullscreenElement===root || root.classList.contains('fs'); }
  function fsFit(){ if(!fsOn()) return; var z=Math.min(window.innerWidth/1280, window.innerHeight/720); root.style.setProperty('--fsz',z); root.style.setProperty('--fsw',(1280*z)+'px'); root.style.setProperty('--fsh',(720*z)+'px'); }
  function fsExit(){ if(document.fullscreenElement===root){ if(document.exitFullscreen) document.exitFullscreen(); } else { root.classList.remove('fs'); document.body.classList.remove('sdlc-fs'); document.documentElement.style.overflow=''; } fsSync(); }
  function fsEnterFallback(){ root.classList.add('fs'); document.body.classList.add('sdlc-fs'); document.documentElement.style.overflow='hidden'; fsFit(); fsSync(); }
  function fsSync(){ if(fsBtn) fsBtn.setAttribute('aria-pressed', fsOn()?'true':'false'); }
  var fsRestoreBtn=root.querySelector('[data-sdlc-restore]');
  function fsExitAll(){ if(!document.fullscreenElement||!document.exitFullscreen){ fsExit(); return; } fsRestoring=true; var first=document.exitFullscreen(); var step2=function(){ if(document.fullscreenElement&&document.exitFullscreen){ document.exitFullscreen(); } else { fsRestoring=false; fsSync(); } }; if(first&&first.then) first.then(function(){ setTimeout(step2,0); }); else setTimeout(step2,0); }
  if(fsRestoreBtn) fsRestoreBtn.addEventListener('click',function(e){ e.stopPropagation(); fsExitAll(); });
  if(fsBtn) fsBtn.addEventListener('click',function(){ if(fsOn()){ fsExit(); return; } if(root.requestFullscreen){ var pr=root.requestFullscreen(); if(pr&&pr.catch) pr.catch(function(){ fsEnterFallback(); }); } else fsEnterFallback(); });
  document.addEventListener('fullscreenchange',function(){ fsFit(); fsSync(); });
  window.addEventListener('resize',fsFit);
  /* image lightbox while in PPT mode: hand the fullscreen layer to the lightbox, take it back when it closes */
  var lb=document.getElementById('lb'), lbOwnsFs=false;
  if(lb){
    new MutationObserver(function(){
      var on=lb.classList.contains('on');
      if(on && !lbOwnsFs && (fsOn() || root.classList.contains('fs'))){
        lbOwnsFs=true;
        if(document.fullscreenElement===root && lb.requestFullscreen){ var pr=lb.requestFullscreen(); if(pr&&pr.catch) pr.catch(function(){ lbOwnsFs=false; }); }
      } else if(!on && lbOwnsFs){
        lbOwnsFs=false;
        if(document.fullscreenElement===lb){
          if(root.requestFullscreen){ var pr2=root.requestFullscreen(); if(pr2&&pr2.catch) pr2.catch(function(){ if(document.exitFullscreen) document.exitFullscreen(); }); }
          else if(document.exitFullscreen){ document.exitFullscreen(); }
        }
        fsFit(); fsSync();
      }
    }).observe(lb,{attributes:true,attributeFilter:['class']});
  }
  var wl=0; root.addEventListener('wheel',function(e){ if(!fsOn()) return; e.preventDefault(); var now=Date.now(); if(now-wl<500||Math.abs(e.deltaY)<12) return; wl=now; go(i+(e.deltaY>0?1:-1),true); },{passive:false});
  var sx=null; root.addEventListener('pointerdown',function(e){ if(e.pointerType==='touch') sx=e.clientX; },{passive:true});
  root.addEventListener('pointerup',function(e){ if(sx===null) return; var dx=e.clientX-sx; sx=null; if(Math.abs(dx)>40) go(i+(dx<0?1:-1),true); },{passive:true});
  /* hooks for the image lightbox: pause autoplay while an image is open, resume after it closes */
  var lbHold=false;
  window.__sdlcCarouselPause=function(){ lbHold=true; pause(false); };
  window.__sdlcCarouselResume=function(){ lbHold=false; resume(); };
  var _active=active; active=function(){ return !lbHold && _active(); };
  if('IntersectionObserver' in window){
    new IntersectionObserver(function(es){ es.forEach(function(e){ inView=e.isIntersecting; root.classList.toggle('is-live',root.classList.contains('is-live')||inView); if(inView) resume(); else pause(false); }); },{threshold:.15}).observe(root);
  } else { inView=true; root.classList.add('is-live'); }
  /* language switch → refresh a11y strings & caption */
  var mo=new MutationObserver(function(){ a11y(); });
  tabs.forEach(function(t){ mo.observe(t,{childList:true,subtree:true,characterData:true}); });
  paint();
})();
"""

A11Y = {
    "sdlc.a11y.region": L("Fenix 工作原理：SDLC 闭环轮播", "How Fenix works: SDLC loop carousel"),
    "sdlc.a11y.slide": L("第 {n} 页，共 {t} 页", "Slide {n} of {t}"),
    "sdlc.ctrl.prev": L("上一页", "Previous slide"),
    "sdlc.ctrl.next": L("下一页", "Next slide"),
    "sdlc.ctrl.play": L("暂停 / 继续自动播放", "Pause / resume autoplay"),
    "sdlc.ctrl.fs": L("全屏播放（← → 或滚轮翻页，Esc 退出）", "Play fullscreen (← → or wheel to flip, Esc to exit)"),
    "sdlc.ctrl.restore": L("退出全屏", "Exit fullscreen"),
}


def main():
    """Regenerate the carousel inside the truth source: the base already carries a frozen
    carousel (style#sdlc-css / figure#sdlc / script#sdlc-js / sdlc.* i18n keys); replace those
    blocks in place so the rest of the page is never touched."""
    base = BASE.read_text(encoding="utf-8")
    figure = build_html()
    for k, v in A11Y.items():
        reg(k, v)
    figure = figure.replace('data-sdlc-play aria-pressed', 'data-sdlc-play data-sdlc-k="sdlc.ctrl.play" aria-pressed')
    figure = figure.replace('data-sdlc-prev>', 'data-sdlc-prev data-sdlc-k="sdlc.ctrl.prev">')
    figure = figure.replace('data-sdlc-next>', 'data-sdlc-next data-sdlc-k="sdlc.ctrl.next">')
    out = base

    # 1) CSS block
    m = re.search(r'<style id="sdlc-css">.*?</style>\n', out, re.S); assert m, "sdlc css block not found"
    out = out[:m.start()] + "<style id=\"sdlc-css\">" + CSS + "</style>\n" + out[m.end():]
    # 2) HTML figure
    fstart = out.index('<figure class="sdlc rv" id="sdlc"')
    # balanced <figure>…</figure> scan (the carousel contains nested <figure class="sdlc-shot">)
    depth, pos = 0, fstart
    for mm in re.finditer(r'<(/?)figure\b[^>]*>', out[fstart:]):
        depth += -1 if mm.group(1) else 1
        if depth == 0:
            fend = fstart + mm.end(); break
    else:
        raise SystemExit("sdlc figure end not found")
    out = out[:fstart] + figure + out[fend:]
    # 3) i18n: drop old sdlc.* keys, insert the regenerated set
    for lang in ("zh", "en"):
        i = out.index(f'  "{lang}": {{\n'); j = out.index('\n  }', i); blk = out[i:j]
        blk = re.sub(r'    "sdlc\.[^"]*": (?:[^"\n]|"(?:[^"\\]|\\.)*")*,\n(?=    "sdlc\.|    "[^s])', '', blk)  # no-op guard
        lines = [ln for ln in blk.split('\n') if not ln.startswith('    "sdlc.')]
        blk = '\n'.join(lines)
        keys = "".join("    " + json.dumps(k, ensure_ascii=False) + ": " + json.dumps(v, ensure_ascii=False) + ",\n" for k, v in I18N[lang].items() if k.startswith("sdlc."))
        marker = f'  "{lang}": {{\n'
        blk = blk.replace(marker, marker + keys, 1)
        out = out[:i] + blk + out[j:]
    # 4) JS block
    m = re.search(r'<script id="sdlc-js">.*?</script>\n', out, re.S); assert m, "sdlc js block not found"
    out = out[:m.start()] + "<script id=\"sdlc-js\">" + JS + "</script>\n" + out[m.end():]
    # 4c) annotation round 1 · home-problem-body: the "read more" link goes to the 使用场景 page, not dev.to
    for lang, new_txt in (("zh", "阅读：Fenix 的使用场景"), ("en", "Read: Why Fenix")):
        old_line = json.dumps("p1.link", ensure_ascii=False) + ": " + json.dumps({"zh": "阅读完整复盘：The Software Entropy in the AI Era", "en": "Read: The Software Entropy in the AI Era"}[lang], ensure_ascii=False)
        assert out.count(old_line) == 1, ("p1.link dict", lang)
        out = out.replace(old_line, json.dumps("p1.link", ensure_ascii=False) + ": " + json.dumps(new_txt, ensure_ascii=False))
    old_a = '<a class="more" href="https://dev.to/luistak/the-software-entropy-in-the-ai-era-1ok7" target="_blank" rel="noopener" style="margin-top:1.1rem"><span data-i18n="p1.link">阅读完整复盘：The Software Entropy in the AI Era</span>'
    new_a = '<a class="more" href="why.html" style="margin-top:1.1rem"><span data-i18n="p1.link">阅读：Fenix 的使用场景</span>'
    assert out.count(old_a) == 1, "p1 link anchor"
    out = out.replace(old_a, new_a)
    # 5) plain-level banner (draft only; stripped again at §6 入库)
    assert out.count("<body>") == 1
    banner = ('<div class="proto-plain-banner" role="note" data-proto-id="proto-plain-banner">仿样原型 · 视觉参照、无约束力'
              '<span>纯 HTML/CSS 仿样 · 不进入 UI 真相源绑定</span></div>\n')
    out = out.replace("<body>", "<body>\n" + banner, 1)
    css_banner = "\n/* plain-level banner (prototype only) */\n.proto-plain-banner{position:relative;z-index:101;background:var(--color-ink);color:#fff;font-family:var(--font-mono);font-size:12px;line-height:1.5;letter-spacing:.04em;padding:.42rem 1rem;text-align:center}\n.proto-plain-banner span{color:var(--color-dark-muted);margin-left:.75rem}\n"
    out = out.replace('<style id="sdlc-css">', '<style id="sdlc-css">' + css_banner, 1)

    OUT.write_text(out, encoding="utf-8")
    print(f"wrote {OUT} ({len(out):,} bytes); i18n keys zh={len(I18N['zh'])} en={len(I18N['en'])}")
    missing = set(I18N["zh"]) ^ set(I18N["en"])
    if missing:
        print("I18N KEY DRIFT:", sorted(missing))
    ids = re.findall(r'data-proto-id="([^"]+)"', out)
    new = sorted({a for a in ids if a.startswith("home-sdlc")})
    print(f"sdlc anchors ({len(new)}):", ", ".join(new))


if __name__ == "__main__":
    main()
