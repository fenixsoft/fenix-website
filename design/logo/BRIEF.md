# Fenix Harness logo 重设计 · 第二轮（非字母型）

> 反馈：① 字母型（d）不合适，要字母型以外的风格；② 网站标题固定为 **Fenix Harness**，且各方案的标题字体/字重/风格要拉开差异。
> 第一轮记录见文末存档。

## 本轮三个概念（类型各不相同，字标各不相同）

| | 名称 | 类型 | 一句话 | 字标处理 | 诚实风险 |
|---|---|---|---|---|---|
| **A**（推荐） | **Carabiner 登山扣** | 象形 | 一只带门的环：循环有门禁，Harness 本义就是挂扣系统。 | `FENIX HARNESS` 全大写，Archivo 600，宽字距（+12%），机构感、技术感。 | 象形物件，需要"被学习"它是登山扣；小尺寸只剩"带缺口的环"。 |
| B | **Loop & Spec 环扣方** | 抽象互扣 | 循环（圆环）穿在 SPEC（方框）上：循环被规格束缚。 | `Fenix` 衬线正体 + `Harness` 衬线斜体（站点内嵌 Instrument Serif），编辑感、克制。 | 与"链环/连接"类标志同族；16 px 下圆与方糊成一团，32 px 起才清晰。 |
| C | **Trefoil 三叶结** | 抽象结 | 三道工序（SPEC→实现→验证）编成一条不断的带子；是现有扭带的平面演进。 | `FENIX` 粗大写 + `HARNESS` 墨色胶囊 + 等宽标语 `THE AI-NATIVE SDLC`（现有锁定标的精修版）。 | 读作"结/三叶结"（ Celtic/trinity 联想）；是三者中最接近旧标志的保守选项。 |

**推荐 A**：唯一把"门"（质量门禁）画进标志的方案，"Harness" 直接对应登山扣，开发工具类别里无人使用，32 px 起一眼可辨，反白/单色/圆形裁切均成立。

## 本轮探索但放弃的方向（草图见 `renders/sketch-06..13.png`）

横向 D 形登山扣（读成字母 D）、椭圆登山扣（读成 0）、参数化三叶结（曲线自相切、带子粘连）、环上方珠/菱形珠（读成珍珠戒指）、带直杆的环（读成 CI）、几何翅膀/羽毛（读成对勾）、凤凰/衔尾鸟/螺旋/缎带（第一轮已否决：撞 Fuchsia/PyTorch/Debian 或读成角/6/Q）。

## 构造与测试

- A 登山扣：高 212、宽 132 的圆角框（r 44、带 32），左脊外弓 9 单位；右侧为直门：门杆与带同宽、顶端圆角、与框的 seat 留 24 单位门缝；hinge 处门杆并入框。`svg_audit` 100/100。
- B 环扣方：圆环 R50/带 26 穿过方框（164²、r30、带 24）左壁；下穿越处切圆环、上穿越处切方壁（evenodd 精确裁切，无缝）。`svg_audit` 99/100。
- C 三叶结：内等边三角形（r 0.56）+ 三条三次贝塞尔外瓣构成的对称三叶结，三处 60° 穿越，under 段按"完全让开 + 6 单位缝"切断，切口边缘吸附到 15° 整数角。`svg_audit` 98/100，205 锚点（套件阶段改写为贝塞尔）。
- 测试表（`renders/preview-r2.png`）：A 在 16 px 仍是"带缺口的环"，32 px 起清晰；B 16 px 成团，32 px 起可辨；C 16 px 三瓣可辨，缝在 32 px 消失（渐进披露）。反白版因 irradiation 略重，套件阶段减细 2–5%。镜像/倒置无不良读意。
- 字标全部轮廓化（无 `<text>`）：Archivo / Instrument Serif / IBM Plex Mono 均为站点原型内嵌字体（OFL）。

## 文件

- `fenixharness-logo-concepts-r2.png`：概念总览（灰度，真实 64/32/16 px）。
- `header-mockup-r2.png`：真实原型页头/页脚实景对照（现状 vs A/B/C，标题统一 Fenix Harness）。
- `colour-hints-r2.png`：三者色彩提示（品红 symbol + 墨色字标 / 品红底反白 / 深底反白）。
- `concepts/`：`a-carabiner-v3.svg`、`c-interlock-v3.svg`、`c-trefoil-v4.svg`（symbol 母版）；`{a,b,c}-lockup-{r2,white-r2,color-r2,tight-r2,white-tight-r2,color-tight-r2}.svg`；字标部件 `wm-*.svg`、`tag-c-mono.svg`。
- `tools/`：`build_round2.py`（登山扣 / 环扣方）、`build_trefoil.py`（三叶结）、`wordmark.py`（字体→轮廓，支持 woff2/可变字重/字距）、`lockup2.py`（多段字标 + 胶囊 + 标语合成）、`tighten.py`（按 getBBox 紧裁切）。

## 下一步

选定方向后出套件：色板（含反白减细）、横/竖锁定标、小尺寸简化版、favicon + app icon + web icon、行业实景演示板、一页使用指南；然后替换原型里的 `logo-64.png` 与页头/页脚锁定标（标题保持 Fenix Harness），重建站点并验证。

---

# 存档：第一轮（字母型，已否决）


> 方法：`logo-design` skill（kaankiziltug/logo-design-skill @ 9e92d67，已安装到 `/root/.dsh/skills/logo-design`）。
> 本轮停在**概念检查点**：只出三个概念 + 推荐，不建套件（kit）。选定方向后再做 Phase 7。

## 1. 简报

| 项 | 内容 |
|---|---|
| **Summary** | Fenix Harness（Fenix Loop Engineering Framework）：Harness 中立、AI 原生的软件开发闭环框架，SPEC 驱动、循环验证、质量门禁、知识蒸馏，对抗 AI 时代的软件熵增。 |
| **Audience** | 开发者 / 技术负责人 / 用 AI Agent 写代码的工程团队；开源社区。接触点：官网页头（标志约 32–42 px + 字标）、favicon（16 px）、GitHub 头像/社交卡、文档、终端/CLI、dashboard。 |
| **品牌形容词** | 克制（disciplined）、清晰（lucid）、持续运转（continuous）、可验证（trustworthy）、现代。**避免**：火气/激进、可爱、通用 AI 味（✦ 星芒）、企业蓝。 |
| **Promise / 大创意** | 每一轮循环都回到门口受检：质量由收敛保证（"质量由循环收敛保证"，摘自站点 footer 文案）。 |
| **竞争地貌** | developer-tools 类别（库内 295 枚）：abstract 25% / pictorial 22% / combination 22% / letterform 11%；颜色 multi 28% / blue 19% / mono 16%，**pink 0.7% / purple 4.4%**（品红是空地）。陈词：括号与代码、六边形、节点图、立方体、火焰（Firebase/PyTorch/CodeIgniter/Prometheus…）、∞/折叠缎带（Visual Studio、Redux）、机器人、星芒。 |
| **标志类型假设** | 名字短、尚未广为人知 → 以字标为主导的组合标（symbol + wordmark）；symbol 需在 16 px 独立成立（favicon/avatar 优先）。 |
| **必须成立** | 16 px favicon、32–42 px 页头、深色页头/页脚反白、圆形头像裁切、GitHub README、单色印刷。 |
| **约束** | 保留品红色相家族（站点配色宪法 `orchid-aurora`，`--ember #B8409A`）；不绑定制式 Harness 品牌；禁 emoji；全站禁长破折号。 |
| **成功标准** | 16 px 仍可辨；与 Visual Studio/PyTorch/Fuchsia/npm 等无撞形；读起来"克制、清晰、持续"。 |
| **决策人 / 交付** | 用户本人；本轮交付：概念总览图 + 页头实景对照 + 概念 SVG；选定后再出完整套件。 |

### 我做的假设（欢迎纠正）

1. 字标用产品本名 **`fenixd`**（小写，与 CLI 命令一致），替换现有 "FENIX HARNESS · THE AI-NATIVE SDLC" 锁定标；若要 Title case（`Fenix Harness`）可一键切换。
2. 字标沿用站点已内嵌的 **Archivo** 可变字体（OFL 许可，允许 logo 使用），取字重 650 并收紧字距，已转为轮廓路径（无 `<text>`）。
3. 品红 `#B8409A` 作为 symbol 品牌色，字标用墨色 `#111827`；渐变暂不进入标志（套件阶段可做"极光渐变"的次级版本）。
4. 保留旧标志的"循环"理念与色相，不保留其 3D 缎带形体（见下）。

## 2. 现有标志诊断与资产审计

- **现状**：`logo-64.png` 是一张 64 px 的 **AI 生成 3D 渲染位图**（粉→紫渐变扭带，512 版为放大糊图），非矢量；16 px 糊成一团，无法单色/反白，属于"渐变与光影救形体"的典型；锁定标文字 "FENIX HARNESS" 与产品名 Fenix Harness 不一致，且"Harness"与 Harness 中立口径相悖。
- **资产排序**：① 品红/紫色调（全站品红极光配色）→ **保留**；② "循环/扭带"意念 → **保留意念、换形体**；③ 3D 光影缎带形体 → **放弃**；④ 字标 → **重做**。
- **策略**：色相与意念走"演进"，形体与字体走"革新"。

## 3. 词图 → 概念长名单（12 条，含否决理由）

词图：Fenix→phoenix/ember（站点主色 token 就叫 `--ember`）/rebirth/rise/wing；Loop→cycle/orbit/recursion/converge/return；Gate→checkpoint/bracket/rule/straight line/verify；daemon→后台常驻进程、名字结尾的 d；entropy→order。

| # | 一句话概念 | 类型 | 结论 |
|---|---|---|---|
| 1 | **守护进程的 d**：环（循环）被一道直门（竖笔）束缚，每轮终点是门 | letterform | ✅ 入选（三颗心：方/焰/圆） |
| 2 | 圆环加方 counters = "绕着 SPEC 转" | letterform | ✅ 即 A |
| 3 | 环心一粒余烬 = 每轮重燃的凤凰 | letterform | ✅ 即 B |
| 4 | 凤凰蜷成环（衔尾鸟） | pictorial | ✗ 读成 Fuchsia 式"环+尾"，小尺寸只剩缺口 |
| 5 | 环上升起两翼（phoenix rise） | pictorial | ✗ 读成牛角/郁金香/皇冠 |
| 6 | 环+上扬单翼 | pictorial | ✗ 读成角/气球/9 |
| 7 | 收敛螺旋（每圈更紧） | abstract | ✗ 读成 6/e/@，与 Debian/Grafana/Processwire 撞类 |
| 8 | 环跨在门线（sunrise gate） | abstract | ✗ 读成"球放在支架上" |
| 9 | 一角为直角的环（loop with a hard corner） | abstract | ✗ 平淡，像通用 app 图标轮廓 |
| 10 | 旧扭带拍平：菱形带 + 一道折痕 | abstract | ✗ 平淡，与折叠缎带类撞型 |
| 11 | 自交打的环结（loop knot） | abstract | ✗ 读成 Q/放大镜 |
| 12 | `fx` 字母组合（function） | lettermark | ✗ 通用，且跳过了名字里的 eni |

结论：**只有"d = 循环 + 门"通过 16 px 测试**；三个概念共用这一骨架，差别在"环里放什么"。

## 4. 三个概念

| | 名称 | 类型 | 一句话 | 诚实风险 |
|---|---|---|---|---|
| **A**（推荐） | **Spec Loop** | letterform | 循环绕着 SPEC（方形页面）转，终点是一道直门（质量门禁）。 | 方 counters 在 ~20 px 以下收成一个点（16 px 时三者同形）；以 F 开头的品牌用 d 作 symbol，需要字标陪伴直到被记住。 |
| B | **Ember Loop** | letterform | 同一个循环，心里点着一粒余烬：每轮都重燃的凤凰，呼应站点主色 `--ember`。 | 可能被读成水滴而非火焰；"火"在开发工具类别是陈词，只是这里藏在 d 里。 |
| C | **Daemon Loop** | letterform | 最纯粹的字母形：一个环、一道门，别无他物。 | 没有可"发现"的细节，最不 ownable；胜在 timeless。 |

**推荐 A**：唯一把产品独有机制（SPEC 驱动 + 门禁）装进标志的方案；方 counters 在页头 42 px 清晰可见，在 favicon 退化为安静的点。

## 5. 构造（symbol，viewBox 256）

笔画统一 40。碗：圆心 (112,160) r=80，底部与竖笔齐平拉平；竖笔 x 140–180、y 36–240（上伸 204 = 1.275 × 碗高）。counters：圆 r40（被竖笔裁切）/ 64×72 圆角方页 r14（右边贴竖笔）/ 48×76 焰形（2 条三次曲线 + 1 段圆弧，10 个锚点）。整体平移 (24, −20) 使碗的视觉重心略高于画布中心。字标：Archivo 650 小写 `fenixd`，x-height 100 单位，tracking −2，HarfBuzz 取字距，全部轮廓化。

## 6. 测试记录

- `svg_audit.py`：三枚 symbol **99/100**，无 WARN/FAIL（仅 INFO：纵向留白 16/36，为有意的视觉居中）；lockup 88/100，WARN 为 Archivo `x` 的 57.4°/122.8° 近似角（字体本身，预期内）。
- 16 / 32 / 48 px 像素测试：16 px 仍读作 d，counters 收为点；20 px 起可辨。
- 反白（白 on #111）：因 irradiation 略显更重，套件阶段做 2–5% 减细版。
- 眯眼/镜像/180°：轮廓清晰；镜像读作 b、倒置读作 p（字母形的预期，无不良读意）。
- 货架测试（vs npm / git / GitHub / GitLab / Docker / Node / Rust / Deno / VS Code / Ruby / Rails / React / Vue / Angular / webpack）：最近邻是 npm 的"方中 n"，本标为独立字形 + 页形 counters，不混入。

## 7. 文件

- `fenix-harness-logo-concepts.png/.svg`：概念总览（灰度，真实 64/32/16 px）。
- `header-mockup.png`：真实原型页头/页脚实景对照（现状 vs A/B/C）。
- `colour-hint-a.png`：推荐方案的色彩提示（品红 symbol + 墨色字标；品红底反白；深底反白）。
- `concepts/`：`a-spec-loop-v1.svg`、`b-ember-loop-v1.svg`、`c-daemon-loop-v1.svg`（symbol 母版，黑）；`*-lockup-v1.svg`（墨）、`*-lockup-white-v1.svg`（反白）、`*-lockup-tight.svg`（紧裁切，页头用）、`wordmark-fenixd.svg`（字标轮廓）、`a-lockup-color.svg`、`a-tile-orchid.svg`、`a-colour-hint.svg`。
- `exploration/`：全部探索草图（sketch-*），`renders/`：参考表、测试表、过程图。
- `tools/`：`build_symbols.py`（symbol 生成）、`wordmark.py`（字体→轮廓）、`lockup.py`（锁定标合成）、`sheet.py`（联系表）、`header_mock.py`（实景对照）。
- `brief/Archivo-var.woff2`：从原型页提取的站点字体副本（OFL）。

## 8. 下一步（选定方向后）

套件内容：色板（含单色/反白减细版）、横/竖锁定标、小尺寸简化版、favicon + app icon + web icon 集、行业实景演示板（README / 终端 / 页头）、一页使用指南；然后替换原型真相源里的 `logo-64.png` 与页头/页脚锁定标，重建站点并验证。
