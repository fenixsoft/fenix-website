## 2026-11-26

- 自上次自省以来无 SPEC 活动，跳过自省。

## 2026-11-27

- 自上次自省以来无 SPEC 活动，跳过自省。

## 人工步骤（SPEC website-home-primary-pages · GitHub Pages 上线）

- [x] `gh auth login`：GitHub CLI 认证（2026-11-27 admin 处置时点核验：已认证账号 fenixsoft，含 repo+workflow scopes）。
- [x] GitHub Pages 启用与首次部署（2026-11-27 admin 处置核验）：Pages 已启用且 build_type=workflow，push main 触发 deploy-pages workflow success，五页实测全 200，站点已上线。
- [ ] `scripts/setup_pages.sh` 缺陷待修（产品脚本，走评审链，不由 admin 热修）：步骤 3/4 校正分支的 build_type 字面量 `github-actions` 非法——GitHub API 仅接受 `legacy`/`workflow`（HTTP 422 实证），对已启用（build_type=workflow）的仓库重跑会在校正分支 exit 1；应改为以 `workflow` 为正确值做幂等判定。
- 完成判定：~~推送 main 触发 deploy-pages workflow 跑绿，https://fenixsoft.github.io/fenix-website/ 五页全 200~~ ✅ 已达成（2026-11-27 实测）。

## 2026-11-28

### 浪费
- **bigmodel API 停滞 50 分钟贯穿 10 run**
  - 自进化：问题成立 / 建议部分合理 / — 不需要
  - 影响：近 24 小时窗内 14 个 run 有 10 个在 bigmodel.cn@glm-5.3-flash 腿上发生 API 停滞（单次请求往返长时间无响应的空转等待），合计停滞 3007.2 秒≈50.1 分钟纯墙钟等待；最严重单 run 是验证裁决第 1 轮（1045.9 秒 API 时长中停滞 739.0 秒，占 70.7%）。无 run 失败，但全链交付墙钟被显著拉长。
  - 证据：逐 run 回源各 transcript 的 run_metrics（框架逐 run 延迟汇总记录）：planner-judge-website-home-primary-pages-1795752817-a1 stalls=3 total=739.0s max=514.3s；planner-judge-...-1795754185-a1 stalls=1 total=534.2s；planner-plan-...-1795751556-a1（计划起草，即当日初筛离群 run：136 turns/72 文本轮/19.6 分钟/$5.04）stalls=5 total=567.5s，停滞占其墙钟 48.2%；code-review-1795798963 的 bigmodel 腿 1 次 187.3 秒停滞后遇 429，同 run 换道 deepseek 腿 41 turns 零停滞——同窗同机对照。
  - 调查评估：暴露于 website-home-primary-pages SPEC 全链（plan/impl/judge/admin 车道均中招）。已核实：停滞数字全部回源当晚 transcript 内 run_metrics 原始记录，非转引摘要；汇总口径为 10 个停滞 run 的 stall 合计（整窗量，非单车道分量）。根因未定、两假说并存：主假说 bigmodel 服务端限流/降级（硬 429 触发换道 + deepseek 对照腿零停滞佐证），本地网络假说无证据支持但不排除——故只下形态层结论：本窗 bigmodel 腿普遍慢、deepseek 腿干净。与存量工作关系：429 硬错误已有 escalation chain（车道候选换道环）承接，停滞形态无对应机制（见 improvements 配套条目）。结论：约 50 分钟为可止损的纯等待，run 全部成功收尾故无产出损失，属过程性浪费。
  - 建议：短期先把停滞观测升级为信号：日汇总将「单 run 停滞合计>600s 或单次>300s」记 info 级信号留痕（当前只进离群深扫，无实时信号）；机制性止损由 improvements 条目「停滞阈值换道」承接。

### 失误
- **code-fix 车道误伤无测试项目，回归信号三度重发**
  - 自进化：问题成立 / 建议部分合理 / — 不需要
  - 影响：周期 code-review（自动代码评审）01:02 产出 17 条 findings（含 2 条 major 正确性缺陷：build_site.py:238 与 build_proto.py 的 _md_inline 内联代码未做 HTML 转义，`<name>` 类占位符在产物文档中被吞）后，code-fix 车道（评审发现的自动修复车道）因 verify.yaml 缺 regression 段 fail-closed（缺件即拒派）拒派批次，17 条 findings 至窗末 0/17 修复（.fenix/code-review/fix-progress.json：phase=blocked，reason=regression_section_missing）；信号三度重发（本地 01:08:50、01:37:37、02:07:37，第三发在窗闭后 5 分钟实测仍在发生），已烧 2 个 administrator（管理员处置）run 重复同一结论，合计 $2.80、约 710 秒 API 时长、63 turns。
  - 证据：告警 3a1ac2fbcce4（首轮 verify_regression_missing 信号，01:08:50）→ admin-fenixd-website-1795799564（$0.82/19 turns）resolved；告警 87d44d0d0df5（重发，01:37:37，距上轮 resolved 23 分钟）→ admin-fenixd-website-1795801064（$1.98/44 turns）升级人工二选一；信号 521266aaa6fe（第三发，02:07:37）。源码级根因：.fenix/core/code_fix.py:3958 _signal_inflight（信号在途去重门）跳过 handled/escalated 记录——处置一完成即失去去重保护；code_fix.py:5910 守卫对 regression is None 一律 fail-closed、无「无测试体系」豁免口。
  - 调查评估：暴露于 fenix-website 项目级 code-fix 车道（对已 done 的 website-home-primary-pages 做售后维护批时触发）。已核实事实：admin_alerts.json 30 条记录时间线、两 run transcript 终态字段、守卫与去重门源码行、fenix-harness.log 18:02:45Z 周期回归巡逻对同一情形仅 INFO 级跳过。根因：框架层缺口（无测试体系豁免缺失 + 去重门对已升级信号失效），非 administrator 处置失误——两轮处置均按手册得出同一正确结论（项目确无测试体系，regression 段依 .fenix/verify.yaml 2026-11-27 头注有意省略），第二轮已正确识别结构死环并升级人工。与存量工作关系：spec/changes/ 仅 website-home-primary-pages（已 done）、spec/archive/ 为空，无在飞 SPEC 与此相关，非重复立项。结论：结构性死环，升级 7eb7f1e8c368 的人工裁决是当前唯一出口，重发环每约 30 分钟将继续消耗 administrator run。
  - 建议：人工对升级 7eb7f1e8c368 尽快二选一，建议优先「声明无测试体系」方向而非整体停用 code-fix 车道（保住后续 findings 自动修复能力；两选项原文在处置记录 48e8f3a15ef4）；17 条 findings（2 条 major 转义缺陷）在车道解除前需人工修复或另立 SPEC。框架侧豁免通道见 improvements 配套条目。

### 可改进
- **API 停滞无换道机制，单次空转最长 534 秒**
  - 自进化：问题成立 / 建议合理 / ✓ 值得立项 · 处理：待处理 · 删除：是
  - 影响：复发敞口：bigmodel 腿停滞形态复现时，同等规模（14 run）的一日将再损失约 50 分钟墙钟（本窗实测 3007.2 秒），且单次空转可长达 534.2 秒（≈8.9 分钟）无任何换道或止损动作。
  - 证据：对照实验已在本窗自然发生：code-review-1795798963 在 bigmodel 腿 187.3 秒停滞后遇 429（限流硬错误），escalation chain（车道候选换道环）立即切换 deepseek@deepseek-flash（fenix-harness.log 2026-11-27T17:06:16Z [provider switched] 记录，chain_index=1，attempt 2/2），后腿 41 turns 零停滞完成——429 有换道、长停滞没有，机制不对称；停滞样本见 waste 条目 run_metrics 回源数字。
  - 调查评估：暴露于 website-home-primary-pages 全链。已核实：run_metrics 双腿对照与 provider_marker（换道标记）记录均在 transcript 内。根因归属：机制缺口——停滞（无错误返回的慢流）不在换道触发条件内，与 429 共用同一换道路径却缺触发；停滞本身的根因未定（服务端降级 vs 本地网络，见 waste 条目），但本提案不依赖根因裁决——无论停滞源于何端，换道均对称有效。与存量关系：escalation chain 换道机制已存在，本条是同路径新增触发条件，非新建机制，非重复立项。结论：证据充分、可立项，新 agent 可据此直接起草 SPEC。
  - 建议：SPEC 提案：runner 层增加停滞换道——单次 API 往返空转超过阈值（建议 300 秒，本窗实测两个 8 分钟级空转样本 514.3s/534.2s）即向 escalation chain 后候选换道（与 429 同路径、共享 attempt 计数），同时把停滞明细（次数/时长/触发换道与否）落盘供回溯；需带防抖（候选环单轮最多换道一次，避免慢而活的候选被频繁跳过）。

- **回执落地核验误报升级，重验 83 秒直达 done 不被认账**
  - 自进化：问题成立 / 建议部分合理 / — 不需要
  - 影响：已发生 1 条 major 误报升级挂起：env_fix_receipt_unverified 4d9d041fd54c（处置回执落地校验失败告警）——实际重验已 22/22 全绿交付 done，处置回执却被错标 receipt_landing=invalid（对账语义失真）；复发敞口：每次「复位重验走快道直达 done」都会复发，单次清理代价 1 个 administrator run（本窗同车道实测 $0.49-$2.21/个）。
  - 证据：时间线已核实：13:05:01 administrator 收 verify_env_blocked（验证环境阻塞信号：pages-live-deployed 场景因 Pages 未上线五页 404 而阻塞）；13:07:02 处置（run admin-website-home-primary-pages-1795755901）写 resolved 并复位重验；13:08:25 重验 22/22 全绿、STATE（框架规格状态账）直达 done（verification-report.md 合成时间戳与 STATE.md updated 一致）；13:17:41 判定窗（10 分钟）满，核验判 invalid 并发升级。源码根因：core/admin_monitor.py:1520 env_fix_receipt_landed 双通道——① STATE 状态严格等值 expected_status（testing），快道 83 秒内 testing→done 直落，窗满采样只见 done；② 仅认 .fenix/runs/ 下 verify- 前缀 run 文件，而本轮重验为 in-process（框架内部验证，不落外部 run 文件：runs 归档 14 个文件无一 verify-*，却完成了一轮 22 场景全量验证），通道②同样落空。
  - 调查评估：暴露于 website-home-primary-pages（已 done）的 env 阻塞处置链。已核实事实：处置记录 74f4260cd981（resolved）、验证报告头 22/22、STATE.md 终态 done、双通道源码语义逐行读核。根因：落地判定过窄——「done」严格强于预期终态 testing+verified，却不算有效落地；in-process 重验产物也不被通道②识别。与存量工作关系：spec/changes/ 无在飞相关 SPEC、archive 为空，非重复立项。结论：结构性误报，且升级告警缺「宿主 spec 已终态自动失效」机制，将永久挂起误导后续人工。归因到单因确定性（源码级），非多假说形态。
  - 建议：SPEC 提案：env_fix_receipt_landed 增加「entry.status==done 视为有效落地（强于预期终态）」分支，并把 in-process 重验的产物指纹（verification-report 轮次指纹）纳入通道②证据；同批给升级告警加宿主终态自动失效（spec done 时未决升级自动闭环留痕）；先人工关闭挂起的 4d9d041fd54c。

- **回归契约三处口径不一，缺无测试体系豁免通道**
  - 自进化：问题成立 / 建议合理 / ✓ 值得立项 · 处理：待处理 · 删除：是
  - 影响：复发敞口：不做豁免通道，code-fix 车道对无测试体系项目持续 fail-closed，每约 30 分钟重发一次信号、每发消耗 1 个 administrator run（本窗实测单 run $0.82-$1.98）；本仓 17 条 code-review findings 修复链持续受阻。
  - 证据：同一情形（verify.yaml 有意省略 regression 段，头注 2026-11-27 已记载「项目无测试体系，不臆造命令」理由）在框架三处组件三种口径：code_fix.py:5910 fail-closed 拒派并发信号；dashboard regression_routes.py:353 autodraft 官方口径「项目无可用测试体系时维持原契约不变并输出 no_test_system marker 结案」；周期回归巡逻 admin_monitor.py:5126 仅 INFO 级「缺段跳过周期回归」（fenix-harness.log 18:02:45Z 实测该日志）。
  - 调查评估：暴露于 fenix-website 项目级 code-fix 车道。已核实：三处源码/日志行逐处读核，契约头注在位。根因：框架组件间政策不一致，缺共享的「无测试体系」声明位（如 verify.yaml 契约内 skipped 标记），使各组件各自推断且互不认账。与存量工作关系：administrator 第二轮处置（记录 48e8f3a15ef4）已给出人工二选一（两选项均含停用 code-fix 车道），本条与之互补而非重复——契约内豁免通道保住车道不整体停用，可并行呈报人工。结论：框架侧提案（本车道铁律不改框架代码），落地后 mistakes 条目所述重发环与车道误伤同步消解。
  - 建议：向 Fenix 框架仓库提案：code-fix 车道守卫识别 verify.yaml 契约内「无测试体系」声明标记（省略段+声明=跳过回归门并静默、不再发信号），三处组件（code_fix 守卫/dashboard autodraft/周期巡逻）共用同一判定函数；本仓短期以人工裁决升级 7eb7f1e8c368 兜底。

## 2026-11-29

### 浪费
- **回归契约缺失死循环再烧2个处置run共3.53美元**
  - 自进化：问题成立 / 建议合理 / ✓ 值得立项 · 处理：接受 · 删除：是
  - 影响：延续11-28既有条目（恶化）：窗口内死循环新增第3、4轮处置，2个Administrator（管理员处置）run合计3.53美元、70 turns、574秒API时长，产出仍是同一份「项目无测试体系、regression段合法省略」结论；同型信号累计4轮总代价6.33美元、133 turns、约21.4分钟API时长。复发敞口：守卫源码未改（.fenix/core/code_fix.py:5951 仍对 regression is None 一律 fail-closed、无「无测试体系」豁免口），code-fix 车道（评审发现的自动修复车道）下次被激活即再撞守卫重发信号，单轮代价1.13-2.40美元（本窗实测）。
  - 证据：fenix-harness.log 四次「已写回归契约缺失信号： verify_regression_missing（回归契约缺失信号）」（UTC 11-27 17:08:50、17:37:37、18:07:37、18:37:37），各唤起一个 admin run：1795799564（0.82美元/19 turns）、1795801064（1.98美元/44 turns）、1795803493（1.13美元/25 turns）、1795804694（2.40美元/45 turns，run_metrics 口径 text_turns=69/113 占比61.1%触发离群线）；第4轮处置自述「第4度复发（约30分钟周期），形成 Administrator 唤起死循环」。
  - 调查评估：在 fenix-website 项目 code-fix 车道售后维护批派发时暴露。已核实事实：信号时间线、4轮 run 终态成本与 turns、处置记录（admin_alerts.json e46ff01f45c6、72e815baa563 等）四轮结论一致且均按手册正确执行——根因是框架层缺口（派批守卫无豁免口 + 信号在途去重门对已处置信号失效），不是处置失误。与存量工作关系：11-28 todo 失误节已立项此死循环，本窗为其恶化段（+2轮、+3.53美元）；框架运行副本源码已漂移（守卫行号5910迁移至5951）但守卫本体与豁免缺失未变，未闭环。新增未定项：18:37Z 后24小时以上无第5发信号、code-fix 车道 checkpoint（30分钟巡查点）日志完全消失，停发机制多假说并存（checkpoint 激活条件不再满足、blocked 态停止 re-arm、夜间静默窗），证据不足以裁决，故「已停发」不等于「已修复」。结论：升级单 9b0cbf8e7ebd、59a0dfb2818f、998ecf99ec7a 均未人工收口，人工裁决仍是唯一出口。
  - 建议：Administrator/人工对第4轮处置给出的三选一尽快裁决落地：A 停用本项目 code_review_fix 车道、B 以 SPEC 给项目补最小测试体系换 regression 段、C 框架给派批守卫加 no_test_system（无测试体系）豁免口；框架侧优先 C——与 core/dashboard/routes/regression_routes.py autodraft「无测试体系时维持原契约、输出 marker 结案」的既有口径对齐，消除三组件口径分裂。

- **评审积压17条涨到30条只进不出且含1条critical**
  - 自进化：问题成立 / 建议合理 / — 不需要
  - 影响：周期 code-review（只读代码审查）11-29 01:03 花1.69美元、462秒API产出新一轮30条 findings（评审发现项，含1条 critical：原型生成器 build_proto.py:146 md_to_html 返回语句三元表达式优先级错误、无 mermaid 的帮助页正文被整体丢弃；2条 major：内联代码 `<name>` 占位符未做 HTML 转义在产物中被吞），而修复消费方 code-fix 车道仍处于 blocked（phase=blocked，reason=regression_section_missing，total=17、done=0，进度文件自11-28 02:37 未再更新）——积压从17条涨到30条、0条被修复，critical 缺陷已滞留约25小时。复发敞口：审查按周期继续跑则每周期1.69美元持续产出无法消费的 findings。
  - 证据：run code-review-1795885412 终态 cost=1.688247美元；.fenix/code-review/items.jsonl 11-29 01:11 被重写为30条（critical 1、major 2、minor 22、info 5，其中17条指向未入库的 specs/website-home-primary-pages/prototype 目录）；fix-progress.json mtime 11-28 02:37 停在 blocked/17/0；critical 与 build_site.py:238 major 内容经 items.jsonl 原文核实。
  - 调查评估：在 code-fix 车道售后维护批（blocked 态）时暴露。已核实事实：审查 run 本身成功（11 turns，中途2次 API 停滞共384.5秒、单次最长289.2秒，未超车道阈值），浪费在产出侧无消费方。根因归属：上游死循环（同日 waste 第1条）的下游后果，非审查自身失误。与存量工作关系：11-28 todo 失误节已点名 build_site.py:238 major 至今未修，本窗新增的是积压翻倍与 critical 入列；评审积压的处置出口在既有死循环条目的三选一裁决之内，不另立新 SPEC。结论：裁决死循环出口时应把30条积压的分流作为同一动作收口，避免解锁后批次计划与积压清单错配。
  - 建议：随死循环出口一并分流积压：若选框架豁免口（C）则解锁后按 severity 排序消化（critical 先行）；若选停用车道（A）则把1条 critical 与2条 major 转 SPEC 或人工修复、其余降级留档，避免30条 findings 滞留成死库存。

### 失误
- **CDN英文化SPEC目录未入库即灭失审计链断**
  - 自进化：问题成立 / 建议部分合理 / — 不需要
  - 影响：一个与3个已合入提交（908b0b8 英文化+CDN预热、b05cf27 Pages 自定义域、cb2a60d README 对齐，均11-27）同主题的 SPEC，其交付物目录（proposal.md、request.md、.spec.yaml 共2563字节）从未 git 提交，11-28 14:53 被散件盘点提示后已从工作树物理消失，git 全历史零留痕——该需求的提案-评审-验收链路不可回溯，仅剩一条 info 级散件信号证明其存在过。
  - 证据：散件首现信号 e5e52a4692d8（11-28 14:53，目录集合 spec/changes/website-default-en-cdn，3 entries，自带「spec/ 交付物目录不应 ignore，应提交入库」注记）；`git log --all -- spec/changes/website-default-en-cdn` 为空（从未提交）；当前文件系统该目录不存在；对照正面样本 website-home-primary-pages 有 6b7611f、c0d8ed3 两次成文留痕提交。
  - 调查评估：在主树 untracked 散件周期盘点时暴露。已核实事实：目录曾存在（信号 evidence 文件清单）、从未入库（git log --all 为空）、现已消失（ls 与 git status 均无）。「谁删除的、为何删」未核实——多假说并存（人工清理未接管草稿、目录被误删），证据不足以裁决单因，故条目只写到「未入库即灭失」形态层。根因归属形态：SPEC 目录生成后未走入库提交即失去保护，属流程缺口而非一次性失误——散件盘点只发 info 提示、无入库强制点。与存量工作关系：website-home-primary-pages 的同类目录已入库（fcfaf45、8dae1a3），spec/changes/ 现仅剩该目录，无在飞 SPEC 与本条重叠。结论：审计链断裂已不可逆，补救只能是按现存提交重建最小存档或显式记废弃。
  - 建议：若 en-cdn 需求仍有效，按现存三个提交（908b0b8、b05cf27、cb2a60d）重建最小 spec 存档并提交入库；若已废弃则在 PROJECT_LOG.md 补一行废弃说明。框架侧在 spec-review 成文收尾提交中固定「spec 目录随成文一并 git 提交」检查项，杜绝同类灭失。

### 可改进
- **已失效升级告警无自动替代收口机制滞留超24小时**
  - 自进化：问题成立 / 建议合理 / ✓ 值得立项 · 处理：接受 · 删除：是
  - 影响：两条升级告警（escalation，升级人工的告警）在台账分别滞留36.8小时与24.3小时：4d9d041fd54c（env_fix_receipt_unverified，处置回执落地校验失败）的诉求对象 SPEC website-home-primary-pages 已于11-27 12:08 端到端验收通过并合入（23f6b9e、cfbb998），其「预期 testing 态迁移」永久不可能满足，属确定性失效告警却无收口路径；59a0dfb2818f（孤儿处置收敛核查升级，处置组已终态但底层信号未收口）同样悬空。两条每日进日摘要「超24h未处理」，持续消耗人工注意力。
  - 证据：admin_alerts.json：4d9d041fd54c created 2026-11-27T05:17:41Z handled=false；59a0dfb2818f created 2026-11-27T18:23:13Z handled=false；git 23f6b9e（11-27 12:08 验收通过并勾选全部任务）、cfbb998（12:09 merge）、fcfaf45（verification-report 入库）证明诉求对象已终结；11-28 todo 可改进节已独立认定该告警为误报（重验22/22全绿直达 done、回执却被错标 receipt_landing=invalid）。
  - 调查评估：在验证契约 website-home-primary-pages 的售后台账上暴露。已核实事实：告警创建时点晚于 SPEC done 时点约1小时，滞留时长超台账24小时红线；11-28 条目已立项其误报机理与清理代价（复发敞口：每次快道直达 done 的复位重验都会复发，单次清理1个 administrator run）。本窗新增事实仅是滞留恶化进入每日重复提醒态，故标注延续恶化、不重复立项。框架缺口形态：AdminMonitor 已有孤儿处置收敛核查（59a0dfb2818f 即其产物），但对「告警诉求对象已 done 或 archived」无对账替代（supersede，诉求失效即自动收口）路径——失效告警只能靠人工逐条手动 handled。结论：加一条终态对账规则即可消除该类台账积压。
  - 建议：框架侧为 escalation 增加终态对账：告警 expected_status 指向的 SPEC 终态变为 done 或 archived 时自动 supersede 收口并留痕；存量两条人工核实后手动 handled——4d9d041fd54c 按11-28条目结论（已全绿交付）直接收口，59a0dfb2818f 随死循环三选一裁决一并收口。

- **散件gitignore草案生成后无执行通道滞留一天以上**
  - 自进化：问题部分成立 / 建议部分合理 / — 不需要
  - 影响：主树 untracked 散件盘点窗口内发3类提示信号，其中 .local/（gh CLI 运行时产物目录，36字节）与 articles/（4个文件约521KB）的 gitignore 草案已自动写进信号 evidence，但生成后超24小时无任何执行通道，仍滞留；当前 git status 长期挂4项 untracked（.STATE.md.lock、.local/、articles/、spec/changes/website-home-primary-pages/.tasks.md.lock），干扰人工与工具对主树状态的判读；另有34个 entry 约7.6MB 的 specs/ 原型目录归属未裁决。
  - 证据：信号 bbb74613a602（11-28 09:13，.local 1 entry，gitignore 草案行「.local/」）、e5e52a4692d8（14:53，specs 34 entries 7988859字节）、c5c50284327a（15:31，stale 滞留告警：8 entry 超过30分钟宽限，含两个 .lock 文件）；会话起始 git status 快照仍见4项 untracked；specs/ 内含评审 items.jsonl 中17条 findings 的指向对象（原型生成器 build_proto.py 等）。
  - 调查评估：在主树 untracked 散件周期盘点时暴露。已核实事实：三个信号均 info 级（只提示不处置、不唤起人工，属框架有意降噪设计），滞留主因不是框架不告警而是「草案到执行」无闭环——既无人工执行动作项，也不进 SPEC 流；两个 .lock 文件（.STATE.md.lock、.tasks.md.lock）残留另含框架小缺陷：进程终态后自有锁文件未清理，每轮盘点重复入清单。与存量工作关系：specs/ 目录的归属裁决与评审积压条目（同日 waste 第2条）部分耦合——17条 findings 指向该目录内文件，入库与否影响修复批次的合回路径；website-home-primary-pages 的 spec 侧文件已入库，与失误节 en-cdn 灭失条目互为正反样本。结论：补一次 .gitignore 与一次归属裁决即可清零，框架侧加锁文件终态清理可绝后患。
  - 建议：按信号 evidence 中已生成的 gitignore 草案一次性补 .gitignore（.local/ 等运行时产物），specs/ 与 articles/ 由人工裁决后入库或 ignore（specs/ 建议入库以承接17条评审 findings 的修复合回）；框架侧在 checkpoint 收尾清理自有 .lock 文件。

## 2026-11-30

### 浪费
- （当日无）

### 失误
- （当日无）

### 可改进
- **升级人工告警滞留60.8小时，缺时效催办与裁决选项覆盖**
  - 自进化：问题成立 / 建议合理 / ✓ 值得立项 · 处理：接受 · 删除：是
  - 影响：4 条升级/信号类 admin 告警超 24 小时无人处理，最长一条（env_fix_receipt_unverified，处置回执落地校验失败的升级告警）已滞留 60.8 小时，问题第 3 天原样滚存；复发敞口：框架对「升级人工」后的条目无任何再催办/时效升级/一键裁决机制，今后每条升级告警都将重复此滞留——而同窗对照组证明同框架 7.8 分钟即可收口同类升级。
  - 证据：告警 4d9d041fd54c（env_fix_receipt_unverified 升级，spec=website-home-primary-pages）11-27 13:17 本地时间登记至今 handled=false，而其宿主 spec 在 STATE.md 已终态 done（11-27 重验 22/22 全绿，11-28 回顾已源码级核实该告警为落地判定过窄的误报，本日复核 STATE 终态一致），纯待人工关闭；信号 87d44d0d0df5 与 521266aaa6fe（均为 verify_regression_missing 回归契约缺失重发信号，后者 spec 字段为空）分别滞留 48.3/47.7 小时；告警 59a0dfb2818f（AdminMonitor 孤儿处置生效核查未通过、升级人工的 critical 条目）滞留 47.7 小时。对照组：maintree_untracked_stray_escalated（主树 untracked 散件滞留升级）因带 choices 裁决选项 payload，11-29 15:01:40 发出 WARNING → run admin-fenixd-website-1795935887（terminal=success，338.5 秒/1.11 美元/43 turns，唯一停滞 64.9 秒）→ commit 5df208e（15:09:26）收口，全链约 7.8 分钟。源码核实：裁决注册表 .fenix/core/dashboard/data/adjudication_choices.py:519 ADJUDICATION_CHOICES 共 15 类信号（含 verify_env_blocked、maintree 散件等），全文 grep 无 env_fix_receipt_unverified、verify_regression_missing；「超 24 小时未处理提醒」仅进每日自省数据摘要这一被动文本通道。
  - 调查评估：在每日台账对账与 maintree 散件升级处置（admin-fenixd-website-1795935887）对照中暴露。已核实事实：4 条滞留条目 handled=false 的时间线逐条回源 admin_alerts.json；对照组收口链（WARNING 15:01:40 → commit 15:09:26）与 run_metrics、commit 内容（.gitignore 追加 6 行，articles 1 md+4 png 共 568K 完整移入 .fenix/stray-archive/20261129T070933Z/ 带 _manifest.md，零删除）均经 git show 与日志原始汇总行核实。根因：系统性缺口而非处置失误——裁决选项机制（add-human-adjudication-choices 桶体系）与自动执行引擎（core/admin_auto_exec.py，仅自动执行 reversible-experiment 档）均已存在，但两类涉事信号类型恰未登记进注册表，且升级后无时效性跟进闭环，「超24h提醒」写入 todo.md 后无消费者。与存量工作关系：11-28 回顾已蒸馏 receipt 落地判定放宽+宿主终态自动失效（4d9d041fd54c 的根治）与无测试体系豁免通道（回归死循环的根治），本条不重复立项——补的是「根治落地前滞留告警如何被裁决消费」的通知/裁决层缺口；30 条评审积压（1 条 critical 已滞留约 49 小时、fix 车道自 11-28 02:37 blocked）的出口同卡在无人裁决，属同缺口波及面。结论：收口能力已被对照组实证存在，缺的仅是注册表覆盖与时效催办两块小改动，收益直接。残余风险一句：归档散件（articles 568K 内容资产）现存放于 ignored 目录、脱离版本库与盘点保护，属归档选项的既定代价，有 manifest 可寻回。
  - 建议：SPEC 提案（框架侧）：① 在 adjudication_choices.py 注册表为 env_fix_receipt_unverified 登记「确认已修复→resolve 收口 / 环境仍阻塞→重派验证处置」二选、为 verify_regression_missing 登记第 4 轮处置已给出的三选一（停用车道/补最小测试体系/框架豁免），按 state-advance 档标注；② 升级告警超 24 小时未响应时在下一次任意 admin 唤起自动附上该告警与 choices（或 dashboard 置顶），超 72 小时升 severity；③ 落地第一批动作即消化存量 4 条——4d9d041fd54c 可径直关闭（宿主 spec 已 done 的已核实误报）。

## 2026-12-01

### 浪费
- **周期评审第3日空烧1.38美元，积压涨至44条零消费**
  - 自进化：问题成立 / 建议合理 / — 不需要
  - 影响：（恶化，延续 11-29 评审积压条目）周期 code-review（自动代码评审）在修复车道持续阻塞下第 3 次产出无人消费的发现清单：本窗再花 1.38 美元、213.3 秒墙钟，评审发现（findings）积压从上窗 30 条涨到 44 条、仍为零修复，最重的 critical 缺陷（build_proto.py md_to_html 三元表达式优先级错误致无 mermaid 帮助页正文整体丢弃）自 11-29 01:03 发现至本窗末已滞留约 49 小时。
  - 证据：run code-review-1796058294（11-30 17:04Z＝本地 12-01 01:04 起跑）run_metrics 实测：28 turns、213.3 秒、1.3777 美元，内含 1 次 API 停滞 131.8 秒占墙钟 61.8%（bigmodel.cn 腿，transcript 首行 provider_marker chain_index=0）；评审发现清单 .fenix/code-review/items.jsonl 于本地 12-01 01:08 被该 run 重写为 44 条（critical 1、major 4、minor 28、info 11），major 较上窗新增 2 条（build_site.py 冒烟步骤后置于产物 rename、build_proto.py 转义缺陷变体）；修复车道进度快照 fix-progress.json mtime 停在 11-28 02:37 本地，total=17、done=0、phase=blocked，快照与 44 条实况错配较上窗进一步扩大。
  - 调查评估：在 fenix-website 项目级 code-fix 车道（评审发现自动修复车道）售后维护时暴露。只读核实：run_metrics、items.jsonl 重写时刻与 mtime、fix-progress.json 字段均当晚回源，非转引。根因未变：上游回归契约死循环未裁决（verify_regression_missing，回归契约缺失信号的三选一仍无人收口）致 fix 车道自 11-28 02:37 blocked，评审侧按周期继续产出即持续失血——上窗条目预言的复发敞口「每周期约 1.69 美元」本窗以 1.38 美元兑现。与存量工作关系：11-29 waste 第 2 条已立项同一问题并给出随死循环出口分流积压的建议，本条为该条目的恶化重述（+14 条、+2 major、再耗 1.38 美元），非重复立项，不另设出口。结论：评审 run 本身成功无过错，浪费在产出侧零消费方；新增一点独立事实——fix-progress 快照（17）与积压实况（44）错配扩大，任何解锁方案都不能沿用旧快照排批。
  - 建议：维持 11-29 既有条目出口不变：随 verify_regression_missing 三选一裁决同一动作分流 44 条积压（按 severity 排序、critical 先行）；补充执行约束——解锁批次 MUST 以 items.jsonl 现值重算（44 条），禁止沿用 fix-progress.json 的 total=17 旧快照，否则批次计划与积压清单错配。

### 失误
- **散件WIP处置双重执行，台账留下自相矛盾失败记录**
  - 自进化：问题成立 / 建议合理 / — 不需要
  - 影响：窗内唯一一条 ERROR 日志与一条 failed 处置记录均为误报：主树散件 WIP 处置实际已成功（提交 37afcbd 已落库），但 choice（裁决选项）执行器在 45 秒后复跑同一动作、以「清单陈旧」为名记 ERROR 与「choice 执行未生效」，台账同一处置同时存在 resolved 与 failed/error 两套结论——本次核查初读该 ERROR 即被误导为「文件凭空消失」，审计链路已被实际污染。
  - 证据：commit 37afcbd（散件 WIP 保真提交，7 文件 +14/-6）创建于 11-30 04:39:17Z；fenix-harness.log 04:40:02.187413Z ERROR「处置 choice 执行失败 choice_id=commit_stray_wip……信号清单内文件已全部不在当刻工作区改动中（同指纹一次性告警，清单陈旧），不产生空提交」；台账 admin_alerts.json 同一信号落三条处置：1679cf91cc10（pending 占位）、efb19a4d8d21（result=failed，错误文案同上）、930d3be527bf（result=resolved 但 error 字段记「choice 执行未生效（commit_stray_wip）」）；run admin-fenixd-website-1796013432（管理员处置 run，169.2 秒/26 turns/0.83 美元）处置摘要自述「执行裁决选项 commit_stray_wip：git add 7 文件 → git commit → 提交 37afcbd」。
  - 调查评估：在 maintree_stray_wip_stale（主树已跟踪散件改动滞留告警）处置时暴露。只读核实：git show 37afcbd 时间戳（+0800 12:39:17＝04:39:17Z）早于 ERROR 整 45 秒，故「清单陈旧」措辞失实——清单并未陈旧，动作刚被本处置自行落地；空提交守卫（不产生空提交）本身行为正确。根因归属证据不足、多假说并存：假说 A 为 admin agent 违反契约（自行 git 执行后又声明 choice_id，致框架执行器复跑）；假说 B 为契约本就允许自行执行加声明，而执行器缺「已由本次处置落地」的幂等对账。现有证据（处置摘要自述、执行器错误文案、无手册原文在手）不足以在两假说间裁决，故只下形态层结论：声明与执行两个环节各跑了一次同一动作，执行器无法区分「已被自己人执行」与「清单陈旧」。与存量工作关系：spec/changes/ 仅 website-home-primary-pages（已 done）、archive 为空，无在飞 SPEC 覆盖此机制；处置业务结果本身无损（提交在库、可 revert）。结论：单次误报、零直接资源损耗，但污染窗内唯一 ERROR 通道与台账语义，且同型双执行若发生在非幂等 choice（如 untrack_stray_wip，散件出库改写 .gitignore）上将不仅是误报。
  - 建议：choice 执行器在「清单内文件已全部不在当刻工作区改动」分支增加一步对账：若清单文件集已被本处置 run 起点之后的提交覆盖（git log 按运行窗过滤），则记「已由处置自行落地（附 commit hash）」的成功语义而非 ERROR；同时在 administrator 手册显式写明「自行执行与声明 choice 二选一」，消除假说 A 的操作空间；错误文案「清单陈旧」改为区分两种形态（陈旧清单 vs 已被执行）。

### 可改进
- **内容草稿型散件三日再生信号，归档失效白名单闲置**
  - 自进化：问题成立 / 建议合理 / ✓ 值得立项 · 处理：接受 · 删除：是
  - 影响：复发敞口：articles/（文章草稿目录，含 md 正文与 4 张配图）作为人类在主树进行中的内容创作，每次内容改动都重置散件盘点指纹再发一轮信号——本窗单日已发 3 条 info 级信号，且 11-28 起连续 3 日再生；一旦滞留累计 24 小时将升级（escalation，升级人工告警）并唤起 admin run（管理员处置 run），11-29 同型处置实测单 run 1.11 美元/338.5 秒，而归档与 ignore 两条既有出路对内容草稿一个已被证明无效、一个方向性错误（会把正被创作的内容资产脱库）。
  - 证据：本窗 3 条信号：4bb7ee4073db（maintree_untracked_stray_first_sight，主树未跟踪散件首现提示，11-30 06:48Z，articles/ 4 entry）、53de0981916e（stale 滞留提示，07:18Z，5 entry——新增 md）、b24b0c618c1f（stale，10:46Z，6 entry——新增 html，证明创作在进行中）；stray_untracked_registry.json（untracked 散件登记表）现存新旧两个指纹条目，whitelist 字段为空 {}；11-29 admin run admin-fenixd-website-1795935887 已把同路径 1 md+4 png 共 568K 归档入 .fenix/stray-archive/20261129T070933Z/，次日同路径散件再现且增长；首现提示自动起草的 gitignore 草案把 articles/ 标注为「运行时产物目录」并建议预防性 ignore——分类与实情相反。同窗另有 51d3457ac0c6、947532558ee8（site/.tmp-build 构建产物首现提示，03:46/03:50Z，每次构建再生 13-15 entry）属该 ignore 而 ignore 掉的另一类。
  - 调查评估：在主树 untracked 散件周期盘点时暴露。只读核实：3 条信号 evidence 与登记表、归档目录、当前 articles/ 实况（md+html+4 png 在盘）逐项回源。已核实事实：归档路径对持续创作无效（11-29 归档后次日再现且内容增长）；ignore 路径对内容资产方向错误（草案成因注释误标「运行时产物目录」）；登记表 whitelist 机制存在但为空置、无登记入口。根因归属：系统性缺口——tracked 型散件归因已有 maintree-interactive-session（主树活交互会话探测）补充，untracked 型盘点无对应归因，人类内容创作会话在主树必然被判为无主散件并进入信号循环。与存量工作关系：与 11-29 既有条目（散件 gitignore 草案生成后无执行通道）互补而非重复——该条解决「构建产物类该 ignore 而没人执行」的缺口（site/.tmp-build 即此条新证），本条解决「内容草稿类不该 ignore 也没人认领」的分类缺口；11-30 处置摘要的建议（2）已预告「同路径反复出现时约定策略」，本窗即其兑现条件。结论：缺口小、证据足，可支撑框架侧 SPEC 提案。
  - 建议：SPEC 提案（框架侧）：① 给 untracked 散件盘点补内容型出路——在裁决注册表为 maintree_untracked_stray_escalated 增加「认领·登记白名单」选项（写入 stray_untracked_registry.json 既有 whitelist 字段并留痕），或给 untracked 盘点加主树活交互会话归因（对齐 tracked 型既有探测）；② 首现提示的 gitignore 自动草案按目录性质分类，内容目录（含 md/html 源）改建议「核对归属后提交入库」，禁用「运行时产物」误标；③ 存量处置：articles/ 待文章成文后人工提交入库，site/.tmp-build 按既有 11-29 条目补 ignore。

## 2026-12-02

### 浪费
- **评审第4轮空烧1.23美元，积压涨至54条零消费**
  - 自进化：问题成立 / 建议合理 / — 不需要
  - 影响：（恶化，延续 11-29 评审积压条目）周期 code-review（自动代码评审）在修复车道持续阻塞下第 4 轮产出无人消费的发现清单：本窗再耗 1.23 美元、171 秒墙钟，积压 44→54 条、仍零修复，其中最重的同一 critical 缺陷自 11-29 凌晨首次入列已滞留约 4 天（≈97 小时）；复发敞口：裁决不落地则每周期 1.2-1.7 美元持续空烧。
  - 证据：run code-review-1796144461（12-01 17:03Z 起跑的周期审查 run）run_metrics（框架逐 run 成本与延迟汇总记录）实测 10 turns/171.4 秒/1.2338 美元，含 1 次 84.6 秒 API 停滞（单次请求往返长时间无响应的空转等待，占 9 轮 API 往返的 11%、整 run 墙钟约 49%）；items.jsonl（评审发现清单）12-02 01:03 本地被重写为 54 条（critical 2/major 4/minor 34/info 14）；fix-progress.json（修复车道进度快照）mtime 仍停 11-28 02:37、total=17/done=0/phase=blocked；4 条升级告警（escalation，升级人工处置的告警）滞留进入第 5 天（admin_alerts.json 台账均在册 handled=false）。
  - 调查评估：在 fenix-website 项目 code-fix 车道（评审发现自动修复车道）售后维护时暴露。只读核实新增三项事实：① critical 缺陷获运行时实证——原型产物 prototype/help/04-cli.html 实测仅 14 字节（只剩 </body></html> 收尾标签的空白页），证实 md_to_html 三元表达式优先级错误真实存在；② 生产管线无此缺陷——SPEC 交付物 build_site.py:341 用独立 if 语句而非三元表达式，且重验冒烟 help 16 页全 200，波及面收窄为原型归档产物（17 个帮助页中约 11 个无 mermaid 图表的为空白页）；③ specs/（36 个文件）与 articles/（6 个文件）均已入库 tracked，修复合回路径已通。根因未变：上游回归契约三选一裁决（verify_regression_missing，回归契约缺失信号）自 11-28 起无人收口，fix 车道持续 blocked。与存量关系：11-29 waste 条目已立项同一问题，本条为第 4 次（恶化）重述，不另设出口；存量侧本窗有部分兑现——articles/ 内容资产已随主树散件升级处置入库（提交 5333653），主树全净。结论：评审空烧与积压的出口仍在既有三选一裁决内，裁决分诊时应按『缺陷所在文件是否产品交付物』调权——仅波及原型归档产物的 critical 不应压过 build_site.py 等生产文件上的 major。
  - 建议：维持既有出口：随 verify_regression_missing 三选一裁决同一动作分流 54 条积压，批次计划以 items.jsonl 现值重算（禁用 fix-progress.json 的 total=17 旧快照）；分诊排序按『产品交付物优先于原型归档产物』重排权重。

### 失误
- （当日无）

### 可改进
- **评审去重失效：同一缺陷跨轮换壳重复入库**
  - 自进化：问题成立 / 建议部分合理 / — 不需要
  - 影响：复发敞口：周期评审的去重指纹只做精确匹配，未修复缺陷跨轮换措辞重报即被当新发现入库——54 条积压中至少 6 条是 4 个真实缺陷的重复行，账本随每轮评审继续虚增，分诊清单与严重级别计数随之失真（同一 critical 缺陷被计成 2 条 critical + 1 条 major）。
  - 证据：items.jsonl 按（文件,行号）分组回源：build_proto.py:15（HELP_SRC 硬编码仓库外绝对路径缺陷）有 4 份重复条目，first_seen 跨 11-27/11-28/11-30/12-01 四轮且措辞各异；md_to_html 优先级缺陷共 3 份——其中两份落在完全相同的 (file,line)=(build_proto.py,160) 上、去重指纹不同（5d5c33200015 与 3387b87b77fb）且严重级别漂移（11-30 判 major、12-01 判 critical），另一份在行 146（原型文件 12-01 被 d830d0b 改动致行号漂移）；全表按位点归并后仅约 48 个真实缺陷位点。
  - 调查评估：在周期 code-review 积压对账时暴露，是 11-29 既有积压条目（消费侧零消化）之外新识别的供给侧虚增机制。已核实事实：54 条按（文件,行号）归并后约 48 个位点、重复行 ≥6 条；条目自带 fingerprint（去重指纹）字段但仅精确匹配生效，而评审 agent 每轮独立重读代码、独立措辞、行号随文件改动漂移，重报必然换壳绕过。根因：去重键过严（标题/行号派生的精确指纹），缺语义级归并。与存量关系：与 11-29 积压条目互补——该条解决『修不了』，本条解决『账本虚增』；与 12-01 条目『解锁后必须以 items.jsonl 现值重算』的约束同向——先归并去重，现值才可信。结论：机制小、收益直接（止住虚增、让积压计数反映真实缺陷数），可支撑框架侧 SPEC 立项。
  - 建议：SPEC 提案（框架侧）：评审车道入库前加语义去重——新发现与同文件 open 条目做相似度裁决（LLM judge 或嵌入比对，行号漂移 ±N 行内视为同位点候选），命中则更新既有条目的 last_seen/occurrence 计数并保留最重严重级别，不再插新行。

## 2026-12-03

- 自上次自省以来无 SPEC 活动，跳过自省。

## 2026-12-06

- 自上次自省以来无 SPEC 活动，跳过自省。

## 2026-12-07

- 自上次自省以来无 SPEC 活动，跳过自省。

## 2026-12-08

- 自上次自省以来无 SPEC 活动，跳过自省。

## 2026-12-09

- 自上次自省以来无 SPEC 活动，跳过自省。

## 2026-12-10

- 自上次自省以来无 SPEC 活动，跳过自省。

## 2026-12-11

- 自上次自省以来无 SPEC 活动，跳过自省。

## 2026-12-12

### 浪费
- **评审 run 单次 API 停滞 183.5 秒，占墙钟 83.7%**
  - 自进化：问题成立 / 建议合理 / — 不需要
  - 影响：本窗唯一的周期代码评审 run（code-review 车道，自动审查代码并入库发现项）219.3 秒墙钟里约 84% 是一次 API 往返的纯空转等待——单次 183.5 秒，剔除非停滞耗时后该 run 约 36 秒即可完成；run 成功收尾无产出损失，属过程性等待浪费。
  - 证据：告警 a856dc75ae4d（run_stall_budget_warning，单 run API 停滞累计越线的 warning 信号，窗内唯一 warning 级）；fenix-harness.log 行 8725-8727：round #2 单次停滞 183.5s（provider bigmodel.cn）、3 轮 API 往返中位 5.0s/max 183.5s/stall_wall=83.7%；run_metrics（框架逐 run 成本与延迟汇总行）wallclock_seconds=219.32、stall_total=183.53、cost_usd=0.927。
  - 调查评估：在周期评审收尾对账时暴露。已核实：停滞数字逐项回源 fenix-harness.log 8725-8727 原始汇总行与告警 evidence，两处一致；全程 provider 为 bigmodel.cn@glm-5.3-flash，日志无 provider switched / in-place retry 痕迹——单次慢往返后正常返回，run 成功，属自愈型单发。根因：与 11-28 既有条目「API 停滞无换道机制」立项的是同一形态——慢流无错误返回、不在既有 429 换道触发条件内；停滞自身的服务端降级 vs 本地网络两假说该条目已按「未定」处理，本窗单样本不足以推进裁决。与存量工作关系：11-28 提案（✓值得立项·待处理）至今未落地（spec/changes/ 仅 website-home-primary-pages、archive 为空），本条为复发确认，不重复立项。结论：单次 3 分钟级等待规模小，真正的敞口是停滞换道缺口仍在。
  - 建议：不另立项：该告警按其自身语义（success 终态不影响累计档、过程性浪费面留痕）作日摘要证据即可。若未来 7 日窗内同型「单次停滞>120s 且占墙钟>50%」复发 ≥3 次，按 11-28 既有提案（单次停滞 300 秒阈值触发向 escalation chain 后候选换道、带防抖）推进落地。

- **评审积压 54→65 条零消费，fix 车道 blocked 满 14 天**
  - 自进化：问题成立 / 建议部分合理 / — 不需要
  - 影响：周期代码评审本窗花 0.93 美元对本周网站变更产出 11 条新发现（7 minor + 4 info，全部落在 build_site.py），但自动修复消费方持续阻塞——积压账本 54→65 条、零修复，critical 级发现自 11-29 入列已滞留约 13 天；复发敞口：裁决不落地则每次源码变更触发的评审都继续向无消费方的账本入库（历史实测每轮 1.2-1.7 美元）。
  - 证据：run code-review-1797008592 终态 cost_usd=0.927，fenix-harness.log 8730 行「周期审查完成 inserted=11, fixed=0」；items.jsonl（评审发现清单）12-12 01:06 被重写为 65 条（critical 2/major 4/minor 41/info 18），与 12-02 存量 54 条（critical 2/major 4/minor 34/info 14）逐档相加吻合（minor+7、info+4=本次 inserted）；fix-progress.json（修复车道进度快照）mtime 停在 11-28 02:37，phase=blocked、reason=regression_section_missing、total=17/done=0；verify.yaml 行 10 头注确认 regression 段系有意省略（项目无测试体系）。
  - 调查评估：在周期评审与修复车道（code-fix，评审发现的自动修复车道）对账时暴露。已核实事实：积压算术逐档吻合；fix 车道阻塞快照 14 天未动；阻塞根因为 verify.yaml 无 regression 段而派批守卫 fail-closed、无测试体系豁免通道未落地——11-28/11-29 既有条目已立项并升级人工三选一（停用车道/补最小测试体系/框架豁免口）。本窗新增两点：其一，评审空窗 9 天（12-03~12-11 runs 归档无任何 code-review run）后随源码变更恢复——审查窗口机制 compute_window（审查范围自上次评审时点起算，spec/.fenix 目录不入窗）与两笔人工提交刚改动的 build_site.py 吻合，本次 11 条发现落在真实新变更上，检测本身有效而非空烧；其二，旧升级告警已随台账滚动出窗（admin_alerts.json 现存 18 条仅覆盖 12-06 起），当时的人工裁决是否收口无法从台账追溯、未核实——但 fix-progress.json 阻塞快照未动证明消费侧仍未解锁。与存量工作关系：本条为 11-29 评审积压条目的第 4 次恶化重述（前次 12-02），出口仍在既有三选一裁决内，不另立项。结论：评审侧无过错且本次产出有真实检测价值，浪费在 65 条账本零消费。
  - 建议：维持既有出口：人工对 verify_regression_missing（回归契约缺失信号）的三选一尽快裁决落地；解锁后修复批次 MUST 以 items.jsonl 现值 65 条重算（禁用 fix-progress.json 的 total=17 旧快照，12-01 条目约束继续有效），分诊按「产品交付物优先于原型归档产物」调权。

- **散件信号再发 3 条，tmp-build ignore 修复 13 天未执行**
  - 自进化：问题成立 / 建议合理 / — 不需要
  - 影响：site/.tmp-build（build_site.py 构建期临时目录，构建结束即删）每轮本地构建验收都重新触发散件首现信号——本窗 2 个构建循环复发 3 条（单循环内 2 分钟连发 2 条），零直接成本（info 级只提示、不唤起处置）但持续污染信号通道；复发敞口：注册表随目录消失复位，此后每次构建验收都重复 1-3 条。
  - 证据：告警 df27103b4622（12-11 17:15 本地，18 entry/6052229 字节）、05cd7f7a12ca 与 77fa3516d250（12-12 00:10/00:12 本地，18 entry/6067835 字节，间隔 2 分钟），均为 maintree_untracked_stray_first_sight（主树未跟踪散件首现提示，info 级）；三条时刻分别紧贴 17:18 与 00:24 两笔提交的构建验收窗口；.gitignore 行 25-31 仅盖 site/dist/ 与 .site-cache/（且两段内容重复），无 site/.tmp-build/；stray_untracked_registry.json 的 first_sight_dirs 现已复位为空（目录不存在即复位）。
  - 调查评估：在信号通道对账时暴露。已核实事实：三条信号 ID、时刻、体积逐条回源 admin_alerts.json；目录现不存在、注册表已复位——按信号自身语义「目录消失复位后再现视为新首现」，临时目录建-删生命周期注定每轮构建重报（00:10/00:12 同体积双报为同一验收循环内建-删-建被两个盘点周期分别捕获，逐行机理未核实，只下形态层结论）。与存量工作关系：11-29 条目「散件 gitignore 草案生成后无执行通道」与 11-30 条目建议③均已点名 site/.tmp-build 应补 ignore 且自进化判定为接受，13 天未执行——本条为复发确认，不重复立项。结论：一行 .gitignore 即可永久消音，缺口纯粹在「已接受提案的执行环节」。
  - 建议：执行既已接受的修复：.gitignore 追加 site/.tmp-build/（顺带合并行 25-31 的重复段落）；属人工/维护批一分钟动作，无需 SPEC。

### 失误
- （当日无）

### 可改进
- **【跟踪项】主树散件 WIP 同文件第 2 度 commit_stray_wip（原型修订轮次直改主树不入分支）**
  - 自进化：问题成立 / 建议部分合理 / — 不需要
  - 载体：本条目（admin 处置 run admin-fenixd-website-1797054883；铁律 10 evo-recurring-stray-remediation 根治二选一中选「挂显式跟踪项」）。复查时机：下次同文件集（specs/website-home-primary-pages/prototype/ 五页 + tools/agents/inject_agents.py）再发 maintree_stray_wip_stale 时。
  - 形态：原型修订工作流每轮直改主树后闲置，30 分钟宽限后升级告警，admin 只能逐轮提交收编——12-12 一日内已两度（d5ffc0f 第三轮 / 本轮第四轮）。改动为手写源文件（原型=UI 真相源），非构建生成物，untrack 反破坏仓库，故不适用 untrack_stray_wip。
  - 系统性出路（供人工裁决）：原型修订轮收尾应由该车道轮末自行提交，而非依赖 admin 滞后收编；若同文件集第 3 度触发，建议固化「原型修订轮末自动 commit」约定于该车道编排。
  - 【第 3 度复查记录 2026-12-12】复查时机已到：同文件集第 3 度 maintree_stray_wip_stale（first_seen 2026-12-12T09:23:50Z，指纹 ae2d46669f8e6dd1，admin run admin-fenixd-website-1797069288）按 commit_stray_wip 收编为 b93ff6d（第五轮精调：logo 尺寸校准 26px→32.5px + lockup SVG 重制 + agent-more 贴底对齐）。复查结论：① untrack 复核维持不适用（原型=手写 UI 真相源，非生成物）；② 一日三度收编（d5ffc0f/6bbb688/b93ff6d）实证该形态为确定性复发，跟踪项第 3 度触发即按约定升级为人工裁决项——系统性出路（原型修订车道轮末自动 commit 约定，改动落点在 Fenix Harness 框架的 prototype 车道编排而非本仓库）超出 admin 车道维护权限，不代行落地，处置记录已携 suggested_choice 建议注册表演进「固化轮末自动 commit / 或人工裁决该车道直改主树为合法形态免升级」；③ 若人工裁决前第 4 度触发，admin 继续按 commit_stray_wip 收编（改动为有效精调，无丢弃风险）。
  - 【第 5 度复查记录 2026-12-14】复查时机已到：同文件集第 5 度 maintree_stray_wip_stale（first_seen 2026-12-14T09:17:41Z，指纹 d4c3ef9aea71fe77，admin run admin-fenixd-website-1797241940；信号侧按指纹口径计为第 2 度处置）触发本条复查。本次改动=五页同构移动端导航 CSS 修复（nav.main 由 position:fixed 改相对页头 absolute 定位 + 100dvh 撑满，修复 backdrop-filter 页头使 fixed 后代包含块失效、移动端菜单被压进 65px 页头的 bug，五页 hunk 逐一核对同构、无杂散改动），清单仅五页 HTML（本轮无 inject_agents.py）。复查结论：① untrack 第 4 度复核维持不适用（改动仍为手写 UI 真相源修复，非生成物）；② 人工二选一裁决（固化轮末自动 commit / 声明直改主树合法免升级）截至 12-14 仍未落地，第 4 度（3e7bf30）与本度均按预案③继续 commit_stray_wip 收编；③ 本度起收编纪律固化：只声明 choice 不手工 git 提交（hash 由执行器回填），规避 12-13 双重执行 ERROR 失误教训的复发面。附带发现（建议随人工裁决一并知悉）：真实站点 site/dist/*.html 同样携带该 fixed 导航 CSS（grep 实测五页全命中），移动端菜单 bug 在部署产物上大概率同在——属产品缺陷修复，超出 admin 车道，建议随下一次 website 变更批顺带修复（对应发现清单已有相近条目家族）。
  - 【第 6 度复查记录 2026-12-22】复查时机已到：同文件集第 6 度 maintree_stray_wip_stale（first_seen 2026-12-22T03:52:41Z，指纹 48aec44631c10f66，admin run admin-fenixd-website-1797913537；信号侧按指纹口径计为第 3 度处置）触发本条复查。本次改动=community「近期动态」真实 Release 注入功能批：build_site.py 新增 inject_releases 阶段（GitHub Releases API 取 Fenix Harness 与 dsh-plugins 各最近 3 个 Release，API 不可达降级兜底行）+ verify 新增 data-release-rows≥1 断言；community.html 原型 comm-releases-list 示意行改版、.relgroup/.rellinks 样式与 road.* i18n 键段重写；why.html .chip 样式自 .cell 作用域提升为全局 + .pain-chips 胶囊导语；inject_agents.py 证据区 agent 计数注入（data-agent-count-stat）与 SDLC 文案；README.md 同步构建文档——较既有文件集扩 build_site.py 与 README.md 两文件，仍全为手写真相源非生成物。复查结论：① untrack 第 5 度复核维持不适用（手写 UI/构建/文档真相源，非生成物）；② 人工二选一裁决（固化轮末自动 commit / 声明直改主树合法免升级）截至 12-22 仍未落地，按预案③继续 commit_stray_wip 收编，收编纪律照旧：只声明 choice 不手工 git 提交（hash 由执行器回填）；③ 收编前自检已做：全量构建 BUILD_EXIT=0（含新 inject_releases 注入、verify 与冒烟五页 + help 200/annotator 404），新增代码无仓外路径依赖（GitHub API 经 urllib 且失败降级兜底行，符合 12-14 失误条目的收编前自检建议）。
  - 【第 7 度复查记录 2026-12-22】复查时机已到：同文件集第 7 度 maintree_stray_wip_stale（first_seen 2026-12-22T06:32:57Z，指纹 996d61eaceab7843，admin run admin-fenixd-website-1797923140；信号侧按指纹口径计为第 4 度处置）触发本条复查。本次改动=品牌名清扫续轮 + capabilities 页精修：build_site.py GH_RELEASE_REPOS 分组标题「dsh-plugins · DSH 插件」→「DeepSeek Harness 插件」；index.html hero.lede「DSH 等多种 Harness」→「DeepSeek Harness 等多种 Harness」（zh/en 双语）+ 快速开始命令行新增 cmdhint 导语行（p7.cmdhint 键）+ 能力全景死链修复为 capabilities.html#cap-command-center；capabilities.html 新增六卡「读：」help 文档深链（.cell .dl 样式与 c*.link 键）、站点截图网格 .stationgrid 四列布局（响应式 2/1 列）与步骤序号校准、CTA 快速开始/阅读文档按钮；community.html 与 docs.html 同构小改——全部为手写真相源语义改动，非生成物。复查结论：① untrack 第 6 度复核维持不适用（手写 UI/构建真相源，非生成物）；② 人工二选一裁决（固化轮末自动 commit / 声明直改主树合法免升级）截至本度仍未落地，按预案③继续 commit_stray_wip 收编，收编纪律照旧：只声明 choice 不手工 git 提交（hash 由执行器回填）；③ 收编前自检已做：全量构建 BUILD_EXIT=0（冒烟五页 + zh/en help 200、annotator 404、题注与图库断言全过），上游同步幂等（同源 3f616432ecef，仅 upstream/.source.json synced_at 时间戳刷新，已按 bdc9701 先例单独提交认领）。
  - 【第 8 度复查记录 2026-12-29】复查时机已到：主树散件 WIP（原型修订轮次直改主树不入分支）第 8 度触发 maintree_stray_wip_stale（first_seen 2026-12-29T01:25:27Z，指纹 2595a25fe57028b7，admin run admin-fenix-website-1798509573；信号侧按指纹口径计为第 4 度处置），文件集本度收窄为 research/why2/build_why2.py + specs/website-home-primary-pages/prototype/why.html——why2 研究车道首次纳入本跟踪项家族。本次改动=why 页两层图 amap 表格列宽校准（首列 minmax 190→250px、状态列 96→128px、min-width 880→1000px、.st 状态格加 overflow hidden 并收紧内边距为英文标签留宽），build_why2.py 构建源与 why.html 再生成产物同构 6+/4-。本度新增证据形态（归属实证）：处置诊断期内活跃工作流于本地 10:00:08 自行提交 503c434（仅 research/why2/deploy_proto.py，原型预览副本隐藏仿样横幅与配色 dock），距 admin 首次 git status 仅 100 秒；文件 mtime 同秒配对（09:24:54 build+why.html、09:59:25 deploy+why2.html）证实为长节奏直改主树、轮间自提交的 why 页工作流，30 分钟宽限落在其轮间思考间隙必然过期——信号「无主」判定系探测盲区（框架 evidence 已自注该形态升级仅为告警）。复查结论：① untrack 第 7 度复核维持不适用（构建源与原型均为手写真相源；why.html 更是 build_site.py:49 唯一界面来源 PROTO 的入库真相源，非生成物）；② 人工二选一裁决（固化轮末自动 commit / 声明直改主树合法免升级）自 12-12 挂起至今仍未落地，12-23 条目已量化悬置代价（两 run 3.38 美元尽数重诊），按预案③继续 commit_stray_wip 收编，收编纪律照旧：只声明 choice 不手工 git 提交（hash 由执行器回填台账）；③ 收编前自检已做：research/why2/build_why2.py:23 sys.path.insert 为仓内相对路径（非 12-14 失误条目 /tmp 仓外依赖形态），全量构建 BUILD_EXIT=0（冒烟五页 + zh/en help 200、annotator 404 全过）；④ 本度附带收口：构建自检触发的 upstream/ 随跑刷新（.source.json 指针 656063e3→d33f3792 + CHANGELOG 12-28 批注器统一条目 + 双语 16/18 两篇）已按 bdc9701 先例单独提交认领（8199774），注册表 commit_stray_wip desc 已补「已自行 git 提交请勿再声明」提醒语（12-13/12-15/12-28 三度处方落地，.fenix/core 为 ignore 路径不产生 tracked 提交）；24h 催办 5 条（3×tmp-build 首现、1×tools 首现、1×run_stall a856dc75ae4d）复核与 12-20 上轮结论一致均无新动作。

## 2026-12-13

### 浪费
- **评审积压涨至85条零消费，新增major滞留生产构建脚本**
  - 自进化：问题成立 / 建议部分合理 / — 不需要
  - 影响：周期代码评审本窗对当日19笔网站提交产出20条新发现（major +1、minor +18、info +1），评审积压账本（code-review车道跨轮累计的发现清单items.jsonl）从65条涨到85条、零修复——自动修复消费方code-fix车道（评审发现的自动修复车道）已阻塞第15天；复发敞口：修复裁决不落地，此后每次源码变更触发的评审都继续向无消费方的账本入库（历史实测每轮1.2-1.7美元）。
  - 证据：run code-review-1797095097（本窗唯一周期评审run，284.4秒/28 turns，成本字段本轮缺失未核实）于12-13 01:09本地重写items.jsonl为85条（critical 2/major 5/minor 59/info 19），其中first_seen_at=2026-12-12的20条为本窗新增；修复车道进度快照fix-progress.json（记录阻塞原因与批进度的文件）mtime实测仍停在11-28 02:37（phase=blocked、total=17、done=0、reason=regression_section_missing）；新增major为build_site.py:315「markdown图片语法![alt](src)未实现，帮助文档截图在站内渲染为!+链接而非图片」。
  - 调查评估：在周期code-review（自动代码评审）售后维护批中暴露。已核实：85条按severity分档与前值65条（2/4/41/18）逐档相加吻合、新增20条逐条回源first_seen_at，新增major内容经items.jsonl原文核实且落在产品交付物build_site.py上。根因未变：verify.yaml（验证契约）的regression段自11-27起有意省略（项目无测试体系），派批守卫fail-closed且无「无测试体系」豁免口，11-28/11-29既有条目已立项并升级人工三选一（停用车道/补最小测试体系/框架豁免口），至今未裁决。与存量关系：本条为评审积压条目家族（11-29→12-01→12-02→12-12）第5次恶化重述，出口仍在既有三选一裁决内，不另立项。结论：新增major落在产品交付物上，按12-02已蒸馏的「产品交付物优先于原型归档产物」分诊调权规则值得提级处理。
  - 建议：维持既有出口：人工对回归契约三选一尽快裁决；解锁后修复批次以items.jsonl现值85条重算（禁用fix-progress.json的total=17旧快照）；build_site.py:315图片语法缺陷可不等车道解锁，随下一次website变更批人工顺带修复。

- **评审run单次API停滞162秒占墙钟57%，同型再度复发**
  - 自进化：问题成立 / 建议合理 / — 不需要
  - 影响：本窗唯一周期评审run的284.4秒墙钟里162.1秒是一次API往返的纯空转等待（占57.0%，发生在第7轮），run成功收尾无产出损失，属过程性等待；该「单次停滞>120秒且占墙钟>50%」形态是12-12观察规则设立后的第1度复发，距「7日窗内复发≥3次则推进换道立项」的触发线尚余2次。
  - 证据：告警829d2512f71b（run_stall_budget_warning，单run API停滞累计越线的warning信号）：stall_total=162.1秒/墙钟284.4秒/占比57.0%/rounds=12/stalls=1；run_metrics（框架逐run成本与延迟汇总行）stall_details实测：round 7单次162.13秒、request_bytes≈258KB；run transcript无provider switched/in-place retry/gave up痕迹（grep计数0），停滞轮逐轮provider未留痕、不裁定。
  - 调查评估：在周期评审收尾对账时暴露。已核实：停滞数字逐项回源run_metrics原始行与告警evidence，两处一致；单次慢往返后正常返回、成功终态，属自愈型单发，全程无换道。根因：与11-28「API停滞无换道机制」既有立项同一形态——慢流无错误返回、不在既有429换道触发条件内；停滞自身的服务端降级vs本地网络两假说维持「未定」。与存量关系：12-12既有条目已为同型立规并判定「不另立项」，本条为其计数+1的复发确认，不重复立项。结论：单次约2.7分钟规模小，真正敞口是停滞换道缺口仍未落地且计数在积累。
  - 建议：按12-12既有规则继续观察计数；若7日窗内第3次复发，即按11-28既有提案推进框架侧立项「单次停滞超阈值向escalation chain（车道候选换道环）后候选换道，与429同路径、带防抖」。

### 失误
- **/tmp调试模块依赖随收编提交入主树，CI部署构建失败一次**
  - 自进化：问题成立 / 建议合理 / — 不需要
  - 影响：推送main触发的Deploy GitHub Pages工作流本窗失败一次（run 48940374152，本地14:13，15秒即败）：构建链脚本tools/agents/inject_agents.py依赖仅存在于本机/tmp的调试模块i18nlib，干净环境的CI必然ImportError；797564d的内容部署延迟约4.5分钟（14:17修复提交c48c148转绿，run 48940755194 success）。
  - 证据：gh run list实测：06:13:15Z「第三轮定稿」failure（15s）→06:17:35Z「修复CI构建失败」success；c48c148 diff删除sys.path.insert(0, "/tmp"); import i18nlib，代之以33行内联_i18n_span（括号配对定位PROTO_I18N字典）；git log -S证实该/tmp依赖由散件收编提交d5ffc0f（本地11:45）引入，该提交9文件/631行，含3个此前从未入库的全新工具文件（tools/agents/__init__.py、agents_data.py 142行、inject_agents.py 294行）。
  - 调查评估：在当日19笔网站提交的推送与CI验证环节暴露。已核实时间线：/tmp依赖先随d5ffc0f进入主树（admin处置run 1797047081按commit_stray_wip即散件WIP原样保真收编裁决选项，把工作区WIP连同3个全新未验证工具文件一并提交；transcript实测该run仅Write过处置JSON、对tools/目录只读+git add，故/tmp import来源于收编前的工作区WIP本身），14:13随「第三轮定稿」一并推送即败，4分钟修复。根因两层：①一次性失误——会话scratch调试代码（依赖仓外/tmp状态）写进了会被推送的构建链脚本，且本地冒烟必然测不出（本机/tmp文件存在，只有干净机器的CI能暴露仓外依赖）；②commit_stray_wip收编按设计原样保真、无任何质量门，全新工具文件经此通道直上main零校验点。与存量关系：无在飞SPEC相关；12-12散件跟踪项管「收编必要性」，本条是「收编内容质量」的新缺口面，互补不重复。结论：单发失误、爆炸半径小（部署延迟4.5分钟），但收编通道今后仍会扫入新scratch文件，复发敞口存在。
  - 建议：①约定构建链脚本（inject_agents.py/build_site.py）推送前做导入级冒烟并grep仓外路径依赖（sys.path.insert、/tmp字面量）；②与散件跟踪项的人工裁决合并处理：收编含全新工具文件时处置run先跑一次导入冒烟再收编，把「无仓外路径依赖」列为收编前自检项。

- **管理员自行收编后又声明choice致双重执行误报ERROR**
  - 自进化：问题成立 / 建议合理 / — 不需要
  - 影响：本窗全部3条ERROR日志（UTC 03:46/05:56/09:58）为同一误报形态：3个管理员处置run先自行git提交收编了散件WIP，收尾又声明choice_id=commit_stray_wip（交框架执行器一键提交的裁决选项），执行器复跑时清单内文件已全部提交、以「清单陈旧」口径记ERROR；同一处置在台账各落result=failed与result=resolved两条自相矛盾记录——业务结果无损（空提交守卫正确），损失在ERROR通道与审计台账语义被污染。
  - 证据：fenix-harness.log三条ERROR（choice_id=commit_stray_wip，文案「信号清单内文件已全部不在当刻工作区改动中……不产生空提交」）与d5ffc0f/6bbb688/b93ff6d三笔收编提交时刻各仅差24/29/70秒；admin_alerts.json同一信号各落failed记录（id 3141179c0f6b/34c4e8505c33/3f59311ba0c9）与resolved且error=「choice 执行未生效」记录（id 07ce6e957934/204c0d0de272/7cb27271f32c）；run 1797047081 transcript实测Bash调用「git add build_site.py specs/...」后声明choice；对照组run 1797073789处置摘要自述「按11-30双重执行事故教训（todo.md 128条），本次只声明不手工git commit，hash由执行器回填」→双记录均resolved、零ERROR。
  - 调查评估：在maintree_stray_wip_stale（主树tracked散件改动滞留告警）处置中暴露。已核实：ERROR与自行提交的先后时刻差、failed/resolved记录对、第4个run的守约自述均逐项回源。12-01既有条目曾对同型ERROR两假说并存（A：管理员违反契约自行执行后再声明；B：契约允许双做而执行器缺幂等对账）——本窗构成自然实验并裁决假说A：唯一「只声明不手工执行」的处置干净收口，其余三例全部复跑报错，即12-01建议的人工侧纪律一旦被遵守ERROR即消失。同时暴露制度化缺口：第4个run守约仅因其自行翻读了todo.md历史教训，纪律未写进处置手册或裁决选项文案，后续处置run未读到即复发；12-01建议的执行器侧幂等对账（框架侧）仍未落地。与存量关系：本条为12-01既有失误条目的恶化段（+3次复发）并附假说裁决新证据，不另立项。结论：根因可确定性归因（自然实验+transcript工具调用双证据），修复路径明确但两侧均未落地。
  - 建议：①框架侧维持12-01双建议：执行器对「清单文件已被本run窗口内提交覆盖」记成功语义、ERROR文案区分「清单陈旧」与「已由处置自行落地」，并在administrator手册写明「自行执行与声明choice二选一」；②本仓侧立即可做：在项目副本裁决注册表.fenix/core/dashboard/data/adjudication_choices.py（commit_stray_wip选项定义于其192行附近）的选项描述里附一句「若已自行git提交请勿再声明本选项」。

### 可改进
- **散件WIP一日4度收编，系统性出路仍待人工裁决**
  - 自进化：问题成立 / 建议部分合理 / — 不需要
  - 影响：主树tracked散件WIP（超30分钟宽限无人认领的未提交改动）同文件集本窗一日4度触发升级并各唤起一个管理员处置run：4 run合计约518秒墙钟/78 turns，产出4笔收编提交（d5ffc0f/6bbb688/b93ff6d/3e7bf30，均为有效原型精调无丢弃）；复发敞口：原型修订每轮在主树停留超30分钟即重演「信号→升级→处置run」全套（单套实测91-197秒），人工裁决不落地则下一轮原型精调继续触发。
  - 证据：4条maintree_stray_wip_stale信号（id a0eae580d9a3 03:43Z/a3b9b547c038 05:53Z/48906964aedd 09:54Z/47ccdfd88a41 11:09Z）→4个处置run（admin-fenixd-website-1797047081/1797054883/1797069288/1797073789，墙钟91.1/132.2/197.3/97.1秒，turns 22/18/25/13）→4笔提交（本地11:45/13:56/17:56/19:11）；第3度复查记录已按12-12跟踪项预案落盘，第4度（3e7bf30）按预案「admin继续按commit_stray_wip收编」执行。
  - 调查评估：在原型修订车道（fenix-prototype交互会话直改主树、不经框架实现分支）连续多轮精调后暴露。已核实：信号、run、提交三链逐对齐，改动集为五页原型HTML+构建脚本（手写UI真相源），untrack出路维持不适用。根因（跟踪项已蒸馏）：原型修订轮直改主树后停留超30分钟宽限，归因机制对非框架车道零命中即判无主；系统性出路（原型车道轮末自动commit约定）落点在Fenix Harness框架的prototype车道编排，超出本仓admin车道权限，第3度处置已携suggested_choice升级人工裁决。与存量关系：本条为12-12既有跟踪项的恶化重述（第4度兑现预案），出口仍在既有人工裁决内，不另立项。结论：按预案运转无损失，敞口收敛的唯一路径是人工裁决落地。
  - 建议：人工对第3度处置留痕的suggested_choice尽快二选一（固化原型车道轮末自动commit/或声明该车道直改主树为合法形态免升级）；裁决前admin继续按跟踪项预案收编。

## 2026-12-14

- 自上次自省以来无 SPEC 活动，跳过自省。

## 2026-12-15

### 浪费
- （当日无）

### 失误
- **首页循环表述改一族漏两族 6 处旧文案残留并已上线**
  - 自进化：问题成立 / 建议合理 / — 不需要
  - 影响：首页 hero 区表述已统一为「代码实现 → 自主验证 → 修复问题」并随 12-14 20:54 部署上线，但同页机制卡文案 p2.m2d（首页「Loop verification」机制卡描述）与页脚品牌文案 footer.brand 的中英双语共 6 处仍为旧表述「实现 → 独立验证 → 打回修复」——线上首页同页可见两套循环表述，产品核心价值主张口径分裂；无资源损耗，损失为对外表述一致性。
  - 证据：commit c9a5757（12-14 20:52，hero 循环表述修改）diff 实测仅改 specs/website-home-primary-pages/prototype/index.html 的 hero.lede 三处（正文+PROTO_I18N 页面内联中英翻译字典的中英两份）；同文件行 599/1086/1323（key p2.m2d 三处）与行 975/1229/1466（key footer.brand 三处）grep 实测仍为旧表述；提交信息自述「p2.m2d 与 footer.brand 未在本次范围」；site/dist/index.html（20:51 构建，未入库的本地构建产物）grep 实测新旧两组文案并存；CI run 49290925202（Deploy GitHub Pages 部署工作流，12-14 12:54:30Z，success，38 秒）已将混合状态部署上线。
  - 调查评估：暴露于 website-home-primary-pages SPEC（已 done）的首页售后文案修改。已核实事实：diff 范围、6 处残留行号、构建产物内容、CI 部署成功均回源核实。根因：同一循环表述族在单文件内散布 12 处（3 个文案 key × 正文+中文字典+英文字典），修改靠人工记忆定位；执行者明确知情（提交信息留痕「未在本次范围」）却未登记跟踪项或后续批，知情分批演变为无人跟进的悬空。与存量工作关系：spec/changes/ 仅 website-home-primary-pages（已 done）、spec/archive/ 为空，无在飞 SPEC 覆盖，属执行完整性缺口而非机制问题，一次补齐即可、无需立项。结论：线上表述分裂已用户可见，修复成本约 6 处文本+一次重建部署，低代价高确定性。
  - 建议：下一批 website 变更把 p2.m2d 三处（正文+中英字典）统一为「实现 → 自主验证 → 修复问题」族、footer.brand 三处同族对齐，重建 site/dist 并部署；此后同族文案修改固定收尾自检——按文案 key 全量 grep（如 grep -n 'p2\.m2d\|footer\.brand\|hero\.lede' prototype/index.html）核对正文与双字典同步，未改完的 key 登记跟踪项而非仅写进提交信息。

### 可改进
- **防双重执行纪律未固化进裁决注册表文案，固化停留在文档层**
  - 自进化：问题成立 / 建议合理 / ✓ 值得立项 · 处理：待处理 · 删除：是
  - 影响：复发敞口：「管理员自行 git 收编后再声明 choice（交框架执行器一键执行的裁决选项）致执行器复跑记 ERROR」同型失误的防复发纪律目前只写在 todo.md 复查记录文字里，裁决注册表 commit_stray_wip 选项描述（.fenix/core/dashboard/data/adjudication_choices.py 行 192-200）未附「已自行 git 提交请勿再声明本选项」提醒——按 12-13 实测，处置 run 未翻读 todo.md 历史即复发，单次复发代价为 3 条 ERROR 污染唯一错误通道+台账 failed/resolved 双记录（12-13 同型三连发实测）；而修复动作本身是选项 desc 一句话的一分钟改动。
  - 证据：adjudication_choices.py 行 192-200 的 commit_stray_wip 定义 grep 实测 desc 仅含「核对归属后直接提交主树信号清单内的散件改动（与 stash 类动作互斥，处置记录附提交 hash；全局信号可执行）」，无自行执行提醒；对照组：12-14 第 5 度处置 run admin-fenixd-website-1797241940（管理员处置 run，255.4 秒/48 turns/$1.21/零 API 停滞）自述「本度起收编纪律固化：只声明 choice 不手工 git 提交」，窗口内零 ERROR（fenix-harness.log 与数据摘要一致）证明纪律当轮被遵守——但守约来源是该处置翻读了 todo.md 教训，而非注册表文案。
  - 调查评估：暴露于 maintree_stray_wip_stale（主树已跟踪散件改动滞留告警）处置链。已核实：注册表 desc 原文、第 5 度复查记录自述（todo.md 12-12 跟踪项第 5 度复查记录）、窗口 ERROR=0 三项回源。12-13 失误条目已论证「纪律未写进处置手册或裁决选项文案，后续处置 run 未读到即复发」；本窗新增证据是「固化被高估」——复查记录写明纪律已固化，但执行面（注册表文案）实际未改，固化只存在于文档层，本窗守约具有偶然性、不具制度化保证。与存量工作关系：本条是 12-13 失误条目建议②（本仓侧立即可做）的执行跟踪确认，非重复立项，出口同一。结论：改动一分钟、敞口真实（下一轮原型精调触发第 6 度收编即考验），值得随散件跟踪项的人工二选一裁决同批落地。
  - 建议：在 .fenix/core/dashboard/data/adjudication_choices.py 的 commit_stray_wip 选项 desc 追加一句「若已自行 git 提交请勿再声明本选项」（约一分钟），使纪律不依赖处置 run 翻读 todo.md；随散件跟踪项的人工二选一裁决同批落地。

## 2026-12-16

- 自上次自省以来无 SPEC 活动，跳过自省。

## 2026-12-17

- 自上次自省以来无 SPEC 活动，跳过自省。

## 2026-12-18

### 浪费
- **五 run API 停滞合计约 28 分钟，两 run 占墙钟四到五成**
  - 自进化：问题部分成立 / 建议部分合理 / — 不需要
  - 影响：窗口内 5 个 run 出现 API 停滞（run 过程中单次 API 往返超阈值的长等待）合计约 1689.5 秒（约 28 分钟）纯等待，全部成功收尾、无产出损失，但显著拉长整条管线墙钟；最重的实现 run 占其墙钟 41.6%。
  - 证据：数据摘要第 6 节停滞聚合逐行：impl-bilingual-help-docs-manifest-1797490060-a1（实现分支 run）stalls=6 合计 952.8s、单次最长 335.6s；planner-plan-bilingual-help-docs-manifest-1797490060-a1（规划 run）stalls=5 合计 475.8s、最长 148.3s；另有 spec-review 109.3s、planner-judge 80.0s、administrator 71.6s。告警 e4799226af21 与 06b784ca3823（run_stall_budget_warning，单 run API 停滞累计越线的过程性告警）分别记录两 run 占墙钟 51.7%（墙钟约 921s、rounds=57）与 41.6%（墙钟约 2291s、rounds=156），与聚合行吻合（476/953 为取整）。
  - 调查评估：核实：合计 1689.5s 为第 6 节五条逐行数字的算术加总（单 run 分量口径，非另行汇总源）；两条大额 run 的占比与墙钟回源到 .fenix/admin_alerts.json 两条告警原文，数字一致。评估：检测面（单 run 累计档告警）已按设计命中且 success 终态不豁免，监测无缺口；停滞根因本窗口证据不足以裁决——摘要未附 provider switched / in-place retry / gave up 救回痕迹，「上游 API 延迟、限流退避、网络抖动」多假说并存，根因未定，按归因证据边界不做单一归因。与存量关系：无既有 SPEC 覆盖停滞的缓解与取证，现有工作止于告警。结论：属过程性浪费面而非产出损失，残余缺口在停滞时段的归因取证缺失，无法判断换道或退避能否缓解。
  - 建议：在 run 收尾指标中把停滞时段与当时的 provider 上下文（端点、连续错误、退避间隔）关联留档；连续多 run 停滞占墙钟超 40% 时在车道级汇总升一档提示，为后续「高停滞换道」决策积累证据，而非先按未经证实的根因修复。

- **同一散件 WIP 告警双通道重复处置，自动 choice 竞态失败空转**
  - 自进化：问题部分成立 / 建议部分合理 / — 不需要
  - 影响：一次散件 WIP 滞留告警由 administrator（管理员处置代理）认领 run 与自动处置 choice 两条通道同时接手，choice 晚 58 秒执行失败，产生 1 条 ERROR 日志和 1 条 failed 且未闭环的处置记录，属无产出的重复消耗；空提交被守卫正确拦下，无实际损害。
  - 证据：告警 d65421b12507（maintree_stray_wip_stale，主树 tracked 未提交散件滞留超 30 分钟宽限且在飞车道零命中的无主判定；指纹 99f694dd92bb227d，first_seen=2026-12-17T08:03:57Z）派生处置；administrator run admin-fenixd-website-1797496595 于 08:36:35Z 开始处置（记录 787dfc5fd927），08:40:00Z 提交 b604960（git show 核对恰为 upstream/.source.json 与 upstream/docs/help/guides/08-dashboard.md 两文件，与告警清单一致）；自动 choice（处置动作 commit_stray_wip，把无主散件直接提交入库；记录 2a863db4245d，result=failed）于 08:40:58.819152Z 对陈旧清单执行失败，ERROR 原文「信号清单内文件已全部不在当刻工作区改动中……不产生空提交」。
  - 调查评估：核实：告警→administrator 认领提交→choice 失败三段时间线由 admin_alerts.json 逐条记录与 git show b604960 交叉验证，文件一致、58 秒时序差成立。根因：同一指纹（同一次滞留事件的去重键）告警同时派生「administrator 认领」与「自动 choice」两条处置路径，缺认领互斥或取消联动，choice 按快照清单执行遇陈旧是设计内竞态。与存量关系：守卫（拒绝空提交）已把损失压到日志噪声级；administrator 处置记录 daa55066907f 诊断确认该 WIP 为构建期 ensure_upstream()（上游副本自动同步步骤）的例行副产物，源头治理见改进条目「upstream/.source.json 每跑刷新即变」。结论：本次纯为重复处置空转，且有更坏次序敞口——若 choice 先执行，会把 administrator 拟核对后语义化提交的散件原样 commit。
  - 建议：choice 执行前检查同指纹是否已有 administrator 处置在跑或已完成认领（认领互斥），administrator 落认领记录后自动作废待执行 choice；此类「清单陈旧、已由他路处置」的失败降级为 INFO 留痕，不再记 ERROR。

### 失误
- **capabilities 页灯箱自重绘引入起失效约 6 天未被守卫捕获**
  - 自进化：问题成立 / 建议合理 / — 不需要
  - 影响：官网 capabilities（能力地图）页的图片点击放大（灯箱）自 2026-12-11 17:18 随 BMAD 风格重绘引入起即完全不响应，直至 12-17 19:37 才修复，功能缺失持续约 6 天；期间站点多次构建部署（12-15 移动端系列、12-17 双语系列均以此原型为源）均带此缺陷，且是靠人工核验而非任何自动化检查发现。
  - 证据：修复提交 6f6e36b（12-17 19:37）自述根因「BMAD 重绘把图片容器改为 .wideimg 且不在 <figure> 内，灯箱选择器 figure .imgwrap img[data-lb] 匹配 0 张」；git show 1725775（12-11 17:18「BMAD 风格重绘五页」）中 capabilities.html 同时含 9 处 wideimg 容器、8 处 data-lb 绑定而仅 3 处 imgwrap，同提交的 index.html 则是 imgwrap+data-lb 结构（灯箱正常），与「capabilities 页独有失效」吻合；git log -S data-lb 显示 index.html 中该绑定唯一次数变化点即 1725775，即灯箱功能与失效结构同提交引入。
  - 调查评估：核实：引入时间与失效时长由 1725775 与 6f6e36b 的 git 内容回源确认，约 6 天（12-11 17:18 至 12-17 19:37）成立。根因：重绘改动 DOM 结构（图片容器移出 figure）时未同步灯箱绑定选择器，选择器与页面结构强耦合，verify（构建校验）与 smoke（构建冒烟）都不覆盖交互绑定的命中存在性，故零匹配静默放行 6 天。与存量关系：58b2bfb 同日新增的伪标签泄漏守卫只覆盖 script 被吞一类失效，与本类「绑定 0 匹配」互补不重复；6f6e36b 已放宽五页选择器完成修复，执行失误本身已闭环。结论：失误已修，但同类回归面（结构调整破坏交互绑定）仍无守卫，系统性部分转改进条目「页面结构调整破坏交互绑定无守卫」。
  - 建议：无需重复修复动作；把「含图页面 img[data-lb] 命中数至少 1」的交互绑定守卫并入 verify（见改进条目），防下次重绘复发。

- **英文 07 篇页头中文泄漏：渲染器未转义伪标签吞掉 script**
  - 自进化：问题成立 / 建议合理 / — 不需要
  - 影响：英文站 07 篇（帮助文档第 7 篇）页头显示中文且该页 i18n（多语言切换）与灯箱失效——正文行内代码里的裸占位符被浏览器解析为未知 HTML 元素，吞掉了后续 <script> 节点；当日引入当日 18:42 修复，修复后全量核验 67 页零泄漏。
  - 证据：修复提交 58b2bfb（12-17 18:42）仅改 build_site.py 一个文件（30 行）：渲染器按标签白名单转义行内代码与裸占位符（<number>、<model>、<run_id> 等），并新增 verify 伪标签泄漏守卫；英文帮助页 33 篇系当日 15:02 由 5688dd3 随上游子树同步引入本仓库构建。
  - 调查评估：核实：修复内容与守卫由 git show 58b2bfb 确认，67 页零泄漏为提交自述的核验结论。根因：渲染器对文档正文行内代码段未做 HTML 转义，形如标签的占位符直接进入产出页，浏览器把 <number> 等当未知元素吞掉后续 script，i18n 与灯箱随之失效、英文界面露出中文——属渲染管线的执行层缺口而非一次性手误，所有含占位符的页面都暴露在同风险下。与存量关系：与本窗口灯箱选择器失误同属「产出页被静默破坏而构建校验不覆盖」的守卫家族，但该缺口已随本提交闭环（白名单转义 + verify 守卫）。结论：已修复且带防复发守卫，无残余缺口。
  - 建议：无需新动作，守卫已覆盖；后续模板或渲染管线改动保持必跑 verify 即可。

- **灯箱重做遗留居中缺陷，41 分钟后补修一轮**
  - 自进化：问题部分成立 / 建议合理 / — 不需要
  - 影响：灯箱原图查看器重做（7f61bfb，23:18）后图片在查看器内不居中——frame 先用 flex 预居中未缩放图框、又以 transform 定位，两套定位叠加偏移；41 分钟后 f035723（23:59）补修，多消耗一轮修复与核验，属会话内自检发现、未流出部署的轻微失误。
  - 证据：7f61bfb 提交灯箱重做（去缩放上限、滚轮缩放、拖拽平移等）；f035723 提交自述「frame 不再用 flex 预居中未缩放的图框，transform 为唯一定位」，同提交含五页 prototype 与 tools/help_template.py 共 6 文件改动。
  - 调查评估：核实：两提交相差 40 分 24 秒，修复内容与自述一致（git show f035723）。根因：重做时新旧两套定位机制并存（flex 预居中与 transform），提交前未对缩放后的最终视效逐状态核验。评估：当轮内发现并修复，无部署外损失，按执行失误下限记录。与存量关系：与灯箱选择器、伪标签两失误同属灯箱/页面交互改造期的质量问题，无 SPEC 层缺口。结论：记录在案即可，无需立项。
  - 建议：交互组件重做提交前按状态清单（打开、缩放、拖拽、复位）过一遍截图核验，把这类视效回归挡在提交前。

### 可改进
- **upstream/.source.json 每跑刷新即变，反复制造散件 WIP 告警循环**
  - 自进化：问题成立 / 建议合理 / ✓ 值得立项 · 处理：立项失败 · 删除：否
  - 影响：上游副本元数据文件 upstream/.source.json（记录同步来源、commit、时间戳、页数）每次同步都会变化，12-17 一天内被提交 3 次，还额外触发一次滞留约 36 分钟的 major 级无主告警，消耗一次 administrator run 与一次失败的自动处置；同类事件再发生一次将重复整套「告警→认领→处置」开销（复发敞口）。
  - 证据：git log 该文件当日三次入库：5688dd3（15:02，105 文件全子树刷新）、1377f5c（15:22，自述「仅 .source.json 元数据，内容无变化」仍单独成提交）、b604960（16:40，散件 WIP 认领）；git show b604960 显示该文件仅 repo（本地路径与 github URL 两种取值间翻转）、commit、synced_at 三字段变化；告警 d65421b12507 first_seen=2026-12-17T08:03:57Z 至 16:40:00 认领提交，滞留约 36 分钟。
  - 调查评估：核实：三次提交、字段级 diff、滞留时长均回源自 git log/show 与 admin_alerts.json。根因：synced_at 时间戳使文件在内容零变化时也必变（1377f5c 为直接证据），且 repo 字段随同步源（FENIX_HARNESS_SRC_URL 本地源或 github 远端）取值翻转，产出不确定；该仓库「上游内容落库 + 构建期自动更新」的设计（277eab0）有意跟踪此文件，问题只在「无变化也产生变更」。与存量关系：5a0afca 已把 .fenix-run-result.json 加 gitignore 解决另一类运行时噪声，思路同类但未覆盖本文件；无在飞 SPEC 涉及。结论：系统性缺口，值得小 SPEC 立项；治理后可同时消掉散件 WIP 双通道竞态（见 waste 条目）的主要触发源。
  - 建议：立项小改：sync_upstream 仅当上游 commit 或内容集变化时才改写 .source.json（synced_at 不再单独触发改动）；repo 字段固定为规范 github URL，使例行同步不再产生工作区噪声。

- **页面结构调整破坏交互绑定无守卫，灯箱 0 匹配潜伏 6 天**
  - 自进化：问题成立 / 建议合理 / ✓ 值得立项 · 处理：立项失败 · 删除：否
  - 影响：灯箱绑定选择器与页面 DOM 结构强耦合，BMAD 重绘改容器后 capabilities 页匹配 0 张，verify 与 smoke（构建校验与冒烟）全绿放行，缺陷潜伏 6 天靠人工发现；同类事件再发生一次的敞口是又一次数天级线上功能静默失效。
  - 证据：6f6e36b（12-17 19:37）修复前选择器 figure .imgwrap img[data-lb] 在 capabilities 页命中 0 张（该页容器为 .wideimg，不在 figure 内，见 1725775）；期间 12-15 移动端系列与 12-17 双语系列均通过构建部署，无任何检查报警；发现途径是 12-17 晚灯箱功能迭代时的人工核验。
  - 调查评估：核实：失效时长与 0 匹配由 1725775（重绘引入）与 6f6e36b（修复）的 git 内容回源。评估：58b2bfb 已为「伪标签吞 script」一类 i18n 失效加 verify 守卫，6f6e36b 放宽选择器是修复而非守卫——「交互绑定在每页命中数至少 1」这层回归面至今无任何检查覆盖；本窗口两次静默破坏（灯箱 0 匹配、伪标签泄漏）同属此守卫家族缺口，互为印证、不重复。与存量关系：无既有 SPEC 或知识页覆盖（spec/knowledge/ 目录不存在）。结论：值得与伪标签守卫同族小立项，把交互绑定存在性纳入构建校验。
  - 建议：verify 新增交互绑定守卫：含图片的页面 img[data-lb] 命中数至少 1、产出页含 i18n 注入脚本；重绘或模板类改动后必跑，命中 0 即 fail。

- **在飞实现分支期间主树 spec 修订是闸门盲区，本次侥幸无损**
  - 自进化：问题部分成立 / 建议部分合理 / — 不需要
  - 影响：实现分支在飞期间主树 spec 目录出现已提交修订（daf2774 补 .spec.yaml 双语标题与 locale），现行三道闸门（针对未提交改动的并发保护）不覆盖已提交修订，存在 merge-back（实现分支合并回主树）相撞风险；本次由 administrator 只读诊断确认合并后字节一致、17/17 任务无损，属侥幸闭环，同类事件再发生且真撞车时代价约一轮 merge-back 冲突处理加复核（复发敞口，参照本次 impl run 墙钟约 2291 秒）。
  - 证据：告警 e2032c7747e9（spec_amendment_inflight，major，spec=bilingual-help-docs-manifest，15:25）自述「与分支 fenix/bilingual-help-docs-manifest-1797490061 对同一 spec 目录的改动存在 merge-back 相撞风险（现行三道闸门只覆盖未提交改动）」；处置记录 a58f1b4fc8ad 结论 resolved：git diff daf2774 5800243 -- spec/changes/bilingual-help-docs-manifest/.spec.yaml 为空（修订在合并后字节一致）、tasks.md 17/17 已勾；daf2774（15:05）晚于 impl run 派发、早于合并 5800243（15:25），在飞期间成立。
  - 调查评估：核实：告警原文与处置只读诊断（merge 完整性校验命令与结论）均回源自 admin_alerts.json；框架自身已断言「在飞期间出现已提交修订」，无需另行推断时序。根因：闸门设计边界——只拦未提交改动，不拦已提交修订，主树 spec 收尾提交与在飞分支之间无协调机制。与存量关系：无既有 SPEC 覆盖此盲区；本次靠 administrator 人工级只读诊断兜底成功，校验逻辑（合并后字节一致比对）已存在于处置记录但未沉淀为自动步。结论：敞口型系统性缺口，值得立项自动化。
  - 建议：立项：在飞分支存在期间对主树该 spec 目录的已提交修订加闸（提示等待 merge-back 或自动标注风险）；merge-back 时自动执行「修订在合并后字节一致」校验，把 a58f1b4fc8ad 处置中的手工校验脚本化。

- **.history 目录 9 个 untracked 散件滞留，两次 info 告警未治理**
  - 自进化：问题部分成立 / 建议合理 / — 不需要
  - 影响：编辑器 Local History 插件目录 .history/ 以 9 个 untracked entry（主树未跟踪文件）滞留工作区，16:09 首现提示、16:39 超宽限滞留告警，至今既未入库也未 ignore，属纯噪声面；盘点周期每轮都会重复提示。
  - 证据：告警 11c910e1b6fc（maintree_untracked_stray_first_sight，主树未跟踪散件首现提示，16:09，「目录型产物集合 .history 首次出现 9 个 untracked entry」）与 72c80be70672（maintree_untracked_stray_stale，超 30 分钟宽限滞留，16:39）；当前 git status 仍显示未跟踪的 .history/ 目录。
  - 调查评估：核实：两条告警回源自 admin_alerts.json，目录至今仍在（本会话起始 git status 同样显示）。评估：info 级只提示不处置是设计内降噪，但该目录是编辑器插件副产物，与 site/.tmp-build 同类——后者已于 2026-12-12 预防性 ignore（administrator 处置记录 daa55066907f 提及），.history/ 属同一治理模式的漏网项。与存量关系：无 SPEC 涉及，属仓库卫生小改。结论：一行 gitignore 可消掉的重复噪声，不值得独立立项，可随手处理或并入其他仓库卫生改动。
  - 建议：.gitignore 增加 .history/（编辑器 Local History 目录），与既有 site/.tmp-build 的预防性 ignore 同模式。

## 2026-12-19

- 自上次自省以来无 SPEC 活动，跳过自省。

## 2026-12-20

### 浪费
- **五条陈旧 info 信号滞留信号面，升级处置重复核查空耗轮次**
  - 自进化：问题成立 / 建议部分合理 / — 不需要
  - 影响：本次 admin 处置 run（管理员处置代理的一次执行，239 秒、24 turns、约 1.28 美元）专门花一步「催办 5 条逐条核查」，核查对象全是 12-11~12-12 创建、早已实质失效的一次性 info 信号（产生一次提示后不再重复的最低档信号）：三条 site/.tmp-build 首现提示的目录已不存在且 12-12 已预防性 ignore，一条 tools 提示的集合已消失复位，一条 run_stall_budget_warning（单 run API 停滞累计越线的过程性告警）已是 9 天前的一次性事件——5 条核查全部无新产出，属重复劳动。复发敞口：info 信号无退役机制，每次 major 升级处置都要重查全部积压，积压越多单次处置越贵。
  - 证据：5 条信号在 admin_alerts.json（管理员告警与处置留档）中至今 handled=False：df27103b4622、05cd7f7a12ca、77fa3516d250（site/.tmp-build 首现提示，12-11 创建）、b75c96920a92（tools 首现提示，12-12 创建）、a856dc75ae4d（run_stall_budget_warning，12-11 17:08Z 创建）；处置记录 5cb303591412（本次散件升级的最终诊断与处置留档）处置时间线第 5 步「催办 5 条逐条核查」及最终结果段的逐条收口结论。
  - 调查评估：在处置本次散件升级信号时暴露。已核实：admin_alerts.json 逐条读取确认 5 条记录 handled=False、status=None 挂在信号面，创建于 12-11~12-12（本次核查时点已 8~9 天）；升级证据文本「另附 5 条超 24h 催办告警需核查」把它们整体组装进本次 major 升级，admin run 随之逐条核查并给出收口结论（三条目录已不存在加已 ignore、一条集合已消失复位、一条 9 天前一次性过程信号），全部无动作产出。根因：info 档一次性信号按设计只发一次提示，但底层条件消失后记录不自动过期或复位，长期滞留信号面并在下次升级时整体附带。与存量工作关系：12-18 条目「散件 WIP 告警双通道重复处置」是认领互斥缺口，与本条「陈旧信号不退役」互补不重复；12-18 条目「.history 目录 9 个散件滞留」已随本次 dfa9b1d 的预防性 ignore 闭环，不再重述。结论：小额但纯粹的重复劳动，机制上可零成本消除。
  - 建议：给 info 档一次性信号加退役机制：底层指纹消失或超 N 天自动置 handled 或 expired，升级证据组装时只附未退役项；choice（处置动作）执行成功时顺带关闭同源已失效 info 信号，让催办核查只面对活信号。

### 失误
- （当日无）

### 可改进
- **设计源料滞留主树约一日才升级入库，产出流程缺收尾归属裁决**
  - 自进化：问题成立 / 建议部分合理 / — 不需要
  - 影响：约 9MB（207 项，合计 9390296 字节）工作产物滞留主树约 24 小时无版本保护，其中 design/ 198 项为 logo 锁定标设计源料（BRIEF.md 含两轮用户反馈存档、三轮迭代稿、生成工具链、SIL OFL 可再分发字体包，入库约 8.4MB），滞留期间一次工作区事故即可能丢失；处置消耗 1 条 major 升级告警与 1 个 admin run（239 秒、24 turns、约 1.28 美元），并附带核查 5 条陈旧催办。同类设计探索产物再滞留一次，将重复「约一日无保护 + major 升级 + admin run 约 1.3 美元」整套开销（复发敞口）。
  - 证据：信号 86495d97b7c3（maintree_untracked_stray_escalated，主树 untracked 散件滞留升级告警，major）：207 项滞留超 24 小时（滞留计时 first_seen=2026-12-18T07:49:52Z）；处置记录 5cb303591412（admin run admin-fenixd-website-1797666685 的最终诊断留档）；提交 dfa9b1d（12-19 15:54 本地时间，design/ 198 项入库加 .gitignore 追加 .history/ 段）与 5e98db2（12-19 15:55，追加 41 条 ignore 规则）；daemon 日志（UTC）12-19 07:50:30 升级、07:51:25 唤起 Administrator、07:55:25 resolved；design/ 目录首现为 12-18 01:24:59Z（2 项起）。
  - 调查评估：本次处置暴露的是 12-17~12-18 页头锁定标重设计（提交 97ae65f 等，矢量化成果已入库）遗留的稿件源头归属问题。已核实：design/ 目录 12-18 09:25 本地时间首现即被盘点记录，集合成形后按滞留计时 24 小时升级 major，升级到唤起仅 55 秒、唤起到 resolved 仅 4 分钟，反应链本身健康；处置后 git status 全量归零，指纹（同一次滞留事件的去重键）消失后同集合不重复升级。根因：产出设计稿的会话在提交矢量化成果时未同步收编稿件源头，而盘点链 info 档按设计只提示不动作，唯一强制动作点在 24 小时升级档，形成「产出不收编、滞留等升级、admin 兜底」的固定模式——daemon 日志显示该升级信号已是第三次（11-29 8 项、12-01 6 项、本次 207 项，前两次均为 articles/ 稿件）。与存量工作关系：12-18 条目「.history 目录 9 个散件滞留」只覆盖编辑器本地历史目录一侧且本次已按其建议 ignore 闭环；design/ 侧无既有条目、无 SPEC 覆盖（spec/changes 活跃区 bilingual-help-docs-manifest 与 website-home-primary-pages 均已 done 待人工归档、与仓库卫生无关），admin 处置记录「对人类的建议」自承此为系统性观察但仅留痕未立项。结论：系统性缺口，值得小立项——把「产物归属裁决」前移到产出流程收尾，而非依赖事后盘点升级兜底。
  - 建议：立项小改：在会话与 SPEC 收尾清单加「git status 非空即归属裁决」检查点（入库提交、追加 ignore、claim 登记三选一当场定），并把盘点 first_sight（散件首现提示）路由为对在飞工作的收尾提醒而非等 24 小时升级档；顺带把处置记录 5cb303591412 建议栏已定义的 commit_untracked_stray（认领入库）语义补进盘点信号四个执行选项，避免下次借道 ignore_untracked_stray 选项完成入库提交。

## 2026-12-21

- 自上次自省以来无 SPEC 活动，跳过自省。

## 2026-12-22

- 自上次自省以来无 SPEC 活动，跳过自省。

## 2026-12-23

### 浪费
- **散件收编一日两度复发，全窗 2 个 run 尽耗于重诊悬置决策**
  - 自进化：问题成立 / 建议合理 / — 不需要
  - 影响：同一文件集散件 WIP（主树已跟踪未提交改动）一日内第 6、7 度复发，各触发一轮「告警→管理员处置 run 全量诊断→收编→挂跟踪项」循环，两个 administrator run 合计 3.38 美元、51 turns、约 883 秒墙钟——即本窗全部 2 个 run（数据摘要第 2 节总 run 数 2）尽数消耗在重诊一个自第 3 度起已明确的复发根因上，唯一待办「人工二选一裁决」三度催办至今未拍板；窗闭时工作区已有第 8 度触发源（upstream/.source.json 随跑刷新再度变脏）。
  - 证据：run 归档终态行回源：admin-fenixd-website-1797913537（第 6 度处置，1.77 美元/28 turns/340 秒）与 admin-fenixd-website-1797923140（第 7 度处置，1.609 美元/23 turns/543 秒，中途 1 次 69.4 秒 API 停滞）；两轮共产出 6 条 admin 提交——收编 572f413（8 文件）与 7897cd0（5 文件）、跟踪项复查记录 06fcbe6 与 483a147、上游副本随跑刷新认领 bdc9701（29 文件）与 18eddef；第 6 度处置自述「散件人工二选一裁决（第 3 度起三度催办仍未拍板）」、第 7 度自述「根治出口仍是跟踪项挂起的人工二选一裁决（固化原型车道轮末自动 commit / 声明直改主树合法免升级）」；git diff 实测 upstream/.source.json 当前为脏（commit 指针 04ab0d2→c57f714e，非仅时间戳）。
  - 调查评估：暴露于 maintree_stray_wip_stale（主树已跟踪散件改动滞留超 30 分钟宽限且在飞车道零命中的无主判定信号）处置链。已核实事实：两 run 成本轮次回源 run 归档 JSONL 终态行（合计口径为两 run 分量加总，窗内无其他 run）；6 条提交经 git log/show 核对存在且内容与处置自述一致；「人工二选一未拍板」引自两轮处置终态自述原文。根因：决策悬置——修复动作落点在框架 prototype 车道编排（超出本仓库 admin 车道权限），处置 run 每轮只能按预案重诊重收编，形成「会话直改主树→宽限判无主→admin 全量诊断收编」的固定循环，本轮两度复发即其利息。与存量工作关系：12-18 条目「upstream/.source.json 每跑刷新即变」标记立项失败仍未落地（本窗 bdc9701/18eddef 两次手工认领上游副本即其持续代价），12-20 条目「产出流程缺收尾归属裁决」同向，两轮处置自述的人工二选一即这些条目的共同出口，本条是该决策悬置的代价量化，不另立新案。结论：循环本身可由一次裁决止损，裁决前每轮继续按「收编+挂跟踪项」预案执行即可。
  - 建议：尽快拍板散件跟踪项挂起的人工二选一（固化原型车道轮末自动 commit，或声明直改主树合法免升级），裁决落地后本循环自然消解；顺带重启 12-18 已立项失败的 .source.json 小改（仅内容变化时改写），减少每次收编附带的上游副本认领开销。

### 失误
- **散件处置已生效却误发 critical 升级，悬挂待人工收口**
  - 自进化：问题成立 / 建议合理 / — 不需要
  - 影响：第 6 度散件收编处置实际已生效（8 文件经收编提交入库、构建自检 PASS），但底层信号未随处置回写收口，2.5 小时后 AdminMonitor（守护巡检）孤儿收敛对这起已生效处置误发 1 条 critical 升级告警，至今 handled=false 悬挂信号面，把一起无需人工介入的事件挂成「需人工介入」；按 12-20 实测形态，后续每次 major 升级处置的催办核查都会把这条陈旧升级附带重查一次。
  - 证据：升级 99d06c63cf9a（AdminMonitor 孤儿处置收敛核查的误报产物，created 2026-12-22T07:05:40Z，severity=critical，handled=False）原文「处置组已终态但底层信号 maintree_stray_wip_stale 仍未收口，生效核查未找到动作已实际生效的真实状态证据」；对照仓库真实状态：收编提交 572f413（12-22 12:31 本地，git show 核对 8 文件与信号清单一致）+06fcbe6+bdc9701 均已入库，处置终态记录 401ad22135fa/0b13d4922d61（result=resolved）04:31:19Z 落账；本核查时点两底层信号记录 d17962ec03f8 与 076ae0640a89 均 handled=True——升级所赖的条件已消失，唯升级记录本体无机制关闭。
  - 调查评估：暴露于第 6 度散件处置 run admin-fenixd-website-1797913537 的收尾落账环节。已核实事实：处置动作与终态记录、收编提交三者齐备且同刻（04:31Z）落库，生效核查却在 07:05:40Z 判「未找到动作已实际生效的真实状态证据」——仓库真实状态与核查结论相悖，升级属误报而非处置失效。信号回写（处置 run 收尾把底层信号标记 handled 的落账步骤）缺失的成因未定、多假说并存（run 收尾回写异常、回写门时序边界），run 终态 is_error=False/terminal_reason=completed 使「中断」假说存疑但证据不足以裁决，按归因证据边界只写形态层、不下单一归因；误报升级的机制成因已可源码级单因裁决，见 improvements 配套条目。与存量工作关系：12-20 条目「升级告警缺宿主终态自动失效」与本条同族互补（彼条讲升级记录不清对，本条讲升级误发出），非重复立项。结论：当前唯一待办是人工把 99d06c63cf9a 手动 resolve 收口（处置确已生效），机制面转 improvements 条目立项。
  - 建议：人工核对 572f413/06fcbe6/bdc9701 三条提交后，把升级 99d06c63cf9a 手动 resolve 收口；机制修复（生效核查证据面扩展）由 improvements 配套条目承接，本条不重复立项。

### 可改进
- **生效核查缺散件类归一白名单，已生效处置必误报升级**
  - 自进化：问题成立 / 建议合理 / ✓ 值得立项 · 处理：待处理 · 删除：是
  - 影响：复发敞口：凡散件收编类处置组（spec-less 信号，即无宿主 spec 的守护级信号，落盘 spec=None）进入孤儿收敛巡检且信号恰好未随处置回写，生效核查按现有证据家族必然查不到生效证据、必然 fail-closed（查不到证据宁可升级人工也不假闭环的保守取向）误发 critical 升级并悬挂待人工——本次实测代价 1 条 critical 告警加一次人工核查；本窗第 7 度处置组（记录 64e6ac90b51e，同为 resolved 终态）若同样出现回写缺失即复现同型误报。
  - 证据：源码级证据链（.fenix/core/admin_monitor.py）：孤儿处置生效核查 _orphan_group_effect_evidence（行 10762 起）取组 spec 用 _normalize_orphan_group_spec（仅归一 None↔"global" 两种空形态），处置组记录的 spec="fenixd-website"（项目名）被当具体 spec 名去 state_machine.read_one 查 STATE（框架规格状态账）——无此条目落空；证据家族③（STATE 旁证）以 sig_spec is None 为门被跳过；家族②（提交旁证）只认「提交消息含 spec 名的 merge commit 或归档收尾提交」，散件收编提交（消息形如「[fenix] admin: 提交主树散件 WIP…」）两者皆非；家族①（解冻族 Transition 留痕）与散件收编无关——四路全空，fail-closed 升级必然发生。对照面：同一项目名在关联信号查询侧 _orphan_signal_query_spec 已有 SPEC_LESS_STORED_SIGNAL_TYPES 白名单（docstring 明载 stray_wip 类信号落盘 spec=None，须宽口径归一 None 才能命中）。
  - 调查评估：暴露于孤儿处置收敛生效核查（evo-add-admin-orphan-disposition-effect-check 能力）对散件收编处置的首次实战。已核实事实：升级记录原文、处置组全部记录的 spec 字段取值、两条归一函数源码逐行读核、收编提交入库事实（git show）——根因单因可裁决：2026-10-24 事故修复（evo-fix-stray-escalation-evidence-budget 2.1/R3）给查询侧补了 SPEC_LESS 宽口径归一，但生效核查侧的 sig_spec 未同步该白名单，同一项目名在两条归一路径上语义分叉，查询能命中信号、核查却认不出处置。与存量工作关系：现有证据家族（解冻留痕/提交旁证/STATE 旁证）全部以「spec 名」为匹配锚点，而散件收编处置的真实生效形态是「信号清单文件集已入库、离开 git 脏集」，不在任何家族识别面内，属结构性证据面缺口而非数据异常；12-20 条目「升级告警缺宿主终态自动失效」治理的是升级记录不清对，与本条「升级误发出」互补。结论：源码级单因、修复面小（归一对齐+新增一个证据家族），未参与该时段的新 agent 可据此直接起草 SPEC 提案。
  - 建议：SPEC 提案两步：① _orphan_group_effect_evidence 的 sig_spec 归一对齐 _orphan_signal_query_spec（SPEC_LESS 信号类型宽口径归一 None），使证据家族③对散件类处置组生效；② 新增「散件收编生效」证据家族：以真实仓库状态为凭，核查信号清单文件集已不在 git dirty 集或清单内文件在对账窗内产生入库提交；随批把悬挂的升级 99d06c63cf9a 人工 resolve 收口。

## 2026-12-24

- 自上次自省以来无 SPEC 活动，跳过自省。

## 2026-12-25

- 自上次自省以来无 SPEC 活动，跳过自省。

## 2026-12-26

- 自上次自省以来无 SPEC 活动，跳过自省。

## 2026-12-27

- 自上次自省以来无 SPEC 活动，跳过自省。

## 2026-12-28

### 浪费
- （当日无）

### 失误
- **散件处置双重执行 ERROR 第 5 例，注册表固化未落地**
  - 自进化：问题成立 / 建议合理 / — 不需要
  - 影响：本窗唯一 1 条 ERROR 日志与一条 failed 处置记录均为误报：处置实际成功（提交 6760110 在库、信号已核销），损失为错误通道与台账 failed/resolved 双记录污染加执行器一轮复跑；此为 12-01 首例、12-13 三连发之后的同型第 5 例。
  - 证据：fenix-harness.log 2026-12-27T13:45:51.715Z ERROR（choice_id=commit_stray_wip，交框架执行器一键提交的裁决选项，文案与 12-01/12-13 逐字同型「清单陈旧、不产生空提交」）；git 6760110（9 文件 upstream/docs/help 同步副本，13:45:26Z 先落库）；信号 7438df5d8687（主树散件滞留告警，13:42:30Z 发出）双处置记录 40b2d7713aaa（failed）与 fbc3794b0dc7（resolved，覆盖写）相差 10 毫秒；处置 run admin-fenix-website-1798379044 实测 107.2 秒/12 turns/$0.729183/success（run_metrics 即框架逐 run 成本与延迟汇总记录）；裁决注册表 .fenix/core/dashboard/data/adjudication_choices.py 行 195-199 的 commit_stray_wip desc 至今无「已自行 git 提交请勿再声明」提醒语（本窗 grep 复核仍为原文）。
  - 调查评估：暴露于 maintree_stray_wip_stale（主树已跟踪散件改动滞留超宽限无人认领的守护级信号，spec=None 即无宿主 SPEC）信号 7438df5d8687 的处置。已核实事实（逐项回源）：处置 run 于 13:45:26Z 自行 Bash 提交 6760110（git show 核对 9 文件与信号清单一致）；13:45:30.988Z 信号被 auto-resolve-claim（台账自动认领核销动作）关闭，resolve_note 附该提交；run 收尾 13:45:51.715Z 声明 choice 后执行器复跑发现清单内文件已全部不在工作区，落 ERROR 与 failed 记录，10 毫秒后同信号覆盖写 resolved 终态——同一处置落 failed/resolved 双记录，形态与 12-01/12-13 完全同型。根因：12-13 既有条目已用自然实验裁决假说 A（处置 run 先自行执行再声明 choice，违反「二选一」纪律），纪律失效的制度成因 12-15 条目已指明——固化只存在于 todo.md 文档层，注册表 desc 一句话改动至今未执行，处置 run 未翻读历史即复发。与存量工作关系：12-01 失误条目（首例）→12-13（三连发+假说裁决）→12-15（固化未落地，标记值得立项待处理）→本窗第 5 例，是 12-15 一分钟建议未执行的直接后果实证，非新问题，不另立项；执行器侧幂等对账（12-01/12-13 框架侧双建议）亦未落地。结论：业务无损（空提交守卫行为正确、9 文件在库、信号已核销、工作区复核干净），损失限于错误通道与台账语义污染；出口明确且便宜（注册表一句话），该改动落地即可止住复发。
  - 建议：执行 12-15 条目的一分钟改动：在裁决注册表 commit_stray_wip 选项 desc 追加「若已自行 git 提交请勿再声明本选项」，使纪律不依赖处置 run 翻读 todo.md；框架侧同步推进 12-01/12-13 双建议（执行器对「清单文件已被本 run 窗口内提交覆盖」记成功语义而非 ERROR，错误文案区分「清单陈旧」与「已由处置自行落地」）。

### 可改进
- **误报升级告警悬挂 5 天 11 小时，每轮核查均绕过**
  - 自进化：问题成立 / 建议部分合理 / — 不需要
  - 影响：误报升级告警（escalation，升级人工处置的告警）99d06c63cf9a 在台账悬挂 5 天 11 小时（12-23 核实为误报时仅挂 2.5 小时，恶化约 50 倍），期间每日产生 1 条「超 24h 未处理」提醒进自省摘要，每轮散件处置核查附带重查，持续消耗注意力却从未收敛到收口动作。
  - 证据：admin_alerts.json 实测 99d06c63cf9a（AdminMonitor 即守护巡检的孤儿处置收敛核查产物，critical，created 2026-12-22T07:05:40Z）仍 handled=false、handled_at=null；12-23 既有条目已核实其误报（第 6 度处置实际生效：收编提交 572f413/06fcbe6/bdc9701 均入库、底层信号当时已 handled=True），唯一待办为人工手动 resolve 这一分钟动作；本窗 13:44:04Z 八条 auto-resolve（台账批量核查关闭）与 13:45:51Z 处置记录内「24h 催办核查收口」（核查 5 条旧告警）均绕过了这条挂着本体的 critical。
  - 调查评估：暴露于 admin 台账超期提醒链路（全量台账口径，数据摘要第 3 节本窗唯一超期条目即此条）。已核实事实：台账本窗复核仍 handled=false；12-23 条目已核实升级所赖的条件早已消失（处置已生效），且预告「后续每次 major 升级处置的催办核查都会把这条陈旧升级附带重查一次」——本窗该预测精确重演，两轮台账核查共核查 13 条记录却无一条把悬挂本体收口，核查只消费注意力、从不收敛。根因两层：机制层为 12-23 条目已源码级裁决的生效核查证据面缺口（spec 归一分叉致散件类处置组必 fail-closed 即查不到证据宁可升级人工也不假闭环，修复 SPEC 建议已在案、标记值得立项待处理）叠加 11-29 条目「已失效升级无自动 supersede（诉求失效即自动收口）机制」；执行层为人工收口动作五天无人执行。与存量工作关系：本条是 12-23 条目 410（悬挂 2.5 小时态）的恶化重述，机制出口与 418/11-29 两条既有立项同一，不另立新案，仅量化恶化并补「核查绕过悬挂本体」新证据。结论：悬挂本身业务无损，代价是每日提醒加每轮重查的注意力利息；先做一分钟手动 resolve 止血，机制修复按 418 在案 SPEC 推进即可让同型误报不再产生。
  - 建议：先按 12-23 在案依据人工把 99d06c63cf9a resolve 收口（一分钟）；机制面推动 418 条目已标记立项的源码修复（生效核查 spec 归一对齐+新增「散件收编生效」证据家族）与 11-29 终态对账 supersede 机制落地，并在核查类处置的动作清单里把「悬挂升级本体收口」列为核查收尾固定步骤，避免再出现查完 13 条绕过第 14 条的空转。

## 2026-12-29

- 自上次自省以来无 SPEC 活动，跳过自省。

## 2026-12-30

### 浪费
- **admin run 墙钟 34.5% 空耗于 3 次 API 停滞，计 305.4 秒**
  - 自进化：问题成立 / 建议合理 / — 不需要
  - 影响：窗口内唯一 run（admin-fenix-website-1798509573，第 8 度散件复查）全长 885.6 秒，其中 305.4 秒（34.5%）为 3 次 stall（单次 API 请求往返长时间无响应的空转等待），纯墙钟空耗；run 仍成功收尾，无产出损失，且未超 30 分钟停滞告警阈值。
  - 证据：run_metrics（框架逐 run 成本与延迟汇总记录）实测：duration 885.64s、cost $2.731365、turns 31、terminal success、provider bigmodel.cn；stall 明细 3 次（88.1s/117.9s/99.4s），落在 run 第 301/498/601 秒处，request_bytes 逐次递增 112KB→395KB→504KB，usage_source=unavailable；admin_monitor 已落 run_stall_budget_warning 信号（run 停滞预算警示，告警 db9cc10ad2d9，warning 级）留痕。
  - 调查评估：暴露于第 8 度散件复查 run（maintree_stray_wip_stale 信号处置）。已核实：停滞数字逐项回源 fenix-harness.log 内 run_metrics 原始行，非转引摘要；三次停滞集中在 run 前 10 分钟，伴随请求体持续增大。根因：现有证据仅能说明停滞形态（大请求体长往返、用量上报不可用），不足以在「bigmodel 服务端排队」「本地网络路径」「上下文组装放大」等假说间裁决，根因未定、多假说并存，不下单一归因。与存量工作关系：11-28 既有条目「bigmodel API 停滞 50 分钟贯穿 10 run」（单 run 最大 739 秒）已量化同型形态，其配套在案立项「API 停滞无换道机制」仍为待处理，观测信号化建议已落地（本窗 run_stall_budget_warning 信号即其产物）——出口已有承接，不重复立项。结论：本窗量级（单 run 305 秒、占比 34.5%）远低于既有形态，单日单 run 样本不足以新开立案，按复发样本记录并继续跟踪聚合趋势。
  - 建议：本窗不立项：下轮自省复查 API 停滞聚合行，若再次出现停滞占比超 30% 的 run 或多 run 同日复发，再沿 11-28 在案口径立项取证（留存请求体尺寸分布与 provider 侧耗时对照）；机制面推进在案的停滞阈值换道立项即可。

### 失误
- （当日无）

### 可改进
- **误报升级告警悬挂恶化至 7 天 10.9 小时，人工收口仍未执行**
  - 自进化：问题成立 / 建议合理 / — 不需要
  - 影响：一条已判定为误报的 critical 升级告警在台账悬挂 7 天 10.9 小时未收口，较上轮（12-29 记录的 5 天 11 小时）再恶化约 2 天；期间每日产生 1 条「超 24h 未处理」提醒进自省摘要、每轮散件处置核查附带重查，持续消耗注意力。业务无损——12-23 已核实该告警所赖条件早已消失（底层处置实际生效）。
  - 证据：数据摘要第 3 节唯一超期条目：[超24h] maintree_stray_wip_stale（主树已跟踪散件改动滞留超宽限无人认领的守护级信号）spec=None；admin_alerts.json（告警台账）实测告警 99d06c63cf9a（escalation，即升级人工处置的告警，critical，created 2026-12-22T07:05:40Z）本窗复核仍 handled=false；登记时长与创建时间吻合（12-30 02:01 减 7 天 10.9 小时 ≈ 12-22 15:05 本地）。
  - 调查评估：暴露于 admin 台账超期提醒链路（全量台账口径，非具体 SPEC 处置）。已核实事实：台账本窗复核仍未处理；12-29 既有条目已核实其误报并给出「人工 resolve 一分钟收口」建议，本窗该动作仍未执行，每日提醒按其预测继续产生。根因：12-29 既有条目已两层裁决——机制层为生效核查证据面缺口（spec 归一分叉致散件类处置组查不到证据宁可升级人工也不假闭环）叠加已失效升级无自动 supersede（诉求失效即自动收口）机制，执行层为人工收口动作持续无人执行；本窗无新机制证据，新增事实仅为恶化 +2 天。与存量工作关系：本条是 12-23/12-29 条目的恶化重述，机制出口与既有条目 418（生效核查证据面源码修复，已标记值得立项待处理）及 11-29 条目（supersede 机制）同一，不另立新案，仅量化恶化。结论：悬挂本身业务无损，代价是注意力利息；先一分钟手动 resolve 止血，机制修复按在案立项推进。
  - 建议：立即人工把告警 99d06c63cf9a resolve 收口（一分钟，12-23 在案依据）；把「悬挂升级本体收口」列入核查类处置的收尾固定步骤；机制面按既有条目 418 与 11-29 条目在案方向推进源码修复。

- **散件人工二选一裁决悬置 18 天，第 8 度复查再耗 2.73 美元**
  - 自进化：问题成立 / 建议合理 / ✓ 值得立项 · 处理：待处理 · 删除：否
  - 影响：复发敞口：主树散件信号每 2-3 天触发一次、每次一个 admin 复查 run，人工二选一裁决自 12-12 挂起至今 18 天未落地，期间已累积 8 度复查；本窗第 8 度 run 实测 885.6 秒、2.73 美元、31 turns，裁决落地前按每度约 2.7 美元/15 分钟继续累积。
  - 证据：git 352578d（12-29 10:13 第 8 度复查记录，落盘 todo.md 1 行）与 137d2d3（10:14 框架执行器提交清单内 2 文件 research/why2/build_why2.py + specs/website-home-primary-pages/prototype/why.html）；run_metrics 实测 admin-fenix-website-1798509573 duration 885.64s / cost $2.731365 / success；todo.md 第 3-8 度复查记录逐度在案，均记「人工二选一裁决（固化轮末自动 commit / 声明直改主树合法免升级）仍未落地」。
  - 调查评估：暴露于 website-why-page-rewrite（why 页重写 SPEC，12-29 10:43 定稿归档）收尾阶段的原型/研究车道直改主树形态——why2 研究车道（build_why2.py）首次纳入本散件家族。已核实事实：8 度复查序列逐度落盘 todo.md（12-12 第 3 度起升级人工裁决项），每度结论同构「untrack 不适用（手写真相源非生成物）+ 人工裁决未落地 + 按预案③（继续按 commit_stray_wip——交框架执行器一键提交散件清单的裁决选项——收编）处理」；本度处置守约（执行器提交、窗口 ERROR=0），且防双重执行的注册表提醒语已核实落地（.fenix/core/dashboard/data/adjudication_choices.py:199）。根因：系统性出路（原型修订车道轮末自动 commit 约定）落点在 Fenix Harness 框架仓库的 prototype 车道编排，超出本仓 admin 车道维护权限，人工裁决悬置即重复复查的直接根因。与存量工作关系：12-12 跟踪项与 12-23 量化条目已在案，本窗为第 8 度重申并新增 why2 车道纳入证据，出口同一不另立。结论：悬置是设计上的等待而非失误，但每度触发都重花一个 admin run；裁决一日不落地，复发敞口按每度约 2.7 美元/15 分钟继续累积。
  - 建议：把人工二选一裁决推到显式人工入口（升级告警或人工网关），附 8 度复查证据摘要促拍板；裁决落地前 admin 每度继续按预案③收编（改动为有效真相源，无丢弃风险）；框架仓库侧评估原型车道轮末自动 commit 约定的可行性。

- **英文文案溢出两日 5 笔提交逐处返工，缺双语成批审计**
  - 自进化：问题成立 / 建议合理 / — 不需要
  - 影响：复发敞口：同一模式（英文文案比中文长导致 SVG/版面溢出）两天内 5 笔修复提交、至少 9 处部位，全部为逐处发现逐处修；本窗 4 笔跨 14.4 小时（00:31-14:55），单次修复代价分钟级，但持续占用 why 页定稿后的收尾带宽，下一个双语页面或下一轮文案调整即再产生同类返工。
  - 证据：git log 逐一核对：79ac366（12-27 SDLC 轮播「验收」节点英文副标收窄）、6c3597e（00:31 三权分立图 8 行、两层图副标题、点阵画布加宽）、188799d（09:16 METR 标签、时间轴图例固定槽位、两层图胶囊宽度取中英较大者）、ad97acb（14:28 能力全景英文溢出）、6587400（14:55 02 页英文图注收窄）——5 笔部位互不重叠、模式一致。
  - 调查评估：暴露于 website-why-page-rewrite（why 页重写 SPEC）英文版收尾与 website-home-primary-pages（首页主页面 SPEC）英文版修正。已核实事实：5 笔提交时间与修复部位逐一回源 git log，无一处重复修复，说明每次修复时未知其余溢出点。根因：双语版面按中文文案长度设计与调优，英文串显著更长，缺一道「切换语言后逐页扫溢出」的成批审计或构建期英文文案长度上限断言，导致同型缺陷逐处泄漏逐处修。与存量工作关系：活跃 SPEC bilingual-help-docs-manifest（帮助文档双语渲染改造）覆盖 docs 帮助区双页渲染，不覆盖站点页面（home/why）的版面宽度审计；查 spec/changes/ 无在飞 SPEC 覆盖此检测环节，属新缺口。结论：单点修复本身无误，缺口在检测环节缺席；已达到「未参与该时段的新 agent 可直接起草 SPEC」的清晰度。
  - 建议：立 SPEC：在构建/校验管线新增双语溢出扫描步骤——对 zh/en 双语页面逐页渲染检测文本超出容器（或对英文文案设长度上限断言），并先对现存五页跑一轮成批扫描清理存量溢出。

## 2026-12-31

### 浪费
- **双条误报升级悬挂占据人工告警面，真告警将被淹没**
  - 自进化：问题成立 / 建议合理 / — 不需要
  - 影响：本窗数据摘要第 3 节仅有的两个人工关注位——「升级告警 1 条（未处理 1 条）」与「超 24 小时未处理提醒 1 条」——全部被已证伪的误报占据，无一条真告警：较老一条已悬挂 8 天 11 小时且每日产 1 条超期提醒进自省摘要，较新一条本窗新挂；按 12-28 实测形态（单轮台账核查 13 条绕过悬挂本体），后续每轮散件处置核查都会把这两条附带重查一次，持续消耗注意力并挤占真升级的可见性。
  - 证据：台账 admin_alerts.json（管理员告警与处置留档）实测：升级告警 99d06c63cf9a（12-22 由 AdminMonitor 孤儿处置收敛核查误发的 critical 升级，升级人工处置的最高档告警）与本窗新增的 994897d751a7（同源误报，12-30 产生）均 handled=false；超期提醒登记时长与创建时刻算术吻合（2026-12-22T07:05:40Z 距窗末约 8 天 11 小时）；两例底层处置的生效证据均已仓库实证——第 1 例收编提交 572f413（散件 8 文件入库）、06fcbe6（跟踪项复查记录）、bdc9701（上游副本认领）本日复核仍在 git log，第 2 例提交 dfa9b1d（design/ 198 项入库）经 git cat-file 确认存在于本仓库。
  - 调查评估：暴露于 admin 台账超期提醒链路与本窗孤儿核查升级（无宿主 SPEC 的守护级信号面）。已核实：两升级记录 handled=false、告警面两条目全假的判读与数据摘要逐项对得上。根因两层——产生面为 12-23 可改进条目「生效核查缺散件类归一白名单」已源码级裁决的证据面缺口，本日读核现行代码确认仍未修复；悬挂面为 11-29 既有条目指出的「已失效升级无终态对账 supersede（诉求失效即自动收口）机制」，叠加人工 resolve 一分钟动作自 12-23 起多轮催办未执行。与存量工作关系：12-23、12-29、12-30 三轮条目已在案同一出口，本条为其第 3 次恶化重述并新增第 2 例，不重复立项。结论：先人工双收口止血，机制修复沿在案立项推进。
  - 建议：立即人工把 99d06c63cf9a 与 994897d751a7 各自 resolve 收口（一分钟级动作，12-23 既有条目与本日核查均已在案依据）；机制面按 12-23 条目与 11-29 supersede 条目在案方向落地，并把「悬挂升级本体收口」列入核查类处置的收尾固定步骤。

- **全窗唯一run耗于文章散件被动收编，草稿滞留超24小时**
  - 自进化：问题成立 / 建议合理 / — 不需要
  - 影响：本窗全部 run 预算（唯一 1 个管理员处置 run，116 秒、0.67 美元，run_metrics 即框架逐 run 成本与延迟汇总记录实测）消耗于给一篇滞留超 24 小时的成品文章补办入库手续：《AI 写得更快，交付为什么没有更快》及 14 张配图共 15 项、约 1.6MB 自 12-29 上午起无版本保护滞留主树，直至散件升级才由 admin 兜底入库；产出会话收尾不提交的形态每复发一次即重复「滞留一日无保护＋升级＋admin run」整套开销（复发敞口，本次实测 116 秒/0.67 美元）。
  - 证据：信号 ac56ea0ea8f5（maintree_untracked_stray_escalated，主树未跟踪散件滞留升级告警，major 级，2026-12-30T08:20:25Z，15 entry/1607571 字节）；处置记录 32efeba04b93（08:26:33Z resolved，含文章结构完整性核验：37401 字节、导语/正文/参考文献齐全）；提交 70141e7（12-30 16:26 feat(articles)，经 git log origin/main..main 实测尚未推送、无意外上线风险）；run_metrics 终态行回源 fenix-harness.log：duration_seconds=116.236、cost_usd=0.6655、turns=11、terminal=success、零 API 停滞。
  - 调查评估：暴露于主树未跟踪散件周期盘点对 articles/ 内容目录的处置（该升级类第 4 度：11-29 articles 8 项、12-01 articles 6 项、12-18 design 207 项、本度 articles 15 项）。已核实：升级→唤起→收编全链约 6 分钟，处置质量良好（入库前核验文章结构完整性、收编后工作区归零、入库提交未推送）。根因与 12-20 既有条目「设计源料滞留主树约一日才升级入库，产出流程缺收尾归属裁决」同一——内容产出会话不提交即离场，盘点 info 档只提示不动作，唯一强制点在 24 小时升级档。与存量工作关系：12-20 条目在案，且其建议（给注册表补 commit_untracked_stray 即认领入库选项）本度处置再次以 suggested_choice 字段重申（32efeba04b93 实测）仍未落地，本条为复发量化、不重复立项。结论：处置链健康，损失限于滞留风险与被动消耗，按既有条目推进收尾归属裁决即可。
  - 建议：落地 12-20 既有条目建议：产出会话收尾加「git status 非空即归属裁决」检查点（入库/ignore/登记三选一当场定），并在裁决注册表为 maintree_untracked_stray_escalated 补 commit_untracked_stray 选项（已两度被 suggested_choice 重申）；70141e7 推送前按常规确认文章终稿即可。

### 失误
- **孤儿核查第2例误报：12-19已生效处置被挂需人工介入**
  - 自进化：问题成立 / 建议合理 / — 不需要
  - 影响：一条 critical 升级告警（升级人工处置的最高档告警）把一起 11 天前已实际生效的散件处置错挂成「处置终态未收口、需人工介入」，本窗产生后悬挂至今无自动收口路径；该家族复发即再产一条（复发敞口：散件类处置组凡遇同类型新信号即被回扫并必然误报）。
  - 证据：升级告警 994897d751a7（critical，2026-12-30T08:24:37Z，handled=false，action_taken 原文「AdminMonitor 孤儿处置收敛核查：生效核查未通过，不补记 resolved，升级人工（fail-closed）」）指控对象为 run admin-fenixd-website-1797666685（12-19 的 design/ 散件入库处置组）；反证三件均当日实测：提交 dfa9b1d 在本仓库（git cat-file 返回 commit）、.gitignore 第 50 行已有 .history/ 规则、该组底层信号 86495d97b7c3 的 handled 字段为 True（12-19T07:55Z 即收口）；升级记录与新 pending 处置 93f31719527d 的注册时刻仅差 44 毫秒（08:24:37.398→.442）。
  - 调查评估：暴露于 AdminMonitor（守护巡检）孤儿处置收敛核查对 maintree_untracked_stray_escalated（主树未跟踪散件滞留升级，无宿主 SPEC 的守护级信号）历史处置组的例行回扫。已核实（源码级，.fenix/core/admin_monitor.py 逐行读核）：触发条件第④步 unhandled_signal_for（按 spec 宽口径与信号类型查找未收口信号的台账查询）按「(spec, 信号类型)」匹配而非锚定处置组自身信号实例——回扫时唯一未收口的同型信号是 4 分钟前新发的文章散件信号 ac56ea0ea8f5，11 天前的旧组因此被拖入生效核查；而生效核查证据家族（STATE 冻结态/解冻留痕/提交旁证/STATE 旁证）仍全部以「spec 名」为匹配锚点，散件收编提交消息携带的是信号类型而非 spec 名、STATE（框架规格状态账）无该项目名条目，各家族落空即 fail-closed（查不到证据宁可升级人工也不假闭环的保守取向）升级，两例误报文案与源码模板行 10593 逐字吻合。根因单因可裁决：12-23 既有条目已裁决的证据面缺口在现行代码未修，且本例新增源码级 facet——信号按类型误配使「历史终态组 × 同类型新信号」交叉时必然误报，升级文案「底层信号仍未收口」实际指新信号、与旧组自身状态无关。与存量工作关系：12-23 失误条目「散件处置已生效却误发 critical 升级」为同族第 1 例，本条为第 2 例实战复发并补新 facet 证据，不重复立项。结论：误报机理完全可源码级归因，修复面明确（证据家族＋信号实例锚定）。
  - 建议：随 12-23 在案 SPEC 一并纳入新 facet：孤儿收敛的信号匹配以处置组自身关联信号实例（id）为准，同类型新信号不触发对历史终态组的生效核查；落地前人工对 994897d751a7 按 12-23 同样依据（处置已生效）resolve 收口。

### 可改进
- **孤儿核查误报两处源码根因齐备，在案SPEC可直接起草**
  - 自进化：问题成立 / 建议合理 / ✓ 值得立项 · 处理：待处理 · 删除：否
  - 影响：复发敞口：现行代码下，凡散件类（SPEC_LESS，无宿主 SPEC 的守护级信号）处置组终态后，只要同类型出现新信号且未收口，历史终态组就会被回扫并必然再误发一条 critical 升级——12-22、12-30 两例实测，前者悬挂已 8 天 11 小时、后者当日新增；修复落地前每度散件处置都可能再累计一条悬挂与每日超期提醒。
  - 证据：源码证据链（.fenix/core/admin_monitor.py 本日逐行读核）：其一，孤儿收敛触发条件按 unhandled_signal_for(_orphan_signal_query_spec(group_spec, sig_type), sig_type) 匹配——按 (spec 宽口径, 信号类型) 查找、不锚定组自身信号 id；其二，_orphan_group_effect_evidence（生效核查证据函数，行 10780 起）证据家族仍全部以 spec 名为锚点，12-23 条目建议的「散件收编生效」证据家族未落地；其三，12-22/12-30 两例升级文案与源码消息模板逐字吻合，证实为现行代码产出；时序旁证：两例升级分别与同类型新信号出现时刻相隔 2.4/4.2 分钟、与新 pending 处置注册同秒（13/44 毫秒）。
  - 调查评估：暴露于本窗第 2 例误报升级（994897d751a7）的归因复核，无宿主 SPEC（守护级信号面）。已核实：源码两处口径、两例时序与两例底层处置均已仓库实证生效（572f413/06fcbe6/bdc9701 与 dfa9b1d 在库）——「误报」定性证据闭环。根因单因可裁决：12-23 条目裁决的证据面缺口在现行代码未修，叠加本日新发现的信号按 (spec, type) 误配 facet，二者共同构成完整机理；12-23 之后框架新增的代际感知机制（evo-admin-orphan-effect-generation-aware，针对具体 spec 组 frozen 再冻结误判）与本缺口正交、未覆盖散件类。与存量工作关系：12-23 可改进条目「生效核查缺散件类归一白名单」已标记值得立项待处理，本条不重复立项，交付的是其 SPEC 起草所需的完整源码行号与新增 facet；悬挂收口出口见 12-29/12-30 条目，不变。结论：两处小改可消除同型误报，未参与该时段的新 agent 可据此直接起草 SPEC 提案。
  - 建议：SPEC 提案（框架侧）两处修复＋一批收口：① _orphan_group_effect_evidence 新增「散件收编生效」证据家族——以信号清单文件集已离开 git 脏集或对账窗内产生入库提交为凭（12-23 原案）；② 孤儿收敛触发匹配锚定处置组自身关联信号实例 id，同类型新信号不回扫历史终态组；③ 首批动作含人工 resolve 两条悬挂升级（99d06c63cf9a、994897d751a7）。

## 2027-01-01

- 自上次自省以来无 SPEC 活动，跳过自省。

## 2027-01-02

- 自上次自省以来无 SPEC 活动，跳过自省。
