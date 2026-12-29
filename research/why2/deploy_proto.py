#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""deploy_proto.py · 构建 why2.html 并部署到原型草稿目录，输出第 N 轮访问地址。

用法：python3 research/why2/deploy_proto.py --round 2
步骤：build_why2.main() → 复制为 .fenix/prototypes/<spec>/index.html（站内跨页链接改指线上站）
      → 同步 logo-64.png 与 skill 的 annotator.js → proto_serve.py 算出本机地址 → 按
      ~/.agents/AGENTS.md「原型访问地址」换成 http://home.icyfenix.cn:8787 → 探测 HTTP 200。
"""
import argparse, json, re, shutil, subprocess, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = "website-why-page-rewrite"
DRAFT = ROOT / ".fenix" / "prototypes" / SPEC
PUBLIC = "http://home.icyfenix.cn:8787"
LIVE = "https://dev.icyfenix.cn/"

ap = argparse.ArgumentParser()
ap.add_argument("--round", type=int, required=True)
ap.add_argument("--spec", default=SPEC)
args = ap.parse_args()

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_why2  # noqa: E402
if build_why2.main() != 0:
    sys.exit("build failed")

DRAFT.mkdir(parents=True, exist_ok=True)
src = (ROOT / "specs" / "website-home-primary-pages" / "prototype" / "why2.html").read_text(encoding="utf-8")
src = re.sub(r'href="(index\.html#quickstart|index\.html|docs\.html|capabilities\.html|community\.html)"',
             lambda m: 'href="' + LIVE + m.group(1) + '"', src)
src = src.replace('href="why.html"', 'href="index.html"')
assert '<script src="annotator.js" defer></script>' in src
# 原型预览时隐藏仿样横幅与配色 dock（站点构建会净化；这里只是让预览不显示，不改真相源）
src = src.replace('</style>', '</style>\n<style id="preview-hide">.proto-banner,.pal-dock{display:none!important}</style>', 1)
(DRAFT / "index.html").write_text(src, encoding="utf-8")
shutil.copyfile(ROOT / "specs" / "website-home-primary-pages" / "prototype" / "logo-64.png", DRAFT / "logo-64.png")
shutil.copyfile("/root/.claude/skills/fenix-prototype/assets/annotator.js", DRAFT / "annotator.js")

r = subprocess.run([sys.executable, "/root/.claude/skills/fenix-prototype/scripts/proto_serve.py",
                    "--project", "/root/fenix-website", "--spec", args.spec, "--round", str(args.round), "--json"],
                   capture_output=True, text=True)
if r.returncode != 0:
    sys.exit(f"proto_serve failed ({r.returncode}):\n{r.stdout}\n{r.stderr}")
info = json.loads(r.stdout)
url = info["url"].replace("http://127.0.0.1:8787", PUBLIC)
with urllib.request.urlopen(urllib.request.Request(url, method="GET"), timeout=15) as resp:
    code = resp.status
print(f"deployed → {DRAFT}")
print(f"round {args.round} url: {url}  (HTTP {code})")
sys.exit(0 if code == 200 else 1)
