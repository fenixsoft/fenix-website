# website-why-page-rewrite · Why 页重写为 AI-Native SDLC 十五问

> 状态：已批准（原型确认环 14 轮批注，2026-12-29 用户明示「定稿，提交推送」）· 本文为归档说明，实现已随原型定稿直接落到 `specs/website-home-primary-pages/prototype/why.html`

## 背景与问题

原 why 页（六失控点 + 四机制）的批评：问题笼统、缺具体场景、不系统，读者无法判断"遇到的问题就是这些"。研究阶段产出三份文档作为事实依据：

- [research/ai-native-sdlc-problems.md](../../../research/ai-native-sdlc-problems.md)：从一个前提（传统 SDLC 按"写代码最贵"设计）推三条传导路径（瓶颈迁移 / 理解赤字 / 制度滞后），用价值流 × 切面矩阵穷举出 15 个问题，每个带场景、证据、自检信号；证据三角验证（学术 RCT / 千万级遥测 / 大样本调研 / 实践手册 / 产业观察）。
- [research/fenix-mapping.md](../../../research/fenix-mapping.md)：15 个问题 × 两个层级（氛围编程 / 软件工厂）映射到 Fenix 机制，标出 ●◐○ 覆盖与 8 条需求缺口；核出原页两处与文档不符的宣称（"零 LLM" 边界、"永不进主干"）。
- [research/why-copy-draft.md](../../../research/why-copy-draft.md)：页面全文文案与各轮批注处置表。

## 目标

用"一个前提 → 三条路径 → 十五张自检卡片 → 两个层级 → 六组机制 → 覆盖映射表 → SPEC 受控一生 → 对照表"重写 why 页，中英全键成对，诚实标注覆盖缺口。

## 设计决策（经 14 轮批注定稿）

- 开场用巴西工程师案例（原页文案 + dev.to 复盘链接），右侧 METR RCT 落差图（+24% / +20% / −19%）；数据卡出处以超链接放右下角。
- 术语：氛围编程（人发起、Agent 执行的交互会话）/ 软件工厂（daemon 常驻自动编排）；中文 Agent 统一大写，英文按语法小写。
- 红色仅用于映射表"未覆盖"，其余负面指标石板灰 `#3f4a5a`。
- 映射表默认折叠，由"Fenix 能够解决上述哪些问题？"开关展开（样式同 agents-note）。
- 6 张内联 SVG 示意图：METR 落差、下午时间轴（前提区）、价值流前提反转、两层桥接、三权分立、覆盖点阵；文字走 i18n，英文变长经三档宽度溢出 / 互叠扫描。
- 卡片筛选后正文跟随宽度换行，≥700px 时场景通栏、变化与证据并排。
- 全站页头 Logo 180 → 160、页脚 159 → 160；移动端 107 不变。外链只开新窗口（去掉同页跳转兜底）。

## 构建与校验

- 生成脚本：`research/why2/build_why2.py --official`（模板 `why.template.html` 为重写前原页副本；英文覆写 `why2_en.py`）。
- 构建期硬门：中英键成对、英文值不含中文。
- `build_site.py` 六步通过（preflight / 净化 / 67 页帮助文档 / 数据注入 / 校验 / 冒烟）。
- 英文模式 SVG 文本溢出 / 互叠 / 压图形扫描 0 处（1920 / 1280 / 1024）。

## 界面原型（UI 真相源）

- `specs/website-why-page-rewrite/prototype/index.html`（纯 HTML/CSS 仿样，视觉参照、无约束力；plain 层）。
- 渲染凭证：`why-full-zh.png` / `why-full-en.png`（1920×1080 @2x 整页）。
- 批注记录：`feedback.round-1..14.json`（49 + 14 条，含每轮处置依据）。
- Scenario：页面布局与组件选型以 `specs/website-why-page-rewrite/prototype/` 为视觉参照（plain 层不进入绑定力通道；实现即原型本体，已直接落位）。
