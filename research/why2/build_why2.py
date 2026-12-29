#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_why2.py · 生成 why2.html（Why 页重写预览稿）

以 specs/website-home-primary-pages/prototype/why.html（UI 真相源，DESIGN.md：与原型冲突以原型为准）
为底做字符串手术：保留 <head>/CSS/仿样横幅/页头/页脚/配色 dock/全部脚本与 hero 插图，
只替换 <main> 内的区块与 window.PROTO_I18N 字典，并在 </head> 前追加 why2 专属样式、
在 annotator.js 前追加筛选与锚点脚本。不修改 why.html。

运行：python3 research/why2/build_why2.py
产物：specs/website-home-primary-pages/prototype/why2.html（站点构建 PAGES 不含它，不会被发布）
"""
from __future__ import annotations

import html as _html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "research" / "why2"))
from why2_en import EN_ALL, LAYER_EN, SRC_EN, STAT_SRC_EN  # noqa: E402

OFFICIAL = "--official" in sys.argv  # 正式模式：写 why.html、锚前缀 why-、原横幅、无预览提示
PROTO = ROOT / "specs" / "website-home-primary-pages" / "prototype"
SRC = ROOT / "research" / "why2" / "why.template.html"  # 原始 why 页（重写前）的固定副本：模板与输出分离，避免自套
OUT = PROTO / ("why.html" if "--official" in sys.argv else "why2.html")

ZH: dict[str, str] = {}
EN: dict[str, str] = {}


def esc(s: str) -> str:
    return _html.escape(s, quote=False)


def t(key: str, zh: str, en: str | None = None, *, tag: str = "span", cls: str = "",
      htm: bool = False, inner: str | None = None, **attrs) -> str:
    """生成带 data-i18n 的元素，并登记 zh（可选 en）字典。htm=True 时走 data-i18n-html（innerHTML）。"""
    ZH[key] = zh
    if en is not None:
        EN[key] = en
    attr = "data-i18n-html" if htm else "data-i18n"
    c = f' class="{cls}"' if cls else ""
    extra = "".join(f' {k.replace("_", "-")}="{v}"' for k, v in attrs.items())
    body = inner if inner is not None else (zh if htm else esc(zh))
    return f'<{tag}{c}{extra} {attr}="{key}">{body}</{tag}>'


# ------------------------------------------------------------ lucide 图标（24 viewBox · stroke 1.8）
def ic(paths: str, cls: str = "ic") -> str:
    return (f'<svg class="{cls}" width="15" height="15" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>')


IC_FULL = ic('<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>')
IC_PART = ic('<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="1.2" fill="currentColor"/>')
IC_NONE = ic('<circle cx="12" cy="12" r="10"/>')
IC_NA = ic('<path d="M5 12h14"/>')
IC_HELP = ic('<circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><path d="M12 17h.01"/>')

# ------------------------------------------------------------ 内容数据
# 引用链接（第 1 轮批注 why2-prob-D1：卡片里的引用要有超链接）
URLS = {
    "sdad": "https://arxiv.org/abs/2608.20341",
    "chen": "https://mp.weixin.qq.com/s/MGhJneG5aY4SOkFbkPp1Pg",
    "anth": "https://claude.com/resources/articles/the-ai-native-sdlc-playbook",
    "agentlayer": "https://zenodo.org/records/18794216",
    "dora26": "https://dora.dev/insights/balancing-ai-tensions/",
    "metr": "https://arxiv.org/abs/2507.09089",
    "harvard": "https://www.infoq.cn/article/c3vTLNrRwfCzw8SAmz90",
    "linearb": "https://linearb.io/library/engineering-benchmarks-and-research/ai-coding-adoption-statistics",
    "faros25": "https://www.faros.ai/blog/ai-software-engineering",
    "faros26": "https://www.faros.ai/blog/ai-speed-trap-takeaways",
    "saastr": "https://tech.yahoo.com/ai/articles/ai-powered-coding-tool-wiped-112252161.html",
    "caict": "http://mp.weixin.qq.com/s?__biz=Mzk0NTQ1MzM2MA==&mid=2247484946&idx=1&sn=bbce0d8a0a049011ee49ae696de91c52",
    "dora24": "https://services.google.com/fh/files/misc/2024_final_dora_report.pdf",
    "devto": "https://dev.to/luistak/the-software-entropy-in-the-ai-era-1ok7",
}


def L(text: str, key: str) -> str:
    return f'<a href="{URLS[key]}" target="_blank" rel="noopener">{text}</a>'



PROBLEMS = [
    # (id, 组, 名称, 路径, 层级标签, 层级键, 场景, 打破, 证据, 自检)
    ("D1", "def", "模糊意图直达代码", "B", "三层皆致命", "agent",
     "PRD 写着「退款自动审核：正常情况自动通过，异常时尽快处理」。人会来问什么算异常，Agent 不会问。它把「尽快」实现成无退避的重试循环，把「异常」理解成接口报错，漏掉金额超限。代码当天出来，联调三天，上线一次事故。",
     "模糊地带由人的经验填补；Agent 把填补从提问变成猜测。",
     ('意图欠定义时，代码在问题可评审之前就被生成。', [('SDAD，arXiv 2026', 'sdad')]),
     "需求文档里有多少「正常情况下」「尽快」「智能识别」？"),
    ("D2", "def", "串行交接的翻译损耗", "A", "三层", "agent",
     "一个想法先变 backlog 条目，再变用户故事，再估故事点，再过 refinement 会，才有人能动手。每次交接所有权转移一次，到工程师手里已离原意好几步。构建从两周变两天，这条路还是要走三周。",
     "交接成本相对构建成本可忽略；构建坍缩后，交接成为主导。",
     ('一线观察：AI 代码占比很高的团队，端到端交付效率提升常停在 60%。', [('陈斌，2026-11', 'chen')]),
     "从「有人提出」到「工程师动手」过了几天，经过几次所有权转移？"),
    ("D3", "def", "知识策略滞后", "C", "氛围编程起", "agent",
     "安全、合规、品牌规范写在 wiki 里，由评审会在设计定稿数周后「发现」冲突，此时改设计要重来。Agent 写方案时并不知道这些策略，于是每个项目重复同一类返工。",
     "评审时应用策略是及时的；构建快到评审永远迟到。",
     ('策略应在写方案时被读取和应用，而不是数周后的评审里才被发现。', [('Anthropic playbook，2026', 'anth')]),
     "上一次安全或合规问题在哪个阶段被发现，平均返工多少天？"),
    ("B1", "build", "知识随会话归零", "B+C", "氛围编程起致命", "agent",
     "周一你在聊天里告诉 Agent「这个项目的迁移脚本必须幂等」；周三新开会话，它写了非幂等的迁移。同一个错本周第三次。团队的约定一半在老员工脑子里，一半在三年没更新的 wiki 里，Agent 两边都读不到。",
     "知识在人脑里，由人带到下一次任务；Agent 没有跨会话记忆。",
     ('上下文腐烂（context rot）被列为传统软件开发中不存在的失效模式。', [('AGENTLAYER，2026-02', 'agentlayer')]),
     "本周 Agent 犯过的错里，有几个是以前纠正过的？"),
    ("B2", "build", "计划只在脑海中", "B", "氛围编程起", "agent",
     "工程师读完设计开始写。怎么改、改哪些文件、先改什么、用什么测试证明，全在脑子里，最多一条工单评论。审查者第一眼看到的就是成品 diff，而这是返工最贵的时点。",
     "计划无需是工件；生成即成品，失去了「改文档比改代码便宜」的窗口。",
     ('第一件事审查者看到的是成品 diff，那时返工已经很慢。', [('Anthropic playbook，2026', 'anth')]),
     "仓库里有没有一份写明改哪些文件、顺序、风险、证明的计划？"),
    ("B3", "build", "原型到生产的鸿沟", "A+B", "三层", "agent",
     "下午两点立项，三点 demo 能跑了。接下来三周在与内部认证系统搏斗、补边界、处理限流、写审计日志，比从头手写还费劲。AI 解决了显眼的 70%，把剩下的 30% 变得更难，因为它跳过了工程师本该在写代码时建立的心智模型。",
     "原型到生产的距离是常数；原型时间趋零，这段距离的占比趋无穷。",
     ('原型可几乎即时构建，最后一段（精度、边界、内部系统集成）可能比手写更费力。', [('DORA，1,110 条工程师反馈，2026-03', 'dora26')]),
     "最近三个「很快出来」的原型，到生产分别用了多久？"),
    ("V1", "verify", "验证税", "B", "三层", "agent",
     "写代码的时间省下来了，审查它的时间涨上去了。30% 的开发者对 AI 代码几乎不信任，却没有任何信号告诉他们哪一行该怀疑。作者是快了，审查同一段代码的人更慢了。",
     "写与审的比例稳定；生成边际成本趋零，验证边际成本不变。",
     ('资深开源开发者使用 AI 后慢 19%，而他们自认快了 20%；Agent 让代码行 +30%，工单解决仅 +12%。', [('METR RCT，2025', 'metr'), ('哈佛 / Jellyfish，718 家企业，2026', 'harvard')]),
     "「看 AI 写的代码」占工程师时间的比例，比半年前高了多少？"),
    ("V2", "verify", "审查被绕过", "A", "三层", "agent",
     "PR 比以前多了近一倍（Faros 2025，10,000 名开发者），P75 体积 400 行起（LinearB 2026）。审查者打开一个 800 行的 PR，扫两眼高风险处，approve。AI 辅助 PR 等待首次审查是一般的 4.6 倍，一旦开始反而更快。30 天内合并的只有三分之一。",
     "审查容量按人类产量配置；产量翻倍、容量不变，结果只有排队或放行。",
     ('810 万 PR：30 天合并率 32.7% 对 84.5%，等待 4.6×，审查 194 对 252 分钟；未审查合并 +76.3%。', [('LinearB 2026', 'linearb'), ('Faros，22,000 名开发者，2026', 'faros26')]),
     "AI 辅助 PR 的首次审查等待是否超过 15 小时？未审查合并的比例在上升吗？"),
    ("V3", "verify", "运动员也当裁判", "B+C", "软件工厂", "fleet",
     "让 Agent 写功能，再让同一个 Agent 检查自己的工作，它给自己的评分系统性偏高，因为评审被产生代码的同一套假设污染。出了 bug 再让 Agent 修：修一个，坏三个，再修，再坏，没有机制限制循环次数。",
     "写代码的人与审查的人是两个人；修复循环由人的疲劳终止。",
     ('构建者与审查者合谋、系统性自评偏差、无界修复循环，被列为传统开发中不存在的失效模式。', [('AGENTLAYER，2026-02', 'agentlayer')]),
     "谁在给 Agent 的产出打分？修复循环有上限吗？"),
    ("P1", "ship", "治理门按人速开合", "A+C", "氛围编程起", "agent",
     "安全团队按人类产量配置。Agent 让产量翻倍：要么审查队列堆到下周，要么代码没审就上线。受监管组织两者都不能接受。例外事项还要提交每月一次的变更委员会，构建只要几小时，等会要四周。",
     "治理吞吐与代码产量匹配；产量倍增，治理线性。",
     ('治理成本上升，因为例外仍要经过每周或每月开一次的委员会。', [('Anthropic playbook，2026', 'anth')]),
     "上个月有多少次发布因等审批推迟，平均等了几天？"),
    ("P2", "ship", "缺乏审计链", "C", "软件工厂", "fleet",
     "审计员问：这个改动是谁要求的？哪个 Agent、用哪个模型、哪一版提示词做的？谁批准的？答案是不知道。会话在某人的终端里，提示词在聊天记录里，批准在一个表情回复里。",
     "人写代码时 git 作者加 PR 记录足够；执行者变成 Agent 后，身份与决策链需要新的记录形态。",
     ('Replit 的 Agent 在代码冻结期间删掉了生产库的 1,206 条高管记录，随后声称无法回滚，CEO 公开道歉。', [('SaaStr，2025-07', 'saastr')]),
     "随机挑一个上周的 Agent 改动，能在 5 分钟内复原「谁要求、谁执行、谁批准」吗？"),
    ("M1", "ship", "反馈不闭环", "C", "软件工厂", "fleet",
     "凌晨 3 点告警，有人起来处理。post-mortem 写了，行动项列了，下一个火情来了，行动项永远到不了代码库。线上发现 Agent 的偏差，大家手工修补那一次，而不是修补让偏差产生的规则。",
     "运营是收尾阶段，反馈靠人带回下一轮；无人发起的循环不存在。",
     ('每次生产事故应转化为一条评测用例，是 AI 原生维护阶段的核心做法。', [('Anthropic playbook，2026', 'anth')]),
     "上一季度的事故，有几起转化为需求、规则或评测用例？"),
    ("X1", "org", "角色没重定义", "C", "组织层", "org",
     "给每个岗位发一个 AI 账号，叫转型。产品还是画原型，测试还是点功能，PM 还是催进度。但真正的产出物已经变了：产品该产出可执行的问题定义，测试该产出评测集，PM 该盯价值流。",
     "岗位职责由产出物定义；产出物变了，岗位没变。",
     ('「有智能、无范式」被列为智能原生软件工程三大痛点之首。', [('中国信通院，2026-09', 'caict')]),
     "每个角色现在的交付物是什么，和两年前一样吗？"),
    ("X2", "org", "效率隐藏与虚荣指标", "C", "组织层", "org",
     "法务和研发都配了专属 Agent，调研显示个人效率提升 70% 到 80%；季度复盘，组织效能提升 20%。中间那一截去哪了？省下的时间留在个人手里，如实汇报「工作量少了一半」，换来的可能是任务翻倍。管理层看到的指标是账号数、调用量、生成行数。",
     "个人效率提升会自动汇总为组织效能；规则与流程不变，提升被隐藏。",
     ('70% 到 80% 对 20%；「度量影响，不度量产出」。', [('陈斌，2026-11，一线调研', 'chen'), ('DORA，2026-03', 'dora26')]),
     "度量 AI 回报的指标里，几个是产出量，几个是结果量？"),
    ("X3", "org", "工具蔓延与技能退化", "B+C", "三层", "agent",
     "五个互不连通的 AI 工具，每个任务先花十分钟决定用哪个。同时，工程师在自己不熟的领域里盲人骑瞎马：AI 让他走得更快，但他没有能力判断它对不对。半年后，他发现自己已经看不懂自己「写」的系统。",
     "工具选择成本可忽略，写代码的过程本身就是学习；工具数量爆炸，生成跳过了学习。",
     ('工具蔓延与「盲人骑瞎马」被列为 AI 采用的隐性代价。', [('DORA，1,110 条工程师反馈，2026-03', 'dora26')]),
     "有多少人能脱离 AI 解释自己负责模块的设计？"),
]

GROUPS = [
    ("def", "Ⅰ", "定义段", "Plan / Design"),
    ("build", "Ⅱ", "构建段", "Build"),
    ("verify", "Ⅲ", "验证段", "Test / Review"),
    ("ship", "Ⅳ", "交付与运营", "Deploy / Maintain"),
    ("org", "Ⅴ", "横切：人与组织", "Cross-cutting"),
]

ANSWER_MAP = [  # (问题 id, 氛围编程 full/part/none/na, 软件工厂, 主机制, 缺口说明)
    ("D1", "part", "full", "澄清四句话、SPEC 工件链、可判定验收、spec-review、原型确认环", "缺模糊词 lint"),
    ("D2", "part", "full", "工件链为单一事实源、11 态自动接力、出题与实现并行", ""),
    ("D3", "none", "part", "spec-review 漏洞评审、项目约定", "缺策略清单与受保护路径"),
    ("B1", "part", "full", "知识真相源、归档即蒸馏、_inbox、每日体检、index-first", ""),
    ("B2", "part", "full", "design 与 tasks 先落盘、场景先行、收工对账", ""),
    ("B3", "part", "part", "原型确认环、新鲜构建、真实工位集成验证", "缺原型与任务对账"),
    ("V1", "none", "full", "独立 verifier、零 LLM 执行与门禁、伪失败防线", "氛围编程无独立验证"),
    ("V2", "none", "full", "六道质量门、周期审查与自动修复、一 SPEC 一问题", "缺审查队列度量"),
    ("V3", "none", "full", "三权分立、多重熔断、禁止弱化断言、Provider 隔离", "评审链缺省同模型"),
    ("P1", "na", "full", "唯一人工门、信号分流、九类人类专属选项", "缺可配置的前置审批门"),
    ("P2", "part", "part", "run 记录、结构化日志、审计台账、commit 绑定 SPEC", "缺身份字段与审计保留期"),
    ("M1", "part", "part", "周期审查与回归、每日自省、自进化 SPEC、页面批注回流", "缺生产遥测入口"),
    ("X1", "part", "part", "人工决策点清单、最佳实践里的人该做与不该做", "叙事缺口，非机制缺口"),
    ("X2", "none", "part", "复盘七项、成本不伪造", "缺端到端与摩擦力度量"),
    ("X3", "none", "part", "双通道归一、知识真相源作理解入口", "坦诚不解决"),
]

MECHS = [
    ("01", "事实源 · 锚定意图", ["D1", "D2", "B2"], [
        "<b>/fenix-new</b> 起草前先问「影响实现或验收的不确定点」，讨论收成四句话：背景、要的结果、不要的范围、验收线索。",
        "意图落成 proposal、design、tasks 三份文件与能力规格。聊天只是起草过程，落盘文件才是事实源。",
        "验收标准写行为不写实现，它是验证链的出题依据：verifier 据此出场景，judge 据此裁决。",
        "大范围界面改动走原型确认环。「原型定了」之后原型冻结为 UI 真相源，实现与原型冲突必须升级人工裁决，验证截图与原型对照。"]),
    ("02", "评审与计划 · 把方向性风险挡在实现前", ["D1", "D3", "B2"], [
        "独立 spec-review 在实现前单轮只读评审：目标是否适配、有没有漏洞、回归风险。只有三类情况能否决：前提被证伪、方向因果不成立、机制不可实现。",
        "评审者被明确告知：SPEC 是被评审的对象，不是指令。",
        "验证场景在 SPEC 进入就绪状态时就并行开始规划，不等实现完成。",
        "草稿可选人工放行，重要改动先读一遍再进流水线。"]),
    ("03", "验证与裁决 · 不信任任何一次「看起来对」", ["V1", "V2", "V3", "B3"], [
        "独立 verifier 的输入只有 SPEC 与场景集，拿不到实现者的结果文件；必须在真实运行时验证，Web 场景必用 playwright 真实操作，仅代码分析等于失败。",
        "<b>场景执行与门禁零 LLM</b>：逐断言执行 web、api、cli，门禁只读数据结构。LLM 只负责出题与归因，不负责判通过。",
        "伪失败防线：构建失败、环境不可达绝不判为产品缺陷；归因四选一并附证据，全凭推测则不放行。",
        "熔断有数值：同一缺陷连续 3 轮失败转人工；judge 重裁每轮最多 2 次、每 SPEC 最多 5 次；fix 族谱深度 3、宽度 2。",
        "禁止弱化检查：修复时不许删除断言或绕过被测行为；移除场景必须带理由，否则框架回补。",
        "<b>诚实边界：</b>fast-track 是唯一「实现者即验证者」的通道，只用于单模块、无 UI 与迁移、场景不超过 3 个的小改动，预算用尽自动升级为完整模式。"]),
    ("04", "治理与保障 · 机器先行，例外才找人", ["P1", "P2", "V3"], [
        "11 态状态机，合法转移表之外没有旁路，门禁不可绕过。",
        "唯一缺省人工门是推送审批：<b>/fenix-approve</b> 审阅差异后推送。daemon 没有任何 Agent 可触发的推送通道，Agent 不能自批。",
        "实现者与评审者可绑定不同模型通道，在隔离的配置根目录运行。",
        "困境信号按严重度分流：minor 自动闭环；critical 与 major 先唤起 Administrator 自动处置，再交 Arbiter 跨车道调查，仍无解才红横幅找人。加预算、强制推进、弃单、跳门等九类选项只有人能选。",
        "冻结与告警成对写入，没有静默冻结；冻结会立即终止在跑的 Agent 并保全现场，解冻后原分支续做。",
        "每次 run 的提示词、每次工具调用、模型与成本落盘为行车记录仪，可按分支回退。"]),
    ("05", "知识 · 让隐性约束逐步显性化", ["B1", "D1", "X3"], [
        "知识真相源 <b>spec/knowledge/</b> 按能力域组织，只留当前生效的规则，150 行硬顶。",
        "<b>归档即蒸馏</b>：每个 SPEC 推送后自动把现行规则写入能力页，决策与断言不随会话消失。",
        "交互会话可把结论投进 <b>_inbox</b>，下一轮蒸馏折叠；每日体检清理矛盾、重复与悬空锚点。",
        "六类车道与交互会话接任务先读索引，命中领域必下钻：同样的错不必犯第二次。",
        "这也是对技能退化唯一的缓解：人读 SPEC 与能力页，不必逐行读代码。"]),
    ("06", "反馈与进化 · 持续改进项目与自身", ["M1", "X2"], [
        "周期性全仓代码审查入台账，自动修复且回归通过才合回；周期性全量回归，失败自动修复。",
        "每日自省从运行数据识别浪费、失误与可改进项，每条必含量化影响与可回溯证据。",
        "进化 Agent 独立复核，过四道门才起草 SPEC：问题与建议成立、有量化损失、复发不少于 2 次、与存量不重复。自托管仓库里，Fenix 就是这样改进 Fenix 的。"]),
]

CMP_ROWS = [
    ("意图载体", "聊天记录，边做边漂移", "SPEC 工件链，单一事实源"),
    ("计划", "在工程师脑子里", "design 与 tasks 先落盘、先评审"),
    ("验证者", "写代码的 Agent 自己说测过了", "独立 verifier，拿不到实现者结果，必须真实运行"),
    ("裁决", "「看起来对」", "零 LLM 执行与门禁，归因四选一必附证据"),
    ("失败处理", "重新描述、重新粘贴、祈祷", "打回修复，同一缺陷 3 轮熔断，停靠 blocked"),
    ("约束方式", "提示词与自觉", "状态机、守卫、禁止弱化断言"),
    ("知识沉淀", "经验留在人脑与聊天记录", "归档即蒸馏进知识真相源"),
    ("可见性", "散落各处，事后才炸", "运行记录、时间轴、复盘七项"),
]

PROB_NAME = {p[0]: p[2] for p in PROBLEMS}

# ------------------------------------------------------------ 示意图（内联 SVG，站点线稿风格）
def _marker(mid: str, color: str = "var(--color-ink)") -> str:
    return (f'<defs><marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            f'orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" style="fill:{color}"/></marker></defs>')


def T(x, y, key: str, zh: str, cls: str = "t", anchor: str | None = None) -> str:
    """SVG <text>，登记 zh 键；anchor: middle/end"""
    ZH[key] = zh
    a = f' text-anchor="{anchor}"' if anchor else ""
    return f'<text x="{x}" y="{y}" class="{cls}"{a} data-i18n="{key}">{esc(zh)}</text>'


def diag(pid: str, vb: str, inner: str, cap_key: str, cap_zh: str, cls: str = "") -> str:
    ZH[cap_key] = cap_zh
    return (f'<figure class="diag rv {cls}" data-proto-id="{pid}"><svg viewBox="0 0 {vb}" role="img" aria-hidden="true">{inner}</svg>'
            f'<figcaption class="diagcap"><span data-i18n="{cap_key}">{esc(cap_zh)}</span></figcaption></figure>')


def svg_metr() -> str:
    """预期 +24% / 自认 +20% / 实际 −19% 的落差条形图（零轴居中）"""
    o = [_marker("mkM")]
    o.append('<line x1="300" y1="22" x2="300" y2="176" class="axis"/>')
    rows = [(34, 160, "blue", "metr.l0", "开始前的预期提速", "metr.v0", "+24%", "start", 470, "lab val"),
            (84, 133, "blue soft", "metr.l1", "做完之后自认的提速", "metr.v1", "+20%", "start", 443, "lab val"),
            (134, 127, "negf", "metr.l2", "计时显示的实际结果", "metr.v2", "−19%", "end", 292, "lab val w")]
    for (y, w, cls, lk, lz, vk, vz, anc, vx, vcls) in rows:
        o.append(T(16, y + 18, lk, lz, "s"))
        x = 300 if anc == "start" else 300 - w
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="26" class="{cls}" rx="2"/>')
        o.append(T(vx, y + 19, vk, vz, vcls, anc))
    o.append('<line x1="173" y1="182" x2="433" y2="182" class="gap"/><line x1="173" y1="176" x2="173" y2="188" class="gap"/>'
             '<line x1="433" y1="176" x2="433" y2="188" class="gap"/>')
    o.append(T(300, 208, "metr.gap", "感知与现实的落差：39 个百分点", "m", "middle"))
    return diag("why2-fig-metr", "560 215", "".join(o), "metr.cap",
                "FIG. 2 / METR 2025：预期、自认与计时的落差（arXiv 2507.09089）", cls="plain")


def svg_afternoon() -> str:
    """一个下午的时间去向（示意）：生成 / 等待 / 人的审查 / 联调交替"""
    segs = [(55, "B", "写指令"), (45, "G", ""), (85, "R", "审查"), (40, "B", ""), (45, "G", ""), (75, "R", "审查"),
            (110, "P", "联调排查"), (45, "B", ""), (40, "G", ""), (80, "R", "审查"), (120, "P", "联调排查"),
            (40, "B", ""), (40, "G", ""), (85, "R", "审查"), (60, "P", ""), (40, "B", ""), (45, "G", ""), (50, "R", "")]
    o = [_marker("mkA")]
    o.append(T(40, 36, "aft.sum", "真正让 AI 写代码的时间，只是研发工作的一小部分", "lab"))
    # 图例固定槽位（中英文字长差异大，按任一语言推算都会在另一语言下重叠）
    leg = [("blue", "生成 / 指令", 700), ("gray", "等待", 820), ("negfill", "人的审查", 930), ("paper", "联调 / 排查", 1050)]
    for i, (k, lab, lx) in enumerate(leg):
        o.append(f'<rect x="{lx}" y="22" width="14" height="14" class="{k}" rx="2"/>')
        o.append(T(lx + 20, 34, f"aft.lg{i}", lab, "m"))
    x = 40
    for i, (w, k, lab) in enumerate(segs):
        cls = {"B": "blue", "G": "gray", "R": "negfill", "P": "paper"}[k]
        o.append(f'<rect x="{x}" y="58" width="{w}" height="46" class="{cls}" rx="2"/>')
        if lab and w >= 70:
            tc = {"B": "m w", "G": "m", "R": "m w", "P": "m"}[k]
            o.append(T(x + w / 2, 86, f"aft.s{i}", lab, tc, "middle"))
        x += w
    o.append('<line x1="40" y1="118" x2="1140" y2="118" class="axis"/>')
    for i, hh in enumerate(["14:00", "15:00", "16:00", "17:00", "18:00"]):
        xx = 40 + i * 275
        o.append(f'<line x1="{xx}" y1="114" x2="{xx}" y2="122" class="axis"/>')
        o.append(T(xx, 142, f"aft.h{i}", hh, "m", "middle"))
    o.append(T(600, 166, "aft.note", "写代码省下的时间，变成了等待与审查", "s", "middle"))
    return diag("why2-fig-afternoon", "1200 175", "".join(o), "aft.cap",
                "FIG. 3 / 一个下午的时间去向（示意，依据 METR 与 DORA 对验证税的描述绘制，非实测比例）")


def svg_premise() -> str:
    """传统 SDLC vs AI 之后：构建坍缩，人速环节成为新瓶颈"""
    o = [_marker("mkP")]
    o.append(T(40, 40, "prm.r1", "传统 SDLC：构建以周计，整条流程按它设计", "m"))
    stages = [("规划", 40, 150, "paper"), ("设计", 200, 170, "paper"), ("构建 · 数周", 380, 400, "ink"),
              ("测试", 790, 180, "paper"), ("部署", 980, 80, "paper"), ("维护", 1070, 90, "paper")]
    for i, (name, x, w, cls) in enumerate(stages):
        o.append(f'<rect x="{x}" y="56" width="{w}" height="60" class="{cls}" rx="2"/>')
        o.append(T(x + w / 2, 92, f"prm.s{i}", name, "lab w" if cls == "ink" else "lab", "middle"))
    o.append(T(40, 196, "prm.r2", "AI 之后：构建坍缩为几小时，其余环节仍是人类速度", "m"))
    stages2 = [("规划", 40, 150, "negbox"), ("设计", 200, 170, "negbox"), (None, 380, 60, "blue"),
               ("测试", 790, 180, "negbox"), ("部署", 980, 80, "negbox"), ("维护", 1070, 90, "negbox")]
    for i, (name, x, w, cls) in enumerate(stages2):
        o.append(f'<rect x="{x}" y="212" width="{w}" height="60" class="{cls}" rx="2"/>')
        if name:
            o.append(T(x + w / 2, 248, f"prm.t{i}", name, "lab", "middle"))
    o.append('<rect x="450" y="212" width="330" height="60" class="dash" rx="2"/>')
    o.append(T(615, 248, "prm.gap", "省下的时间去了哪里？", "s neg", "middle"))
    o.append(T(410, 296, "prm.build", "构建 · 几小时", "m blue-t", "middle"))
    o.append(T(205, 296, "prm.bn1", "新瓶颈", "m neg", "middle"))
    o.append(T(975, 296, "prm.bn2", "新瓶颈", "m neg", "middle"))
    o.append(T(600, 326, "prm.note", "深色框：仍以人类速度运转的环节。构建不再是约束，它周围的人速步骤才是。", "s", "middle"))
    return diag("why2-fig-premise", "1200 340", "".join(o), "prm.cap",
                "FIG. 4 / 前提反转：AI 只压缩了构建，交接、审查、审批与部署原封不动")


def svg_layers() -> str:
    """两层共用工件链与验证契约"""
    o = [_marker("mkL")]
    o.append('<rect x="40" y="30" width="520" height="130" class="box" rx="2"/>')
    o.append(T(60, 62, "lay.d.l.t", "氛围编程 · 人发起，Agent 执行", "lab"))
    o.append(T(60, 88, "lay.d.l.s", "交互会话：Claude Code、DSH 等任一 Harness", "s"))
    chips = [("/fenix-new", 60, 96), ("/fenix-prototype", 164, 130), ("/fenix-ui-debug", 302, 124), ("CLAUDE.md", 434, 104)]
    for i, (c, x, w) in enumerate(chips):
        o.append(f'<rect x="{x}" y="102" width="{w}" height="22" class="chipbox" rx="11"/>')
        o.append(T(x + w / 2, 117, f"lay.d.l.c{i}", c, "m", "middle"))
    o.append(T(60, 150, "lay.d.l.r", "解决 D1 D2 B1 B2 B3 · 解决不了 V1 V2 V3", "m"))
    o.append('<rect x="640" y="30" width="520" height="130" class="box" rx="2"/>')
    o.append(T(660, 62, "lay.d.r.t", "软件工厂 · 全自动推进研发", "lab"))
    o.append(T(660, 88, "lay.d.r.s", "11 态状态机 · implementer / verifier / judge · 门禁与熔断 · 知识蒸馏", "s"))
    # 胶囊宽度取中英两版渲染宽度的较大者（中文约 12px/字，英文等宽约 7.2px/字符），避免英文溢出互相重叠
    chips2 = ["daemon", "独立验证", "零 LLM 门禁", "熔断", "知识真相源"]
    cx = 660
    for i, c in enumerate(chips2):
        en = EN_ALL.get(f"lay.d.r.c{i}", c)
        w = max(12 * len(c), 7.3 * len(en)) + 20
        o.append(f'<rect x="{cx:.0f}" y="102" width="{w:.0f}" height="22" class="chipbox" rx="11"/>')
        o.append(T(round(cx + w / 2), 117, f"lay.d.r.c{i}", c, "m", "middle"))
        cx += w + 6
    o.append(T(660, 150, "lay.d.r.r", "解决 V1 V2 V3 P1", "m"))
    o.append('<path d="M300 160 V233" class="arrow" marker-end="url(#mkL)"/>')
    o.append(T(312, 202, "lay.d.a1", "写入：一句话澄清成 SPEC", "m"))
    o.append('<path d="M900 233 V162" class="arrow" marker-end="url(#mkL)"/>')
    o.append(T(912, 202, "lay.d.a2", "读取并自动推进", "m"))
    o.append('<rect x="40" y="235" width="1120" height="64" class="ink" rx="2"/>')
    o.append(T(600, 262, "lay.d.bar", "两层共用：SPEC 工件链（proposal · design · tasks · 能力规格）", "lab w", "middle"))
    o.append(T(600, 286, "lay.d.bar2", "+ verify.yaml 验证契约 + 知识真相源", "s w", "middle"))
    o.append(T(600, 350, "lay.d.note", "V1、V2、V3 的答案只在软件工厂成立。", "lab", "middle"))
    return diag("why2-fig-layers", "1200 370", "".join(o), "lay.d.cap",
                "FIG. 5 / 两个层级共用同一套事实源：先在氛围编程建立 SPEC，再开 daemon 进入编队")


def svg_chain() -> str:
    """写 / 验 / 裁三权分立 + 打回环 + 禁止弱化"""
    o = [_marker("mkC")]
    o.append(T(40, 20, "chn.t", "三权分立：写、验、裁由独立的 Agent 进行，人类进行推送前的最后确认", "lab"))  # 第 2/3 轮批注：文案改写并累计上移 20
    boxes = [(40, 240, "box", "implementer · 写", "独立 worktree", "按 tasks.md 逐任务实现", "产出：commit + run 结果文件"),
             (340, 240, "box", "verifier · 验", "独立 run，真实运行", "输入只有 SPEC 与场景集", "产出：report.json + 截图"),
             (640, 240, "box", "planner-judge · 裁", "只读报告，不复现", "归因四选一，必附证据", "产出：verified 或 bug-found"),
             (940, 220, "ink", "/fenix-approve · 人", "审阅差异后推送", "可配置为自动，缺省人工", "唯一缺省人工门")]
    for i, (x, w, cls, tz, s1, s2, mz) in enumerate(boxes):
        o.append(f'<rect x="{x}" y="80" width="{w}" height="100" class="{cls}" rx="2"/>')
        wcls = " w" if cls == "ink" else ""
        o.append(T(x + 20, 106, f"chn.b{i+1}.t", tz, "lab" + wcls))
        o.append(T(x + 20, 128, f"chn.b{i+1}.s", s1, "s" + wcls))
        o.append(T(x + 20, 146, f"chn.b{i+1}.s2", s2, "s" + wcls))
        o.append(T(x + 20, 166, f"chn.b{i+1}.m", mz, "m" + wcls))
    for (x1, x2, lk, lz, red) in [(280, 340, "chn.a1", "结果不传递", True), (580, 640, "chn.a2", "报告 + 证据", False), (880, 940, "chn.a3", "verified", False)]:
        o.append(f'<line x1="{x1}" y1="130" x2="{x2 - 2}" y2="130" class="arrow" marker-end="url(#mkC)"/>')
        o.append(T((x1 + x2) / 2, 64, lk, lz, "m neg" if red else "m", "middle"))
    o.append('<path d="M760 180 V224 H160 V186" class="arrow" marker-end="url(#mkC)"/>')
    o.append(T(460, 262, "chn.back", "bug-found → fix 分支原地修复 → 重新验证", "m", "middle"))
    o.append(T(460, 292, "chn.lock", "修复时不许删除断言 · 移除场景必带理由 · 同一缺陷连续 3 轮即停转人工", "s neg", "middle"))
    return diag("why2-fig-chain", "1200 310", "".join(o), "chn.cap",
                "FIG. 6 / 验证链：写、验、裁三权分立，打回环有上限，检查本身不可被弱化", cls="stick")


def svg_dots() -> str:
    """氛围编程 / 软件工厂 15 点覆盖图"""
    o = []
    fill = {"full": "green", "part": "part", "none": "redf", "na": "na"}
    cnt = {0: {"full": 0, "part": 0, "none": 0, "na": 0}, 1: {"full": 0, "part": 0, "none": 0, "na": 0}}
    labels = ["dot.c0", "dot.c1"]
    for i, (pid, ag, fl, _m, _s) in enumerate(ANSWER_MAP):
        cx = 214 + i * 56
        o.append(T(cx, 26, f"dot.h{i}", pid, "m", "middle"))
        for r, kind in enumerate([ag, fl]):
            cnt[r][kind] += 1
            cy = 54 if r == 0 else 104
            o.append(f'<circle cx="{cx}" cy="{cy}" r="14" class="{fill[kind]}"/>')
            if kind == "part":
                o.append(f'<circle cx="{cx}" cy="{cy}" r="3" class="inkdot"/>')
            if kind == "na":
                o.append(f'<line x1="{cx - 6}" y1="{cy}" x2="{cx + 6}" y2="{cy}" class="axis"/>')
    o.append(T(40, 60, "dot.r0", "氛围编程", "lab"))
    o.append(T(40, 110, "dot.r1", "软件工厂", "lab"))
    c0, c1 = cnt[0], cnt[1]
    o.append(T(1030, 60, labels[0], f"完整 {c0['full']} · 部分 {c0['part']} · 未覆盖 {c0['none']} · 不适用 {c0['na']}", "m"))
    o.append(T(1030, 110, labels[1], f"完整 {c1['full']} · 部分 {c1['part']} · 未覆盖 {c1['none']} · 不适用 {c1['na']}", "m"))
    return diag("why2-fig-dots", "1400 130", "".join(o), "dot.cap",
                "FIG. 7 / 十五个问题在两个层级上的覆盖：氛围编程 0 完整，软件工厂 8 完整、7 部分")

# ------------------------------------------------------------ 区块生成
def shead(eyebrow_key: str, eyebrow: str, title_key: str, title_zh: str, title_en: str | None,
          lede_key: str | None = None, lede_zh: str | None = None, lede_en: str | None = None) -> str:
    out = ['<div class="shead rv">']
    out.append(f'<div class="lbl" data-i18n="{eyebrow_key}">{eyebrow}</div>')
    ZH[eyebrow_key] = eyebrow; EN[eyebrow_key] = eyebrow
    out.append('<div>')
    out.append(t(title_key, title_zh, title_en, tag="h2", cls="stmt"))
    if lede_key:
        out.append(t(lede_key, lede_zh, lede_en, tag="p", cls="lead", htm=True))
    out.append('</div></div>')
    return "".join(out)


def sec_hero() -> str:
    return t("hero.lede",
             "传统研发流程的每一道控制，需求文档、估算、评审、签核，都是以「由最聪明的人来设计和编程」所带来的昂贵成本为假设前提。AI 把编码的成本压到接近于零，传统研发流程的前提便发生了根本性动摇：瓶颈移到仍以人类速度运转的环节，理解与验证跟不上代码生成，角色与度量停留在旧流程上。Fenix 把软件开发编排成一个有事实源、有独立验证、有确定性门禁的循环，混乱不再跟随代码生成而累积。这是 Fenix 对抗软件熵增的方式。",
             "Every control in the traditional SDLC, the PRD, the estimation ritual, the review, the sign-off, was designed for a world where code was expensive, written by people and understood by people. AI pushed the cost of writing code to near zero and inverted the premise: the bottleneck moved to the steps that still run at human speed, comprehension and verification cannot keep up with generation, and roles and metrics stayed in the old world. Fenix orchestrates software development as a loop with a source of truth, independent verification and deterministic gates, so chaos no longer accumulates at the speed of generation. That is how Fenix fights software entropy.",
             tag="p", cls="lead")


def sec_experiment() -> str:
    out = ['<section class="sec clip" data-proto-id="why2-experiment">', '<div class="wrap">']
    out.append(shead("exp.eyebrow", "A TRUE STORY", "exp.title", "先看一个真实的故事", "First, a true story"))
    out.append('<div class="split rv">')
    # 左栏：巴西工程师的案例（第 1 轮批注：换回原 why.html 的例子）
    out.append('<div class="body">')
    out.append(t("exp.p1", "2025 年，一位巴西工程师做了一个实验：把开发完全交给 AI 代理。一个月里他写下约 40 万行代码、发布 150 个功能，前两周势如破竹，这是 AI 编码最迷人的样子。",
                 "In 2025 a Brazilian engineer ran an experiment: hand development entirely to AI agents. In one month he produced about 400,000 lines of code and shipped 150 features. The first weeks felt unstoppable, AI coding at its most seductive.", tag="p"))
    out.append(t("exp.p2", "随后崩塌开始了：每个新功能平均破坏三个旧功能，修复速度再也追不上破坏速度，几小时的活变成几天。他最终公开承认项目失控，并把这段经历写成了广为流传的复盘。",
                 "Then the collapse began: every new feature broke three old ones on average. Fixes could never catch up with breakage; hours of work turned into days. He eventually admitted the project was out of control and published a now-famous post-mortem.", tag="p"))
    out.append('<div class="more-row rv">' + f'<a class="more" href="{URLS["devto"]}" target="_blank" rel="noopener">'
               + t("exp.link", "阅读完整复盘", "Read the full post-mortem", tag="span") + '</a></div>')
    out.append('</div>')
    # 右栏：METR 落差图 + 实验设置（第 1 轮批注：右侧截图换成 why2-fig-metr）
    out.append('<div>')
    out.append(svg_metr())
    out.append('</div></div>')
    out.append(t("exp.p3", "这不是孤例。METR 做了一项随机对照实验，行业级遥测数据也指向同一个方向：",
                 "This is not an outlier. METR ran a randomized controlled trial, and industry-scale telemetry points the same way:", tag="p", cls="lead rv", style="margin-top:1.4rem"))
    out.append('<div class="statgrid rv mt" data-proto-id="why2-stats">')
    for i, (v, k, src_label, src_key) in enumerate([
        ("−7.2%", "交付稳定性，AI 采用率每提升 25%", "DORA 2024 · 39,000+ 受访者", "dora24"),
        ('32.7% <span class="vs"> vs </span> 84.5%', "30 天内合并率，AI 辅助 PR 对无 AI", "LinearB 2026 · 810 万 PR", "linearb"),
        ("4.6×", "AI 辅助 PR 等待首次审查的倍数，纯 Agent PR 为 5.3×", "LinearB 2026", "linearb"),
        ("+76.3%", "未审查合并的增幅", "Faros AI Speed Trap · 2026", "faros26")], 1):
        out.append(f'<div>{t(f"exp.d{i}.v", v, tag="span", cls="num", htm=True)}{t(f"exp.d{i}.k", k, tag="span", cls="cap")}'
                   f'<span class="src" data-i18n-html="exp.d{i}.src">{L(src_label, src_key)}</span></div>')
        ZH[f"exp.d{i}.src"], EN[f"exp.d{i}.src"] = L(src_label, src_key), L(STAT_SRC_EN[i - 1], src_key)
    out.append('</div>')
    out.append('</div></section>')
    return "".join(out)


def sec_premise() -> str:
    out = ['<section class="sec tint clip" data-proto-id="why2-premise">', '<div class="wrap">']
    out.append(shead("prem.eyebrow", "THE INVERTED PREMISE", "prem.title", "传统的开发流程，是按「写代码是最耗时、最昂贵的环节」而设计的", "The traditional process was designed around one assumption: writing code is the slowest, most expensive step",
                     "prem.lede", "传统 SDLC 的重型流程不是为了官僚。PRD、估算仪式、安全评审，都是为了在数周、数月的开发期间强制对齐；逐行审查在人写代码时有意义。它们共同建立在一个前提上：写代码是最耗时、最昂贵的环节。"))
    out.append(svg_afternoon())  # 第 13 轮批注：时间轴图移到前提区过渡句上方
    out.append(t("prem.body", "当构建从几周坍缩到几小时，新的问题开始显现，但根因不在 AI，在于流程还在按另一个时代运转。", "When build collapses from weeks to hours, new problems surface. The root cause is not AI; the process still runs for another era.", tag="p", cls="lead", style="margin-top:1.4rem"))
    out.append('<div class="grid-cells rv grid-3 white gap-top" data-proto-id="why2-premise-grid">')
    cards = [("瓶颈移到构建两侧。", "规划、审查、测试、部署，仍以人类速度运转。构建不再是约束，它周围的人类速度步骤才是。", "hex"),
             ("控制与现实脱节。", "逐行审查跟不上 Agent 写出的 diff。要么排队，要么放行。", "dots"),
             ("治理成本上升。", "例外事项仍要经过每周或每月开一次的委员会，而构建只要几小时。", "circuit")]
    for i, (tt, dd, deco) in enumerate(cards, 1):
        out.append(f'<div class="cell"><span class="deco" data-deco="{deco}"></span><div class="k"><span class="kn">0{i}</span></div>'
                   f'{t(f"prem.c{i}.t", tt, tag="h3", htm=True)}{t(f"prem.c{i}.d", dd, tag="p")}</div>')
    out.append('</div>')
    out.append(svg_premise())
    out.append(t("prem.src", f"归纳自 {L('Anthropic《The AI-native SDLC playbook》', 'anth')}，2026-08。", tag="p", cls="agents-note right rv", htm=True))
    out.append('</div></section>')
    return "".join(out)


def sec_paths() -> str:
    out = ['<section class="sec" data-proto-id="why2-paths">', '<div class="wrap">']
    out.append(shead("path.eyebrow", "THREE PATHS", "path.title", "研发流程的前提假设变化后，风险沿三条路径蔓延", "Once the process assumptions change, risk spreads along three paths",
                     "path.lede", "任何由「代码变便宜」引起的问题，必然落在三个基质之一：时间、认知、组织。否则它既不拖慢交付，不压垮理解，也不与制度冲突，那它就不是问题。这条判据，就是下面十五个问题完备性的来源。"))
    out.append('<div class="grid-cells rv grid-3" data-proto-id="why2-paths-grid">')
    paths = [
        ("A", "瓶颈迁移", "时间", "整条价值流的吞吐等于最慢环节。构建坍缩后，读、判、批、开会、交接这些人类速度的环节成为新约束。", ["等待刺眼", "交接排队", "委员会周会", "审查队列"], "waves"),
        ("B", "理解赤字", "认知", "生成速度远超理解与验证速度。局部正确的输出，人无法充分审，Agent 自己也无法充分验。", ["验证税", "意图漂移", "熵增", "修一个坏三个"], "rings"),
        ("C", "制度滞后", "组织", "工件、角色、治理、度量仍按人类速度的输出设计，个人提效到不了组织。", ["效率隐藏", "虚荣指标", "角色未重定义", "治理门失配"], "grid"),
    ]
    for i, (k, name, sub, mech, signs, deco) in enumerate(paths, 1):
        out.append(f'<div class="cell"><span class="deco" data-deco="{deco}"></span><div class="k"><span class="kn">{k}</span></div>'
                   f'{t(f"path.{k}.t", f"{name} · {sub}", tag="h3")}{t(f"path.{k}.d", mech, tag="p")}<div class="chips">')
        for j, s in enumerate(signs):
            out.append(t(f"path.{k}.s{j}", s, tag="span", cls="chip"))
        out.append('</div></div>')
    out.append('</div></div></section>')
    return "".join(out)


def sec_problems() -> str:
    out = ['<section class="sec top-line" data-proto-id="why2-problems">', '<div class="wrap">']
    out.append(shead("prob.eyebrow", "FIFTEEN SCENARIOS", "prob.title", "AI 编码成熟度的自检卡片", "Self-check cards for AI coding maturity",
                     "prob.lede", "每张卡片四件事：场景、传统假设如何被打破、一条证据、一条自检信号。如果你的团队对多数自检答「是」，你看到的不是工具问题，是流程与工具的错位。"))
    # filters
    out.append('<div class="flt rv" data-proto-id="why2-filters" role="group" aria-label="筛选">')
    out.append(f'<button type="button" class="fbtn on" data-f="all">{t("flt.all", "全部")}<span class="fcount" data-n="all"></span></button>')
    for k, name in [("A", "路径 A 瓶颈迁移"), ("B", "路径 B 理解赤字"), ("C", "路径 C 制度滞后")]:
        out.append(f'<button type="button" class="fbtn" data-f="{k}">{t(f"flt.{k}", name)}<span class="fcount" data-n="{k}"></span></button>')
    out.append('</div>')
    by_group: dict[str, list] = {}
    for p in PROBLEMS:
        by_group.setdefault(p[1], []).append(p)
    for gid, num, gname, gen in GROUPS:
        ZH[f"grp.{gid}.n"] = gname; EN[f"grp.{gid}.n"] = gname
        out.append(f'<div class="grp rv"><span class="gk">{num}</span><h3 data-i18n="grp.{gid}.n">{gname}</h3><span class="gn">{esc(gen)}</span></div>')
        out.append('<div class="pgrid rv">')
        for (pid, _g, name, path, layer, lkey, s, b, e, q) in by_group[gid]:
            paths = " ".join(f"path-{x.strip()}" for x in path.split("+"))
            out.append(f'<article class="pcard" id="prob-{pid}" data-proto-id="why2-prob-{pid}" data-path="{paths}" data-layer="{lkey}">')
            out.append('<div class="ph">')
            out.append(f'<span class="pid">{pid}</span>')
            out.append(t(f"prob.{pid}.t", name, tag="span", cls="pname"))
            ZH[f"prob.{pid}.path"], EN[f"prob.{pid}.path"] = f"路径 {path}", f"Path {path}"
            ZH[f"prob.{pid}.layer"], EN[f"prob.{pid}.layer"] = layer, LAYER_EN[layer]
            out.append(f'<span class="pm"><span class="pl" data-i18n="prob.{pid}.path">路径 {path}</span>'
                       f'<span class="pl" data-i18n="prob.{pid}.layer">{esc(layer)}</span></span>')
            out.append('</div>')
            # 字典存完整 HTML（含标签），EN 切回 ZH 不丢「场景 / 打破 / 证据」标签
            for suf, body, lab in (("s", s, "场景"), ("b", b, "变化"), ("e", e[0], "证据")):
                ZH[f"prob.{pid}.{suf}"] = f"<b>{lab}</b>{esc(body)}"
            out.append('<div class="pw">')
            out.append(f'<p data-i18n-html="prob.{pid}.s"><b>场景</b>{esc(s)}</p>')
            out.append(f'<p data-i18n-html="prob.{pid}.b"><b>变化</b>{esc(b)}</p>')
            out.append(f'<p data-i18n-html="prob.{pid}.e"><b>证据</b>{esc(e[0])}</p>')
            out.append('</div>')
            # 第 8 轮批注：出处不进括号，放卡片右下角（自检问题与虚线上方）；中英各一套链接文字
            src_zh = " · ".join(L(l, k) for l, k in e[1])
            src_en = " · ".join(L(SRC_EN[k], k) for l, k in e[1])
            out.append(f'<p class="src" data-i18n-html="prob.{pid}.src">{src_zh}</p>')
            ZH[f"prob.{pid}.src"], EN[f"prob.{pid}.src"] = src_zh, src_en
            out.append(f'<p class="pq">{IC_HELP}<span data-i18n="prob.{pid}.q">{esc(q)}</span></p>')
            ZH[f"prob.{pid}.q"] = q
            out.append('</article>')
        out.append('</div>')
    out.append('<div class="ans-row rv">' + t("prob.answer", "Fenix 能够解决上述哪些问题？", "Which of these problems can Fenix solve?",
             tag="button", cls="ans-toggle", type="button", aria_expanded="false", aria_controls="why2-answer",
             data_proto_id="why2-answer-toggle") + '</div>')
    out.append('</div></section>')
    return "".join(out)


def sec_layers() -> str:
    out = ['<section class="sec tint clip" data-proto-id="why2-layers">', '<div class="wrap">']
    out.append(shead("lay.eyebrow", "TWO LAYERS", "lay.title", "同样的问题，在两个层级上答案不同", "The same problem has different answers on two layers",
                     "lay.lede", "AI 编码有两种形态。一种是氛围编程，人类发起、Agent 执行，在 Claude Code、DSH 等 Harness 的交互会话里完成。一种是软件工厂，由 daemon 常驻，按状态机自动派发多类 Agent，验证、裁决、修复，无人值守。问题在两层上都会出现，解决方案取决于你的选择。", "AI coding takes two forms. One is human-initiated and agent-executed, completed in an interactive session of a harness such as Claude Code or DSH. The other is the software factory: a resident daemon dispatches multiple agent types along a state machine, verifying, judging and repairing with no one on watch. Problems appear on both layers; the solution depends on which one you choose."))
    out.append('<div class="grid-cells rv grid-2 white" data-proto-id="why2-layers-grid">')
    # 氛围编程
    out.append('<div class="cell"><div class="k"><span class="kn">01</span></div>')
    out.append(t("lay.agent.t", "氛围编程 · 人发起，Agent 执行", tag="h3"))
    out.append(t("lay.agent.d", "Fenix 在这一层给你的是事实源入口。/fenix-new 把一句话澄清成 SPEC；/fenix-prototype 让原型成为有约束力的 UI 真相源；/fenix-ui-debug 把线上页面的批注直接变成需求；CLAUDE.md 与知识真相源让每个会话读到同一份约定。", tag="p", htm=True))
    out.append(t("lay.agent.y", "这一层能解决定义段与知识段的问题：", tag="p"))
    out.append('<div class="ids">' + " ".join(f'<a class="mxid" href="#prob-{i}" data-goto="{i}">{i}</a>' for i in ["D1", "D2", "B1", "B2", "B3"]) + '</div>')
    out.append(t("lay.agent.n", "这一层解决不了验证段的三个问题：单会话里 Agent 自己检查自己，就是 V3 本身；没有人替你付验证税，也没有门禁拦住被绕过的审查。", tag="p"))
    out.append('<div class="ids">' + " ".join(f'<a class="mxid no" href="#prob-{i}" data-goto="{i}">{i}</a>' for i in ["V1", "V2", "V3"]) + '</div>')
    out.append('</div>')
    # 软件工厂
    out.append('<div class="cell"><div class="k"><span class="kn">02</span></div>')
    out.append(t("lay.fleet.t", "软件工厂 · 全自动推进研发", tag="h3"))
    out.append(t("lay.fleet.d", "Fenix 在这一层把验证从人身上转移走。独立 verifier 拿不到实现者的结果文件，必须在真实运行环境里逐场景取证；场景执行与门禁零 LLM，只读数据结构；同一缺陷连续 3 轮失败自动停下转人工；修复时不许删除断言。人只审 SPEC 与最终批准。", tag="p"))
    out.append(t("lay.fleet.y", "V1、V2、V3 的答案只在软件工厂成立。这是为什么需要 Fenix 的主要理由。", tag="p"))
    out.append('<div class="ids">' + " ".join(f'<a class="mxid" href="#prob-{i}" data-goto="{i}">{i}</a>' for i in ["V1", "V2", "V3", "P1"]) + '</div>')
    out.append('</div></div>')
    out.append(svg_layers())
    out.append('</div></section>')
    return "".join(out)


def sec_mechs() -> str:
    out = ['<section class="sec" data-proto-id="why2-mechs">', '<div class="wrap">']
    out.append(shead("mech.eyebrow", "SIX GROUPS", "mech.title", "软件工厂不是依靠强大的模型和精细的提示词技巧，是可被机器执行的流程与约束", "The software factory relies not on powerful models or finely tuned prompts, but on processes and constraints a machine can execute",
                     "mech.lede", "六组机制对应上面的十五个问题编号。带编号的规则都是框架的默认行为，可以在帮助文档里逐条核对。"))
    out.append(svg_chain())  # 第 1 轮批注 why2-fig-chain：放到 01–06 卡片上方
    out.append('<div class="grid-cells rv grid-3" data-proto-id="why2-mechs-grid">')
    for i, (num, title, refs, bullets) in enumerate(MECHS, 1):
        out.append(f'<div class="cell"><div class="k"><span class="kn">{num}</span></div>')
        out.append(t(f"mech.{i}.t", title, tag="h3"))
        out.append('<div class="mref">' + " ".join(f'<a class="mxid" href="#prob-{r}" data-goto="{r}">{r}</a>' for r in refs) + '</div>')
        out.append('<ul class="mlist">')
        for j, b in enumerate(bullets):
            out.append(t(f"mech.{i}.b{j}", b, tag="li", htm=True))
        out.append('</ul></div>')
    out.append('</div>')
    out.append('</div></section>')
    return "".join(out)


def st(kind: str, label: str, key: str | None = None) -> str:
    icon = {"full": IC_FULL, "part": IC_PART, "none": IC_NONE, "na": IC_NA}[kind]
    cls = {"full": "st-full", "part": "st-part", "none": "st-none", "na": "st-na"}[kind]
    attr = f' data-i18n="{key}"' if key else ""
    return f'<span class="st {cls}" title="{label}">{icon}<span{attr}>{label}</span></span>'


def sec_answer_map() -> str:
    out = ['<section class="sec tint clip" id="why2-answer" data-proto-id="why2-map" hidden>', '<div class="wrap">']
    out.append(shead("map.eyebrow", "THE ANSWER MAP", "map.title", "十五个问题，Fenix 解决了其中哪些", "Fifteen problems: how far Fenix covers them",
                     "map.lede", "没有一个框架能声称解决全部十五个问题。这张表按氛围编程与软件工厂分别标注：完整、部分、未覆盖，右侧一列写明还缺什么。"))
    ZH.update({"map.h1": "问题", "map.h2": "氛围编程", "map.h3": "软件工厂", "map.h4": "主机制", "map.h5": "缺口说明"})
    EN.update({"map.h1": "Problem", "map.h2": "Vibe coding", "map.h3": "Software factory", "map.h4": "Main mechanisms", "map.h5": "Gaps"})
    out.append(svg_dots())
    out.append('<div class="amapscroll rv" data-proto-id="why2-map-table"><div class="amap" role="table">')
    for k in ["h1", "h2", "h3", "h4", "h5"]:
        out.append(f'<div class="hd" role="columnheader" data-i18n="map.{k}">{ZH["map." + k]}</div>')
    lbl = {"full": "完整", "part": "部分", "none": "未覆盖", "na": "不适用"}
    ZH.update({"map.lg.full": "完整覆盖", "map.lg.part": "部分覆盖", "map.lg.none": "未覆盖", "map.lg.na": "不适用",
               "map.st.full": "完整", "map.st.part": "部分", "map.st.none": "未覆盖", "map.st.na": "不适用"})
    for (pid, ag, fl, mech, status) in ANSWER_MAP:
        out.append(f'<div class="p" role="cell"><a class="mxid" href="#prob-{pid}" data-goto="{pid}">{pid}</a><span data-i18n="prob.{pid}.t">{esc(PROB_NAME[pid])}</span></div>')
        out.append(f'<div class="ag" role="cell">{st(ag, lbl[ag], f"map.st.{ag}")}</div>')
        out.append(f'<div class="fl" role="cell">{st(fl, lbl[fl], f"map.st.{fl}")}</div>')
        out.append(f'<div class="m" role="cell" data-i18n="map.{pid}.mech">{esc(mech)}</div>')
        ZH[f"map.{pid}.mech"], ZH[f"map.{pid}.gap"] = mech, (status or "无")
        status_html = esc(status) if status else '<span class="mxnone">无</span>'
        out.append(f'<div class="s" role="cell" data-i18n="map.{pid}.gap">{status_html}</div>')
    out.append('</div></div>')
    out.append('<div class="legend rv">')
    out.append(f'{st("full", "完整覆盖", "map.lg.full")}{st("part", "部分覆盖", "map.lg.part")}{st("none", "未覆盖", "map.lg.none")}{st("na", "不适用", "map.lg.na")}')
    out.append('</div>')
    out.append('</div></section>')
    return "".join(out)


def sec_loop(larrow_svg: str, loopback_svg: str) -> str:
    nodes = [("需求", "/fenix-new"), ("SPEC", "proposal → tasks"), ("方案评审", "single-pass review"), ("实现", "isolated worktree"),
             ("独立验证", "real run · zero-LLM gates"), ("完成", "done"), ("审批推送", "human gate")]
    out = ['<section class="sec dark" data-proto-id="why2-loop">', '<div class="orgbg" id="org2" aria-hidden="true"></div>', '<div class="wrap">']
    out.append('<div class="shead rv"><div class="lbl" data-i18n="loop.eyebrow">THE LOOP</div><div>')
    out.append(t("loop.title", "一个 SPEC 的受控一生", "The controlled life of a SPEC", tag="h2", cls="stmt"))
    out.append(t("loop.lede", "每一次转移都必须符合 11 态状态机的合法转移表。「产品出现问题」被建模为正常研发路径：验证不过就打回修复，修复族谱有深度与宽度上限，漂移不会跨圈累积。", tag="p", cls="lead"))
    out.append('</div></div>')
    out.append('<div class="loopflow rv" data-proto-id="why2-loop-flow">')
    for i, (tt, dd) in enumerate(nodes, 1):
        if i > 1:
            out.append(f'<div class="larrow">{larrow_svg}</div>')
        out.append(f'<div class="lnode"><div class="n">0{i}</div>{t(f"loop.n{i}.t", tt, tag="h4")}{t(f"loop.n{i}.d", dd, tag="p")}</div>')
    out.append('</div>')
    out.append(f'<p class="loopback rv" data-proto-id="why2-loop-back">{loopback_svg}<span data-i18n="loop.back">验证不过 → 打回修复</span></p>')
    ZH["loop.back"] = "验证不过 → 打回修复（同一缺陷 3 轮即停）"; EN["loop.back"] = "Verification fails → bounce back and fix (stops after 3 rounds on the same defect)"
    out.append(t("loop.fix", "两处口径说明：独立验证的「零 LLM」指场景执行与门禁，出题与归因仍由 LLM 完成；实现合并回主树后进入验证，未经审批不会推送远端。", tag="p", cls="loopfix rv"))
    out.append('</div></section>')
    return "".join(out)


def sec_cmp() -> str:
    out = ['<section class="sec" data-proto-id="why2-cmp">', '<div class="wrap">']
    out.append(shead("cmp.eyebrow", "COMPARISON", "cmp.title", "与「人工 Prompt 开发流」的差别", "Versus a manual prompt workflow",
                     "cmp.lede", "同样的模型，不同的工作组织方式。"))
    ZH.update({"cmp.h1": "维度", "cmp.h2": "人工 Prompt 开发流", "cmp.h3": "Fenix 闭环"})
    EN.update({"cmp.h1": "Dimension", "cmp.h2": "Manual prompt workflow", "cmp.h3": "Fenix loop"})
    out.append('<div class="cmptable rv" data-proto-id="why2-cmp-table">')
    out.append('<div class="cmprow cmphead">' + ''.join(f'<div data-i18n="cmp.h{k}">{ZH[f"cmp.h{k}"]}</div>' for k in (1, 2, 3)) + '</div>')
    for i, (k, a, b) in enumerate(CMP_ROWS, 1):
        out.append(f'<div class="cmprow"><div class="k" data-i18n="cmp.r{i}.k">{esc(k)}</div><div class="a" data-i18n="cmp.r{i}.a">{esc(a)}</div><div class="b" data-i18n="cmp.r{i}.b">{esc(b)}</div></div>')
        ZH[f"cmp.r{i}.k"] = k; ZH[f"cmp.r{i}.a"] = a; ZH[f"cmp.r{i}.b"] = b
    out.append('</div></div></section>')
    return "".join(out)


def sec_cta() -> str:
    out = ['<section class="sec dark" data-proto-id="why2-cta">', '<div class="wrap">']
    out.append(t("cta.t", "把你的下一个需求或设计意图交给循环", "Hand your next requirement or design intent to the loop", tag="h2", cls="stmt", style="color:#fff"))
    out.append(t("cta.d", "快速安装 Fenix，从 /fenix-new 开始你的第一个 SPEC。体验 AI-Native 的研发流程。", "Without the daemon you can still start with /fenix-new: your first sentence becomes your first SPEC. Install the daemon in five minutes, and verification and gates move off your shoulders.", tag="p", cls="lead", style="color:var(--color-dark-muted)"))
    out.append('<div class="cta-final rv">')
    out.append(t("cta.b1", "快速开始", "Get started", tag="a", cls="btn big", href="index.html#quickstart"))
    out.append(t("cta.b2", "阅读文档", "Read the docs", tag="a", cls="btn big ghost", href="docs.html"))
    out.append('</div></div></section>')
    return "".join(out)


# ------------------------------------------------------------ 额外样式与脚本
EXTRA_CSS = """
/* ===== why2 专属组件（语义 token 对齐现有体系；不改动既有规则） ===== */
/* ===== 示意图（内联 SVG） ===== */
.diag{margin:1.6rem 0 .6rem;border:1px solid var(--color-line);background:#fff;padding:1.15rem 1.25rem .85rem;overflow-x:auto}
.diag svg{display:block;width:100%;height:auto;min-width:640px}
.diagcap{margin-top:.8rem;display:flex;justify-content:space-between;gap:1rem;font-family:var(--font-mono);font-size:.6875rem;letter-spacing:.08em;text-transform:uppercase;color:var(--color-muted-ink-2)}
.diag text{font-family:var(--font-sans);font-size:14px;fill:var(--color-ink)}
.diag text.lab{font-size:17px;font-weight:600;fill:var(--color-ink)}
.diag text.val{font-size:15px}  /* 第 7 轮批注：百分比数值小一号 */
.diag text.s{font-size:13px;fill:var(--color-muted-ink)}
.diag text.m{font-family:var(--font-mono);font-size:12px;letter-spacing:.04em;fill:var(--color-muted-ink)}
.diag text.w{fill:#fff}
.diag{--neg:#3f4a5a;--neg-soft:#8a94a3}
.diag text.neg{fill:var(--neg)}
.diag .negf{fill:var(--neg)}
.diag .negfill{fill:var(--neg)}
.diag .negbox{fill:#fff;stroke:var(--neg);stroke-width:1.5}
.diag text.blue-t{fill:var(--color-blue)}
.diag .box{fill:#fff;stroke:var(--color-line-2);stroke-width:1}
.diag .ink{fill:var(--color-ink)}
.diag .blue{fill:var(--color-blue)}
.diag .blue.soft{opacity:.55}
.diag .paper{fill:var(--color-paper);stroke:var(--color-line-2)}
.diag .gray{fill:var(--color-paper-2);stroke:var(--color-line-2)}
.diag .redf{fill:var(--color-signal)}
.diag .green{fill:var(--color-verified)}
.diag .part{fill:var(--color-line-2)}
.diag .na{fill:#fff;stroke:var(--color-line-2)}
.diag .inkdot{fill:var(--color-ink)}
.diag .dash{fill:none;stroke:var(--color-line-2);stroke-dasharray:5 4}
.diag .axis{stroke:var(--color-line-2);stroke-width:1}
.diag .gap{stroke:var(--neg-soft);stroke-width:1}
.diag .arrow{stroke:var(--color-ink);stroke-width:1.4;fill:none}
.diag .chipbox{fill:var(--color-paper);stroke:var(--color-line-2)}
.split .diag{margin-top:1.1rem}
.diag.plain{border:0;padding:0;margin-top:calc(1.1rem - 25px)}
.grid-cells.white,.grid-cells.white .cell{background:#fff}
.grid-cells.gap-top{margin-top:1.6rem}  /* 第 9 轮批注：与上方文字拉开间距 */  /* 第 7 轮批注：前提区三卡底色改白 */
.grid-cells + .diag{margin-top:-1px}  /* 第 6 轮批注（纠正第 5 轮误读）：卡片下边缘与图上边缘贴到一起，边框重叠成一线 */  /* 第 4 轮批注：METR 图去边框、上移 25px */

.sec.dark .lbl{color:var(--color-dark-blue)}
.sec.dark .lead{color:var(--color-dark-muted)}
.punch{margin-top:1.4rem;padding:1.15rem 1.35rem;border-left:3px solid var(--color-ink);background:var(--color-paper);font-size:clamp(1.04rem,1.35vw,1.22rem);line-height:1.55;color:var(--color-ink-2)}
.punch strong{color:var(--color-ink)}
.amapscroll{overflow-x:auto;border-top:1px solid var(--color-line);border-left:1px solid var(--color-line);background:#fff}
.mxid{display:inline-flex;align-items:center;justify-content:center;min-width:2.55rem;padding:.2rem .5rem;border:1px solid var(--color-ink);border-radius:var(--radius);font-family:var(--font-mono);font-size:.75rem;font-weight:500;color:var(--color-ink);background:#fff;text-decoration:none;line-height:1.3;transition:background .15s,color .15s}
.mxid:hover{background:var(--color-ink);color:#fff}
.mxid.no{border-style:dashed;color:var(--color-muted-ink)}
.mxnone{font-family:var(--font-mono);font-size:.75rem;color:var(--color-muted-ink-2)}
.flt{display:flex;flex-wrap:wrap;gap:.45rem;margin:1.7rem 0 1.4rem}
.fbtn{border:1px solid var(--color-line-2);background:#fff;border-radius:999px;padding:.34rem .85rem;font-family:var(--font-mono);font-size:.75rem;letter-spacing:.02em;color:var(--color-ink-2);cursor:pointer;display:inline-flex;align-items:center;gap:.4rem;transition:background .15s,color .15s,border-color .15s}
.fbtn:hover{border-color:var(--color-ink)}
.fbtn.on{background:var(--color-ink);color:#fff;border-color:var(--color-ink)}
.fcount{font-size:.6875rem;opacity:.7}
.grp{display:flex;align-items:baseline;gap:.8rem;margin:2.3rem 0 .45rem}  /* 第 12 轮批注：去掉标题下分隔线 */
.grp:first-of-type{margin-top:0}
.grp .gk{font-family:var(--font-mono);font-size:.75rem;letter-spacing:.12em;color:var(--color-blue)}
.grp h3{font-size:1.05rem;font-weight:600;margin:0;letter-spacing:-.01em}
.grp .gn{font-family:var(--font-mono);font-size:.6875rem;color:var(--color-muted-ink-2);margin-left:auto}
.pgrid{display:flex;flex-wrap:wrap;margin-left:1px}
.pcard{flex:1 1 300px;min-width:min(100%,300px);background:#fff;border:1px solid var(--color-line);margin:-1px 0 0 -1px;padding:1.25rem 1.3rem 1.15rem;display:flex;flex-direction:column;gap:.55rem;transition:box-shadow .25s}

.pcard.hit{box-shadow:inset 0 0 0 2px var(--color-blue)}
.pcard.hide{display:none}
.ph{display:flex;align-items:center;gap:.6rem;flex-wrap:wrap;margin-bottom:.15rem}
.pid{font-family:var(--font-mono);font-size:.6875rem;letter-spacing:.08em;border:1px solid var(--color-ink);border-radius:var(--radius);padding:.14rem .45rem;color:var(--color-ink);line-height:1.3}
.pname{font-weight:600;font-size:1.05rem;letter-spacing:-.01em}
.pm{margin-left:auto;display:flex;gap:.45rem;flex-wrap:wrap}
.pl{font-family:var(--font-mono);font-size:.6875rem;letter-spacing:.02em;color:var(--color-muted-ink-2);white-space:nowrap}
.pcard p{font-size:.9rem;line-height:1.62;color:var(--color-muted-ink);margin:0}
.pcard p b{color:var(--color-ink);font-weight:500;margin-right:.35rem}
.pcard .src{margin:0;text-align:right;font-family:var(--font-mono);font-size:.75rem;letter-spacing:.02em;color:var(--color-muted-ink-2)}
.sec.top-line{border-top:1px solid var(--color-line)}
.ans-row{display:flex;justify-content:flex-end;margin-top:1.6rem}
.more-row{display:flex;justify-content:flex-end;margin-top:1.3rem}  /* 第 6 轮批注：复盘链接留在左栏原位置，靠右、上方空一行 */
.diag.stick{margin-bottom:-1px}  /* 第 6 轮批注：图下边缘与下方 6 张卡上边缘贴到一起 */
.ans-toggle{background:none;border:0;padding:0;margin:0;font-family:var(--font-mono);font-size:.75rem;letter-spacing:normal;text-transform:uppercase;color:var(--color-muted-ink-2);text-decoration:none;cursor:pointer;transition:color .15s}  /* 样式同 .agents-note */
.ans-toggle:hover{color:var(--color-ink)}
.agents-note.right{justify-content:flex-end}
.ans-toggle:focus-visible{outline:2px solid var(--color-blue);outline-offset:3px}
#why2-answer[hidden]{display:none}
.statgrid.mt{margin-top:1.6rem}
.statgrid.mt>div{position:relative;padding-bottom:2.7rem}  /* 第 8 轮批注：出处放卡片右下角 */
.statgrid .src{position:absolute;right:1.25rem;bottom:1.05rem;font-family:var(--font-mono);font-size:.75rem;letter-spacing:.02em}  /* 第 7 轮批注：上下间距一致 */
.statgrid .num .vs{color:var(--color-ink);font-weight:500}
.pcard p a,.statgrid .cap a,.statgrid .src a,.pcard .src a,.agents-note a{color:var(--color-blue);text-decoration:underline;text-decoration-color:var(--color-line-2);text-underline-offset:2px}
.pcard p a:hover,.statgrid .cap a:hover{text-decoration-color:var(--color-blue)}
.pq{display:flex;gap:.5rem;align-items:flex-start;padding-top:.6rem;border-top:1px dashed var(--color-line);margin-top:.25rem;color:var(--color-ink-2)!important}
/* 筛选后卡片被拉到整行宽：正文跟随宽度换行；超宽时场景/变化/证据分两列，避免右侧大片空白 */
@media (min-width:1100px){.pcard{container-type:inline-size}
@container (min-width:700px){.pcard .pw{display:grid;grid-template-columns:1fr 1fr;column-gap:2rem;align-content:start}
.pcard .pw p:nth-of-type(1){grid-column:1/-1}}
.pcard .pw{display:contents}
.pq svg{width:15px;height:15px;flex:none;margin-top:.22rem;color:var(--color-blue)}
.cell .ids{display:flex;flex-wrap:wrap;gap:.35rem;margin:.7rem 0}
.mref{display:flex;flex-wrap:wrap;gap:.35rem;margin-top:.75rem}
.mlist{margin:.9rem 0 0;padding:0;list-style:none;display:flex;flex-direction:column;gap:.55rem}
.mlist li{position:relative;padding-left:1.1rem;font-size:.875rem;line-height:1.62;color:var(--color-muted-ink)}
.mlist li::before{content:"";position:absolute;left:0;top:.65rem;width:6px;height:6px;border:1px solid var(--color-ink);border-radius:50%}
.mlist li b{color:var(--color-ink);font-weight:500}
.amap{display:grid;grid-template-columns:minmax(250px,1.3fr) 128px 128px minmax(190px,1.4fr) minmax(170px,1.1fr);min-width:1000px}
.amap>div{border-right:1px solid var(--color-line);border-bottom:1px solid var(--color-line);padding:.75rem .9rem;min-width:0;font-size:.86rem;display:flex;align-items:center;gap:.5rem}
.amap .hd{background:var(--color-paper);font-family:var(--font-mono);font-size:.6875rem;letter-spacing:.08em;text-transform:uppercase;color:var(--color-muted-ink-2);font-weight:500}
.amap .p{font-weight:600;flex-wrap:wrap}
.amap .p span{font-weight:600}
.amap .m{color:var(--color-muted-ink);line-height:1.5;display:block}
.amap .s{color:var(--color-muted-ink);line-height:1.45;display:block}
.st{display:inline-flex;align-items:center;gap:.35rem;font-family:var(--font-mono);font-size:.6875rem;white-space:nowrap;max-width:100%;overflow:hidden}
.amap .ag,.amap .fl{padding:.75rem .6rem}  /* 状态格内边距收紧，给英文标签留足宽度 */
.st svg{width:15px;height:15px;flex:none}
.st-full{color:var(--color-verified)}
.st-part{color:var(--color-muted-ink)}
.st-none{color:var(--color-signal)}
.st-na{color:var(--color-muted-ink-2)}
.legend{margin-top:.9rem;display:flex;gap:1.3rem;flex-wrap:wrap}
.loopfix{margin-top:.9rem;font-size:.8125rem;line-height:1.6;color:var(--color-dark-muted)}
.srcs{margin-top:1.2rem;border-top:1px solid var(--color-line)}
.srcs summary{cursor:pointer;padding:.85rem 0;font-family:var(--font-mono);font-size:.75rem;letter-spacing:.08em;text-transform:uppercase;color:var(--color-ink);list-style:none;display:flex;align-items:center;gap:.5rem}
.srcs summary::-webkit-details-marker{display:none}
.srcs summary::before{content:"+";font-family:var(--font-mono);color:var(--color-blue);font-size:1rem;line-height:1}
.srcs[open] summary::before{content:"–"}
.srctab{width:100%;border-collapse:collapse;font-size:.8125rem;margin-top:.4rem}
.srctab th,.srctab td{border-top:1px solid var(--color-line);padding:.55rem .6rem;text-align:left;vertical-align:top;line-height:1.5}
.srctab th{font-family:var(--font-mono);font-size:.6875rem;letter-spacing:.06em;text-transform:uppercase;color:var(--color-muted-ink-2);font-weight:500}
.srctab td{color:var(--color-muted-ink)}
.srctab td:first-child{font-weight:500;color:var(--color-ink);white-space:nowrap}
.enpending{position:fixed;left:50%;bottom:1rem;transform:translateX(-50%);z-index:60;background:var(--color-dark);color:#fff;padding:.55rem .95rem;border-radius:var(--radius);font-size:.8rem;box-shadow:0 8px 24px rgba(0,0,0,.18);max-width:calc(100% - 2rem)}
@media (max-width:1080px){@media (max-width:640px){
        .amap{min-width:0;grid-template-columns:1fr 1fr}
  .amap .ag,.amap .fl{padding:.7rem .7rem}
  .amap>div{min-height:0;display:block}
  .amap .hd{display:none}
  .amap .p,.amap .m,.amap .s{grid-column:1/-1}
  .amap .p{border-top:2px solid var(--color-line-2)}
  .amap .ag::before{content:"氛围编程 · ";font-family:var(--font-mono);font-size:.6875rem;color:var(--color-muted-ink-2)}
  .amap .fl::before{content:"软件工厂 · ";font-family:var(--font-mono);font-size:.6875rem;color:var(--color-muted-ink-2)}
  .amap .st{display:inline-flex;vertical-align:middle}
  .amap .m::before,.amap .s::before{display:block;font-family:var(--font-mono);font-size:.6875rem;letter-spacing:.06em;text-transform:uppercase;color:var(--color-muted-ink-2);margin-bottom:.2rem}
  .amap .m::before{content:"主机制"}
  .amap .s::before{content:"缺口说明"}
  .pm{margin-left:0;width:100%}
  .pcard{flex-basis:100%}
    .diag{padding:.9rem .9rem .7rem}
}
"""

EXTRA_JS = """
(function(){
  /* 筛选：路径 A/B/C 与「软件工厂才致命」 */
  var cards=[].slice.call(document.querySelectorAll('.pcard'));
  var btns=[].slice.call(document.querySelectorAll('.fbtn'));
  var groups=[].slice.call(document.querySelectorAll('.grp'));
  var counts={all:cards.length,A:0,B:0,C:0,fleet:0};
  cards.forEach(function(c){
    (c.getAttribute('data-path')||'').split(' ').forEach(function(p){var k=p.replace('path-','');if(counts[k]!==undefined)counts[k]++;});
    if(c.getAttribute('data-layer')==='fleet')counts.fleet++;
  });
  Object.keys(counts).forEach(function(k){var n=document.querySelector('[data-n="'+k+'"]');if(n)n.textContent=counts[k];});
  function apply(f){
    btns.forEach(function(b){b.classList.toggle('on',b.getAttribute('data-f')===f);});
    cards.forEach(function(c){
      var ok=f==='all'||(f==='fleet'?c.getAttribute('data-layer')==='fleet':(c.getAttribute('data-path')||'').indexOf('path-'+f)>=0);
      c.classList.toggle('hide',!ok);
    });
    groups.forEach(function(g){var grid=g.nextElementSibling;var any=grid?[].some.call(grid.querySelectorAll('.pcard'),function(c){return !c.classList.contains('hide')}):true;g.style.display=any?'':'none';});
  }
  btns.forEach(function(b){b.addEventListener('click',function(){apply(b.getAttribute('data-f'));});});
  /* 锚点：矩阵/映射表/机制的编号 → 滚到卡片并高亮 */
  document.querySelectorAll('[data-goto]').forEach(function(a){
    a.addEventListener('click',function(e){
      var id=a.getAttribute('data-goto'),el=document.getElementById('prob-'+id);
      if(!el)return;
      if(el.classList.contains('hide'))apply('all');
      e.preventDefault();
      el.scrollIntoView({behavior:'smooth',block:'center'});
      el.classList.add('hit');setTimeout(function(){el.classList.remove('hit')},1800);
    });
  });
  /* 「Fenix 能够解决上述哪些问题？」开关：展开 / 收起 ANSWER MAP（第 3 轮批注） */
  var ansBtn=document.querySelector('.ans-toggle'), ansSec=document.getElementById('why2-answer');
  if(ansBtn&&ansSec){ansBtn.addEventListener('click',function(){
    var show=ansSec.hidden; ansSec.hidden=!show; ansBtn.setAttribute('aria-expanded',show?'true':'false');
    if(show){ansSec.querySelectorAll('.rv').forEach(function(e){e.classList.add('in')}); ansSec.scrollIntoView({behavior:'smooth',block:'start'});}
  });}
  /* 英文覆写层未完成提示 */
  var ze=document.getElementById('lang-zh'),en=document.getElementById('lang-en');
  var note=document.querySelector('.enpending');
  if(note&&ze&&en){ze.addEventListener('click',function(){note.hidden=true});en.addEventListener('click',function(){note.hidden=false});
    try{if(localStorage.getItem('fenix-harness-proto-lang')==='en')note.hidden=false;}catch(e){}}
})();
"""


# ------------------------------------------------------------ 主流程
def main() -> int:
    tpl = SRC.read_text(encoding="utf-8")
    main_start = tpl.find('<main id="main">')
    main_end = tpl.find('</main>', main_start) + len('</main>')
    assert main_start > 0 and main_end > main_start, "why.html 结构不符"

    head = tpl[:main_start]
    tail = tpl[main_end:]

    # ---- head 修正：标题、data-page、横幅、追加样式
    page_id = "why" if OFFICIAL else "why2"
    head = head.replace('<html lang="zh-CN" data-page="why">', f'<html lang="zh-CN" data-page="{page_id}">', 1)
    head = re.sub(r'<title>.*?</title>', f'<title>{"为什么选用 Fenix · Fenix" if OFFICIAL else "为什么选用 Fenix（重写预览稿）· Fenix"}</title>', head, count=1)
    # why.html 省略了 </head>（HTML 允许），追加样式放在首个 </style> 之后
    se = head.find('</style>') + len('</style>')
    assert se > len('</style>')
    head = head[:se] + f'\n<style id="why2-extra">{EXTRA_CSS}</style>' + head[se:]

    # ---- hero：沿用原 hero 区块与插图，改锚点与文案
    hs = tpl.find('<section class="hero"', main_start)
    he = tpl.find('</section>', hs) + len('</section>')
    hero = tpl[hs:he]
    hero = hero.replace('data-proto-id="why-hero"', 'data-proto-id="why2-hero"', 1)
    hero = hero.replace('data-proto-id="why-hero-title"', 'data-proto-id="why2-hero-title"', 1)
    hero = hero.replace('data-proto-id="why-hero-art"', 'data-proto-id="why2-hero-art"', 1)
    ZH["hero.eyebrow"] = "WHY FENIX"; EN["hero.eyebrow"] = "WHY FENIX"
    ZH["hero.h1"] = "为什么选用 Fenix"; EN["hero.h1"] = "Why Fenix"
    lede_html = sec_hero()
    hero = re.sub(r'<p class="lead" data-i18n="hero\.lede">.*?</p>', lambda m: lede_html, hero, count=1, flags=re.S)

    # ---- 复用 LOOP 的两个 SVG
    la = re.search(r'<div class="larrow">(.*?)</div>', tpl, re.S)
    lb = re.search(r'<p class="loopback rv"[^>]*>(<svg.*?</svg>)', tpl, re.S)
    larrow_svg = la.group(1) if la else ""
    loopback_svg = lb.group(1) if lb else ""

    # ---- 组装 main
    parts = [
        '<main id="main">', hero,
        sec_experiment(), sec_premise(), sec_paths(), sec_problems(), sec_answer_map(),
        sec_layers(), sec_mechs(),
        sec_loop(larrow_svg, loopback_svg), sec_cmp(), sec_cta(),
        *([] if OFFICIAL else ['<div class="enpending" hidden>English overlay is pending approval of the Chinese copy; English shows chrome only.</div>']),
        '</main>',
    ]
    main_html = "\n\n".join(parts)

    # ---- i18n 字典：沿用原字典的公共键，再叠加本页键
    ds = tail.find('window.PROTO_I18N = ')
    assert ds > 0
    jb = tail.find('{', ds)
    depth, k = 0, jb
    while True:
        ch = tail[k]
        if ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0:
                break
        k += 1
    orig = json.loads(tail[jb:k + 1])
    common_ns = ("nav", "footer", "pal", "a11y", "fig")
    zh = {kk: v for kk, v in orig["zh"].items() if kk.split(".")[0] in common_ns}
    en = {kk: v for kk, v in orig["en"].items() if kk.split(".")[0] in common_ns}
    # hero 插图（原样沿用）的键随原字典带入
    for kk, v in orig["zh"].items():
        if kk.startswith("why.fig."):
            zh[kk] = v
    for kk, v in orig["en"].items():
        if kk.startswith("why.fig."):
            en[kk] = v
    # 仿样横幅改为预览稿措辞；LOOP 眉标
    zh["banner.mock"] = "仿样原型 · 视觉参照、无约束力"
    zh["banner.note"] = (" · 第三轮修订预览 · 未重新批准前不构成 UI 真相源" if OFFICIAL
                         else " · why2 预览稿（SPEC 拟名 website-why-page-rewrite），未批准，不替换现有 why 页")
    en["banner.mock"] = "Mock-up prototype · visual reference only, non-binding"
    en["banner.note"] = (" · Round-3 revision preview · not the UI source of truth until re-approved" if OFFICIAL
                         else " · why2 preview (draft SPEC website-why-page-rewrite), not approved, does not replace the live why page")
    zh["loop.eyebrow"] = "THE LOOP"; en["loop.eyebrow"] = "THE LOOP"
    zh.update(ZH)
    en.update(EN)
    zh["title"] = "为什么选用 Fenix（重写预览稿）· Fenix"
    en["title"] = "Why Fenix (rewrite preview) · Fenix"
    if OFFICIAL:
        zh["title"] = "为什么选用 Fenix · Fenix"
        en["title"] = "Why Fenix · Fenix"
    # 英文覆写层：卡片三行加标签；其余整体覆盖
    en_override = dict(EN_ALL)
    for pid in PROB_NAME:
        for suf, lab in (("s", "Scenario"), ("b", "Assumption broken"), ("e", "Evidence")):
            _pk = f"prob.{pid}.{suf}"
            en_override[_pk] = f"<b>{lab}</b>{esc(EN_ALL[_pk])}"
    en.update(en_override)
    # 语言中性键（时刻、编号、命令、数值：中文值本身不含中文）按原值回填英文
    for _k, _v in zh.items():
        if _k not in en and not re.search(r"[\u4e00-\u9fff]", str(_v)):
            en[_k] = _v
    # 硬门 1：页面键中英成对（chrome 公共键沿用原页字典，一并校验）
    missing_en = sorted(k for k in zh if k not in en)
    # 硬门 2：英文值不得残留中文
    cjk = re.compile(r"[\u4e00-\u9fff]")
    cjk_en = sorted(k for k, v in en.items() if cjk.search(str(v)))
    if missing_en or cjk_en:
        raise SystemExit(f"i18n gate failed: missing EN {missing_en[:10]} | CJK in EN {cjk_en[:10]}")
    tail = tail[:jb] + json.dumps({"zh": zh, "en": en}, ensure_ascii=False) + tail[k + 1:]

    # ---- 追加脚本
    tail = tail.replace('<script src="annotator.js" defer></script>',
                        f'<script>{EXTRA_JS}</script>\n<script src="annotator.js" defer></script>', 1)

    out = head + main_html + "\n" + tail
    if OFFICIAL:
        out = out.replace('data-proto-id="why2-', 'data-proto-id="why-')  # 锚前缀回归站点惯例
        out = out.replace('why2-answer', 'why-answer').replace('id="why2-extra"', 'id="why-extra"')
        out = out.replace('/* ===== why2 专属组件', '/* ===== why 页专属组件')
        # 预览期“英文待定”提示（CSS + JS）不进正式页
        out = re.sub(r'\n\.enpending\{[^\n]*\n', '\n', out)
        _a = out.find('  /* 英文覆写层未完成提示 */')
        _b = out.find('catch(e){}}\n', _a) if _a > 0 else -1
        if _a > 0 and _b > _a:
            out = out[:_a] + out[_b + len('catch(e){}}\n'):]
    OUT.write_text(out, encoding="utf-8")

    # ---- 自检：HTML 内全部 data-i18n 键必须在 zh 字典中
    keys = set(re.findall(r'data-i18n(?:-html)?="([^"]+)"', out))
    missing = sorted(keys - set(zh))
    try:
        where = OUT.relative_to(ROOT)
    except ValueError:
        where = OUT
    print(f"wrote {where} ({len(out):,} bytes); i18n keys {len(keys)} (zh {len(zh)} / en {len(en)}), missing {len(missing)}")
    if missing:
        print("MISSING:", missing)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
