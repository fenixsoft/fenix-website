#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_site.py · fenix-website 站点构建管线

以 specs/website-home-primary-pages/prototype/（UI 真相源）为唯一界面来源，构建
零外部依赖的纯静态站点到 site/dist/：

    preflight   校验真相源（五页 / assets / logo / mermaid）与净化标记
    stage       复制五页 + 静态资源（排除原型脚手架文件 annotator.js）
    sanitize    净化三类原型脚手架：仿样横幅（proto-banner）、annotator.js 引用、
                配色 dock（data-proto-id 以 -palette-dock 结尾的元素及其 localStorage 初始化脚本块）
    render_docs 读取 upstream/ 副本（构建期自动联网刷新，失败回退副本；见
                tools/sync_upstream.py），目录清单（顺序/分组/双标题）以上游
                docs/help/manifest.json 为真相源（缺失 WARN 回退推断）；每篇中文文档
                渲染 help/<stem>.html（lang=zh-CN），有英文覆写层的再渲染
                help/en/<相对路径>.html（lang=en）；图片 → figure 题注、语义 SVG 图
                构建期内联，docs.html 卡片与帮助页左导航随 manifest
    inject_gh_data  经 GitHub 公共 API 取 fenixsoft/fenix-harness 真实 stars/forks/open_issues，
                注入 community.html 数据卡前三格（第四格语言为静态值，不动）；
                API 失败降级注入 "--" 并打印 WARN，构建继续
    inject_releases  经 GitHub Releases API 取 Fenix 与 dsh-plugins 两仓库最近 3 个 Release，
                整体替换 community.html「近期动态」容器（版本链到 release 页 · 发布日期 ·
                上一版→本版对比链接）；API 失败降级为直链 Releases 页的兜底行并打印 WARN
    verify      产物完整性（zh+en 页数 / 资源引用 / 页内与跨页锚点 / lang 属性 / 渲染残留）
    smoke       本地 http.server 冒烟：五页 + zh/en help 页 200 + 图文页标题与题注断言，
                annotator.js 404

构建全部成功后才把临时目录原子替换为 site/dist/，任何一步失败都不产出残缺站点
（非零退出并指明失败子步骤）。标准库实现，无第三方依赖。
"""
from __future__ import annotations

import json
import math
import os
import posixpath
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROTO = ROOT / "specs" / "website-home-primary-pages" / "prototype"
SITE = ROOT / "site"
DIST = SITE / "dist"
TMP = SITE / ".tmp-build"
CACHE = ROOT / ".site-cache" / "fenix-harness"
# 上游内容副本（入 git）：docs/help + agents。构建期先尝试联网刷新，失败则回退副本。
UPSTREAM = ROOT / "upstream"
SYNC_TOOL = ROOT / "tools" / "sync_upstream.py"
HELP_TEMPLATE_TOOL = ROOT / "tools" / "help_template.py"
SRC_REPO_URL = os.environ.get("FENIX_HARNESS_SRC_URL", "https://github.com/fenixsoft/fenix-harness")
GH_API_URL = "https://api.github.com/repos/fenixsoft/fenix-harness"
# Actions 运行器共享出口 IP，匿名请求常撞 60 次/小时的速率上限（2026-12-27 实测 403 rate limit exceeded）；
# 工作流注入 GITHUB_TOKEN 后走认证通道（5000 次/小时）。本地无 token 时沿用匿名请求。
GH_TOKEN = (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or "").strip()


def _gh_headers() -> dict:
    h = {"Accept": "application/vnd.github+json",
         "X-GitHub-Api-Version": "2022-11-28",
         "User-Agent": "fenix-website-build"}
    if GH_TOKEN:
        h["Authorization"] = "Bearer " + GH_TOKEN
    return h
# Agent 系统提示词来源：上游 Fenix Harness 仓库 agents/*.md（首页 03 段卡片 + 点击弹窗）。
# 渲染逻辑单源在 website 仓库的 agents_data / inject_agents 模块（见 AGENT_TOOLS_DIR）。
AGENT_TOOLS_DIR = ROOT / "tools" / "agents"
GITHUB_AGENT_BASE = "https://github.com/fenixsoft/fenix-harness/blob/"
GITHUB_BLOB_BASE = "https://github.com/fenixsoft/fenix-harness/blob/main"

PAGES = ["index.html", "why.html", "capabilities.html", "docs.html", "community.html"]
STATIC_FILES = ["logo-64.png", "mermaid.min.js"]
# help 文档集随上游 Fenix Harness 仓库演进，不再硬编码清单：preflight 只校验真相源侧的净化标记，
# 实际文档集与卡片分组/顺序/双语标题全部由上游 docs/help/manifest.json 驱动（目录清单
# 真相源，Fenix Harness 侧有 --check 守护）。manifest 缺失时 WARN 并回退到文件树推断。
# 保留一份最低基线用于发现异常（上游仓库文档被清空时构建应失败而非静默发布空文档中心）。
EXPECTED_HELP_MIN = 30
EXPECTED_ASSETS = [
    "dash-activities.png", "dash-command.png", "dash-knowledge.png",
    "dash-overview.png", "dash-project-specs.png", "dash-spec-detail.png",
    # BMAD 风格重绘新增截图（产物区三图 / 观测区）：
    # 项目首页（文件即状态）、项目知识（按能力域累积）、代码审查已修复问题台账
    "dash-project-home.png", "dash-project-knowledge.png", "dash-codereview-resolved.png",
    # 02 · 机制 SDLC 闭环轮播（home-sdlc-loop-carousel）证据行截图：
    "dash-spec-doc-proposal.png", "dash-spec-doc-design.png", "dash-spec-timeline-review.png",
    "dash-spec-timeline-dev.png", "dash-spec-tasks.png", "dash-spec-scenarios.png",
    "dash-spec-bugs.png", "proto-annotate.png",
    # 01 · 问题配图：前提反转精简版（源 SVG 见 prototype/generator/problem-fig，栅格化 2400×1350）
    "home-problem-premise.png",
    "home-problem-premise-en.png",   # 英文版（data-i18n-src 随语言切换）
]

# i18n 字典中文档卡键形如 d01-quick-start.t / d15.d / dreadme.t；分组标签键 grp.<key>.t
DOC_KEY_RE = re.compile(r"^d(?:\d+|[a-z0-9-]+)\.(?:t|d)$")

# 无英文版文档在英文包里的标题/摘要（manifest title_en 为 null 时使用；2026-12-17 用户指令
# 「最后的帮助文档变更记录在英文语言下显示的是中文」）
UNTRANSLATED_EN = {
    "CHANGELOG.md": {
        "title": "Help docs changelog",
        "digest": "Dated log of the help-document changes that affect reader behaviour or terminology: pages added or retired, navigation and catalog changes, substantive revisions (Chinese only).",
    },
}
GRP_KEY_RE = re.compile(r"^grp\.[a-z0-9-]+\.t$")


class BuildError(Exception):
    """带失败子步骤标签的构建错误（错误信息指明失败子步骤）。"""

    def __init__(self, step: str, msg: str):
        super().__init__(f"{step}: {msg}")
        self.step = step
        self.msg = msg


# ============================================================ 1. preflight
def preflight() -> None:
    missing: list[str] = []
    for name in PAGES:
        if not (PROTO / name).is_file():
            missing.append(name)
    for name in EXPECTED_ASSETS:
        if not (PROTO / "assets" / name).is_file():
            missing.append(f"assets/{name}")
    for name in STATIC_FILES:
        if not (PROTO / name).is_file():
            missing.append(name)
    if missing:
        raise BuildError("preflight", "原型真相源缺件: " + ", ".join(missing))

    issues: list[str] = []
    for name in PAGES:
        text = (PROTO / name).read_text(encoding="utf-8")
        if "proto-banner" not in text:
            issues.append(f"{name} 缺仿样横幅标记 proto-banner")
        if "annotator.js" not in text:
            issues.append(f"{name} 缺 annotator.js 引用")
        if not re.search(r'data-proto-id="[^"]*-palette-dock"', text):
            issues.append(f"{name} 缺配色 dock 锚 -palette-dock")
    if issues:
        raise BuildError("preflight", "净化标记校验失败: " + "; ".join(issues))


# ============================================================ 2. stage
def stage(tmp: Path) -> None:
    tmp.mkdir(parents=True, exist_ok=True)
    for name in PAGES:
        shutil.copyfile(PROTO / name, tmp / name)
    for name in STATIC_FILES:
        shutil.copyfile(PROTO / name, tmp / name)
    (tmp / "assets").mkdir()
    for name in EXPECTED_ASSETS:
        shutil.copyfile(PROTO / "assets" / name, tmp / "assets" / name)
    (tmp / "help").mkdir()
    # annotator.js 属原型脚手架，不复制进站点
    # GitHub Pages 自定义域：CNAME 文件必须位于发布 artifact 根
    cname = Path(__file__).resolve().parent / "CNAME"
    if cname.exists():
        shutil.copyfile(cname, tmp / "CNAME")
    # 机器可读安装入口（harness 按 it 指引安装 Fenix Harness）
    inst = Path(__file__).resolve().parent / "install.md"
    if inst.exists():
        shutil.copyfile(inst, tmp / "install.md")


# ============================================================ 3. sanitize
PAL_DOCK_DIV_RE = re.compile(
    r'<div class="pal-dock" data-proto-id="[A-Za-z0-9-]+-palette-dock"[^>]*>.*?</div>\n?', re.S)
PAL_DOCK_JS_RE = re.compile(
    r"\n  var PAL_DOCK = document\.querySelector\('\.pal-dock'\);.*?\n  \}\n", re.S)
BANNER_DIV_RE = re.compile(r'<div class="proto-banner"[^>]*>.*?</div>\n?', re.S)
BANNER_CSS_RE = re.compile(r"\.proto-banner(?: strong)?\{[^}]*\}\n?")
ANNOTATOR_RE = re.compile(r"<script[^>]*annotator\.js[^>]*></script>\n?")


def sanitize(html: str, page: str) -> str:
    """移除三类原型脚手架；站点内容与交互（i18n / 移动端导航 / 灯箱）不动。"""
    # ① 仿样横幅：div 块 + 同名 CSS 规则（含跨行规则体）
    html, n = BANNER_DIV_RE.subn("", html)
    if n != 1:
        raise BuildError("sanitize", f"{page}: 仿样横幅块匹配 {n} 处（预期 1）")
    html = BANNER_CSS_RE.sub("", html)
    # ② annotator.js script 引用（按 src 含 annotator.js 匹配）
    html, n = ANNOTATOR_RE.subn("", html)
    if n != 1:
        raise BuildError("sanitize", f"{page}: annotator.js 引用匹配 {n} 处（预期 1）")
    # ③ 配色 dock：元素 + 其 localStorage 初始化脚本块
    html, n_div = PAL_DOCK_DIV_RE.subn("", html)
    html, n_js = PAL_DOCK_JS_RE.subn("\n", html)
    if n_div != 1 or n_js != 1:
        raise BuildError("sanitize",
                         f"{page}: 配色 dock 移除异常（div={n_div}, js={n_js}，预期各 1）")

    # 帮助页（render_docs 产物）若带预览批注器引用，同样剥离
    html = re.sub(r'<script[^>]*annotator\.js[^>]*></script>\n?', "", html)
    # 断言：三标记零残留
    for marker in ("proto-banner", "annotator.js", "-palette-dock"):
        if marker in html:
            raise BuildError("sanitize", f"{page}: 净化后仍有残留标记 {marker}")
    # 断言：站点交互完整保留（语言切换 / 移动端导航 / i18n 引擎 / 灯箱）
    kept = ('id="lang-zh"' in html and 'id="lang-en"' in html
            and 'id="nav-burger"' in html and "PROTO_I18N" in html
            and "card-shot" in html)
    if not kept:
        raise BuildError("sanitize", f"{page}: 站点交互元素缺失（语言切换/移动端导航/i18n/灯箱）")
    return set_default_lang(html, page)


# 默认语言英文化（构建层后处理；原型真相源保持中文初显不动）：
# 无 localStorage 偏好的访客首屏英文；手动切换 zh 后仍记忆（localStorage 机制不变）。
# help/*.html 渲染页不参与：文档本体是中文内容，lang="zh" 语义正确。
def set_default_lang(html: str, page: str) -> str:
    # 两代原型锚并存（旧版 var saved / 新版 var cur），按页实际形态择一替换；
    # 任一形态命中即通过，两者皆缺失才算真相源漂移。
    legacy = "var saved = 'zh';"
    modern = "var cur='zh';"
    if html.count(legacy) + html.count(modern) == 0:
        raise BuildError("sanitize", f"{page}: 默认语言锚缺失（var saved / var cur 皆未命中）")
    subs = [
        ('<html lang="zh-CN"', '<html lang="en"', 1),
        ("var saved = 'zh';", "var saved = 'en';", html.count(legacy)),
        ("var cur='zh';", "var cur='en';", html.count(modern)),
        ("localStorage.getItem('fenix-harness-proto-lang') || 'zh'",
         "localStorage.getItem('fenix-harness-proto-lang') || 'en'",
         html.count("localStorage.getItem('fenix-harness-proto-lang') || 'zh'")),
        ("localStorage.getItem(KEY)||'zh'", "localStorage.getItem(KEY)||'en'",
         html.count("localStorage.getItem(KEY)||'zh'")),
    ]
    if subs[3][2] + subs[4][2] == 0:
        raise BuildError("sanitize", f"{page}: localStorage 语言回退锚缺失（两代形态皆未命中）")
    # 运行时缺省回退（首帧防闪烁脚本 / Copy 反馈 / 灯箱题注）：与首屏默认同向改写为 en，
    # 避免存储缺失时局部组件回落中文与首屏英文不一致。
    html = html.replace("localStorage.getItem('fenix-harness-proto-lang')||'zh'", "localStorage.getItem('fenix-harness-proto-lang')||'en'")
    html = html.replace("window.__lang||'zh'", "window.__lang||'en'")
    for old, new, expect in subs:
        n = html.count(old)
        if n != expect:
            raise BuildError("sanitize",
                             f"{page}: 默认语言替换锚「{old[:48]}」匹配 {n} 处（预期 {expect}）")
        html = html.replace(old, new)
    if "|| 'zh'" in html or "||'zh'" in html:
        raise BuildError("sanitize", f"{page}: 默认语言替换后仍有 'zh' 回退残留")
    return html


# ============================================================ 4. render_docs
_UPSTREAM_CACHE: dict | None = None


def resolve_upstream() -> dict:
    """确定本次构建使用的上游内容根目录（单次构建内只解析一次）。

    优先级：联网刷新 upstream/ 副本 → 失败则用仓库内副本。
    两条路都不可用（副本缺失/损坏）才判定构建失败——此时无法产出文档与 Agent 卡片，
    不应静默发布残缺站点。构建只读 UPSTREAM，不再直接依赖网络克隆目录。
    """
    global _UPSTREAM_CACHE
    if _UPSTREAM_CACHE is not None:
        return _UPSTREAM_CACHE
    if not SYNC_TOOL.is_file():
        raise BuildError("clone", f"缺少同步工具 {SYNC_TOOL}")
    sys.path.insert(0, str(SYNC_TOOL.parent))
    import importlib
    mod = importlib.import_module("sync_upstream")
    importlib.reload(mod)
    force_offline = os.environ.get("FENIX_HARNESS_UPSTREAM_OFFLINE") == "1"
    try:
        root, meta, refreshed = mod.ensure(force_offline=force_offline)
    except Exception as exc:
        raise BuildError("clone", f"上游内容不可用：{exc}")
    if refreshed:
        print(f"[build_site]   上游已刷新：docs/help {meta.get('help_pages')} 文件、"
              f"agents {meta.get('agents')} 文件（{meta.get('channel')}）")
    _UPSTREAM_CACHE = {"help": root / "docs" / "help", "agents": root / "agents", "meta": meta}
    return _UPSTREAM_CACHE


# ---- 渲染管线（迁移自原型 generator/build_proto.py，行为不变；HELP_SRC 参数化为克隆路径） ----
_MD_CSS = ("body{font-family:-apple-system,'PingFang SC','Microsoft YaHei',sans-serif;color:#1f2937;"
           "max-width:860px;margin:0 auto;padding:48px 24px;line-height:1.75;font-size:15px}"
           "h1{font-size:30px;border-bottom:2px solid #e5e7eb;padding-bottom:12px}"
           "h2{font-size:22px;margin-top:36px}h3{font-size:17px;margin-top:28px}"
           "code{background:#f3f4f6;border:1px solid #e5e7eb;border-radius:4px;padding:1px 5px;font-size:13px;"
           "font-family:ui-monospace,Menlo,Consolas,monospace}"
           "pre{background:#0f172a;color:#e2e8f0;padding:14px 16px;border-radius:10px;overflow-x:auto}"
           "pre code{background:none;border:0;color:inherit;padding:0}"
           "table{border-collapse:collapse;margin:16px 0;width:100%}th,td{border:1px solid #e5e7eb;padding:7px 11px;"
           "font-size:13.5px;text-align:left}th{background:#f9fafb}tr:nth-child(even) td{background:#fafafa}"
           "blockquote{border-left:3px solid #d1d5db;margin:14px 0;padding:4px 16px;color:#6b7280;background:#f9fafb}"
           "hr{border:0;border-top:1px solid #e5e7eb;margin:28px 0}a{color:#9c2f81}"
           ".back{display:inline-block;margin-bottom:20px;font-size:13.5px;color:#9c2f81;text-decoration:none}"
           ".back:hover{text-decoration:underline}.meta{color:#9ca3af;font-size:12px;margin-top:40px;"
           "border-top:1px solid #e5e7eb;padding-top:12px}")
_MD_CSS += ("pre.mermaid{background:none;border:0;padding:0;margin:16px 0;overflow-x:auto;text-align:center}"
            "pre.mermaid svg{max-width:100%;height:auto}"
            ".mm-err{font-family:ui-monospace,Menlo,monospace;font-size:12.5px;color:#4b5563;"
            "white-space:pre-wrap;text-align:left}")


def _md_inline(t: str, ctx: dict) -> str:
    """行内 markdown（code/strong/链接/行内图片）。链接按渲染上下文改写：

    - 语言树内 .md 文档 → 同语言输出页（zh 扁平 help/<stem>.html；en 嵌套 help/en/<相对路径>.html），
      锚点原样保留；
    - spec/knowledge/…（仓库根相对）→ GITHUB_BLOB_BASE/<path>；
    - 其余仓库内 .md（如 ../install.md）→ 源仓库 blob 原文；
    - 非 md 相对资源（llms.txt 等）按输出树 relpath；
    - 外链 / 锚点 / 站点绝对路径原样保留。
    """
    # 行内代码内容必须 HTML 转义：`## <number>. <title>` 这类占位符若原样输出会被浏览器
    # 当成未知元素并吞掉后续 <script>（2026-12-17 线上 07 篇页头中文根因），也是注入面。
    # 用占位符保护 code 片段，使其不参与后续 strong/img/link 的正则。
    codes: list[str] = []

    def _code(m):
        codes.append("<code>" + _esc(m.group(1)) + "</code>")
        return "\x00%d\x00" % (len(codes) - 1)

    t = re.sub(r"`([^`]+)`", _code, t)
    # 裸露的尖括号占位符（正文/标题里未加反引号的 <model>、<run_id>、<spec> 等）同样转义：
    # 不是 HTML 标签，浏览器却会解析成未知元素（2026-12-17 线上 07 篇页头中文事故的第二来源）
    # 下一个字符是字母时才像标签：但占位符 <model>/<run_id>/<spec> 也以字母开头——判据改为
    # 「不在本渲染器会产出的标签白名单内」（a/strong/code/img 及其闭合），其余一律转义
    t = re.sub(r"<(/?)([a-zA-Z][a-zA-Z0-9_-]*)(?=[\s>/])",
               lambda m: m.group(0) if m.group(2).lower() in ("a", "strong", "code", "img") else "&lt;" + m.group(1) + m.group(2), t)
    t = t.replace("<", "&lt;") if False else t
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)",
               lambda m: f'<img src="{_esc(_img_href(m.group(2), ctx))}" alt="{_esc(m.group(1))}">', t)

    def _link(m):
        href = m.group(2)
        if not href.startswith(("http://", "https://", "mailto:", "data:", "#", "/")):
            base, sep, frag = href.partition("#")
            if base:
                href = _link_href(base, frag if sep else None, ctx)
            else:
                href = "#" + frag
        return f'<a href="{_esc(href)}">{m.group(1)}</a>'

    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _link, t)
    # 回填行内代码（链接文字里的 code 同样受保护）
    t = re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], t)
    return t


def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _resolve_rel(src: str, ctx: dict) -> str | None:
    """把 markdown 里的相对 src 解析为 docs/help 根相对的 posix 路径；越界返回 None。"""
    if not src:
        return None
    norm = posixpath.normpath(posixpath.join(ctx["doc_dir"], src))
    return None if norm.startswith("..") else norm


def _img_href(src: str, ctx: dict) -> str:
    """图片 src → 输出树相对路径（相对当前输出页所在目录）。"""
    norm = _resolve_rel(src, ctx)
    if norm is None:
        return src
    return posixpath.relpath(norm, ctx["page_dir"] or ".")


def _link_href(base: str, frag: str | None, ctx: dict) -> str:
    frag_s = "#" + frag if frag else ""
    norm = _resolve_rel(base, ctx)
    if base.endswith(".md"):
        if norm is not None and norm in ctx["doc_lookup"]:
            # 语言树内文档 → 同语言输出页
            return posixpath.relpath(ctx["doc_lookup"][norm], ctx["page_dir"] or ".") + frag_s
        if base.startswith("spec/knowledge/"):
            # 仓库根相对的知识库链接 → GitHub 原文
            return f"{GITHUB_BLOB_BASE}/{base}{frag_s}"
        # 帮助文档集之外的 .md（如 ../install.md）指向源仓库原文
        repo_path = posixpath.normpath("docs/help/" + base)
        if not repo_path.startswith(".."):
            return f"{GITHUB_BLOB_BASE}/{repo_path}{frag_s}"
        return base + frag_s
    if norm is not None:
        # 非 md 相对资源（llms.txt 等）按输出树 relpath
        return posixpath.relpath(norm, ctx["page_dir"] or ".") + frag_s
    return base + frag_s


def _site_header(prefix: str = "../") -> str:
    """从首页真相源提取 <header> 片段（含 logo、导航、语言切换），供帮助页复用。

    帮助页位于 help/ 子目录（en 覆写层更深），站内相对链接按输出深度提升
    （help/ 一级 ../，help/en/<组>/ 三级 ../../../）。按 prefix 缓存，避免重复解析。
    """
    global _SITE_HEADER_CACHE
    if prefix in _SITE_HEADER_CACHE:
        return _SITE_HEADER_CACHE[prefix]
    html = (PROTO / "index.html").read_text(encoding="utf-8")
    a = html.find('<header class="site"')
    b = html.find("</header>", a) + len("</header>")
    if a < 0 or b <= a:
        raise BuildError("render", "首页缺少 <header class=\"site\">，无法构建帮助页页头")
    frag = html[a:b]
    # 站内链接提升到站点根；hover/active 由 CSS 处理，保持原样
    def _bump(m: "re.Match[str]") -> str:
        attr, val = m.group(1), m.group(2)
        if val.startswith(("#", "http", "mailto:", "data:")) or val == "":
            return m.group(0)
        return '%s="%s%s"' % (attr, prefix, val)
    # 帮助页在 help/ 子目录：站内 href 与相对 src（logo 图片）都需提升
    frag = re.sub(r'\b(href|src)="([^"]*)"', _bump, frag)
    # 去掉 data-proto-id（帮助页不参与原型批注锚体系）与 aria-current（由各页自行判定）
    frag = re.sub(r'\s+data-proto-id="[^"]*"', "", frag)
    frag = frag.replace(' aria-current="page"', "")
    # 文档中心一项在帮助页恒为当前
    frag = re.sub(r'(<a href="%sdocs\.html"[^>]*?)>' % re.escape(prefix),
                  r'\1 aria-current="page">', frag, count=1)
    _SITE_HEADER_CACHE[prefix] = frag
    return frag


_SITE_HEADER_CACHE: dict[str, str] = {}


def _doc_group(rel: Path) -> str:
    """由 markdown 相对路径推断所属分组（一级目录名；顶层文件归入附录）。"""
    parts = rel.parts
    return parts[0] if len(parts) > 1 else ""


def _doc_frontmatter(src: Path, lang: str = "zh") -> tuple[str, str]:
    """读取文档头部元信息（最后更新 / 适用版本），用于标题行右侧弱化 aside。"""
    text = src.read_text(encoding="utf-8")
    upd = ver = ""
    upd_pat = r"最后更新[：:]\s*([\d.-]+)" if lang == "zh" else r"Last updated[：:]\s*([\d.-]+)"
    m = re.search(upd_pat, text[:1200])
    if m:
        upd = m.group(1)
    # 原文形态：「适用版本：≥ v0.2.30）」——符号与版本号之间有空格，右全角括号收尾
    ver_pat = (r"适用版本[：:]\s*([^）)|\n]+?)\s*[）)|\n]" if lang == "zh"
               else r"Applies to[：:]\s*([^）)|\n]+?)\s*[）)|\n]")
    m = re.search(ver_pat, text[:1200])
    if m:
        ver = m.group(1).strip()
    return upd, ver


# 独立成行的 markdown 图片（截图 / 语义 SVG 图），块级渲染为 figure
_IMG_LINE_RE = re.compile(r"^!\[([^\]]*)\]\(([^)\s]+)\)\s*$")
_SVG_TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.S)


def _inline_svg(svg_path: Path) -> str:
    """读语义 SVG 源码，剥 XML 声明 / DOCTYPE，保留 class 词汇（着色交给页内 CSS）。"""
    text = svg_path.read_text(encoding="utf-8")
    text = re.sub(r"<\?xml[^>]*\?>\s*", "", text)
    text = re.sub(r"<!DOCTYPE[^>]*>\s*", "", text, flags=re.S)
    return text.strip()


def _figure_html(alt: str, src: str, ctx: dict) -> str:
    """独立成行的图片 → <figure>（截图 <img> / diagrams/*.svg 构建期内联）+ 题注。

    题注 = 图-N / Figure N（按文档内出现序编号）+ alt；SVG 图题注取其 <title>。
    截图 src 相对源文档目录解析到 help/images/（构建期拷贝），点击开灯箱。
    """
    ctx["fig_no"] += 1
    prefix = f"图-{ctx['fig_no']}" if ctx["lang"] == "zh" else f"Figure {ctx['fig_no']}"
    norm = _resolve_rel(src, ctx)
    if norm is not None and norm.startswith("diagrams/") and norm.endswith(".svg"):
        svg_text = _inline_svg(ctx["help_src"] / norm)
        tm = _SVG_TITLE_RE.search(svg_text)
        cap_text = re.sub(r"<[^>]+>", "", tm.group(1)).strip() if tm else alt
        return (f'<figure class="help-figure help-figure-svg"><div class="fenix-diagram-wrap">'
                f"{svg_text}</div><figcaption>{_esc((prefix + ' ' + cap_text).strip())}</figcaption></figure>")
    img_src = _img_href(src, ctx)
    return (f'<figure class="help-figure help-figure-png"><img src="{_esc(img_src)}" alt="{_esc(alt)}" '
            f'loading="lazy"><figcaption>{_esc((prefix + " " + alt).strip())}</figcaption></figure>')


# ---- 连续截图图库（2026-12-19 用户指令，参照 dev.icyfenix.cn 首页 FIG. 7/8/9 缩略卡控件）----
# 文档内两张及以上独立成行的截图（相邻图片行之间只隔空行）并排为一行 2–4 张缩略卡，
# 替代连续垂直平铺。归并口径与 Fenix Harness 帮助页 helpGallery.ts 同构（两端必须一致）：
#   - 独立成行 = 整行恰为一张图片，且下一行为空行 / 文件尾 / 另一独立图片行；
#   - 图片行之间任意多个空行不打断，遇到其它内容即截断；
#   - 语义 SVG 门面图（diagrams/*.svg）不参与归并并截断归并段（缩略化会使图内文字不可读）。
# 围栏代码块内的图片行在主循环里已被 ``` 分支整段消费，不会走到图片分支，故此处不另判围栏。


def _is_diagram(src: str, ctx: dict) -> bool:
    """语义 SVG 门面图判定：与 Fenix Harness 帮助页 resolveDiagramSrc 同口径（diagrams/ 下 .svg）。"""
    norm = _resolve_rel(src, ctx)
    return norm is not None and norm.startswith("diagrams/") and norm.endswith(".svg")


def _standalone_image_lines(lines: list[str]) -> set[int]:
    """独立成行的图片行号集合（0 基）：自底向上递推「本行是图片行，且下一行为空行 /
    文件尾 / 另一独立图片行」。"""
    n = len(lines)
    is_img = [bool(_IMG_LINE_RE.match(ln.rstrip())) for ln in lines]
    out: set[int] = set()
    for i in range(n - 1, -1, -1):
        if not is_img[i]:
            continue
        nxt = i + 1
        if nxt >= n or not lines[nxt].strip() or nxt in out:
            out.add(i)
    return out


def _gallery_columns(count: int) -> tuple[int, int]:
    """图库列数（一行 2–4 张）：≤4 张每张一列，>4 张按每行 ≤4 均衡分行（5 张 3+2、
    7 张 4+3）；窄屏列数收为 2。与 Fenix Harness 帮助页 galleryColumns 同算法。"""
    c = max(1, int(count))
    cols = c if c <= 4 else math.ceil(c / math.ceil(c / 4))
    return cols, min(cols, 2)


def _gallery_html(items: list[tuple[str, str]], ctx: dict) -> str:
    """连续截图图库 → <div class="help-gallery">（列数经 CSS 变量 --cols / --cols-narrow 注入，
    样式在 help_template.py）。每卡沿用 <figure class="help-figure"> 与 <figcaption>，
    既有灯箱绑定（figure.help-figure img 点击、题注取 figcaption）零改动复用；
    图号仍按文档内出现序递增，与 Dashboard 帮助中心编号一致。"""
    cols, cols_narrow = _gallery_columns(len(items))
    prefix = "图-" if ctx["lang"] == "zh" else "Figure "
    cards = []
    for alt, src in items:
        ctx["fig_no"] += 1
        cap = (prefix + str(ctx["fig_no"]) + " " + alt).strip()
        cards.append(
            f'<figure class="help-figure help-gallery-item"><div class="help-gallery-thumb">'
            f'<img src="{_esc(_img_href(src, ctx))}" alt="{_esc(alt)}" loading="lazy"></div>'
            f'<figcaption title="{_esc(cap)}">{_esc(cap)}</figcaption></figure>')
    return (f'<div class="help-gallery" style="--cols:{cols};--cols-narrow:{cols_narrow}">'
            + "".join(cards) + "</div>")


def md_to_html(src: Path, fname: str, ctx: dict, *, docs: list[dict],
               current_href: str, chrome: dict) -> str:
    """markdown → 自包含帮助页（页头 + 左侧分组导航 + 页内目录 + mermaid）。

    ctx 为单篇渲染上下文：lang / doc_dir（源 md 相对 docs/help 的目录）/ page_dir
    （输出页相对 help/ 的目录，zh 扁平为 ""，en 为 en/<组>/…）/ doc_lookup（语言树内
    .md 路径 → 输出页路径）/ fig_no（图号计数）/ help_src。chrome 为模板装配参数
    （chrome i18n 字典、中英对应页、mermaid 兜底路径前缀、站点根前缀、分组标签）。
    """
    out, i, lines = [], 0, src.read_text(encoding="utf-8").splitlines()
    standalone = _standalone_image_lines(lines)
    while i < len(lines):
        t = lines[i].rstrip()
        if not t.strip():
            i += 1
            continue
        if t.startswith("```"):
            lang_ = t[3:].strip().lower()
            buf = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            if lang_ == "mermaid":
                # 保留原文，页尾 vendor mermaid.min.js 渲染；源码同时留作失败回退
                out.append('<pre class="mermaid">' + _esc("\n".join(buf)) + "</pre>")
            else:
                out.append("<pre><code>" + _esc("\n".join(buf)) + "</code></pre>")
            continue
        m = _IMG_LINE_RE.match(t)
        if m:
            # 连续截图图库：起点须为独立图片行且非门面图；向后收集只隔空行的独立截图行，
            # 遇门面图 / 其它内容截断；≥2 张成库，否则按单图 figure 渲染
            if i in standalone and not _is_diagram(m.group(2), ctx):
                items = [(m.group(1), m.group(2))]
                j = i + 1
                while j < len(lines):
                    if not lines[j].strip():
                        j += 1
                        continue
                    mj = _IMG_LINE_RE.match(lines[j].rstrip())
                    if j not in standalone or not mj or _is_diagram(mj.group(2), ctx):
                        break
                    items.append((mj.group(1), mj.group(2)))
                    j += 1
                if len(items) >= 2:
                    out.append(_gallery_html(items, ctx))
                    i = j
                    continue
            out.append(_figure_html(m.group(1), m.group(2), ctx))
            i += 1
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", t)
        if m:
            lv = len(m.group(1))
            htext = _md_inline(m.group(2), ctx)
            hid = ""
            em = re.search(r"\{#([\w-]+)\}\s*$", htext)
            if em:
                hid = em.group(1)
                htext = htext[: em.start()]
            else:
                plain = re.sub(r"<[^>]+>", "", htext)
                plain = re.sub(r"[^\w\u4e00-\u9fff\s-]", "", plain).strip().lower()
                hid = re.sub(r"\s+", "-", plain) or f"h-{lv}-{len(out)}"
            if lv == 1:
                # h1 作为页面标题，不重复出现在正文里（页首已渲染大标题）
                pass
            elif lv <= 4:
                # h2-h4 均出 id：上游互链锚点有指向 h4 的（如 08-dashboard 小节）
                out.append(f'<h{lv} id="{hid}">{htext}</h{lv}>')
            else:
                out.append(f"<h{lv}>{htext}</h{lv}>")
            i += 1
            continue
        if re.match(r"^(---|\*\*\*)\s*$", t):
            out.append("<hr>")
            i += 1
            continue
        if t.lstrip().startswith("|"):
            buf = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                row = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.match(r"^:?-+:?$", c) for c in row):
                    buf.append(row)
                i += 1
            if buf:
                head = "".join(f"<th>{_md_inline(c, ctx)}</th>" for c in buf[0])
                body = "".join("<tr>" + "".join(f"<td>{_md_inline(c, ctx)}</td>" for c in r) + "</tr>" for r in buf[1:])
                # 表格外包 .tbl 滚动容器：<table> 本体 width:100%（窄屏仍可横向滚动），帮助页表格恒满正文宽
                out.append(f"<div class=\"tbl\"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>")
            continue
        if re.match(r"^\s*([-*]|\d+\.)\s+", t):
            items, ol = [], bool(re.match(r"^\s*\d+\.", t))
            while i < len(lines) and re.match(r"^\s*([-*]|\d+\.)\s+", lines[i]):
                items.append(re.sub(r"^\s*([-*]|\d+\.)\s+", "", lines[i]).strip())
                i += 1
            tag = "ol" if ol else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{_md_inline(x, ctx)}</li>" for x in items) + f"</{tag}>")
            continue
        if t.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i].lstrip(">").strip())
                i += 1
            out.append("<blockquote>" + _md_inline(" ".join(buf), ctx) + "</blockquote>")
            continue
        buf = [t]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,4}\s|```|\||\s*([-*]|\d+\.)\s|>|---)", lines[i]):
            buf.append(lines[i].strip())
            i += 1
        out.append("<p>" + _md_inline(" ".join(buf), ctx) + "</p>")
    body_html = "".join(out)
    title_m = re.search(r"<h1[^>]*>(.*?)</h1>", body_html) or re.match(r"^#\s+(.+)$", src.read_text(encoding="utf-8"), re.M)
    title = re.sub(r"<[^>]+>", "", title_m.group(1)).strip() if title_m else fname
    # 正文里不再重复 h1（模板渲染大标题）
    body_html = re.sub(r"<h1[^>]*>.*?</h1>", "", body_html, count=1)
    upd, ver = _doc_frontmatter(src, ctx["lang"])
    # 页首的「最后更新 / 适用版本」引用块已由模板渲染为标题行 aside，正文里不再重复
    if upd or ver:
        body_html, n_meta = re.subn(
            r"\s*<blockquote>[^<]*(?:最后更新|适用版本|Last updated|Updated|Applies to)[^<]*</blockquote>", "", body_html, count=1)
        if n_meta != 1:
            raise BuildError("render", f"{fname}: 元信息引用块匹配 {n_meta} 处（预期 1）")
    import importlib
    sys.path.insert(0, str(HELP_TEMPLATE_TOOL.parent))
    tpl = importlib.import_module("help_template")
    importlib.reload(tpl)
    return tpl.render_page(
        body_html=body_html, title=title, fname=fname, lang=ctx["lang"],
        header_html=_site_header(chrome["site_prefix"]), docs=docs,
        current_href=current_href, updated=upd, version=ver, chrome=chrome)


def help_meta(path: Path) -> tuple[str, str]:
    """读取 help md，返回 (真实标题, 摘要)"""
    lines = path.read_text(encoding="utf-8").splitlines()
    title = ""
    for ln in lines[:8]:
        m = re.match(r"^#\s+(.+)$", ln.strip())
        if m:
            title = m.group(1).strip()
            break
    digest = ""
    for ln in lines[1:80]:
        t = ln.strip()
        if not t or t.startswith(("#", "|", ">", "```", "- ", "*", "!")):
            continue
        t = re.sub(r"[#*`\[\]]", "", t)
        t = re.sub(r"[\U0001F300-\U0001FAFF☀-➿]", "", t)
        t = re.sub(r"\s+", " ", t).strip()
        if len(t) < 10:
            continue
        digest = (t[:66] + "…") if len(t) > 66 else t
        break
    return title, digest


def discover_help_mds(help_src: Path) -> list[Path]:
    """递归发现 docs/help 下的中文文档（顶层 en/ 英文覆写层不属 zh 集，双语渲染走 en 映射）。
    同名文件跨目录冲突时后者覆盖前者并告警——输出为扁平 help/<stem>.html，不允许重名。"""
    mds = sorted(p for p in help_src.rglob("*.md")
                 if p.is_file() and p.relative_to(help_src).parts[0] != "en")
    if len(mds) < EXPECTED_HELP_MIN:
        raise BuildError("render", f"源仓库 docs/help/ 仅发现 {len(mds)} 篇中文文档"
                                   f"（低于基线 {EXPECTED_HELP_MIN}，疑似上游结构变更）")
    seen: dict[str, Path] = {}
    for p in mds:
        if p.stem in seen and seen[p.stem].parent != p.parent:
            raise BuildError("render", f"help 文档跨目录重名：{seen[p.stem]} 与 {p}（扁平输出会互相覆盖）")
        seen[p.stem] = p
    return mds


def discover_en_docs(help_src: Path, zh_rels: set[str]) -> dict[str, Path]:
    """英文覆写层映射：en/<zh 相对路径>.md → 路径（仅收录有英文版的文档）。"""
    en_dir = help_src / "en"
    out: dict[str, Path] = {}
    if en_dir.is_dir():
        for p in sorted(en_dir.rglob("*.md")):
            rel = p.relative_to(en_dir).as_posix()
            if rel in zh_rels:
                out[rel] = p
    return out


def load_help_catalog(help_src: Path) -> dict | None:
    """读上游目录清单 manifest.json（顺序 / 分组 / 双语标题的真相源）。

    缺失时打印 WARN 并返回 None——构建回退到文件树推断（老结构上游仍可构建），
    但顺序与分组不再有 manifest 保证。
    """
    mf = help_src / "manifest.json"
    if not mf.is_file():
        print("[WARN] upstream/docs/help 缺少 manifest.json，目录清单回退到文件树推断",
              file=sys.stderr)
        return None
    return json.loads(mf.read_text(encoding="utf-8"))


def _doc_key(name: str) -> str:
    """i18n 文档键：manifest name 的 stem（不随编号重排漂移，跨目录唯一）。"""
    return "d" + Path(name).stem.lower()


def _tag_for(group: str, name: str) -> str:
    """卡片标签口径（按分组）：reference/runbooks → manual；附录 README → install；其余 → topic。"""
    if group in ("reference", "runbooks"):
        return "manual"
    if group == "" and Path(name).stem == "README":
        return "install"
    return "topic"


def build_catalog(help_src: Path, mds: list[Path], en_map: dict[str, Path],
                  catalog: dict | None) -> tuple[list[dict], list[str], list[tuple[str, dict]]]:
    """由 manifest（或推断回退）构建文档元数据、分组渲染序与分组标签。

    metas 每项：key/no/label/group/href/en_href/title/title_en/digest/digest_en/tag，
    顺序 = manifest 顺序（回退时 = 文件树排序）。分组渲染序 = manifest groups 顺序，
    附录组（key 为 ""，manifest 里列首位）恒排最后。
    """
    zh_by_rel = {p.relative_to(help_src).as_posix(): p for p in mds}
    if catalog is not None:
        raw = [d for d in catalog.get("docs", []) if d["name"] in zh_by_rel]
        missing = sorted(set(zh_by_rel) - {d["name"] for d in raw})
        if missing:
            raise BuildError("render", "docs/help 存在 manifest 未登记的文档（上游清单与文件树"
                                       f"不一致）：{', '.join(missing)}")
        groups = catalog.get("groups", [])
        group_labels = [(g.get("key", ""), {"zh": g.get("label_zh") or g.get("key") or "附录",
                                            "en": g.get("label_en") or g.get("key") or "Appendix"})
                        for g in groups]
    else:
        raw = [{"name": rel, "group": _doc_group(Path(rel)),
                "title": help_meta(zh_by_rel[rel])[0]} for rel in sorted(zh_by_rel)]
        dirs = sorted({d["group"] for d in raw if d["group"]})
        group_labels = [(k, {"zh": k, "en": k}) for k in dirs] + [("", {"zh": "附录", "en": "Appendix"})]
    group_order = [k for k, _ in group_labels if k] + ([""] if any(k == "" for k, _ in group_labels) else [])

    metas = []
    for e in raw:
        rel = e["name"]
        stem = Path(rel).stem
        title, digest = help_meta(zh_by_rel[rel])
        en_path = en_map.get(rel)
        no = stem.split("-", 1)[0] if stem.split("-", 1)[0].isdigit() else stem
        # 无英文版的文档（如 CHANGELOG）：英文包不能回退中文标题/摘要（英文界面会露出中文）。
        # 标题取 manifest title_en，缺失时用内置英文标题；摘要统一为"仅中文"说明
        en_only = UNTRANSLATED_EN.get(rel)
        if en_path:
            title_en, digest_en = e.get("title_en") or title, help_meta(en_path)[1]
        else:
            title_en = e.get("title_en") or (en_only or {}).get("title") or title
            digest_en = (en_only or {}).get("digest") or f"{title_en} (Chinese only; no English translation yet)"
        metas.append({
            "key": _doc_key(rel), "no": no,
            "label": f"{no} · HELP" if no != stem else stem,
            "group": e.get("group", ""), "href": f"{stem}.html",
            "en_href": f"en/{rel[:-3]}.html" if en_path else None,
            "title": title, "title_en": title_en,
            "digest": digest, "digest_en": digest_en,
            "tag": _tag_for(e.get("group", ""), rel),
        })
    return metas, group_order, group_labels


def _dcard_html(m: dict) -> str:
    return (f'<a class="doc-card" href="help/{m["href"]}" data-proto-id="docs-card-{m["key"]}">\n'
            f'  <span class="no mono">{m["label"]} · <span data-i18n="tag.{m["tag"]}">专题</span></span>\n'
            f'  <span class="tt" data-i18n="{m["key"]}.t">…</span>\n'
            f'  <span class="ds" data-i18n="{m["key"]}.d">…</span>\n'
            f'</a>')


def _group_html(gid: str, cards: list[dict]) -> str:
    ik = "appendix" if gid == "" else gid
    cards_html = "".join(_dcard_html(m) for m in cards)
    return (f'<div class="doc-group" data-proto-id="docs-group-{ik}">\n'
            f'  <h3><span data-i18n="grp.{ik}.t">…</span><span class="cnt">{len(cards)}</span></h3>\n'
            f'  <div class="doc-grid">{cards_html}</div>\n'
            f'</div>')


def _scan_json_object(text: str, start: int) -> int:
    """返回与 text[start]（'{'）配对的闭 '}' 下标（跳过字符串字面量）。"""
    depth, in_str, esc = 0, False, False
    for i in range(start, len(text)):
        ch = text[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return i
    raise BuildError("render", "PROTO_I18N 字典未闭合（真相源漂移）")


def update_i18n_docs(html: str, metas: list[dict],
                     group_labels: list[tuple[str, dict]]) -> str:
    """docs.html 的 PROTO_I18N：zh pack = manifest title + zh 摘要；en pack = title_en
    （回退 zh title）+ en 摘要；分组标签键 grp.<key>.t 由 manifest groups 生成。"""
    marker = "window.PROTO_I18N = "
    pos = html.find(marker)
    if pos < 0:
        raise BuildError("render", "docs.html 缺少 PROTO_I18N 字典")
    start = html.index("{", pos + len(marker))
    end = _scan_json_object(html, start)
    i18n = json.loads(html[start:end + 1])
    fresh_docs = {m["key"] + s for m in metas for s in (".t", ".d")}
    grp_key = lambda g: "grp." + ("appendix" if g == "" else g) + ".t"
    fresh_grp = {grp_key(g) for g, _ in group_labels}
    for lang in ("zh", "en"):
        pack = i18n.get(lang)
        if not isinstance(pack, dict):
            raise BuildError("render", f"PROTO_I18N 缺少 {lang} 字典")
        # 先删失效文档/分组键（集合变化），再原位更新/追加（保持既有键序，diff 最小）
        for key in [k for k in pack if DOC_KEY_RE.match(k) and k not in fresh_docs]:
            del pack[key]
        for key in [k for k in pack if GRP_KEY_RE.match(k) and k not in fresh_grp]:
            del pack[key]
        for m in metas:
            pack[m["key"] + ".t"] = m["title"] if lang == "zh" else (m["title_en"] or m["title"])
            pack[m["key"] + ".d"] = m["digest"] if lang == "zh" else (m["digest_en"] or m["digest"])
        for g, labels in group_labels:
            pack[grp_key(g)] = labels[lang]
    return html[:start] + json.dumps(i18n, ensure_ascii=False) + html[end + 1:]


# 原型 docs.html 的静态分组区块（4 块历史形态）；构建期整块替换为 manifest 驱动的 DOM
_DOC_GROUP_BLOCK_RE = re.compile(
    r'<div class="doc-group" data-proto-id="docs-group-[a-z-]+">.*?</div>\n</div>', re.S)


def rebuild_doc_groups(html: str, metas: list[dict], group_order: list[str]) -> str:
    """原型静态分组区块整块替换：组数 / 组序 / 卡片随 manifest（不再断言 4 块）。"""
    assignment: dict[str, list[dict]] = {g: [] for g in group_order}
    for m in metas:
        assignment.setdefault(m["group"], []).append(m)
    blocks = list(_DOC_GROUP_BLOCK_RE.finditer(html))
    if not blocks:
        raise BuildError("render", "docs.html 未找到文档分组区块（真相源漂移）")
    generated = "".join(_group_html(g, assignment.get(g, [])) for g in group_order)
    return html[:blocks[0].start()] + generated + html[blocks[-1].end():]


def _nav_docs(metas: list[dict], group_order: list[str], lang: str) -> list[dict]:
    """帮助页左侧导航清单：manifest 分组序 × manifest 文档序，标题按页面语言。"""
    out = []
    for g in group_order:
        for m in metas:
            if m["group"] != g:
                continue
            href = m["href"] if lang == "zh" else m["en_href"]
            if not href:
                # 无英文版的文档在英文导航里链到中文页，标题用英文（标明 Chinese only），
                # 不在英文界面露出中文（2026-12-17 用户指令）
                out.append({"href": m["href"], "title": m["title_en"],
                            "group": g, "zh_only": True})
                continue
            out.append({"href": href, "title": m["title"] if lang == "zh" else (m["title_en"] or m["title"]),
                        "group": g})
    return out


_SITE_NAV_I18N_CACHE: dict | None = None


def _site_nav_i18n() -> tuple[dict, dict]:
    """从首页真相源的 PROTO_I18N 提取页头用到的键（nav.* / brand.* / lang.*），返回 (en, zh) 两字典。"""
    global _SITE_NAV_I18N_CACHE
    if _SITE_NAV_I18N_CACHE is not None:
        return _SITE_NAV_I18N_CACHE
    html = (PROTO / "index.html").read_text(encoding="utf-8")
    marker = "window.PROTO_I18N = "
    pos = html.find(marker)
    if pos < 0:
        raise BuildError("render", "首页缺少 PROTO_I18N 字典")
    start = html.index("{", pos + len(marker))
    i18n = json.loads(html[start:_scan_json_object(html, start) + 1])
    keys = [k for k in i18n.get("en", {}) if k.startswith(("nav.", "brand.", "lang."))]
    en = {k: i18n["en"][k] for k in keys}
    zh = {k: i18n.get("zh", {}).get(k, k) for k in keys}
    _SITE_NAV_I18N_CACHE = (en, zh)
    return _SITE_NAV_I18N_CACHE


def _chrome_i18n(group_labels: list[tuple[str, dict]]) -> dict:
    """帮助页 chrome 的 data-i18n 字典（分组标签 + 页内目录 + 相关文档 + 上一篇/下一篇 + 灯箱）。"""
    out: dict[str, dict[str, str]] = {"zh": {}, "en": {}}
    for g, labels in group_labels:
        ik = "appendix" if g == "" else g
        out["zh"][f"grp.{ik}.t"] = labels["zh"]
        out["en"][f"grp.{ik}.t"] = labels["en"]
    # 页头站点导航（从首页真相源的 PROTO_I18N 取 nav.* 两语字典，与主站逐字同源）
    try:
        nav_en, nav_zh = _site_nav_i18n()
        out["en"].update(nav_en)
        out["zh"].update(nav_zh)
    except Exception as exc:  # noqa: BLE001 — 页头字典缺失不阻断构建，退回静态中文
        print(f"[build_site]   WARN：页头导航字典提取失败，帮助页导航保持中文：{exc}")
    for k, (z, e) in {"help.toc": ("本页目录", "On this page"),
                      "help.docs": ("← 文档中心", "← Documentation"),
                      "help.prev": ("上一篇", "Previous"),
                      "help.next": ("下一篇", "Next"),
                      "fig.close": ("关闭 ESC", "Close ESC"),
                      "fig.zoomIn": ("放大", "Zoom in"),
                      "fig.zoomOut": ("缩小", "Zoom out"),
                      "fig.zoomFit": ("适配", "Fit"),
                      "fig.hint": ("滚轮缩放 · 双击 1:1 · 拖拽平移", "Scroll to zoom · double-click for 1:1 · drag to pan")}.items():
        out["zh"][k] = z
        out["en"][k] = e
    return out


def render_docs(tmp: Path) -> dict:
    """双语渲染帮助文档 + docs.html 卡片目录。返回 {"metas","n_zh","n_en"}。"""
    up = resolve_upstream()
    help_src = up["help"]
    if not help_src.is_dir():
        raise BuildError("clone", f"上游副本缺少 docs/help/（{help_src}）")
    mds = discover_help_mds(help_src)
    zh_rels = {p.relative_to(help_src).as_posix() for p in mds}
    en_map = discover_en_docs(help_src, zh_rels)
    catalog = load_help_catalog(help_src)
    metas, group_order, group_labels = build_catalog(help_src, mds, en_map, catalog)
    meta_by_rel = {}
    for e, m in zip([d for d in (catalog or {}).get("docs", []) if d["name"] in zh_rels]
                    if catalog else [{"name": r} for r in sorted(zh_rels)], metas):
        meta_by_rel[e["name"]] = m
    n_en = sum(1 for m in metas if m["en_href"])

    # 语言树内 .md 路径 → 输出页路径（zh 扁平 help/<stem>.html；en 嵌套 help/en/<相对路径>.html）
    zh_lookup = {rel: Path(rel).stem + ".html" for rel in zh_rels}
    en_lookup = {"en/" + rel: "en/" + rel[:-3] + ".html" for rel in en_map}
    # 导航/卡片组序统一走渲染序（附录殿后）：i18n 字典仍按 manifest 原序生成无妨
    ordered_labels = [next(x for x in group_labels if x[0] == g) for g in group_order]
    chrome_common = {"i18n": _chrome_i18n(group_labels), "group_labels": ordered_labels}
    nav_zh = _nav_docs(metas, group_order, "zh")
    nav_en = _nav_docs(metas, group_order, "en")

    for rel in sorted(meta_by_rel):
        md = help_src / rel
        m = meta_by_rel[rel]
        stem = Path(rel).stem
        # zh 页：扁平输出 help/<stem>.html
        ctx = {"lang": "zh", "doc_dir": posixpath.dirname(rel), "page_dir": "",
               "doc_lookup": zh_lookup, "fig_no": 0, "help_src": help_src}
        chrome = {**chrome_common, "site_prefix": "../", "mermaid_prefix": "../",
                  "page_dir": "", "en_href": m["en_href"], "zh_href": m["href"]}
        (tmp / "help" / m["href"]).write_text(
            md_to_html(md, md.name, ctx, docs=nav_zh, current_href=m["href"], chrome=chrome),
            encoding="utf-8")
        # en 页：嵌套输出 help/en/<相对路径>.html（无英文版的文档不出 en 页）
        if not m["en_href"]:
            continue
        en_rel = "en/" + rel
        page_dir = posixpath.dirname(en_rel)
        depth = len([s for s in page_dir.split("/") if s]) + 1  # help/ 之下层数 + help 本身
        prefix = "../" * depth
        ctx = {"lang": "en", "doc_dir": posixpath.dirname(en_rel), "page_dir": page_dir,
               "doc_lookup": en_lookup, "fig_no": 0, "help_src": help_src}
        chrome = {**chrome_common, "site_prefix": prefix, "mermaid_prefix": prefix,
                  "page_dir": page_dir,
                  "en_href": posixpath.relpath(m["en_href"], page_dir),
                  "zh_href": posixpath.relpath(m["href"], page_dir)}
        out_path = tmp / "help" / m["en_href"]
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            md_to_html(help_src / en_rel, (help_src / en_rel).name, ctx,
                       docs=nav_en, current_href=m["en_href"], chrome=chrome),
            encoding="utf-8")
    # 上游随文资源：images/ 截图 + agent 可读索引 llms.txt（CHANGELOG 等文内链接引用）
    for extra in sorted(help_src.glob("*.txt")):
        shutil.copyfile(extra, tmp / "help" / extra.name)
    help_images = help_src / "images"
    if help_images.is_dir():
        (tmp / "help" / "images").mkdir()
        for img in sorted(help_images.iterdir()):
            if img.is_file():
                shutil.copyfile(img, tmp / "help" / "images" / img.name)
    # docs.html：卡片目录（分组 DOM 构建期生成）+ i18n 双语文档键
    docs_file = tmp / "docs.html"
    html = docs_file.read_text(encoding="utf-8")
    html = update_i18n_docs(html, metas, group_labels)
    html = rebuild_doc_groups(html, metas, group_order)
    docs_file.write_text(html, encoding="utf-8")
    return {"metas": metas, "n_zh": len(metas), "n_en": n_en}

# ============================================================ 4b. inject_agents
def inject_agents(index_file: Path) -> int:
    """用上游 agents/*.md 重建首页 03 段的 Agent 卡片、提示词数据与弹窗。

    与 docs 卡片同构：清单不硬编码，随上游 agents 目录自动增删；未登记的新 agent
    归入 ops 阶段并以 slug 为名（不会因为上游新增角色而漏掉）。
    """
    agents_dir = resolve_upstream()["agents"]
    if not agents_dir.is_dir():
        raise BuildError("agents", f"源仓库缺少 agents/ 目录（{agents_dir}）")
    if not (AGENT_TOOLS_DIR / "agents_data.py").is_file():
        raise BuildError("agents", f"缺少渲染工具 {AGENT_TOOLS_DIR}/agents_data.py")
    sys.path.insert(0, str(AGENT_TOOLS_DIR))
    import importlib
    agents_data = importlib.import_module("agents_data")
    inject_agents_mod = importlib.import_module("inject_agents")
    importlib.reload(agents_data); importlib.reload(inject_agents_mod)
    agents = agents_data.load_agents(agents_dir)
    if len(agents) < 10:
        raise BuildError("agents", f"上游 agents/ 仅 {len(agents)} 个（低于基线 10，疑似结构变更）")
    html = index_file.read_text(encoding="utf-8")
    # 提示词全文按需加载：写到产物 assets/agent-prompts.json，不内嵌进 HTML
    html = inject_agents_mod.inject(
        html, agents, GITHUB_AGENT_BASE,
        prompts_path=index_file.parent / "assets" / "agent-prompts.json")
    html = inject_agents_mod.inject_i18n(html)
    index_file.write_text(html, encoding="utf-8")
    return len(agents)


# ============================================================ 5. inject_gh_data
def fmt_num(v: int) -> str:
    """原型口径：>=1000 显示 x.xk，其余原值。"""
    return f"{v / 1000:.1f}k" if v >= 1000 else str(v)


def fetch_gh_counts() -> tuple[list[str], str | None]:
    req = urllib.request.Request(GH_API_URL, headers=_gh_headers())
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return ([fmt_num(data["stargazers_count"]), fmt_num(data["forks_count"]),
                 fmt_num(data["open_issues_count"])], None)
    except Exception as exc:  # 网络/限速/非 200 一律降级，不中断构建
        return ["--", "--", "--"], str(exc)


def inject_gh_data(html: str) -> str:
    marker = '<div class="gh-stats" data-proto-id="comm-gh-stats">'
    start = html.find(marker)
    if start < 0:
        raise BuildError("inject", "community.html 缺少 comm-gh-stats 容器（真相源漂移）")
    end = html.find("\n        </div>", start)
    if end < 0:
        raise BuildError("inject", "comm-gh-stats 容器闭合定位失败")
    window = html[start:end]
    vals, warn = fetch_gh_counts()
    if warn:
        print(f"[WARN] GitHub API 不可达（{warn}），社区数据卡注入 -- 占位，构建继续", file=sys.stderr)
    state = {"i": 0}

    def _repl(m: "re.Match[str]") -> str:
        state["i"] += 1
        if state["i"] <= 3:
            return m.group(1) + vals[state["i"] - 1] + m.group(3)
        return m.group(0)  # 第 4 格为语言静态值（Python），不动

    window = re.sub(r'(<div class="v num">)([^<]*)(</div>)', _repl, window)
    if state["i"] < 4:
        raise BuildError("inject", f"comm-gh-stats 容器内仅 {state['i']} 处数据格（预期 4）")
    html = html[:start] + window + html[end:]
    return html


# 近期动态：两仓库最近 N 个 GitHub Release（构建时注入；API 不可达时兜底行，构建不失败）。
# (i18n 键段 road.<key>.label, 仓库 slug, 分组标题 zh 兜底文案)
GH_RELEASE_REPOS: tuple[tuple[str, str, str], ...] = (
    ("fenix", "fenixsoft/fenix-harness", "Fenix · 框架本体"),
    ("plugins", "fenixsoft/dsh-plugins", "dsh-plugins · DeepSeek Harness 插件"),
)
GH_RELEASES_PER_REPO = 3
_RELEASE_LIST_MARKER = '<div class="rv" data-proto-id="comm-releases-list">'
_RELEASE_LINKS_MARKER = '\n      <p class="rellinks"'
_COMPARE_RE = re.compile(r"https://github\.com/[^/\s]+/[^/\s]+/compare/([^\s)\"']+)")


_REL_ITEM_MAX = 3     # 每个 Release 在官网最多带几条变更摘要
_REL_TEXT_MAX = 110   # 单条摘要截断长度（字符）


def _rel_inline(text: str) -> str:
    """Release 正文的最小 Markdown 子集 → HTML：整体转义后还原行内代码与粗体。"""
    s = _esc(text)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    return s


def _clip(text: str, limit: int = _REL_TEXT_MAX) -> str:
    return text if len(text) <= limit else text[:limit - 1].rstrip() + "…"


_REL_SPLIT = "---"   # 双语正文的分隔线（中文在前、英文在后）


def _split_bilingual(body: str) -> tuple[str, str | None]:
    """把 Release 正文拆成 (中文段, 英文段)：以单独一行 ``---`` 为界；没有分隔线
    时英文段为 None（官网两种语言都显示同一段）。"""
    lines = (body or "").splitlines()
    for i, raw in enumerate(lines):
        if raw.strip() == _REL_SPLIT:
            en = "\n".join(lines[i + 1:]).strip()
            return "\n".join(lines[:i]).strip(), (en or None)
    return (body or "").strip(), None


def _release_summary(body: str, tag: str) -> tuple[str, list[str]]:
    """从 Release 正文的一种语言段取 (首行定位, 变更条目)，供官网「近期动态」摘要展示。

    正文按仓库约定写：首行一句话定位本版、"## 变更 / Changes" 下 "- " 条目、
    "## 兼容 / Compatibility" 段（升级前看 Release 页，不上官网）。定位行去掉与
    版本胶囊重复的 "tag：" 前缀。没有结构的正文退化为：首行作定位、其后 "- " 条目
    或段落作摘要；"**Full Changelog**" 行一律丢弃（对比链接单独渲染）。破折号
    「——」不进官网：定位行改冒号衔接，条目改逗号（源头约定见各仓 AGENTS/CLAUDE）。
    """
    title, items = "", []
    in_compat = False
    for raw in (body or "").splitlines():
        line = raw.strip()
        if not line or line.startswith("**Full Changelog**"):
            continue
        if line.startswith("## "):
            h = line[3:].lower()
            in_compat = "兼容" in line or "compat" in h
            continue
        if line.startswith("#"):
            if not title:
                title = line.lstrip("#").strip()
            continue
        if in_compat or line.startswith(("兼容：", "兼容:", "Compatibility:", "compatibility:")):
            continue
        if line.startswith("- "):
            item = line[2:].strip()
            if item.endswith(("：", ":")):      # 「插件内容：」之类的小标签行，不带内容
                continue
            if len(items) < _REL_ITEM_MAX + 1:   # 多收一条：首条「用途」可能升格为标题
                items.append(_clip(item))
        elif not items and not title:
            title = _clip(line)
    if title.startswith(tag):
        title = title[len(tag):].lstrip("：:").strip()
    if title in ("版本说明", "Version notes", "版本说明。"):
        title = ""
    # 无有效标题时，「用途：」/「概述：」条目升格为定位行
    if not title and items and items[0].startswith(("用途：", "用途:", "概述：", "概述:")):
        title = items[0].split("：" if "：" in items[0] else ":", 1)[1].strip()
        items = items[1:]
    title = title.replace("——", "：").replace("—", "：")
    items = [it.replace("——", "，").replace("—", "，") for it in items]
    return _clip(title, 140), items[:_REL_ITEM_MAX]


def fetch_gh_releases() -> tuple[list[dict] | None, str | None]:
    """拉取两仓库最近 N 个 Release → [{"key", "label", "releases": [...]}]。

    每 release 取 tag / 发布日期（UTC 日期）/ release 页链接 / 正文里自动生成的
    "Full Changelog" 对比链接（拆出上一版 tag）/ 正文摘要（_release_summary）。
    任一请求失败（网络/限速/非 200）整体降级为 (None, 原因)，与 fetch_gh_counts
    同口径：不中断构建。
    """
    groups: list[dict] = []
    for key, slug, label in GH_RELEASE_REPOS:
        req = urllib.request.Request(
            f"https://api.github.com/repos/{slug}/releases?per_page={GH_RELEASES_PER_REPO}",
            headers=_gh_headers())
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001 —— 网络/限速/非 200 一律降级
            return None, f"{slug}: {exc}"
        releases: list[dict] = []
        for rel in data if isinstance(data, list) else []:
            if not isinstance(rel, dict) or rel.get("draft"):
                continue
            tag = str(rel.get("tag_name") or "").strip()
            if not tag:
                continue
            m = _COMPARE_RE.search(rel.get("body") or "")
            compare = m.group(1) if m else ""
            prev, sep, cur = compare.partition("...")
            zh_body, en_body = _split_bilingual(rel.get("body") or "")
            zh_title, zh_items = _release_summary(zh_body, tag)
            en_title, en_items = _release_summary(en_body, tag) if en_body else ("", [])
            releases.append({
                "tag": tag,
                "date": str(rel.get("published_at") or "")[:10],
                "url": rel.get("html_url") or f"https://github.com/{slug}/releases/tag/{tag}",
                "prev": prev if (sep and cur) else "",
                "compare": f"https://github.com/{slug}/compare/{compare}" if compare else "",
                "zh": {"title": zh_title, "items": zh_items},
                "en": {"title": en_title, "items": en_items},
            })
        groups.append({"key": key, "label": label, "releases": releases})
    return groups, None


RELEASE_I18N_UPDATES: dict[str, dict[str, str]] = {"zh": {}, "en": {}}


def _release_body_html(r: dict, lang: str) -> str:
    """单个 Release 在一种语言下的内容块：标题 / 变更条目 / 对比链接 + 日期。

    标题 = 该语言正文的首行定位；没有时退化为日期（日期不再重复出现）。
    """
    note = r[lang]
    date, tag = _esc(r["date"]), _esc(r["tag"])
    title = _rel_inline(note["title"]) if note["title"] else ""
    items = "".join(f'<p class="rel-item">{_rel_inline(it)}</p>' for it in note["items"])
    cmp_html = ""
    if r["compare"]:
        date_html = f'<span class="rel-date"> · {date}</span>' if title else ""
        label = "变更" if lang == "zh" else "Changes"
        cmp_html = (f'<p class="rel-meta"><span data-i18n="road.compare">{label}</span>'
                    f'<a class="cmp" href="{_esc(r["compare"])}" '
                    f'target="_blank" rel="noopener">{_esc(r["prev"])} → {tag}</a>'
                    f'{date_html}</p>')
    return f'<h3>{title or date}</h3>{items}{cmp_html}'


def update_i18n_releases(html: str, updates: dict[str, dict[str, str]]) -> str:
    """把 Release 内容块写进 community.html 的 PROTO_I18N（键 rel.<组>.<tag>）。

    先清掉两包里陈旧的 rel.* 键（仓库版本集合随构建变化），再按语言原位写入。
    """
    marker = "window.PROTO_I18N = "
    pos = html.find(marker)
    if pos < 0:
        raise BuildError("inject", "community.html 缺少 PROTO_I18N 字典（真相源漂移）")
    start = html.index("{", pos + len(marker))
    end = _scan_json_object(html, start)
    i18n = json.loads(html[start:end + 1])
    for lang in ("zh", "en"):
        pack = i18n.get(lang)
        if not isinstance(pack, dict):
            raise BuildError("inject", f"PROTO_I18N 缺少 {lang} 字典")
        for key in [k for k in pack if k.startswith("rel.")]:
            del pack[key]
        pack.update(updates[lang])
    return html[:start] + json.dumps(i18n, ensure_ascii=False) + html[end + 1:]


def render_release_rows(groups: list[dict] | None) -> tuple[str, int]:
    """生成 comm-releases-list 容器内的行（缩进 8 空格），返回 (HTML, 行数)。

    groups 为 None 时渲染兜底行：每仓库一行、直链其 Releases 页——构建时 API
    不可达的诚实提示，不再展示写死的陈旧版本。分组标题 / 「变更」标签经
    data-i18n 随语言切换；tag / 日期 / 链接语言中立。
    """
    rows: list[str] = []
    if groups is None:
        RELEASE_I18N_UPDATES.clear()
        RELEASE_I18N_UPDATES.update({"zh": {}, "en": {}})
        for _key, slug, _label in GH_RELEASE_REPOS:
            page = _esc(f"https://github.com/{slug}/releases")
            rows.append(
                '<div class="roadrow"><span class="ver">--</span><div>'
                '<h3 data-i18n="road.unavailable">构建时无法获取 GitHub Releases，'
                f'请直接在 GitHub 查看</h3><p><a href="{page}" target="_blank" '
                f'rel="noopener">{page}</a></p></div></div>')
        return "\n".join("        " + r for r in rows), len(rows)
    out: list[str] = []
    n = 0
    i18n_updates: dict[str, dict[str, str]] = {"zh": {}, "en": {}}
    for g in groups:
        out.append('        <div class="relgroup">')
        out.append(f'          <div class="relgrouplbl" data-i18n="road.{g["key"]}.label">'
                   f'{_esc(g["label"])}</div>')
        for r in g["releases"]:
            n += 1
            tag, date = _esc(r["tag"]), _esc(r["date"])
            url = _esc(r["url"])
            key = f'rel.{g["key"]}.{r["tag"]}'
            # 两种语言各生成一份内容块：zh 写进标记，en 进 i18n 字典，随界面语言切换；
            # 英文段缺失（旧说明只有中文）时英文界面回落中文内容
            zh_html = _release_body_html(r, "zh")
            en_html = _release_body_html(r, "en") if r["en"]["title"] or r["en"]["items"] else zh_html
            for lang, html in (("zh", zh_html), ("en", en_html)):
                i18n_updates[lang][key] = html
            out.append(
                f'          <div class="roadrow"><span class="ver">'
                f'<a href="{url}" target="_blank" rel="noopener">{tag}</a></span>'
                f'<div data-i18n-html="{key}">{zh_html}</div></div>')
        out.append("        </div>")
    RELEASE_I18N_UPDATES.clear()
    RELEASE_I18N_UPDATES.update(i18n_updates)
    return "\n".join(out), n


def inject_releases(html: str) -> str:
    """整体替换 community.html「近期动态」容器内容为真实 Release 行。

    容器闭合锚定在紧随其后的 <p class="rellinks">（真相源漂移即 BuildError）；
    容器打上 data-release-rows 供 verify 核对（兜底行亦计数）。
    """
    start = html.find(_RELEASE_LIST_MARKER)
    if start < 0:
        raise BuildError("inject", "community.html 缺少 comm-releases-list 容器（真相源漂移）")
    stop = html.find(_RELEASE_LINKS_MARKER, start)
    if stop < 0:
        raise BuildError("inject", "community.html 缺少 rellinks 链接段（真相源漂移）")
    close = html.rfind("</div>", start, stop)
    if close < 0:
        raise BuildError("inject", "comm-releases-list 容器闭合定位失败")
    groups, warn = fetch_gh_releases()
    if warn:
        print(f"[WARN] GitHub Releases API 不可达（{warn}），近期动态注入兜底行，构建继续",
              file=sys.stderr)
    body, n_rows = render_release_rows(groups)
    head = html[:start] + _RELEASE_LIST_MARKER.replace(">", f' data-release-rows="{n_rows}">', 1)
    out = head + "\n" + body + "\n      " + html[close:]
    return update_i18n_releases(out, RELEASE_I18N_UPDATES)


# ============================================================ 6. verify + smoke
# 资源引用：src/href；data-i18n-href（语言跟随链接，"zh目标|en目标"）两段都校验存在
REF_RE = re.compile(r'(?:src|href)="([^"]+)"|data-i18n-(?:href|src)="([^"|]+)\|([^"]+)"')   # 双路径属性（href / src）两段都校验
_RAW_MD_IMG_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
# 连续截图图库产物：列数变量 + 卡身序列（卡内不嵌套 figure，非贪婪到首个 </figure> 即一卡）
_GALLERY_RE = re.compile(
    r'<div class="help-gallery" style="--cols:(\d+);--cols-narrow:(\d+)">((?:<figure\b.*?</figure>)*)</div>',
    re.S)
_ID_RE = re.compile(r'id="([^"]+)"')


def verify(dist: Path, counts: dict) -> None:
    """产物完整性：页数（zh + en）、资源引用、页内锚点、lang 属性、渲染残留。"""
    pages = sorted(dist.glob("*.html"))
    helps = sorted((dist / "help").glob("*.html"))
    en_pages = sorted((dist / "help" / "en").rglob("*.html"))
    problems: list[str] = []
    index_has_agents = 'data-agent-slug=' in (dist / "index.html").read_text(encoding="utf-8")
    # 近期动态必须已注入 Release 行（真实行或 API 不可达的兜底行均计数）
    m_rows = re.search(r'data-release-rows="(\d+)"', (dist / "community.html").read_text(encoding="utf-8"))
    if not m_rows or int(m_rows.group(1)) < 1:
        problems.append("community.html 近期动态未注入 Release 行（comm-releases-list 真相源漂移）")
    if len(pages) != len(PAGES):
        problems.append(f"一级页数量 {len(pages)}（预期 {len(PAGES)}）")
    if len(helps) != counts["zh"]:
        problems.append(f"help 页数量 {len(helps)}（预期 {counts['zh']}，与 manifest/zh 文档数一致）")
    if len(en_pages) != counts["en"]:
        problems.append(f"help/en 页数量 {len(en_pages)}（预期 {counts['en']}，与英文覆写层数一致）")
    ids_cache: dict[Path, set[str]] = {}

    def _ids(p: Path) -> set[str]:
        if p not in ids_cache:
            try:
                ids_cache[p] = set(_ID_RE.findall(p.read_text(encoding="utf-8")))
            except OSError:
                ids_cache[p] = set()
        return ids_cache[p]

    for page in pages + helps + en_pages:
        rel = page.relative_to(dist).as_posix()
        text = page.read_text(encoding="utf-8")
        refs = []
        for m in REF_RE.finditer(text):
            refs.extend([g for g in m.groups() if g])
        for ref in refs:
            if ref.startswith("#"):
                # 同页锚点也要存在（如 TOC / 交叉引用 #…）
                frag = ref[1:]
                if frag and frag not in _ids(page):
                    problems.append(f"{rel} -> {ref}（页内锚点不存在）")
                continue
            if ref.startswith(("http://", "https://", "mailto:", "data:")):
                continue
            target, _, frag = ref.partition("#")
            target = target.split("?", 1)[0]
            if not target:
                if frag and frag not in _ids(page):
                    problems.append(f"{rel} -> {ref}（页内锚点不存在）")
                continue
            if not (page.parent / target).exists():
                problems.append(f"{rel} -> {ref}")
            elif frag:
                tp = (page.parent / target).resolve()
                if tp.suffix == ".html" and tp.is_file() and frag not in _ids(tp):
                    problems.append(f"{rel} -> {ref}（目标页锚点不存在）")
        # lang 属性：help/en/ 下恒为 en，其余帮助页恒为 zh-CN（不参与默认语言英文化）
        if rel.startswith("help/"):
            got = re.search(r'<html lang="([^"]+)"', text[:400])
            expected = "en" if rel.startswith("help/en/") else "zh-CN"
            if not got or got.group(1) != expected:
                problems.append(f"{rel} lang={got.group(1) if got else '缺失'}（预期 {expected}）")
        # 渲染残留：未转换的 markdown 图片 / 缺 vendor 脚本的 mermaid 块
        if _RAW_MD_IMG_RE.search(text):
            problems.append(f"{rel} 残留未转换的 markdown 图片 ![…](…)")
        if '<pre class="mermaid">' in text and "mermaid.min.js" not in text:
            problems.append(f"{rel} 存在 mermaid 块但缺 vendor 脚本引用")
        # 连续截图图库结构：列数 2–4、窄屏列数 = min(列数, 2)、每库 ≥2 卡（build 期口径）
        if rel.startswith("help/"):
            for gcols, gnarrow, gbody in _GALLERY_RE.findall(text):
                cards = gbody.count("<figure")
                if not 2 <= int(gcols) <= 4 or int(gnarrow) != min(int(gcols), 2) or cards < 2:
                    problems.append(f"{rel} 图库结构异常（cols={gcols}, narrow={gnarrow}, cards={cards}）")
    if (dist / "annotator.js").exists():
        problems.append("annotator.js 不应出现在产物中")
    # 帮助页不得含行内代码泄漏的伪标签（如 <number>、<title> 占位符）：未知元素会吞掉后续 <script>，
    # 使 i18n/灯箱失效（2026-12-17 线上 07 篇页头中文事故）；也防止 code 内容被当作 HTML 注入
    pseudo = re.compile(r"<(?!/?(?:a|abbr|b|blockquote|br|code|div|em|figcaption|figure|h[1-6]|hr|i|img|li|nav|ol|p|pre|span|strong|table|tbody|td|th|thead|tr|ul|svg|g|path|rect|line|circle|polyline|polygon|marker|defs|text|tspan|title|desc|use|button|article|aside|header|main|section|html|head|body|meta|link|script|style)\b)[a-zA-Z][a-zA-Z0-9_-]*[\s>]")
    for page in helps + en_pages:
        html = page.read_text(encoding="utf-8")
        body = html[html.find("<body"):] if "<body" in html else html
        body = re.sub(r"<script\b.*?</script>", "", body, flags=re.S)
        body = re.sub(r"<style\b.*?</style>", "", body, flags=re.S)
        m = pseudo.search(body)
        if m:
            problems.append(f"{page.relative_to(dist)} 行内代码泄漏伪标签 {m.group(0).strip()!r}（应经 HTML 转义）")
    # 按需加载的提示词 JSON：页面 JS 会 fetch 它，缺失即点击卡片报错
    prompts_json = dist / "assets" / "agent-prompts.json"
    if index_has_agents and not prompts_json.is_file():
        problems.append("assets/agent-prompts.json 缺失（首页 Agent 卡片按需加载依赖它）")
    if problems:
        raise BuildError("verify", "产物完整性校验失败:\n  " + "\n  ".join(problems[:30]))


def smoke(dist: Path) -> None:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    proc = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1",
         "--directory", str(dist)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{port}"
    try:
        ready = False
        for _ in range(25):
            try:
                urllib.request.urlopen(base + "/index.html", timeout=1.5).read(64)
                ready = True
                break
            except Exception:
                time.sleep(0.2)
        if not ready:
            raise BuildError("smoke", "本地 http.server 未就绪")
        help_pages = sorted(p.name for p in (dist / "help").glob("*.html"))[:3]
        en_help_pages = sorted(p.relative_to(dist).as_posix()
                               for p in (dist / "help" / "en").rglob("*.html"))[:2]
        must_200 = ([f"/{p}" for p in PAGES]
                    + [f"/help/{h}" for h in help_pages]
                    + [f"/{h}" for h in en_help_pages]
                    + ["/logo-64.png", "/mermaid.min.js", f"/assets/{EXPECTED_ASSETS[0]}"])
        for path in must_200:
            try:
                code = urllib.request.urlopen(base + path, timeout=5).status
            except Exception as exc:
                raise BuildError("smoke", f"{path} 探测失败: {exc}")
            if code != 200:
                raise BuildError("smoke", f"{path} HTTP {code}（预期 200）")
        try:
            urllib.request.urlopen(base + "/annotator.js", timeout=5)
            raise BuildError("smoke", "annotator.js 不应可访问（净化失败）")
        except urllib.error.HTTPError as exc:
            if exc.code != 404:
                raise BuildError("smoke", f"annotator.js HTTP {exc.code}（预期 404）")
        # zh + en 帮助页正文断言：HTTP 取回页面，<title> 与 figure 题注（图-N / Figure N）存在
        for tree in ("help", "help/en"):
            pick = None
            for p in sorted((dist / tree).rglob("*.html")):
                if "<figure" in p.read_text(encoding="utf-8"):
                    pick = p.relative_to(dist).as_posix()
                    break
            if pick is None:
                raise BuildError("smoke", f"{tree}/ 下找不到含图（figure）的帮助页")
            body = urllib.request.urlopen(base + "/" + pick, timeout=5).read().decode("utf-8")
            tm = re.search(r"<title>([^<]*)</title>", body)
            if not tm or "Fenix Harness" not in tm.group(1):
                raise BuildError("smoke", f"/{pick} 标题异常（{tm.group(1) if tm else '缺失'}）")
            if not re.search(r"<figcaption>(图-\d|Figure \d)", body):
                raise BuildError("smoke", f"/{pick} 缺 figure 题注（图-N / Figure N）")
            # 连续截图图库：有则校验结构（列数 2–4、≥2 卡、题注前缀随页）；当前文档集没有
            # 图库只 WARN 不拦——上游文档是否成库由 Fenix Harness 侧集成测试守，构建期只验渲染产物
            gal = None
            for p in sorted((dist / tree).rglob("*.html")):
                txt = p.read_text(encoding="utf-8")
                if 'class="help-gallery"' in txt:
                    gal = (p.relative_to(dist).as_posix(), txt)
                    break
            if gal is None:
                print(f"[WARN] {tree}/ 下没有含连续截图图库的帮助页，跳过图库结构断言")
            else:
                gm = _GALLERY_RE.search(gal[1])
                if not gm or not 2 <= int(gm.group(1)) <= 4 or gm.group(3).count("<figure") < 2:
                    raise BuildError("smoke", f"/{gal[0]} 图库结构异常（cols={gm.group(1) if gm else '缺失'}）")
                if not re.search(r"<figcaption title=\"(图-\d|Figure \d)", gm.group(3)):
                    raise BuildError("smoke", f"/{gal[0]} 图库卡缺题注（图-N / Figure N）")
        print(f"[build_site] 冒烟通过：五页 + {len(help_pages)} 篇 zh help 页 + "
              f"{len(en_help_pages)} 篇 en help 页 200，annotator.js 404，zh/en 图文页题注与连续截图图库断言通过")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


# ============================================================ main
def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass

    print("[build_site] 1/6 preflight：校验原型真相源与净化标记")
    preflight()

    if TMP.exists():
        shutil.rmtree(TMP)
    print("[build_site] 2/6 stage：复制五页与静态资源到临时产物目录")
    stage(TMP)

    print("[build_site] 3/6 sanitize：净化仿样横幅 / annotator / 配色 dock")
    for name in PAGES:
        path = TMP / name
        path.write_text(sanitize(path.read_text(encoding="utf-8"), name), encoding="utf-8")

    print("[build_site] 4/6 render_docs：同步 Fenix Harness 源仓库并渲染帮助文档（中英双语）")
    rendered = render_docs(TMP)
    print(f"[build_site]   渲染 help/{rendered['n_zh']} 篇 + help/en/{rendered['n_en']} 篇，"
          f"docs.html 卡片同步 {rendered['n_zh']} 篇真实文档")

    print("[build_site] 4b. inject_agents：按上游 agents/*.md 重建首页 Agent 卡片与提示词")
    n_agents = inject_agents(TMP / "index.html")
    print(f"[build_site]   首页 Agent 卡片 {n_agents} 张（含系统提示词弹窗）")

    print("[build_site] 5/6 inject_gh_data：注入 GitHub 仓库真实数据")
    cfile = TMP / "community.html"
    cfile.write_text(inject_gh_data(cfile.read_text(encoding="utf-8")), encoding="utf-8")
    print("[build_site] 5b. inject_releases：注入两仓库最近 3 个 GitHub Release（近期动态）")
    cfile.write_text(inject_releases(cfile.read_text(encoding="utf-8")), encoding="utf-8")

    print("[build_site] 6/6 verify：资源引用完整性 + 本地冒烟")
    verify(TMP, {"zh": rendered["n_zh"], "en": rendered["n_en"]})
    if DIST.exists():
        shutil.rmtree(DIST)
    TMP.rename(DIST)  # 全部成功才产出 site/dist，不产残缺站点
    smoke(DIST)

    files = [p for p in DIST.rglob("*") if p.is_file()]
    total = sum(p.stat().st_size for p in files)
    print(f"[build_site] 产物清单：site/dist 共 {len(files)} 个文件，{total / 1024:.1f} KB")
    print("[build_site] 构建完成 ✓")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BuildError as exc:
        print(f"[build_site] 构建失败 · {exc.step} 步骤：{exc.msg}", file=sys.stderr)
        if TMP.exists():
            shutil.rmtree(TMP, ignore_errors=True)  # 不产出残缺 site/dist
        sys.exit(1)
