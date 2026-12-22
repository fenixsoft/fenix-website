# 验证报告：bilingual-help-docs-manifest

> ⚠️ 本报告由框架于 2026-12-17T08:06:25Z 自动合成（裁决 Agent 未写报告，已由框架合成），内容为结构化验证产物（report.json / .fenix-run-result.json）的忠实渲染。
> 报告时效标记（判定本报告是否属上一轮）：合成源轮次指纹：report.json@2026-12-17T08:06:25.146538+00:00+run-result@mtime1797494785192874444

## 结论：✅ 通过（verified）

**状态：verified — 22/22 场景通过，0 失败，0 错误（全部场景通过）**

全绿快道: 22/22 场景通过、0 失败 0 警告——无分类对象，跳过 judge 机械 verified

| 指标 | 数量 |
| --- | --- |
| 通过 | 22 |
| 失败 | 0 |
| 错误 | 0 |
| 产品 Bug | 0 |
| 本链增量 Token（输入） | 7.50M |
| 本链增量 Token（输出） | 0.15M |


## 场景结果

| 场景 | 描述 | 状态 | 失败断言 | 分类 |
| --- | --- | --- | --- | --- |
| cli-sync-copies-help-subtree | sync_upstream 复制 docs/help 全子树：从本地 Fenix Harness 检出刷新 upstream 后，manifest.json、en/README.md、diagrams/en/state-machine.svg、images/01-app-wall.png 均在 upstream/docs/help/ 下，且 --check 通过（出处：spec/changes/bilingual-help-docs-manifest/tasks.md:20-21、specs/help-catalog-manifest-sync/spec.md「Upstream copy carries the manifest and overlays」） | pass | 0/6 | - |
| cli-sync-check-requires-manifest | 完整性校验拒绝缺 manifest 的副本：备份并删除 upstream/docs/help/manifest.json 后运行 sync_upstream.py --check 须非零退出并在输出中点名 manifest.json，随后恢复副本并复查通过（出处：specs/help-catalog-manifest-sync/spec.md「Integrity check rejects a copy without manifest」、tasks.md:20） | pass | 0/5 | - |
| cli-build-bilingual-site | 双语全量构建：删除 site/dist 与 .site-cache 后以 FENIX_HARNESS_SRC_URL 指向本地 Fenix Harness 全链路构建一次成功，再以 FENIX_HARNESS_UPSTREAM_OFFLINE=1 离线重建成功；help/ 下 zh 页数与 manifest 文档数一致、help/en/ 下（嵌套 help/en/<相对路径>.html，递归计数）en 页数与有英文版文档数一致（当前 34/33），CHANGELOG 有 zh 页无 en 页，关键页面在位（出处：tasks.md:32、43；specs/bilingual-help-rendering/spec.md「Page counts」「Every document renders in both languages」） | pass | 0/9 | - |
| cli-build-manifest-fallback | manifest 缺失时构建回退推理并告警：临时移除 upstream/docs/help/manifest.json 后离线构建仍零退出、日志含 WARN，恢复 manifest 后离线重建使产物回到 manifest 驱动状态（出处：tasks.md:25「load upstream/docs/help/manifest.json（WARN + inference fallback when missing）」） | pass | 0/4 | - |
| cli-restructure-flows-through | 目录重构免代码贯通：向上游 scenarios/ 注入探针文档 99-fixture-probe.md 并在 manifest.json 追加条目，离线构建后 site/dist/help/99-fixture-probe.html 与 docs.html 对应卡片（href=help/99-fixture-probe.html）自动出现，build_site.py 零改动；finally 恢复 manifest、删除探针并离线重建还原干净产物（出处：specs/help-catalog-manifest-sync/spec.md「Restructure flows through without code changes」、tasks.md:25） | pass | 0/5 | - |
| cli-i18n-packs-catalog | docs.html 的 PROTO_I18N 双语包由 manifest 驱动：zh 包含 title（工作原理/小改动场景/快速安装）与 zh 摘要（团队书签墙），en 包含 title_en（How it works/Small change scenario/Quick install）与 en 摘要（README en digest "This page is the entry point of the help center…" 落入 en 包且不落入 zh 包，证明 en 摘要来自英文源）；docs.html 六个分组标题键按 DOM 顺序对应 manifest 组序（入门/场景/指南/参考/运维手册/附录，附录组渲染最后），en 组标签为 Getting Started/Scenarios/Guides/Reference/Runbooks/Appendix；标签按组映射计数正确（reference+runbooks→tag.manual、appendix README→tag.install 共 1）（出处：tasks.md:25-26、specs/help-catalog-manifest-sync/spec.md「Docs catalog follows the manifest」） | pass | 0/8 | - |
| cli-help-pages-integrity | help 产物完整性扫描：全部 zh 页 html lang=zh-CN、en 页 lang=en；零残留原始 ![ markdown 图片；所有 src/href 本地引用在 dist 内可解析（含根相对形态）；build_site.py 源码 EXPECTED_HELP_MIN≥30 且 DOC_GROUPS/DOC_TAGS/HELP_GROUP_ORDER 硬编码清零；「最后更新/Last updated」元信息不出现在 blockquote 内（渲染为 title 行右侧 aside）（出处：tasks.md:27、32、36、41；specs/bilingual-help-rendering/spec.md「Language attribute」「Integrity」） | pass | 0/7 | - |
| cli-docs-readme-warmup | 文档与工作流同步更新：README.md 上游章节描述 manifest.json 与 help/en/ 双语输出布局；deploy-pages.yml 预热清单覆盖全部英文渲染页（按 upstream en 副本树生成嵌套 help/en/<相对路径>.html URL）（出处：tasks.md:44-45） | pass | 0/4 | - |
| web-docs-cards-manifest | docs.html 卡片镜像 manifest（zh 界面）：34 张 .doc-card、6 个 .doc-group 分组区块，scenarios 组区块与新增文档卡片（30-make-a-small-change）可见，中文标题「小改动场景」「原型转产品」渲染；语言态先 seed 为 zh 并重载保证起点（出处：navigate 路径 specs/website-home-primary-pages/prototype/docs.html（stage 复制为 dist 根 docs.html，build_site.py:127）；卡片/分组 DOM 由 tasks.md:25 manifest 驱动生成） | pass | 0/8 | - |
| web-docs-cards-en-titles | docs.html 英文界面卡片标题为 title_en：点击页头语言切换 #lang-en 后卡片标题变为英文（Small change scenario）——修复「English UI shows Chinese card titles」（出处：specs/bilingual-help-rendering/spec.md 与 proposal.md:5；语言切换按钮 DOM specs/website-home-primary-pages/prototype/index.html:443-445） | pass | 0/5 | - |
| web-docs-card-click | 文档卡片点击贯通 zh 帮助页：docs.html 点击 scenarios 组「小改动场景」卡片落到 help/30-make-a-small-change.html（article h1=小改动场景，卡片 href 真实可达）（出处：卡片 href 形态 specs/website-home-primary-pages/prototype/docs.html:605；help/<slug>.html 路由 tasks.md:32） | pass | 0/5 | - |
| web-help-nav-click-zh | zh 帮助页左导航链接贯通且列出全部文档：help/30-make-a-small-change.html 左导航含全部 34 篇（zh 集，含 CHANGELOG），点击 22-install-quick 链接落到 help/22-install-quick.html（article h1=快速安装）（出处：navigate 路径 tasks.md:32 平铺路由；左导航 specs/help-catalog-manifest-sync/spec.md「Left navigation uses manifest order and language titles」） | pass | 0/6 | - |
| web-help-zh-page-chrome | zh 帮助页 chrome：help/02-concepts.html 元信息「最后更新」渲染为 .updated aside（含 2026-12-16），3 幅 diagrams/*.svg 内联为 svg.fenix-diagram，语言切换 .lang 在有对等页时可见（出处：navigate 路径 tasks.md:32；元信息 aside tasks.md:32、图示内联 tasks.md:34、语言切换显示 specs/bilingual-help-rendering/spec.md「Language switch on help pages」） | pass | 0/7 | - |
| web-help-lang-switch-en | 语言切换 zh→en 对等页导航：help/02-concepts.html 点击 #lang-en 后落到 help/en/getting-started/02-concepts.html（嵌套布局）——html lang=en、article h1=How it works（manifest title_en）、英文 chrome「On this page」（出处：specs/bilingual-help-rendering/spec.md「Switch from zh to en」；#lang-en DOM specs/website-home-primary-pages/prototype/index.html:444） | pass | 0/6 | - |
| web-help-changelog-no-counterpart | 无英文对等页的文档：help/CHANGELOG.html 呈现中文正文（article h1=帮助文档变更记录），语言切换 .lang 以 lang-off 隐藏（无对等页时 display:none）；en 侧无 CHANGELOG 页由 cli-build-bilingual-site 场景另行断言（出处：specs/bilingual-help-rendering/spec.md「No counterpart」；标题取自 Fenix Harness docs/help/manifest.json CHANGELOG.md 条目 title） | pass | 0/4 | - |
| web-help-en-figures-lightbox | 英文页图片渲染为带编号题注的 figure 并接入灯箱：help/en/README.html 含 2 个 figure.help-figure，图片可见，首个 figcaption 含「Figure 1」，点击图片打开既有灯箱 #lb（#lbImg 在位，开启后可点），figure ≤80% 版心无溢出（出处：navigate 路径 tasks.md:32；figure/题注 specs/bilingual-help-rendering/spec.md「Figures with captions」、tasks.md:33；灯箱复用 specs/website-home-primary-pages/prototype/index.html:1028 #lb） | pass | 0/9 | - |
| web-help-en-diagrams | 英文页语义 SVG 图示内联：help/en/getting-started/02-concepts.html 将 3 幅 diagrams/en/*.svg 内联为 svg.fenix-diagram（.fenix-diagram-wrap 包裹 ≤80% 版心），题注取自 SVG title（含 four-step loop and the human approval gate）（出处：navigate 路径 tasks.md:32 平铺路由（与 spec.md:42/50 及实现一致的嵌套 en 页路径）；内联与题注 specs/bilingual-help-rendering/spec.md「Inline semantic SVG diagrams」、tasks.md:34、37） | pass | 0/6 | - |
| web-help-en-leftnav | 英文页左侧导航随 manifest：help/en/getting-started/02-concepts.html 左导航列出全部 33 篇（en title_en，链接同语言树），组标签含 Getting Started/Scenarios/Appendix（manifest label_en），当前项 aria-current 指向 02-concepts.html 且标题为 How it works，en 元信息 aside 在位（出处：navigate 路径 tasks.md:32；左导航 specs/help-catalog-manifest-sync/spec.md「Left navigation uses manifest order and language titles」） | pass | 0/9 | - |
| web-help-links-knowledge | 英文页知识链接指向 GitHub：help/en/getting-started/03-lifecycle.html 首个 spec/knowledge 链接 href 为 https://github.com/fenixsoft/fenix-harness/blob/main/spec/knowledge/domains/recovery-continuity/cancel-holdstate-durability.md（GITHUB_BLOB_BASE 改写），页面正文标题为 title_en（出处：navigate 路径 tasks.md:32；知识链接 specs/bilingual-help-rendering/spec.md「Link rewriting per language and knowledge links to GitHub」；链接源 Fenix Harness docs/help/en/getting-started/03-lifecycle.md:150） | pass | 0/4 | - |
| web-help-anchor-link | 英文页锚点文档链接：help/en/03-lifecycle.html 点击 09-config 锚点链接落到 help/en/reference/09-config.html（嵌套布局）（article h1=Configuration reference，lang=en）——.md 链接同语言改写且锚保留（锚可解析性另由构建 verify() 强制）（出处：navigate 路径 tasks.md:32；链接改写 specs/bilingual-help-rendering/spec.md「Link rewriting」；链接源 Fenix Harness docs/help/en/getting-started/03-lifecycle.md:23） | pass | 0/5 | - |
| web-help-same-lang-link | 英文页同语言站内链接：help/en/03-lifecycle.html 点击 05-verification 链接落到 help/en/guides/05-verification.html（嵌套布局）（article h1=Verification system，lang=en），证明 en 树内 .md 链接改写为 help/en/ 目标（出处：navigate 路径 tasks.md:32；链接改写 specs/bilingual-help-rendering/spec.md「Link rewriting」；链接源 Fenix Harness docs/help/en/getting-started/03-lifecycle.md:55） | pass | 0/5 | - |
| web-help-mobile-en | 移动端（390×844）英文帮助页：help/en/README.html 正文与 figure 图片可见、无横向溢出，页头汉堡按钮 #nav-burger 点击后展开左侧导航（nav.side.open 可见）（出处：navigate 路径 tasks.md:32；移动端结构 tools/help_template.py:122-131（≤900px nav.side 隐藏、burger 开合）；figure specs/bilingual-help-rendering/spec.md「Figures with captions」） | pass | 0/7 | - |

## 本轮场景集变更

场景集与持久化集一致，无变更。

