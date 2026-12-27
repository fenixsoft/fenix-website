#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_help_readme.py · 帮助中心 README 页（help/README.html）原型生成器

用网站真实管线渲染（build_site.md_to_html + 草稿副本 generator/help_template.py + 上游
docs/help/*.md + manifest 导航），README 页注入 data-proto-id 锚点（help-readme-*）与批注器；
其余帮助页（zh + en）按同一模板一并渲染进草稿目录，使草稿内的站内链接都能打开。

改模板：改 generator/help_template.py（草稿副本），重跑即重建。
入库：help_template.py 的差异回写 tools/help_template.py；表格 .tbl 包裹同步加到 build_site.md_to_html；
README 正文改动回写上游 Fenix Harness docs/help/README.md（fenix-docs 契约）。
用法：python3 generator/build_help_readme.py
"""
import base64
import importlib.util
import pathlib
import posixpath
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
HERE = pathlib.Path(__file__).resolve().parent
OUT_DIR = ROOT / ".fenix/prototypes/help-readme-page"
OUT = OUT_DIR / "index.html"
HELP_SRC = ROOT / "upstream/docs/help"
LOGO = ROOT / "specs/website-home-primary-pages/prototype/logo-64.png"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def main():
    sys.path.insert(0, str(ROOT))
    bs = load("build_site", ROOT / "build_site.py")
    # build_site reloads `help_template` from HELP_TEMPLATE_TOOL.parent → point it at the draft copy
    bs.HELP_TEMPLATE_TOOL = HERE / "help_template.py"
    sys.modules.pop("help_template", None)
    sys.path.insert(0, str(HERE))

    help_src = HELP_SRC
    mds = bs.discover_help_mds(help_src)
    zh_rels = {p.relative_to(help_src).as_posix() for p in mds}
    en_map = bs.discover_en_docs(help_src, zh_rels)
    catalog = bs.load_help_catalog(help_src)
    metas, group_order, group_labels = bs.build_catalog(help_src, mds, en_map, catalog)
    meta_by_rel = {}
    for e, m in zip([d for d in (catalog or {}).get("docs", []) if d["name"] in zh_rels]
                    if catalog else [{"name": r} for r in sorted(zh_rels)], metas):
        meta_by_rel[e["name"]] = m
    zh_lookup = {rel: Path(rel).stem + ".html" for rel in zh_rels}
    en_lookup = {"en/" + rel: "en/" + rel[:-3] + ".html" for rel in en_map}
    ordered_labels = [next(x for x in group_labels if x[0] == g) for g in group_order]
    chrome_common = {"i18n": bs._chrome_i18n(group_labels), "group_labels": ordered_labels}
    nav_zh = bs._nav_docs(metas, group_order, "zh")
    nav_en = bs._nav_docs(metas, group_order, "en")
    logo = base64.b64encode(LOGO.read_bytes()).decode()

    def render(rel: str, lang: str) -> str:
        """Mirror build_site.render_docs' chrome for one page: links come out page-relative already."""
        m = meta_by_rel[rel]
        if lang == "zh":
            ctx = {"lang": "zh", "doc_dir": posixpath.dirname(rel), "page_dir": "", "doc_lookup": zh_lookup, "fig_no": 0, "help_src": help_src}
            chrome = {**chrome_common, "site_prefix": "/help/../", "mermaid_prefix": "/help/", "page_dir": "",
                      "en_href": m["en_href"], "zh_href": m["href"]}
            return bs.md_to_html(help_src / rel, pathlib.Path(rel).name, ctx, docs=nav_zh, current_href=m["href"], chrome=chrome)
        en_rel = "en/" + rel
        page_dir = posixpath.dirname(en_rel)
        depth = len([x for x in page_dir.split("/") if x]) + 1
        prefix = "../" * depth
        ctx = {"lang": "en", "doc_dir": posixpath.dirname(en_rel), "page_dir": page_dir, "doc_lookup": en_lookup, "fig_no": 0, "help_src": help_src}
        chrome = {**chrome_common, "site_prefix": "/help/" + prefix, "mermaid_prefix": "/help/" + prefix, "page_dir": page_dir,
                  "en_href": posixpath.relpath(m["en_href"], page_dir), "zh_href": posixpath.relpath(m["href"], page_dir)}
        return bs.md_to_html(help_src / en_rel, rel, ctx, docs=nav_en, current_href=m["en_href"], chrome=chrome)

    def finish(html: str, out_path: pathlib.Path) -> str:
        """Site-root assets → absolute (served by the tunnel); doc images → deployed /help/ path; zh-only; banner; annotator; logo.
        Help-page links are left untouched: the template already emits them page-relative, and every page exists in the draft."""
        html = html.replace('"/help/../', '"/')                                   # site root (docs.html, logo, mermaid)
        html = re.sub(r'(src)="(?!/|https?:|data:)([A-Za-z0-9_./-]+\.(?:png|jpg|jpeg|gif|svg|webp))"',
                      lambda mm: _rel_asset(mm.group(2), out_path), html)
        html = html.replace("if(pref!==pageLang){ var target=pref==='zh'?zhHref:enHref; if(target){ location.replace(target); } }",
                            "/* proto: no language redirect */")
        html = html.replace("var pref='en';", "var pref='zh';")
        html = html.replace('src="/logo-64.png"', 'src="data:image/png;base64,' + logo + '"')
        banner = ('<div class="proto-plain-banner" role="note" data-proto-id="proto-plain-banner">仿样原型 · 视觉参照、无约束力'
                  '<span>帮助页模板 · 不进入 UI 真相源绑定</span></div>\n')
        css = ('<style id="proto-css">.proto-plain-banner{position:relative;z-index:101;background:#111;color:#fff;font:12px/1.5 ui-monospace,Consolas,monospace;'
               'letter-spacing:.04em;padding:.42rem 1rem;text-align:center}.proto-plain-banner span{color:#a2acb9;margin-left:.75rem}'
               '.proto-sec{display:block}</style>\n')
        html = html.replace('</head>', css + '</head>', 1)
        html = html.replace('<body>', '<body>\n' + banner, 1)
        depth = 0 if out_path.parent == OUT_DIR else len([q for q in out_path.parent.relative_to(OUT_DIR).parts if q != "."])
        html = html.replace('</body>', '<script src="' + '../' * depth + 'annotator.js" defer></script>\n</body>', 1)
        return html

    def _rel_asset(src: str, out_path: pathlib.Path) -> str:
        """Doc images are emitted page-relative (images/x.png); copy the upstream images into the draft so the
        same relative path resolves there too (live site: help/images/x.png)."""
        return 'src="' + src + '"'

    # ---- README page with anchors
    html = render("README.md", "zh")
    html = html.replace('<header class="site"', '<header class="site" data-proto-id="help-readme-header"', 1)
    html = html.replace('<nav class="side"', '<nav class="side" data-proto-id="help-readme-sidenav"', 1)
    html = html.replace('<div class="title-row">', '<div class="title-row" data-proto-id="help-readme-title">', 1)
    html = html.replace('<article>', '<article data-proto-id="help-readme-article">', 1)
    parts = re.split(r'(?=<h2\b)', html)
    out = [parts[0]]
    for p in parts[1:]:
        title = re.search(r'<h2[^>]*>(.*?)</h2>', p, re.S)
        txt = re.sub(r'<[^>]+>', '', title.group(1)).strip() if title else ''
        slug = {"路线选择": "routes", "阅读路径": "paths", "目录": "toc"}.get(txt, re.sub(r'[^a-z0-9]+', '-', txt.lower()).strip('-') or 'sec')
        out.append(f'<section class="proto-sec" data-proto-id="help-readme-{slug}" data-proto-title="{txt}">{p}</section>')
    html = "".join(out)
    _t = [0]
    def tbl(mm):
        _t[0] += 1
        return f'<div class="proto-table" data-proto-id="help-readme-table-{_t[0]}"><div class="tbl"><table>'
    html = re.sub(r'<table>', tbl, html)
    html = html.replace('</table>', '</table></div></div>')
    _n = [0]
    def ol(mm):
        _n[0] += 1
        return f'<ol data-proto-id="help-readme-path-{_n[0]}">'
    html = re.sub(r'<ol>', ol, html)
    def h3(mm):
        txt = re.sub(r'<[^>]+>', '', mm.group(2))
        slug = {'附录': 'appendix'}.get(txt) or re.sub(r'[^a-z0-9]+', '-', txt.lower()).strip('-') or 'group'
        return f'<h3{mm.group(1)} data-proto-id="help-readme-group-{slug}">{mm.group(2)}</h3>'
    html = re.sub(r'<h3(.*?)>(.*?)</h3>', h3, html)
    html = html.replace('<nav class="pager">', '<nav class="pager" data-proto-id="help-readme-pager">', 1)
    html = html.replace('<p class="meta">', '<p class="meta" data-proto-id="help-readme-meta">', 1)
    html = html.replace('<div id="lb"', '<div id="lb" data-proto-id="help-readme-lightbox"', 1)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    final = finish(html, OUT)
    OUT.write_text(final, encoding="utf-8")
    (OUT_DIR / "README.html").write_text(final, encoding="utf-8")   # same path as the live site (nav links point here)

    # ---- every sibling page (zh + en), plain, same template
    n = 0
    for rel, m in meta_by_rel.items():
        if rel != "README.md":
            p = OUT_DIR / m["href"]
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(finish(render(rel, "zh"), p), encoding="utf-8"); n += 1
        if m["en_href"]:
            p = OUT_DIR / m["en_href"]
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(finish(render(rel, "en"), p), encoding="utf-8"); n += 1
    # doc images: same relative layout as the live site (help/images/*.png)
    import shutil
    img_dst = OUT_DIR / "images"; img_dst.mkdir(exist_ok=True)
    n_img = 0
    for src in help_src.rglob("images/*"):
        if src.is_file():
            shutil.copyfile(src, img_dst / src.name); n_img += 1
    ids = re.findall(r'data-proto-id="([^"]+)"', OUT.read_text(encoding="utf-8"))
    print(f"wrote {OUT} ({OUT.stat().st_size:,} bytes); anchors ({len(ids)}); sibling pages: {n}; images: {n_img}")


if __name__ == "__main__":
    from pathlib import Path  # noqa: E402
    main()
