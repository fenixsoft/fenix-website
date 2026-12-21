# Fenix Harness · 锁定标（第三轮：保留原 logo，只换文字）

要求：以 dev.icyfenix.cn 现有 logo 为基础，**mark 与尺寸不变**；FENIX 改为上传图中的字形；HARNESS 用三叶结方案的字（Archivo 700 大写，胶囊）；AI-NATIVE SDLC（去掉 THE）放在 HARNESS 下方，作为标题的右半部分（左半边是 FENIX），并与 HARNESS 等宽对齐；N 的左下角必须是白色三角。

## 做法
- `fenix-display.svg`：按上传图逐像素测量后重建的 FENIX 字形（纯多边形，68 个锚点，`svg_audit` 100/100）：竖笔 18、横笔 16/15，所有切口 45°/60° 整角，F 左上圆角 r26，E 左下圆角 r18，N 肩部圆角 r9，F–E 共用顶横、E 底横接 N 竖笔，N 斜杠与竖笔之间渐宽斜缝，X 的右上臂沿「\\」方向留 6 单位缝断开。
- HARNESS：Archivo 700 大写、+6 字距（站点内嵌字体，OFL，已轮廓化），置于墨色胶囊内（白字）。
- AI-NATIVE SDLC：IBM Plex Mono 500（站点内嵌字体，已轮廓化），cap 高 4.9 单位；字距按「与 HARNESS 块等宽」反算生成，两行左右边缘严格对齐。
- 排布：左半 FENIX（cap 高 20 单位，与现状 FENIX 等高），右侧一列：上 HARNESS 胶囊（cap 8.2），下 AI-NATIVE SDLC（cap 4.9，与 HARNESS 等宽）。画布高 40 单位不变（页头 59px），宽随内容 159 单位（页头 223px、页脚 159px）；颜色沿用现状 CSS 变量：`var(--text)` / `#fff` / `var(--text-3)`，页脚反白版 `#fff` / `#111418` / `var(--color-dark-muted-2)`。
- N 字形修正：左竖笔为独立矩形（肩部圆角 r9），斜杠与竖笔之间留渐宽斜缝，左下角保持白色三角。

## 文件
- `lockup-header.svg`：页头用（CSS 变量取色）——直接替换原型页头里 `<svg class="logo-lockup" width="174" height="59" viewBox="0 0 124 40">…</svg>` 的内容。
- `lockup-footer.svg`：页脚用（反白），替换页脚 `<svg class="logo-lockup" width="124" height="38" …>`（页脚用 `width="159" height="40"`）。
- `lockup-black.svg` / `lockup-white.svg`：独立黑白版（不依赖 CSS 变量）。
- `lockup-nopill-*.svg`：同排布但 HARNESS 不带胶囊的变体。
- `fenix-display.svg`：FENIX 字形单独文件；`compare.png`：上传图（阈值化）与矢量重建对照；`header-mockup.png`：真实页头/页脚实景（现状 vs 新版 vs 叠放变体）；`lockup-preview.png`：亮底/暗底预览。
- 工具：`build_fenix.py`（字形）、`build_lockup.py`（锁定标合成）、`mock.py`（实景对照）。

## 应用到站点（待确认后执行）
五页原型（index/why/capabilities/docs/community）各有 1 处页头锁定标 + 1 处页脚锁定标；`build_site.py` 的帮助页页头从 index.html 提取，无需另改。页头 CSS 规则 `.brand .logo-lockup{width:139px}`（移动端）与 `.brand .logo-lockup{height:auto}` 需同步改为新宽度（223 / 159）。替换后 `python3 build_site.py` 重建并本地冒烟，再推送触发 Pages 部署。

## 浅色页头的 logo / 标题比例（待确认）
现状页头：mark 32.5px，锁定标 174px 宽。新版锁定标内容更高（FENIX cap ≈ 20px），同宽下显得标题大、logo 小。
比例研究（`proportions.png`，真实页头）：A 38/158、B 40/150、C 42/158；用户反馈 38 仍偏大，再反馈 36 仍偏大，定稿 **logo 34px / 标题 158px**（`proportions-34.png`）。
应用时页头：logo 34px（CSS）；锁定标尺寸由 SVG 属性控制，`width="180" height="45"`（整块 180px，等比 159:40）；移动端 CSS `.brand .logo-lockup{width:107px}`（用户要求移动端保持 107）。

上线记录：`97ae65f` 首次上线（标题 223px=158）；之后标题整块 223 → 212（dea24e3）→ 200×50 → 190×48 → 180×45（移动端 107px，用户要求保持）。
深色页脚版已定稿：mark 不变，锁定标 `width="159" height="40"`。

## 全部方角变体（`square/`）
用户反馈 FENIX 的 FE 是圆角、NIX 是方角，风格不一致，要求看一版全方角。`build_fenix-rounded.py` 保存圆角版；`build_fenix.py` 当前输出全方角（F 左上角 r26、F 内角 r5、E 左下角 r18、N 肩部 r9 全部改直角，其余不变），`square/` 下是全方角版整套锁定标（header / footer / black / white / nopill）。对比：`fenix-square-compare.png`（字形）、`header-square-compare.png`（页头实景，logo 34 / 标题 158）。两版并存，待选定后其一为正式版。
