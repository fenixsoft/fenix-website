# 问题 → Fenix 机制映射 · Why 页定题稿第二步

> 版本 v0.1 · 2026-12-28 · **待确认**
>
> 输入：[ai-native-sdlc-problems.md](ai-native-sdlc-problems.md)（15 个问题，已确认不增删）。
> 证据：Fenix 帮助文档 34 篇 + 17 个 Agent 定义（`upstream/`，与 fenix-harness checkout 一致，commit 656063e / 2f0c4fd4a）。
> 本文只做三件事：① 列出 Fenix 真实机制清单（带文档出处）；② 把 15 个问题按**代理层 / 编队层**分别映射；③ 对未覆盖或部分覆盖的问题，起草 Fenix 需求。不含页面文案。

---

## 0. 一页摘要

| | ● 完整覆盖 | ◐ 部分覆盖 | ○ 未覆盖 |
|---|---|---|---|
| **编队层**（daemon 自动编排） | **8**：D1 D2 B1 B2 V1 V2 V3 P1 | **7**：D3 B3 P2 M1 X1 X2 X3 | 0 |
| **代理层**（人发起、agent 执行） | 0 | **8**：D1 D2 B1 B2 B3 P2 M1 X1 | **6**：D3 V1 V2 V3 X2 X3 |

**核心判断**

1. Fenix 对 **验证段三问题（V1 验证税 / V2 审查被绕过 / V3 自评自修）的答案是结构性的，且只在编队层成立**：独立 verifier（不读实现者结果、必须真实运行）+ 零 LLM 执行与门禁 + 多重熔断 + 禁止弱化断言。代理层（单会话）无法解决这三个问题——这是页面必须诚实说清的边界，也是 Fenix 的真正差异化。
2. 定义段与构建段（D1 D2 B1 B2）在编队层是完整覆盖，靠的是 **SPEC 工件链 + 实现前 spec-review + 知识真相源**，而非提示词技巧。
3. 7 个部分覆盖项中，**4 个可以落为需求**（R-1 受保护路径与前置审批门 / R-2 审计身份与保留 / R-3 生产信号入口 / R-4 穿透指标看板），**3 个是增强或叙事缺口**（X1 角色模型需显式化；X3 技能退化不是框架能解决的，页面应坦诚；B3/X2 的其余部分并入 R-4/R-8）。
4. 当前 why 页有 **2 处宣称与文档不符**（"零 LLM"的边界；"永不进主干"），需修正（见第 5 节）。

---

## 1. 口径

**代理层**：人在交互会话（Claude Code / dsh）里发起，agent 执行。可用的 Fenix 面：`/fenix-new` 澄清与三文档、`/fenix-prototype` 原型确认环、`/fenix-ui-debug` 页面批注、`CLAUDE.md`/`AGENTS.md` 项目约定、知识真相源读取与 `_inbox` 投递。不假设 daemon 在跑。

**编队层**：daemon 常驻，PM 引擎按 11 态状态机自动派发 14 类 Agent，验证流水线、门禁、告警自愈、Dashboard 全开。

**判定标准**
- ● 有机制、默认生效、覆盖问题核心。
- ◐ 有机制但存在明确边界（文档承认、或只在部分通道生效、或缺少关键一环）。
- ○ 文档中无对应机制。
- "—" 不适用。

证据缩写：`gs/` = getting-started/，`sc/` = scenarios/，`gd/` = guides/，`rf/` = reference/，`rb/` = runbooks/，`ag/` = agents/。

---

## 2. Fenix 机制清单（从文档抽取）

### A · 意图与事实源
| 编号 | 机制 | 要点 | 证据 |
|---|---|---|---|
| F-A1 | 澄清式立项 `/fenix-new` | 起草前确认"影响实现或验收的不确定点"；讨论整理为四句话：背景 / 要的结果 / 不要的范围 / 验收线索；按影响面、模块数、验证规模建议 fast-track 或 full | README#路线选择；sc/31#澄清阶段应答 |
| F-A2 | SPEC 工件链 | `proposal.md`（需求背景）、`design.md`（方案、影响面、验收思路、Decisions）、`tasks.md`（编号任务 + `- [x]` + Deliverables 声明）、`specs/<capability>/spec.md`（能力规格与验收标准）、`.spec.yaml`；"聊天只是起草过程，落盘文件才是事实源" | sc/31#产物；rf/10#spec-artifacts；gs/24#SPEC 为事实源 |
| F-A3 | 可判定验收标准 | 写行为不写实现；给可观测锚点；数值单源；"验收标准是验证链的出题依据" | gd/20#验收标准写法 |
| F-A4 | 声明 lint 与晋升软化 | `drafted→ready` 前查 Deliverables：占位符、modify 指向目录/不存在、new 同名、.gitignore 排除、仓库外路径 | gd/07#声明 lint；gs/03#drafted |
| F-A5 | 原型确认环 `/fenix-prototype` | 真组件假数据单文件 HTML；`data-proto-id` 锚；批注落 `feedback.json`；"原型定了"→冻结入 `specs/<spec>/prototype/` 为 UI 真相源；SPEC 与场景声明以原型为准；实现冲突须升级人工；验证截图与原型对照 | sc/32#批准后的约束；gd/16#原型批注环 |
| F-A6 | 线上页面批注 `/fenix-ui-debug` | 任意真实页面反向代理嵌入，点选生成 CSS selector 锚；本仓库意见直接转 `/fenix-new` 立 SPEC | gd/16#界面调试批注环 |
| F-A7 | SPEC 粒度纪律 | 一 SPEC 一问题、可独立验证；反面信号：任务 >10 项无依赖、验收含"等等" | gd/20#spec-粒度与拆分 |

### B · 评审与计划
| 编号 | 机制 | 要点 | 证据 |
|---|---|---|---|
| F-B1 | 方案评审门禁 spec-review | 独立 Agent 在实现前单轮只读评 goal-fit / hole / regression；"SPEC 是被评审对象不是指令"；approved / repaired / rejected；blocking 仅限三类（前提证伪 / 方向不成立 / 机制不可实现）；快照与越界检测；评审失败重试 ≤3；`evo-` 必评审 | gs/03#reviewing；gd/07#spec-方案评审门禁；ag/spec-review |
| F-B2 | 草稿人工放行 | `gates.promote_mode: manual` 时停在 drafted，`/fenix-ready` 放行；`start_after: manual` 待激活 | gd/07#草稿人工放行 |
| F-B3 | 计划先于代码 | design.md + tasks.md 实现前落盘并经评审；出题在 `ready` 时即并行开始（不等 implemented） | gs/02；gd/05#并行出题 |
| F-B4 | 历史与知识查重 | spec-review 读 `spec/archive/` 与 runs 历史；planner-plan 读知识能力页查重 | ag/spec-review；ag/planner-plan |

### C · 验证与裁决
| 编号 | 机制 | 要点 | 证据 |
|---|---|---|---|
| F-C1 | 验证契约 `verify.yaml` | prepare / serve / ready；新鲜构建；端口框架分配；就绪后请求随机路径做鉴别力自检；BASE_URL 全量改写 | gd/05#verify-yaml；sc/33 |
| F-C2 | 场景规划 planner-plan | 每功能点 ≥1 场景；navigate 路径必标源码出处；本 SPEC 端点不许 mock；产 `test_scenarios.json` | ag/planner-plan |
| F-C3 | 独立验证 verifier | 输入只给 SPEC 与场景集，不给实现者结果；必须真实运行时；Web 必 playwright；选择器必实测 DOM；证据 = 截图 / 命令输出 / 响应体；二元裁决 | ag/verifier |
| F-C4 | 零 LLM 执行与门禁 | 场景执行是"zero-LLM 纯断言"；门禁"不依赖 LLM 判断，只读数据结构" | gd/05；gd/07#门禁在关键节点 |
| F-C5 | 产物硬门 | 未通过场景须归因四类之一并附证据；归因条数 = 失败断言数；自报不符改写；全推测则抑制 bug-found | gd/07#产物硬门 |
| F-C6 | 门禁法官 planner-judge | 只读报告数据不复现；归因四分类；不许为凑通过弱化或删除断言；场景修复 ≤3 轮 | ag/planner-judge |
| F-C7 | 伪失败防线 | pass / fail / blocked-env / inconclusive 四分类；构建失败或环境不可达绝不判 bug-found；可达性门、报告完整性门、迟到结果丢弃、逐测超时 | gd/05#verdict 四分类；#伪失败防线 |
| F-C8 | 场景冻结复用 | `test_scenarios.json` 一次设计、验收后冻结、打回复用；变更仅三条通道 | gd/05#场景冻结 |
| F-C9 | 修复循环熔断 | 同一缺陷连续 3 轮→blocked；judge 重裁轮内 2 / spec 5；fix 族谱深度 3 / 宽度 2→`family_explosion`；同一失败链修复轮次 ≤2；fastlane 连续失败 2 次回落整轮 | gd/05；gd/07；gs/03#bug-found |
| F-C10 | 禁止弱化检查 | code-fix 不许删除断言绕过被测行为；judge 移除场景必带 remove_reason 否则框架回补；arbiter 禁项 B4"放宽验证标准" | ag/code-fix；ag/planner-judge；ag/arbiter |
| F-C11 | 交付物终审 dispute-judge | "findings 仅是实现者主张不是事实"；以仓库现实为准 | ag/dispute-judge |
| F-C12 | 六道质量门 | full-suite → frontend-build → code-review → interaction-contract → result-artifact-gate → deliverable-guard；done = passed + skipped | gd/08#质量门禁 Card |
| F-C13 | 集成验证 playgroup | windows / windows-ssh / linux-ssh / android 四形态真实工位；独占容器用后即毁；gate 轮不过→bug-found | gd/05#集成验证；gd/21 |
| F-C14 | fast-track 通道 | 实现者 = 验证者（同上下文），仅限模块 ≤1 / 无 UI 迁移 / 场景 ≤3；每任务修 ≤3 轮；预算尽升级 full | gs/02；ag/fast-track |

### D · 治理与保障
| 编号 | 机制 | 要点 | 证据 |
|---|---|---|---|
| F-D1 | 11 态状态机 | 合法转移表之外无旁路；门禁不可绕过；`verified→testing` 仅门禁自动 | gs/03#完整合法转移表 |
| F-D2 | 唯一人工推送门 | `approve_mode` 缺省 manual；daemon 无 agent 触发推送通道；`/fenix-approve` 审差异后推送 | gd/17#防自批机制；gs/24 |
| F-D3 | 冻结 / 解冻 | `frozen: true` 与告警成对；终止名下全部在跑 run（WIP checkpoint）；解冻保留分支续做 | gs/03#冻结与解冻 |
| F-D4 | blocked 两种语义 | 冻结转人工 vs 阻塞待 admin；判据 = admin 有无杠杆；无静默冻结 | gs/03#blocked 的两种语义 |
| F-D5 | 三类预算 | `impl_run_budget` 耗尽→blocked；`token_budget_millions` 80/95/100% 告警不冻结；`daily_run_limit` | gd/07#三类预算；gd/26 |
| F-D6 | 活性监督与止损 | 超时监督 `judge_window`；run 止损（默认关）；merge 熔断阈值 2；派发退避 [30,120,600] | gd/07 |
| F-D7 | 告警系统 | 巡检信号 repeated_failures / flapping / stuck / merge_streak / blocked_stuck / family_explosion / dispatch_stalled；critical / major→Administrator→Arbiter→人工；minor 自动闭环；`admin_alerts.json` | gd/07#告警系统 |
| F-D8 | 自愈链 Admin→Arbiter→Human | administrator 只处置困境不开发，九类选项人类专属；arbiter 五红线 + 禁项 B1–B5，结论须两处独立来源互证；resolved 硬门三级机判 | gs/25；ag/administrator；ag/arbiter |
| F-D9 | 运行时 / 收工 / 完成度守卫 | 写主树、`..` 逃逸被拒；零变更守卫；交付物守卫；任务书勾选与自报一致；partial 不进 implemented | gd/07#工具调用时的实时拦截；#收工守卫 |
| F-D10 | Provider 按角色隔离 | 实现者与评审者可绑不同模型通道，独立配置根目录（可配，非缺省） | gs/02#LLM Provider 隔离 |
| F-D11 | Worktree 隔离与 merge-back 预检 | 并行 SPEC 不交叉；主树 WIP ∩ 分支触碰非空则不发 merge | gs/02；rb/12#4 |
| F-D12 | 数据边界 | `.fenix/` gitignore；runs jsonl 敏感；apikey 明文于 `~/.fenix/`；Dashboard 仅 127.0.0.1 无鉴权；普通用户运行 | gd/17 |
| F-D13 | 状态事件 Hook | 11 事件订阅 shell 动作；`hook_audit.jsonl`；框架不对 hook 熔断 | gs/03#Hook |

### E · 知识
| 编号 | 机制 | 要点 | 证据 |
|---|---|---|---|
| F-E1 | 知识真相源 `spec/knowledge/` | index → domains → 能力页（规则 / 代码锚点 / 溯源）；150 行硬顶；只留最终态；退役删页 | rf/14 |
| F-E2 | 归档即蒸馏 | 推送→归档→自动蒸馏 run 把现行规则写入能力页；台账 pending，>72h 升 major | rf/14#归档蒸馏链路；sc/35 |
| F-E3 | `_inbox` 候选区 | 交互会话自由格式投递；蒸馏批内折叠；积压 10 条 / 7 天提醒 | rf/14#_inbox |
| F-E4 | 每日体检 | 六类病灶；机械项直修；语义项定向转写；报告 | rf/14#audit |
| F-E5 | 存量回填与史前考古 | `knowledge_backfill` 手动分批；prehistoric 从 git 考古无归档能力 | rf/14；ag/knowledge-prehistoric |
| F-E6 | index-first 消费纪律 | 六车道 + 交互会话接任务先读 `index.md`，命中下钻，禁全量读 | rf/14#index-first |
| F-E7 | 项目约定 `CLAUDE.md` / `AGENTS.md` | 交互会话与 daemon agent 共读；含构建测试、目录边界、禁区、index-first 指路 | sc/33#2 |

### F · 反馈与进化
| 编号 | 机制 | 要点 | 证据 |
|---|---|---|---|
| F-F1 | 周期 code-review → code-fix | 发现入 `items.jsonl`；code-fix 隔离修复，回归通过才合回；或"生成修复 SPEC"；`[fenix-ignore]` 防重报 | gs/25；rf/18 |
| F-F2 | 周期全量回归 | `verify.yaml` regression 段；失败自动修复 / autodraft 补写 | rf/18#验证契约与回归 |
| F-F3 | 每日自省 self-review | 近 24h 数据→waste / mistakes / improvements 写 `todo.md`；条目必含量化影响与可回溯证据 | ag/self-review；sc/35 |
| F-F4 | 自进化 evolution → `evo-*` SPEC | 独立复核；四门（问题与建议成立 / 量化损失 / 复发 ≥2 / 与存量查重）；人工同意，`auto_accept` 缺省关；**仅自托管启用** | ag/evolution；rf/10#.fenixevolution；gs/03#drafted |
| F-F5 | 框架缺口回流 | arbiter 把缺口写 gaps→todo→自进化统一立项 | ag/arbiter |
| F-F6 | 线上批注回流 | `/fenix-ui-debug` 意见→SPEC（见 F-A6） | gd/16 |

### G · 度量与可见性
| 编号 | 机制 | 要点 | 证据 |
|---|---|---|---|
| F-G1 | Dashboard 六页 | 概览 / 项目 / 配置 / 运维 / 指挥中心 / 帮助；SPEC 状态计数、任务完成率、告警计数、运行时间轴 | gd/08 |
| F-G2 | 复盘七项 | 各阶段耗时 `total_duration`、打回轮数与一次通过率、token 三档、失败归因、人工介入、回归与审查、知识积压 | sc/35#复盘指标 |
| F-G3 | run 记录 JSONL | `provider_marker`（provider / model / chain）、`result`（turns / cost）、`run_metrics`、逐轮 usage；18 种前缀 | rf/11#agent-run |
| F-G4 | 结构化日志 | `Transition` 与 `run metrics` 两类机器消费行；10MB×5 | rf/11 |
| F-G5 | 审计台账 | `admin_alerts`（150 + archive 2000）/ `dispute_audits`（500）/ `hook_audit`（无轮转） | rf/11#审计日志 |
| F-G6 | 成本对账 | `cost/*.json`；未配单价显示"成本不可用"不伪造 | gd/26 |
| F-G7 | 调度节拍 | 2s 文件监听 + 多定时源 + 30min 全量兜底 | gd/07#调度节拍 |

---

## 3. 映射矩阵

| 问题 | 代理层 | 编队层 | 主机制 | 差距 → 需求 |
|---|---|---|---|---|
| D1 模糊意图直达代码 | ◐ | ● | F-A1 A2 A3 A4 A5 · F-B1 | 结构化模板与模糊词 lint → **R-6**（增强） |
| D2 串行交接翻译损耗 | ◐ | ● | F-A2 · F-D1 · F-B3 · F-G7 | — |
| D3 策略滞后发现 | ○ | ◐ | F-B1（hole 评审）· F-E7（约定） | 无策略即代码、无受保护路径 → **R-1** |
| B1 知识随会话归零 | ◐ | ● | F-E1–E7 | — |
| B2 计划只在脑子里 | ◐ | ● | F-A2 · F-B3 · F-D9 | — |
| B3 原型到生产鸿沟 | ◐ | ◐ | F-A5 · F-C1 · F-C13 | 原型锚点与任务/场景对账 → **R-8**（增强） |
| V1 验证税 | ○ | ● | F-C3 C4 C7 · F-D2 | 代理层无独立验证 → **R-7**（增强） |
| V2 审查被绕过 | ○ | ● | F-C12 · F-F1 · F-A7 | 审查队列度量 → 并入 **R-4** |
| V3 自评自修 | ○ | ● | F-C3 C6 C9 C10 C11 · F-D10 | 评审链缺省异模型 → **R-5**（增强） |
| P1 治理门按人速开合 | — | ● | F-D1 D2 D4 D7 D8 | 可配置前置审批门 → 并入 **R-1** |
| P2 没有审计链 | ◐ | ◐ | F-G3 G4 G5 · F-D9 · commit `[fenix] <spec>:` | 身份字段、保留期、审计包 → **R-2** |
| M1 反馈不闭环 | ◐ | ◐ | F-F1–F6 · F-E2 | 生产遥测入口 → **R-3** |
| X1 角色没重定义 | ◐ | ◐ | gs/02#人工决策点 · gd/20 | 叙事缺口（非机制） |
| X2 效率隐藏与虚荣指标 | ○ | ◐ | F-G1 G2 G6 | 穿透指标看板 → **R-4** |
| X3 工具蔓延与技能退化 | ○ | ◐ | gs/02#双通道 · F-E1（人读 SPEC 不读代码） | 不建议立需求；页面坦诚 |

---

## 4. 逐问题映射

### D1 · 模糊意图直达代码 — 编队层 ● / 代理层 ◐

**Fenix 的回答**：意图不是被"写清楚"的，是被**澄清 → 落盘 → 评审 → 出题**四步逼清楚的。
- `/fenix-new` 起草前先问"影响实现或验收的不确定点"，把讨论收成四句话，其中必含"验收线索"（F-A1）。
- 意图落成 `proposal.md` / `design.md` / `specs/<capability>/spec.md`，验收标准写行为不写实现（F-A2 A3）；声明 lint 在晋升前拦截不可交付的声明（F-A4）。
- 独立 spec-review 在实现前评 goal-fit / hole / regression，缺口就地修补或否决（F-B1）。
- UI 意图走原型确认环，"说不清但看得见"的需求以原型为真相源（F-A5）。
- 场景规划把验收标准转成可执行场景，验收口径在这一步被机器检验"能不能出题"（F-C2）。

**边界**：澄清质量仍取决于发起者回答；spec-review 单轮。Fenix 不强制"业务目标 / 输入输出 / 规则与状态机 / 防御边界 / 基准案例"的结构（陈斌五要素），模糊词没有 lint。→ R-6。

**代理层**：三文档与可判定验收是文档建议，无评审与 lint 把关。

### D2 · 串行交接的翻译损耗 — 编队层 ● / 代理层 ◐

**Fenix 的回答**：把"人与人的交接"换成"工件与状态的交接"。
- 同一份 SPEC 文件人机共读，"聊天只是起草过程，落盘文件才是事实源"（F-A2）。
- 11 态状态机自动接力：文件变化 2 秒唤醒，无人在环（F-D1 G7）。
- 出题在 `ready` 时与实现并行，不等 `implemented` 才串行开始（F-B3）。
- 每次状态转移写 `Transition` 日志，Dashboard 时间轴可回放每段停留时长（F-G4）。

**代理层**：工件链仍是单一事实源，但接力靠人。

### D3 · 策略滞后发现 — 编队层 ◐ / 代理层 ○

**Fenix 已有**：spec-review 在实现前评 hole 与 regression（F-B1）；`CLAUDE.md` 可写禁区（F-E7）。

**缺口**：
- 安全 / 合规 / 品牌规范没有被编码为"写 spec 时就施加的约束"——spec-review 是通用 LLM 评审，没有可配置的策略清单。
- 运行时守卫只拦 worktree 逃逸与主树写入（F-D9）；**受保护路径（migrations / infra / secrets）的前置拦截文档未提及**；"危险命令拦截"文档未提及。
- Fenix 的 Hook 是状态事件**后置**动作（F-D13），不是 Anthropic 意义上的 PreToolUse 前置审批门。

→ **R-1 受保护路径与前置审批门**。

### B1 · 知识随会话归零 — 编队层 ● / 代理层 ◐

**Fenix 的回答**：这是 Fenix 覆盖最深的问题。
- 知识以文件形态存在于 `spec/knowledge/`，按能力域组织，只留最终态，150 行硬顶（F-E1）。
- 归档即蒸馏：每个 SPEC 推送后自动把现行规则写入能力页（F-E2）。
- 交互会话可向 `_inbox` 投递结论，下一轮蒸馏折叠（F-E3）。
- 每日体检清理矛盾、重复、悬空锚点（F-E4）；存量库可回填与史前考古（F-E5）。
- 六个 daemon 车道 + 交互会话接任务先读 `index.md`（F-E6）；`CLAUDE.md` 为人机共读的约定单源（F-E7）。

**代理层**：读取与投递可用，沉淀（蒸馏、体检）依赖 daemon。

### B2 · 计划只在脑子里 — 编队层 ● / 代理层 ◐

**Fenix 的回答**：计划是被评审、被对账的工件。
- `design.md` + `tasks.md` 实现前落盘并经 spec-review（F-A2 B1）。
- 验证计划（场景集）在 `ready` 时即产生（F-B3）。
- implementer 按 tasks.md 逐任务推进；收工守卫核对勾选与自报一致，partial 不进 implemented（F-D9）；Deliverables 遗漏被守卫拦截（F-A4）。
- dispute-judge 对交付物缺件做终审，"findings 只是主张不是事实"（F-C11）。

### B3 · 原型到生产的鸿沟 — 编队层 ◐ / 代理层 ◐

**Fenix 已有**：
- 原型确认环让原型成为**有约束力的 UI 真相源**：实现与原型冲突须升级人工裁决，验证截图与原型对照（F-A5）——直接堵住"原型→实现"的 UI 漂移。
- `verify.yaml` 新鲜构建 + 真实运行验证把"最后 30%"（边界、集成）提前暴露（F-C1 C3）。
- 集成验证在真实工位（Windows / Linux / Android）跑 gate 轮（F-C13）。

**缺口**：原型的锚点清单与 tasks.md / 验证场景之间没有机械对账——原型里有的交互，实现可能漏做而场景也没覆盖。→ R-8（增强）。

### V1 · 验证税 — 编队层 ● / 代理层 ○

**Fenix 的回答**：验证税不能靠"更聪明的模型"消除，只能靠**把验证从人身上转移到独立 Agent + 确定性引擎**。
- 独立 verifier 的输入只有 SPEC 与场景集，拿不到实现者的自述；必须真实运行，Web 必 playwright（F-C3）。
- 场景执行是零 LLM 纯断言，门禁只读数据结构（F-C4）。
- 伪失败防线区分"验证没发生"与"验证发现缺陷"，环境问题不触发修复（F-C7）。
- 人的角色从"逐行读 diff"变为"审 SPEC 契约 + 最终批准"（F-D2）；Dashboard 提供场景结果、截图、失败归因供人快速复核（F-G1）。

**代理层**：单会话里 agent 自检等于构建者 = 审查者（见 V3），无法消除验证税。→ R-7 让代理层至少能产出"证据包"供人快速复核，并明确标注非独立验证。

### V2 · 审查被绕过 — 编队层 ● / 代理层 ○

**Fenix 的回答**：审查不再依赖人的注意力预算。
- 六道质量门链自动执行，done = passed + skipped，不靠人逐行读（F-C12）。
- 周期 code-review 全仓只读审查，发现入台账，code-fix 自动修复且回归通过才合回（F-F1）。
- 人审的对象从 800 行 PR 变成一份 SPEC（一 SPEC 一问题，F-A7）。
- 回归门与冲突预检在 merge-back 前（F-D11）。

**边界**：Fenix 没有"PR 体积 / 等待审查时长 / 未审查合并"这类审查队列度量（复盘七项里有打回轮数与一次通过率，但无队列视角）。→ 并入 R-4。

### V3 · 构建者 = 审查者、无限修 — 编队层 ● / 代理层 ○

**Fenix 的回答**：这是文档里规则最密的地方。
- 三权分立：implementer 写、verifier 验、planner-judge 裁；verifier 不读实现者结果（F-C3）；dispute-judge 不采信实现者主张（F-C11）。
- 熔断有具体数值：同一缺陷连续 3 轮→blocked；judge 重裁轮内 2 / spec 5；fix 族谱深度 3 / 宽度 2；同一失败链修复 ≤2（F-C9）。
- 禁止弱化检查：code-fix 不许删断言绕过被测行为；judge 移除场景必带理由否则框架回补；arbiter 禁项"放宽验证标准"（F-C10）。
- 评审者可绑不同 Provider（F-D10）。
- 唯一例外 fast-track：实现者 = 验证者，但限模块 ≤1 / 场景 ≤3，每任务修 ≤3 轮，预算尽升级 full（F-C14）。

**边界**：Provider 隔离可配但缺省同通道——verifier 与 implementer 同模型时共享盲点；"fresh context"文档未明说（verifier 是独立 run，天然新上下文）。→ R-5（增强）。

### P1 · 治理门按人速开合 — 编队层 ●

**Fenix 的回答**：把"每阶段都要人确认"收敛为"唯一人工门 + 信号驱动的例外处理"。
- 唯一缺省人工门是推送审批（F-D2）；promote manual 为可选第二道（F-B2）。
- 例外不排周会：困境信号 critical / major 自动唤起 Administrator（冷却 60 分钟），失败再 Arbiter，仍失败才红横幅找人；minor 自动闭环（F-D7）。
- blocked 两种语义把"需要人决策"与"admin 能自己修"分开，冻结与告警成对写入（F-D4）。
- 九类处置选项（加预算 / 强推 / 弃单 / 熔断 / 跳门…）人类专属，administrator 不得产出（F-D8）。

**边界**：企业级前置审批门（变更单、受保护路径、发布授权）不可配置。→ 并入 R-1。

### P2 · 没有审计链 — 编队层 ◐ / 代理层 ◐

**Fenix 已有**：
- 每次 run 的提示词、每次工具调用、消息与结果落 `.fenix/runs/*.jsonl`；`provider_marker` 记 provider / model / chain；`result` 记 turns / cost（F-G3）。
- `Transition` 行可回放状态流转（F-G4）；三类审计台账记告警处置、自动裁决、hook 执行（F-G5）。
- 每个实现 commit 以 `[fenix] <spec>:` 开头，代码与 SPEC 绑定；按分支可回退（gd/17#代码改动的可回溯性）。
- spec-review 派前快照 + 收工越界检测；merge-back 前回归门。

**缺口**（两位抽取者独立确认）：
- **"谁要求"与"谁批准"没有身份字段**——STATE.md 无 requester，审批只记"放行人选择与审计文本"，Dashboard 无登录态故无法记录操作者。
- **审计保留期短**：终态 run 每 300 秒移入 archive，SPEC 归档即删全部 run 流；告警台账裁剪 150 + 2000。
- 没有一键导出的"审计包"。

→ **R-2 审计身份与保留**。

### M1 · 反馈不闭环 — 编队层 ◐ / 代理层 ◐

**Fenix 已有**（仓库内信号的闭环相当完整）：
- 周期 code-review → 台账 → code-fix / 修复 SPEC（F-F1）；周期全量回归 → 自动修复（F-F2）。
- 每日自省从运行数据识别浪费 / 失误 / 可改进项写 `todo.md`，条目必含量化影响与可回溯证据（F-F3）。
- evolution 独立复核 todo，过四门才起草 `evo-*` SPEC 走正常流水线（F-F4）；arbiter 把框架缺口写 gaps 回流（F-F5）。
- 线上页面批注直接转 SPEC（F-F6）；归档即蒸馏让规则回沉（F-E2）。

**缺口**：
- 闭环的**触发源全是仓库内信号或人工**；生产遥测（SLO 越界、告警系统、工单）没有入口——Anthropic 的"breached control band → intent.md"在 Fenix 中无对应。
- evolution 链**仅自托管启用**（`PROJECT_ROOT == FRAMEWORK_ROOT`），普通项目的 todo.md 需要人再走 `/fenix-new`。

→ **R-3 生产信号入口**。

### X1 · 角色没重定义 — 编队层 ◐ / 代理层 ◐

**Fenix 已有**：人工决策点清单明确（approve / promote / freeze / reflow / resume / 告警处置 / evo 接受 / 原型批准 / env 裁决 / 预算处置）；最佳实践定义了人该做（写可判定验收、定档、登记 Deliverables、审批）与不该做（绕审批门、塞 fast-track、手建知识域）。这实际上定义了一种新角色：**人 = 意图定义者 + 验收作者 + 裁决者**；测试职能被拆成 planner-plan（出题）与场景冻结 / 回归（评测）；PM 职能变成 Dashboard 时间轴与 `total_duration`。

**缺口**：这是叙事缺口不是机制缺口——文档没有把它包装成"岗位转型"模型，业务专家 / 产品 / QA 的入口散在各场景页。建议在页面与文档中显式化，**不立代码需求**。

### X2 · 效率隐藏与虚荣指标 — 编队层 ◐ / 代理层 ○

**Fenix 已有**：复盘七项里有真正的结果量——各阶段耗时、打回轮数与一次通过率、人工介入次数、回归与审查、token 三档；"成本不可用"不伪造 $0.00 的原则；SPEC 状态与任务完成率看板（F-G1 G2 G6）。

**缺口**：
- 没有端到端周期（想法→推送）的聚合度量，只有 per-stage。
- 没有"流程摩擦力"（人工等待时长、交接次数）的显式指标。
- 没有"闭环率"（一次通过率有，fast-track 占比 / 自动闭环比例无）与"逃逸缺陷"（推送后 code-review 入账）。
- 指挥中心"KPI 四指标"文档未说明是哪四个。
- "度量产出 vs 度量结果"的原则性表述文档未提及。

→ **R-4 穿透指标看板**。

### X3 · 工具蔓延与技能退化 — 编队层 ◐ / 代理层 ○

**Fenix 已有**：Claude Code ↔ dsh 双通道归一到同一编排与 Dashboard（收敛工具面）；知识真相源让人"读 SPEC 与能力页，不必逐行读代码"，部分缓解认知萎缩。

**判断**：技能退化是组织与个人层面的问题，框架不应也无法解决；页面应坦诚 Fenix 不解决它，并以"知识真相源作为理解入口"作为缓解。**不立需求。**

---

## 5. 页面宣称核对（当前 why 文案 vs 文档）

| 页面文案 | 文档事实 | 处置 |
|---|---|---|
| "零 LLM 验证引擎逐断言执行 web / api / cli 断言，二元裁决"；loop.n5 "独立验证 · zero-LLM" | 零 LLM 的是**场景执行与门禁**；出题（planner-plan）与归因裁决（planner-judge）是 LLM | 改为"零 LLM 执行与门禁"；说明 LLM 只出题与归因、不判通过 |
| "循环验证全量回归，每次修改跑全量验收断言，改坏即打回，**永不进主干**" | 实现在验证**之前**已 merge-back 到主树（`implementing→implemented`）；验证在主树进行，修复在 `fix-<name>` 分支；不进的是**远端** | 改为"未经审批永不推送远端" |
| "真实浏览器级测试代替主观自评" | 准确：verifier 必 playwright 真实操作，仅代码分析 = 失败 | 保留 |
| "人只审意图与最终批准" | 准确：唯一缺省人工门；但 spec-review rejected、原型冲突、告警处置也会找人 | 保留，补"例外才找人" |
| "每个 SPEC 的验收断言与架构决策回沉为仓库知识" | 准确：归档即蒸馏（`knowledge.enabled`） | 保留 |
| "11 态生命周期让每一步漂移可见、可审计" | 可见准确；可审计缺身份字段（R-2） | 保留，R-2 落地前不强调"可审计" |
| "1 个人工门禁" | 准确（approve 唯一缺省；promote manual 可选） | 保留 |
| "500+ SPEC 全自动推进 / 2× 周期车道 / 24/7 daemon" | 页面自标"原型示例数据" | 按决策删除或换真实数据 |
| 未提及 fast-track | fast-track 是唯一"实现者 = 验证者"通道，受预算与升 full 约束 | 页面应主动说明，作为诚实边界 |

---

## 6. 缺口与需求草案

优先级：P1 高（核心承诺的缺口）/ P2 中 / P3 增强。

### R-1 · 受保护路径与前置审批门（P1）— 对应 D3、P1

**背景**：spec-review 是通用评审，没有可配置的策略清单；运行时守卫只拦 worktree 逃逸与主树写入；受保护路径（migrations、infra、secrets、配置）与危险命令的前置拦截文档未提及；Hook 是状态事件后置动作，不是前置审批。

**期望行为**
1. 项目级声明 `guards.protected_paths`（glob）与 `guards.protected_commands`（模式）；命中时运行时守卫在 agent 写入 / 执行前拒绝，记录到 `.fenix/runs/` 与时间轴，并提示"需在 SPEC 中声明变更单或走人工放行"。
2. SPEC 可选段 `policy_review:`（安全 / 合规 / 品牌 / 数据分类清单）；声明后 spec-review 必须逐条回应，缺失项标 hole；晋升 lint 检查清单是否逐条有结论。
3. 前置审批门：`guards.approval_gates` 配置"动作 → 放行人"，命中时 SPEC 进入 `blocked`（冻结语义）等待放行，与现有冻结 / 告警成对机制一致。

**验收**：无声明时行为与现在完全一致；implementer 直接改 `migrations/` 被拒并留痕；`policy_review` 缺项的 SPEC 在 `reviewing` 被标 hole；审批门触发的冻结带告警且解冻后原分支续做。

### R-2 · 审计身份与保留（P1）— 对应 P2

**背景**：run 记录能复原"哪个 agent / 哪个模型 / 花了多少"，但"谁要求"与"谁批准"没有字段；run 记录随 SPEC 归档删除；无审计包导出。

**期望行为**
1. 身份：STATE.md 条目增加 `requester`（`/fenix-new` 发起者，身份源可配：git user / OS user / Dashboard 登录）与 `approved_by` / `approved_at`（`/fenix-approve` 执行者）；run 记录 `provider_marker` 旁增加 `requester_id`。
2. 保留：`audit.run_retention_days`（缺省 90）——归档 SPEC 的 run 流不再随归档即删，到期后清理并留索引；`admin_alerts` 归档不设永久淘汰上限或可配。
3. 导出：`fenix audit-export <spec>` 产出单目录审计包：SPEC 工件链 + run 索引（id / agent / model / provider / turns / cost / 时间）+ 验证证据（report.json + 截图）+ 审批与处置记录 + 相关 hook_audit 片段。

**验收**：任意 `pushed` SPEC 可在 5 分钟内导出审计包并复原"谁要求、哪个 agent / 模型执行、谁批准、花了多少"；归档 30 天后 run 记录仍可查。

### R-3 · 生产信号入口（P2）— 对应 M1

**背景**：闭环触发源全是仓库内信号（code-review、回归、自省）或人工；生产遥测无入口。

**期望行为**
1. `triggers.webhook`（或 `fenix-intent` 命令）接收告警 / 工单 / 指标越界事件；按指纹去重（24h 内同指纹不重复立项）；自动起草 SPEC 候选进入 `drafted`，proposal 含证据链接与"建议结果"，`promote_mode` 尊重项目配置。
2. 与 Hook 对称：Hook 是出（状态→外部），trigger 是入（外部→drafted）。
3. 检测层保持确定性（脚本判阈值），LLM 只在起草时参与——与 Anthropic "detection stays deterministic" 一致。

**验收**：模拟一条 alertmanager webhook，5 分钟内出现 `drafted` SPEC 且 proposal 含证据；同指纹 24h 内不重复；`promote_mode: manual` 时不自动晋升。

### R-4 · 穿透指标看板（P2）— 对应 X2、V2 度量

**背景**：有 per-stage 耗时、打回轮数、一次通过率，但缺端到端周期、人工等待、闭环率、逃逸缺陷、审查队列视角；KPI 四指标未文档化。

**期望行为**：Dashboard 新增"价值流"视图，口径写入文档：
- 端到端周期：`created → pushed` 的 P50 / P85；
- 流程摩擦力：各状态停留时长，其中 `blocked` / `done` 的停留单列为"人工等待"；人工介入次数 / SPEC；
- 闭环率：一次通过率、fast-track 占比、打回轮数分布、告警自动闭环比例；
- 稳定性：回归通过率、逃逸缺陷（`pushed` 后 code-review 入账的 critical / major）、事故→场景转化数；
- 审查队列：code-review 入账→resolved 的等待时长、未修复条目数；
- 人效比：每 SPEC 成本与时长的分布（不做跨团队比较）。
原则写入文档：**不度量生成行数、不度量 token 产出**。

**验收**：每个指标有公式与数据源；无数据时显示空态而非 0；KPI 四指标在文档中定义。

### R-5 · 评审链缺省异模型（P3）— 对应 V3

**期望行为**：项目配置 ≥2 个 Provider 时，`verifier` / `planner-judge` / `spec-review` 缺省绑定到与 `implementer` 不同的候选链；仅 1 个 Provider 时回退并记 warning。文档明示 verifier 为独立 run（fresh context）。

**验收**：双 Provider 项目中 implementer 与 verifier 的 `provider_marker.provider` 缺省不同。

### R-6 · 需求结构化模板与模糊词 lint（P3）— 对应 D1

**期望行为**：`proposal.md` / `spec.md` 可选结构：业务目标 / 输入与输出 / 规则与状态机 / 防御边界 / 基准案例；晋升 lint 检测不可判定词（"正常情况下""尽快""智能""等等"）并要求改写；spec-review 对缺失的"防御边界"标 hole。

**验收**：含模糊词的 SPEC 在 `drafted→ready` 被拦并列出词与位置；可配置关闭。

### R-7 · 代理层证据包（P3）— 对应 V1 代理层

**期望行为**：`fenix verify --local <spec>` 在无 daemon 时按 `verify.yaml` 跑场景集产出 `report.json` + 截图，供人在 IDE 内快速复核；报告与文档明确标注"自检，非独立验证"。

**验收**：无 daemon 环境可运行；报告首行含 `independent: false`。

### R-8 · 原型覆盖对账（P3）— 对应 B3

**期望行为**：冻结原型的 `data-proto-id` 锚点清单与 tasks.md / 验证场景双向对账；收工守卫列出未覆盖锚点，可选择接受并记录。

**验收**：原型 20 个锚点、场景覆盖 15 个时，守卫报告 5 个缺口。

---

## 7. 对页面结构的建议（简）

用户已确认：15 个问题全部呈现；代理层与编队层两种情况均支持。据此建议：

1. **ANSWER MAP 改为 15 行矩阵**，列 = 问题 | 代理层 | 编队层 | Fenix 机制 | 状态（● / ◐ / ○，◐ 与 ○ 标需求编号）。把 ◐ / ○ 诚实展示为"路线图"——没有一个框架能声称解决全部 15 个问题，诚实本身是差异化。
2. **四机制重切为六组**以对齐问题段：事实源（A）/ 评审与计划（B）/ 验证与裁决（C）/ 治理与保障（D）/ 知识（E）/ 反馈与进化（F），度量（G）作为横向底座。
3. **明确两层叙事**：代理层入口（`/fenix-new`、原型确认环、页面批注、`CLAUDE.md`、知识真相源）解决定义段与知识问题；验证段三问题（V1 V2 V3）**只在编队层成立**——这是"为什么需要 daemon"的答案，也是页面目前没有说出的最有力论点。
4. **主动披露 fast-track**：唯一"实现者 = 验证者"的通道及其约束，作为诚实边界。
5. 修正第 5 节列出的两处不符文案。

---

## 8. 待确认

1. 15 × 2 层的 ● / ◐ / ○ 判定是否接受（尤其 D1 编队层判 ● 而 B3 判 ◐）？
2. 8 条需求草案的优先级与取舍：建议先立 **R-1、R-2**（核心承诺的缺口），R-3、R-4 次之，R-5–R-8 作为增强或并入页面"路线图"。
3. 需求落在哪个仓库：R-1–R-6 属 fenix-harness 框架；R-7 涉及 CLI；R-8 涉及原型工具链。确认后我可在 fenix-harness 仓用 `/fenix-new` 起草 SPEC。
4. 第 7 节的页面结构方向是否接受，接受后进入页面文案与信息架构设计（仍不动 why.html，先出文案稿）。
