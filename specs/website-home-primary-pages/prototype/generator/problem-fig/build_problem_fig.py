#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_problem_fig.py · 首页「01 · 问题」配图：前提反转（精简版）

来源：why 页 THE INVERTED PREMISE 区块的 FIG. 3（一个下午的时间去向）与 FIG. 4（两行 SDLC 对比）。
精简为一张 16:9 图：上半 = 一个下午里 AI 生成只占一小段，其余是等待与人的审查；
下半 = 传统 SDLC 的「构建·数周」被 AI 压成「构建·几小时」，两侧人速环节成为新瓶颈，
中间留下「省下的时间去了哪里？」的空洞——这正是左侧文案「跨提交累积成系统性代理熵」的图证。

语法沿用首页 hero 动态图：细黑线 1.25px、方形节点、IBM Plex Mono 大写题注、Archivo 节点标题、
#0F35E0 蓝只用于「AI 生成」与高亮；输出 SVG（vector，可再栅格化）。
用法：python3 generator/build_problem_fig.py  → fig.svg（本目录），再 rasterize 为 assets/home-problem-premise.png
"""
import pathlib, html as H, sys

# ------------------------------------------------------------------ i18n
# Every visible string in zh / en. LANG from argv: build_problem_fig.py [zh|en]  (default zh)
LANG = (sys.argv[1] if len(sys.argv) > 1 else "zh").strip().lower()
T = {
  "kicker":      ("FENIX · THE INVERTED PREMISE", "FENIX · THE INVERTED PREMISE"),
  "title":       ("真正让 AI 写代码的时间，只是研发工作的一小部分", "Time AI spends writing code is only a small part of the work"),
  "lg.gen":      ("AI 生成", "AI writes"),
  "lg.wait":     ("等待", "Waiting"),
  "lg.rev":      ("人的审查", "Human review"),
  "rev":         ("审查", "Review"),
  "wait":        ("等待 / 排队", "Waiting / queued"),
  "axis.note":   ("写代码省下的时间，变成了等待与审查", "Time saved on writing code turned into waiting and review"),
  "rowA":        ("传统 SDLC · 构建以周计，整条流程按它设计", "Traditional SDLC · build measured in weeks, the whole process designed around it"),
  "rowB":        ("AI 之后 · 构建坍缩为几小时，其余环节仍是人类速度", "With AI · build collapses to hours, every other step still runs at human speed"),
  "plan":        ("规划", "Plan"), "design": ("设计", "Design"),
  "build.weeks": ("构建 · 数周", "Build · weeks"),
  "test":        ("测试", "Test"), "deploy": ("部署", "Deploy"), "maintain": ("维护", "Maintain"),
  "build.hours": ("构建 · 几小时", "Build · hours"),
  "gap":         ("省下的时间去了哪里？", "Where did the saved time go?"),
  "bottleneck":  ("新瓶颈 · 仍以人类速度运转", "New bottleneck · still at human speed"),
  "note":        ("深色框：仍以人类速度运转的环节。构建不再是约束，它周围的人速步骤才是；中间的空洞，就是被审查与等待吃掉的产量。",
                  "Dark boxes: steps that still run at human speed. Build is no longer the constraint; the human-speed steps around it are. The hollow in the middle is the output eaten by review and waiting."),
  "cap":         ("FIG. 2 / 前提反转：AI 只压缩了构建，交接、审查、审批与部署原封不动",
                  "FIG. 2 / THE INVERTED PREMISE: AI COMPRESSED ONLY BUILD; HANDOFFS, REVIEW, APPROVAL AND DEPLOYMENT ARE UNTOUCHED"),
  "src":         ("归纳自 ANTHROPIC · THE AI-NATIVE SDLC PLAYBOOK", "ADAPTED FROM ANTHROPIC · THE AI-NATIVE SDLC PLAYBOOK"),
  "aria.t":      ("前提反转：AI 只压缩了构建，周围以人类速度运转的环节成为新瓶颈", "The inverted premise: AI compressed only build; the human-speed steps around it became the new bottleneck"),
  "aria.d":      ("上图：一个下午的时间里，AI 生成代码只占一小段，其余是等待与人的审查。下图：传统 SDLC 中按周计的构建被 AI 压缩为几小时，规划、设计、测试、部署仍以人类速度运转，成为新瓶颈；中间留下省下的时间的空洞。",
                  "Top: across one afternoon, AI-generated code is only a small slice; the rest is waiting and human review. Bottom: the weeks-long build of a traditional SDLC is compressed by AI into hours, while planning, design, testing and deployment still run at human speed and become the new bottleneck, leaving a hollow where the saved time went."),
}
def t(k): return T[k][0 if LANG == "zh" else 1]
# English runs longer: scale all type down ~8% in EN so nothing overflows
TS = 1.0 if LANG == "zh" else 0.92

W, Hh = 1200, 675          # 16:9
PX = 24                     # side padding (bars/ticks run inside PX..W-PX)
INK, INK2, MUT, MUT2, LINE, L2, PAPER, BLUE, DARK = "#000000", "#1C2127", "#5F6B7C", "#7C8797", "#D3D8DE", "#B6BDC7", "#F6F7F9", "#0F35E0", "#1C2127"
MONO, SANS = "IBM Plex Mono, monospace", "Archivo, sans-serif"
o = []
def add(s): o.append(s)
def text(x, y, s, cls="", anchor=None, size=None, weight=None, family=None, fill=None, extra=""):
    a = [f'x="{x}"', f'y="{y}"']
    if cls: a.append(f'class="{cls}"')
    if anchor: a.append(f'text-anchor="{anchor}"')
    if size: a.append(f'font-size="{round(size*TS,1)}"')
    if weight: a.append(f'font-weight="{weight}"')
    if family: a.append(f'font-family="{family}"')
    if fill: a.append(f'fill="{fill}"')
    add(f'<text {" ".join(a)}{(" "+extra) if extra else ""}>{H.escape(s)}</text>')
def rect(x, y, w, h, fill="#fff", stroke=INK2, sw=1.25, rx=2, dash=None, extra=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}{(" "+extra) if extra else ""}/>')
def line(x1, y1, x2, y2, stroke=LINE, sw=1, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<path d="M{x1},{y1} L{x2},{y2}" stroke="{stroke}" stroke-width="{sw}" fill="none"{d}/>')
def arrow_down(x, y1, y2, stroke=INK2):
    add(f'<path d="M{x},{y1} V{y2-8}" stroke="{stroke}" stroke-width="1.25" fill="none"/>')
    add(f'<path d="M-5,-3.5 L5,0 L-5,3.5 Z" transform="translate({x},{y2}) rotate(90)" fill="{stroke}"/>')

# ---------- canvas + frame caption (hero grammar: kicker top-left, source top-right, rule + FIG caption bottom)
add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {Hh}" width="{W}" height="{Hh}" role="img" aria-labelledby="pf-t pf-d">')
add(f'<title id="pf-t">{H.escape(t("aria.t"))}</title>')
add(f'<desc id="pf-d">{H.escape(t("aria.d"))}</desc>')
text(PX, 16, t("kicker"), size=11, family=MONO, fill=MUT, extra='letter-spacing="1.2"')
text(W - PX, 16, "DEV.ICYFENIX.CN", size=11, family=MONO, fill=MUT, anchor="end", extra='letter-spacing="1.2"')

# ============================== 上半：一个下午（FIG. 3 精简）
TY = 52                     # timeline top
text(PX, TY, t("title"), size=17, weight=600, family=SANS, fill=INK)
# legend (right)
items = [(t("lg.gen"), BLUE), (t("lg.wait"), LINE), (t("lg.rev"), INK2)]
total = sum(13 * len(l) + 28 for l, _ in items)
lx = W - PX - total
for lab, col in items:
    tw = 13 * len(lab) + 28
    add(f'<rect x="{lx}" y="{TY-13}" width="14" height="14" rx="2" fill="{col}" stroke="{"#fff" if col==LINE else "none"}"/>')
    text(lx + 20, TY - 2, lab, size=11, family=SANS, fill=MUT)
    lx += tw
# bar: 14:00 → 18:00, x 0..1200 ; segments (fraction start, fraction end, kind)
BW = W - 2 * PX
segs = [(0.00, 0.06, "gen"), (0.06, 0.12, "wait"), (0.12, 0.23, "rev"), (0.23, 0.27, "gen"), (0.27, 0.33, "wait"),
        (0.33, 0.40, "rev"), (0.40, 0.50, "wait"), (0.50, 0.55, "gen"), (0.55, 0.60, "wait"), (0.60, 0.70, "rev"),
        (0.70, 0.77, "wait"), (0.77, 0.81, "gen"), (0.81, 0.86, "wait"), (0.86, 0.95, "rev"), (0.95, 1.00, "gen")]
BY, BH = TY + 22, 58
colmap = {"gen": BLUE, "wait": LINE, "rev": INK2}
for a, b, k in segs:
    rect(PX + a * BW, BY, (b - a) * BW, BH, fill=colmap[k], stroke="#fff", sw=1, rx=0)
# in-segment labels for review blocks
for a, b, k in segs:
    if k == "rev" and (b - a) * W > 52:
        text(PX + (a + b) / 2 * BW, BY + BH / 2 + 5, t("rev"), size=13, weight=600, family=SANS, fill="#fff", anchor="middle")
    if k == "wait" and (b - a) * W > 110:
        text(PX + (a + b) / 2 * BW, BY + BH / 2 + 5, t("wait"), size=11, family=SANS, fill=MUT, anchor="middle")
# axis ticks
line(PX, BY + BH + 14, W - PX, BY + BH + 14, stroke=L2, sw=1)
for i, lab in enumerate(["14:00", "15:00", "16:00", "17:00", "18:00"]):
    x = PX + i * BW / 4
    line(x, BY + BH + 10, x, BY + BH + 18, stroke=L2)
    text(x, BY + BH + 34, lab, size=11, family=MONO, fill=MUT2, anchor="middle")
text(W / 2, BY + BH + 58, t("axis.note"), size=12, family=SANS, fill=MUT, anchor="middle")

# ============================== 连接：省下的时间去哪了
arrow_down(W / 2, BY + BH + 70, BY + BH + 96, stroke=INK2)

# ============================== 下半：两行 SDLC（FIG. 4 精简）
RY = BY + BH + 118          # row A label y
text(PX, RY, t("rowA"), size=12, family=MONO, fill=MUT, extra='letter-spacing=".4"')
AY, AHh = RY + 16, 78       # row A boxes top/height
steps = [(t("plan"), 0.00, 0.17), (t("design"), 0.18, 0.33), (t("build.weeks"), 0.34, 0.66), (t("test"), 0.67, 0.83), (t("deploy"), 0.84, 0.92), (t("maintain"), 0.93, 1.00)]
for i, (lab, a, b) in enumerate(steps):
    dark = lab in T["build.weeks"]
    rect(PX + a * BW, AY, (b - a) * BW, AHh, fill=(DARK if dark else PAPER), stroke=(DARK if dark else L2), sw=1.25, rx=3)
    text(PX + (a + b) / 2 * BW, AY + AHh / 2 + 7, lab, size=17, weight=600, family=SANS, fill=("#fff" if dark else INK), anchor="middle")

BYS = AY + AHh + 58
text(PX, BYS - 8, t("rowB"), size=12, family=MONO, fill=MUT, extra='letter-spacing=".4"')
BBY, BBH = BYS + 8, 78
steps2 = [(t("plan"), 0.00, 0.17, "human"), (t("design"), 0.18, 0.33, "human"), (t("build.hours"), 0.34, 0.39, "gen"),
          (None, 0.40, 0.66, "gap"), (t("test"), 0.67, 0.83, "human"), (t("deploy"), 0.84, 0.92, "human"), (t("maintain"), 0.93, 1.00, "human")]
for lab, a, b, k in steps2:
    if k == "human":
        rect(PX + a * BW, BBY, (b - a) * BW, BBH, fill="#fff", stroke=INK2, sw=1.6, rx=3)
        text(PX + (a + b) / 2 * BW, BBY + BBH / 2 + 7, lab, size=17, weight=600, family=SANS, fill=INK, anchor="middle")
    elif k == "gen":
        rect(PX + a * BW, BBY, (b - a) * BW, BBH, fill=BLUE, stroke=BLUE, sw=1.6, rx=3)
    else:
        rect(PX + a * BW, BBY, (b - a) * BW, BBH, fill="none", stroke=L2, sw=1.25, rx=3, dash="5 4")
        text(PX + (a + b) / 2 * BW, BBY + BBH / 2 + 7, t("gap"), size=16, family=SANS, fill=MUT, anchor="middle")
# labels under row B: build-hours under the blue block; bottleneck markers under the human blocks flanking it
gen_a, gen_b = 0.34, 0.39
text(PX + (gen_a + gen_b) / 2 * BW, BBY + BBH + 24, t("build.hours"), size=11, family=MONO, fill=BLUE, anchor="middle")
for a, b in [(0.00, 0.33), (0.67, 1.00)]:
    x1, x2 = PX + a * BW + 2, PX + b * BW - 2
    add(f'<path d="M{x1},{BBY+BBH+12} V{BBY+BBH+20} H{x2} V{BBY+BBH+12}" stroke="{INK2}" stroke-width="1.25" fill="none"/>')
    text((x1 + x2) / 2, BBY + BBH + 38, t("bottleneck"), size=12, weight=600, family=SANS, fill=INK, anchor="middle")
text(PX, BBY + BBH + 68, t("note"), size=12, family=SANS, fill=MUT)

# ---------- footer rule + caption (hero grammar)
add(f'<path d="M0,{Hh-40} H{W}" stroke="{LINE}" stroke-width="1"/>')
text(PX, Hh - 20, t("cap"), size=11, family=MONO, fill=MUT2, extra='letter-spacing=".8"')
text(W - PX, Hh - 20, t("src"), size=11, family=MONO, fill=MUT2, anchor="end", extra='letter-spacing=".8"')
add("</svg>")
out = pathlib.Path(__file__).resolve().parent / f"fig-{LANG}.svg"
out.write_text("\n".join(o), encoding="utf-8")
print("wrote", out, out.stat().st_size, "bytes")
