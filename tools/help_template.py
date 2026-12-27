#!/usr/bin/env python3
"""help_template.py — 帮助文档页模板（页头 + 左侧分组导航 + 页内目录 + mermaid + 双语 chrome）。

被 build_site.py 的 md_to_html 调用。与旧模板（一行「返回文档中心」+ 正文）相比：
  - 复用站点页头（logo + 六项导航 + 语言切换），与五个一级页同构；
  - 左侧导航按 manifest 分组（分组序/标签由上游 docs/help/manifest.json 提供），
    当前页高亮，分组标题可折叠；
  - 正文右侧/顶部提供页内目录（h2/h3 锚点），长文可快速跳转；
  - 中英双份渲染（zh: lang=zh-CN，en: lang=en）：chrome 文案、导航标题、上一篇/下一篇
    按页面语言静态渲染，并注入 data-i18n 字典引擎（与站点同机制）；
  - 语言切换为跨页导航：跳转对应语言页，无对应版本时整组隐藏；
  - 标题行右侧弱化 aside 承载「最后更新 / 适用版本」（不再渲染引用块）；
  - 图片 → <figure> + 居中题注（图-N / Figure N），点击开灯箱（模板内嵌灯箱）；
  - 连续截图图库：两张及以上相邻独立截图并排为一行 2–4 张缩略卡（.help-gallery，镜像
    Dashboard 帮助中心），门面图不进图库；
  - 语义 SVG 图（diagrams/*.svg）构建期内联，着色走 .fd-* 词表 → 站点 CSS 变量；
  - mermaid 渲染对齐 Fenix Harness dashboard：startOnLoad:false + strict + 字号/字体双层配置，
    图加最大宽度约束不撑破版心，失败回退显示源码（不白屏）。
设计 token 与一级页共用（BMAD 纸墨蓝：Archivo / IBM Plex Mono / #0F35E0 / 2px 锐角）。
"""
from __future__ import annotations
import html as _html
import json
import re
import posixpath

# 首帧语言守卫（<head> 内同步执行，先于渲染）：站点语言偏好缺省英文；页面语言与偏好不一致且有对应页时
# 立即 location.replace 到对应语言页——不会先闪中文再刷新（2026-12-17 用户指令：默认英文，按用户设置切换）
LANG_GUARD_HEAD = r"""<script>(function(){
  var pageLang='__PAGE_LANG__', zhHref='__ZH_HREF__', enHref='__EN_HREF__';
  var pref='en'; try{ var s=localStorage.getItem('fenix-harness-proto-lang'); if(s==='zh'||s==='en') pref=s; }catch(e){}
  window.__lang=pref;
  var langAttr=document.documentElement;
  if(pref==='en') langAttr.lang='en'; else langAttr.lang=pref==='zh'?'zh-CN':langAttr.lang;
  if(pref!==pageLang){ var target=pref==='zh'?zhHref:enHref; if(target){ location.replace(target); } }
})();</script>"""

CSS = r"""
:root{--font-sans:"Archivo","Segoe UI","Microsoft YaHei UI","Microsoft YaHei","PingFang SC","Hiragino Sans GB","Noto Sans SC",sans-serif;
--font-mono:"IBM Plex Mono",ui-monospace,"SFMono-Regular",Menlo,Consolas,"Microsoft YaHei UI","Microsoft YaHei",monospace;
--ink:#000;--ink-2:#1c2127;--paper:#f6f7f9;--paper-2:#edeff3;--line:#d3d8de;--line-2:#b6bdc7;
--muted:#5f6b7c;--muted-2:#7c8797;--blue:#0f35e0;--dark:#111418;--dark-muted:#a2acb9;--dark-line:#2e353e;
--header-h:64px;--side-w:268px;--rail-w:200px;--maxw:1280px}
*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%;scroll-padding-top:calc(var(--header-h) + 1rem)}
body{font-family:var(--font-sans);font-size:16px;line-height:1.65;color:var(--ink);background:#fff;-webkit-font-smoothing:antialiased}
img,svg{display:block;max-width:100%}
a{color:inherit;text-decoration:none}
button{font:inherit;cursor:pointer;background:none;border:0;color:inherit}
::selection{background:rgba(15,53,224,.16)}

/* ---------- 页头（与一级页同构，由模板注入真实 header 片段） ---------- */
header.site{position:sticky;top:0;z-index:100;background:rgba(255,255,255,.72);-webkit-backdrop-filter:blur(12px) saturate(1.4);backdrop-filter:blur(12px) saturate(1.4);border-bottom:1px solid var(--line)}
header.site .bar{display:flex;align-items:center;gap:2rem;height:var(--header-h);width:calc(100% - 56px);margin-inline:auto}
.brand{display:flex;align-items:center;gap:.6rem;font-weight:700;letter-spacing:-.02em;font-size:1.15rem}
.brand .logo-mark{width:32.5px;height:32.5px;flex:none}
.brand .logo-mark img{width:100%;height:100%;object-fit:contain;display:block}
.brand .logo-lockup{display:block;flex:none}
nav.main{display:flex;gap:1.6rem;margin-inline:auto}
nav.main a{font-size:.9rem;font-weight:500;color:var(--muted);padding:.35rem 0;position:relative}
nav.main a:hover,nav.main a[aria-current]{color:var(--blue)}
nav.main a[aria-current]::after{content:"";position:absolute;left:0;right:0;bottom:-2px;height:2px;background:var(--blue)}
.hact{display:flex;align-items:center;gap:1.1rem}
.gh{display:inline-flex;color:var(--muted)}
.burger{display:none}
/* 语言切换：跨页导航（跳对应语言页），样式与一级页同构；无对应语言版本时整组隐藏 */
.lang{display:inline-flex;border:1px solid var(--line);border-radius:2px;overflow:hidden;font-family:var(--font-mono);font-size:.6875rem}
.lang button{padding:.32rem .6rem;color:var(--muted);letter-spacing:.05em}
.lang button.on{background:var(--ink);color:#fff}
.lang.lang-off{display:none}

/* ---------- 布局：左侧导航 + 正文 ---------- */
/* 右栏「本页目录」已移除（2026-12-17 用户指令：空间让给正文），两列布局 */
.shell{display:grid;grid-template-columns:var(--side-w) minmax(0,1fr) var(--rail-w);gap:clamp(1.5rem,3vw,3rem);
  width:calc(100% - 56px);margin-inline:auto;padding:20px 0;align-items:start}
/* ---------- 左侧导航 ---------- */
nav.side{position:sticky;top:calc(var(--header-h) + 1.25rem);align-self:start;max-height:calc(100vh - var(--header-h) - 2.5rem);overflow:auto;
  font-size:.875rem;padding-right:.5rem}
nav.side .grp{margin-bottom:1.1rem}
nav.side .grp>button{display:flex;align-items:center;justify-content:space-between;gap:.6rem;width:100%;font-family:var(--font-sans);font-size:16px;letter-spacing:0;text-transform:none;color:var(--ink);padding:.45rem 0}
nav.side .grp>button>span:first-child{font-weight:700}
nav.side .grp>button svg{width:12px;height:12px;transition:transform .18s}
nav.side .grp.closed>button svg{transform:rotate(-90deg)}
nav.side ul{list-style:none;margin-top:.4rem;border-left:1px solid var(--line)}
nav.side li a{display:block;padding:.42rem .75rem;color:var(--muted);border-left:2px solid transparent;margin-left:-1px;line-height:1.4;font-size:16px}
nav.side li a:hover{color:var(--ink)}
nav.side li a[aria-current]{color:var(--ink);font-weight:600;border-left-color:var(--blue);background:var(--paper)}
nav.side li a .zh-only{margin-left:.4rem;padding:0 .35rem;border:1px solid var(--line);border-radius:999px;font-size:.68rem;color:var(--muted);vertical-align:1px}
nav.side .cnt{flex:none;margin-left:auto;text-align:right;color:var(--muted-2);letter-spacing:.04em;font-weight:500;font-size:12px;font-family:var(--font-mono)}
nav.side .top{display:block;font-family:var(--font-mono);font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);padding:.4rem 0 .8rem;border-bottom:1px solid var(--line);margin-bottom:1rem}
nav.side .top:hover{color:var(--blue)}

/* ---------- 正文 ---------- */
article{min-width:0}
.title-row{display:flex;align-items:flex-start;gap:1.2rem;flex-wrap:wrap;margin:.2rem 0 .9rem}
.title-row h1{font-size:clamp(1.9rem,3.4vw,2.5rem);font-weight:600;letter-spacing:-.025em;line-height:1.15}
aside.updated{margin-left:auto;display:flex;flex-direction:column;gap:.15rem;padding-top:.45rem;font-family:var(--font-mono);font-size:12px;line-height:1.5;color:var(--muted-2);text-align:right;white-space:nowrap}
article h2{font-size:1.45rem;font-weight:600;letter-spacing:-.015em;line-height:1.3;margin:2.4rem 0 .8rem;padding-top:1.6rem;border-top:1px solid var(--line)}
article h2:first-of-type{border-top:0;padding-top:0}
article h3{font-size:1.15rem;font-weight:600;line-height:1.35;margin:1.8rem 0 .55rem}
article h4{font-size:1rem;font-weight:600;margin:1.3rem 0 .4rem}
article p{color:var(--ink-2);margin:.75rem 0}
article strong{color:var(--ink);font-weight:600}
article ul,article ol{margin:.7rem 0 .7rem 1.5rem}
article li{margin:.3rem 0;color:var(--ink-2)}
article a{color:var(--blue);border-bottom:1px solid var(--line-2)}
article a:hover{border-color:var(--blue)}
article code{font-family:var(--font-mono);font-size:.86em;background:var(--paper);border:1px solid var(--line);border-radius:3px;padding:.06em .35em;overflow-wrap:anywhere}
article pre{background:#0f172a;color:#e2e8f0;border-radius:var(--radius,2px);padding:14px 16px;overflow-x:auto;font-size:13px;line-height:1.65;margin:1rem 0}
article pre code{background:none;border:0;padding:0;color:inherit;font-size:inherit}
/* 引用块（镜像 Dashboard 帮助中心规则）：左侧竖线 + 次级字色 + 浅底，零动画 */
article blockquote{margin:12px 0;padding:8px 14px;border-left:3px solid var(--line-2);border-radius:0 6px 6px 0;background:var(--paper);color:var(--muted)}
article blockquote p{color:var(--muted)}
article blockquote>:first-child{margin-top:0}
article blockquote>:last-child{margin-bottom:0}
article hr{border:0;border-top:1px solid var(--line);margin:2rem 0}
article .tbl{width:100%;overflow-x:auto;margin:1rem 0}
article table{border-collapse:collapse;font-size:.875rem;width:100%}
article th,article td{border:1px solid var(--line);padding:.5em .75em;text-align:left;vertical-align:top;min-width:7em}
article th{background:var(--paper);font-weight:600;color:var(--ink)}
article img{margin:1rem 0;border:1px solid var(--line)}
article .meta{margin-top:3rem;padding-top:1rem;border-top:1px solid var(--line);font-family:var(--font-mono);font-size:12px;color:var(--muted-2)}

/* ---------- 图片 figure（镜像 Dashboard 帮助中心：≤80% 内容宽 + 居中题注） ---------- */
figure.help-figure{max-width:80%;margin:16px auto}
figure.help-figure-png{width:fit-content}
figure.help-figure-svg{max-width:none;margin:16px 0}
figure.help-figure-svg .fenix-diagram-wrap{cursor:zoom-in}
figure.help-figure img{margin:0;border:1px solid var(--line);cursor:zoom-in}
figure.help-figure figcaption{margin-top:8px;text-align:center;font-size:12px;line-height:1.6;color:var(--muted-2)}

/* ---------- 连续截图图库（镜像 Dashboard 帮助中心 .help-gallery，2026-12-19 用户指令）：
   文档内两张及以上相邻独立截图并排为缩略卡，一行 2–4 张，列数经 CSS 变量注入（build_site.py
   _gallery_columns：--cols / --cols-narrow）。缩略框 16:9 定比 + contain 完整呈现（帮助截图长宽比
   0.58–4.8 不等，裁切会丢内容）；卡身沿用 figure.help-figure 使既有灯箱零改动复用；
   图注左对齐 3 行截断（全文在 title 与灯箱题注）；零动画。 ---------- */
.help-gallery{display:grid;grid-template-columns:repeat(var(--cols,2),minmax(0,1fr));gap:16px;width:90%;max-width:90%;margin:16px auto}   /* 2–4 张并排恒占正文宽 90%，与张数无关 */
figure.help-figure.help-gallery-item{max-width:none;width:auto;margin:0;padding-bottom:8px;border:1px solid var(--line);border-radius:6px;overflow:hidden;background:#fff}
/* 底部留白归卡身：line-clamp 的溢出行会画进自身 padding 区（overflow 按 padding 边裁切），
   图注不留底 padding 才不会露出半行 */
figure.help-gallery-item .help-gallery-thumb{display:flex;align-items:center;justify-content:center;aspect-ratio:16/9;overflow:hidden;background:var(--paper)}
figure.help-gallery-item .help-gallery-thumb img{margin:0;border:0;max-width:100%;max-height:100%;width:auto;height:auto;cursor:zoom-in}
figure.help-figure.help-gallery-item figcaption{margin-top:0;padding:8px 10px 0;border-top:1px solid var(--line);text-align:start;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:3;overflow:hidden}
@media (max-width:768px){
  .help-gallery{grid-template-columns:repeat(var(--cols-narrow,2),minmax(0,1fr));width:100%;max-width:100%}
  figure.help-figure.help-gallery-item figcaption{-webkit-line-clamp:2}
}

/* ---------- 语义 SVG 图：构建期内联，.fd-* 词表着色（颜色全走站点 CSS 变量） ---------- */
/* 词表与 Dashboard 帮助中心同构：填充/描边/文字色映射到本站变量；强调色（主色）
   只出现在 .fd-node.hot 与 .fd-edge.entry；零 animation / transition（静态渲染红线）。 */
.fenix-diagram-wrap{display:block;max-width:none;margin:0}
.fenix-diagram{display:block;width:auto;height:auto;max-width:100%;margin:16px auto;box-sizing:border-box;font-family:var(--font-sans)}
.fenix-diagram text{font-family:inherit}
.fd-band{fill:var(--paper-2);stroke:var(--line-2);stroke-width:1}
.fd-node{fill:var(--paper);stroke:var(--line-2);stroke-width:1.25}
.fd-node.hot{stroke:var(--blue);stroke-width:2}
.fd-chip{fill:var(--paper-2);stroke:var(--line-2);stroke-width:1}
.fd-chip.ok{stroke:var(--line-2)}
.fd-chip.warn{stroke:var(--line-2)}
.fd-edge{fill:none;stroke:var(--muted-2);stroke-width:1.5}
.fd-edge.soft{stroke:var(--line-2);stroke-dasharray:4 4}
.fd-edge.entry{stroke:var(--blue);stroke-width:1.75}
.fd-head{fill:var(--ink);font-size:16px;font-weight:600}
.fd-n{fill:var(--ink);font-size:14px;font-weight:500}
.fd-sub{fill:var(--muted-2);font-size:12px}
.fd-k{fill:var(--muted-2);font-size:11px;font-weight:600;font-family:var(--font-mono);letter-spacing:.08em;text-transform:uppercase}

/* ---------- 上一篇 / 下一篇（镜像 Dashboard 帮助中心 PrevNextNav） ---------- */
.pager{display:flex;gap:12px;margin-top:32px;padding-top:16px;border-top:1px solid var(--line)}
.pager .pg{flex:1;min-width:0;display:flex;flex-direction:column;gap:.2rem;padding:8px 12px;border-radius:6px;background:var(--paper)}
.pager .pg.next{align-items:flex-end;text-align:right}
.pager .pg .dir{font-size:12px;color:var(--muted)}
.pager .pg:hover .dir{color:var(--blue)}
.pager .pg .pt{font-size:13px;font-weight:500;color:var(--ink);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:100%}
.pager .pg.ghost{background:none}

/* ---------- 灯箱（自一级页内嵌灯箱迁移：深色遮罩常量 + 站点暗色变量） ---------- */
.lb{position:fixed;inset:0;z-index:300;background:rgba(17,20,24,.92);display:none;align-items:center;justify-content:center;flex-direction:column;gap:1rem;padding:clamp(1.2rem,5vw,4rem)}
.lb.on{display:flex}
.lb .frame{position:relative;display:flex;align-items:flex-start;justify-content:flex-start;flex:1 1 auto;min-height:0;width:100%;overflow:hidden;cursor:grab}
.lb.on.svg .frame{align-items:center;justify-content:center}
.lb .frame.dragging{cursor:grabbing}
.lb img{max-width:none;max-height:none;width:auto;height:auto;display:block;transform-origin:0 0;user-select:none;-webkit-user-drag:none;border:1px solid var(--dark-line);background:var(--dark);transition:transform .12s ease}
.lb .frame.dragging img{transition:none}
.lb .bar{display:flex;align-items:center;gap:.6rem;font-family:var(--font-mono);font-size:.6875rem;letter-spacing:.06em;color:var(--muted-2)}
.lb .bar button{color:var(--muted-2);border:1px solid var(--dark-line);border-radius:4px;padding:.35rem .6rem;background:transparent;cursor:pointer;font:inherit;letter-spacing:inherit}
.lb .bar button:hover{color:#fff;border-color:var(--muted-2)}
.lb .bar .zoom{min-width:4.5em;text-align:center}
.lb .lb-svg{width:min(1240px,92vw)}
.lb .lb-svg svg{width:100%;height:auto;display:block}
.lb .lb-svg{background:var(--paper);border:1px solid var(--dark-line);padding:16px;border-radius:6px}
.lb .cap{font-family:var(--font-mono);font-size:.6875rem;letter-spacing:.08em;text-transform:uppercase;color:var(--dark-muted);text-align:center}
.lb .close{position:absolute;top:1.2rem;right:1.4rem;color:var(--dark-muted);border:1px solid var(--dark-line);border-radius:2px;padding:.45rem .7rem;font-family:var(--font-mono);font-size:.6875rem;letter-spacing:.08em;text-transform:uppercase}
.lb .close:hover{color:#fff;border-color:var(--dark-muted)}

/* ---------- 页内目录（h2/h3） ---------- */

/* ---------- 页内目录（h2/h3，右侧粘性栏） ---------- */
.toc{position:sticky;top:calc(var(--header-h) + 1.25rem);align-self:start;min-width:0;max-height:calc(100vh - var(--header-h) - 2.5rem);overflow-y:auto;overflow-x:hidden;
  border-left:2px solid var(--line);padding:.2rem 0 .2rem 1rem;margin:0;font-size:15px;line-height:1.5}
.toc li{min-width:0}
.toc li a{display:block;min-width:0;overflow-wrap:anywhere;word-break:break-word}
.toc b{display:block;font-family:var(--font-mono);font-size:12px;letter-spacing:.1em;text-transform:uppercase;color:var(--muted-2);margin-bottom:.55rem;font-weight:500}
.toc ul{list-style:none;margin:0}
.toc li{margin:8px 0}
.toc li a{color:var(--muted);border:0}
.toc li a:hover{color:var(--blue)}
.toc li a.on{color:var(--ink);font-weight:600}
.toc li.l3{padding-left:.85rem}
.toc li.l3 a{color:var(--muted-2)}

/* ---------- mermaid：对齐 dashboard，图不撑破版心 ---------- */
pre.mermaid{background:none;border:0;padding:0;margin:1.25rem 0;overflow-x:auto;text-align:center;max-width:100%}
pre.mermaid svg{max-width:100%;height:auto;margin:0 auto}
pre.mermaid.mm-err{background:var(--paper);border:1px solid var(--line);padding:12px;text-align:left;overflow:auto;font-family:var(--font-mono);font-size:12.5px;color:var(--muted);white-space:pre-wrap}

/* ---------- 响应式 ---------- */
@media (max-width:1180px){
  .shell{grid-template-columns:var(--side-w) minmax(0,1fr)}
  .toc{display:none}
}
@media (max-width:900px){
  nav.main{display:none}
  .burger{display:block;margin-left:auto}
  .shell{grid-template-columns:minmax(0,1fr);gap:1rem}
  /* 文档目录盒默认隐藏，burger 按钮开合（避免长文页顶部常驻目录） */
  nav.side{display:none}
  nav.side.open{display:block;position:static;max-height:none;border:1px solid var(--line);background:var(--paper);padding:.75rem .9rem;margin-bottom:.5rem}
  nav.side ul{display:none}
  nav.side.open ul{display:block}
  nav.side.open .top{display:block}
  /* 与主页面移动端页头统一：bar 高度与品牌标各缩 20%，左右边距 12px，动作区贴右 */
  header.site .bar{height:51.2px;gap:1rem;width:calc(100% - 24px)}
  header.site .brand .logo-mark{width:26px;height:26px}
  .brand .logo-lockup{width:139px;height:auto}
  .hact{gap:.9rem;margin-left:auto}
  article{max-width:none}
  aside.updated{margin-left:0;text-align:left}
}
@media (max-width:640px){
  .title-row h1{font-size:1.7rem}
  article table{font-size:.82rem}
  figure.help-figure{max-width:100%}
  .fenix-diagram-wrap{max-width:100%}
  figure.help-figure-svg{max-width:none}
}
"""

JS = r"""
(function(){
  /* _blank fallback：内嵌 webview 拦截 window.open 时，target=_blank 的外链退化为同页跳转 */
  document.addEventListener('click',function(e){
    var a=e.target&&e.target.closest?e.target.closest('a[target="_blank"]'):null;
    if(!a||a.target!=='_blank'||!a.href) return;
    if(e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey) return;
    e.preventDefault();
    var w=null; try{ w=window.open(a.href,'_blank',a.rel.indexOf('noopener')>=0?'noopener':''); }catch(x){}
    if(w) return;
    try{ window.location.href=a.href; }catch(x){ a.removeAttribute('target'); a.click(); }
  });
})();
(function(){
  // 左侧导航分组折叠（窄屏默认收起）
  document.querySelectorAll('nav.side .grp>button').forEach(function(b){
    b.addEventListener('click',function(){ b.parentElement.classList.toggle('closed'); });
  });
  if(window.matchMedia('(max-width:900px)').matches){
    document.querySelectorAll('nav.side .grp').forEach(function(g){ if(!g.querySelector('[aria-current]')) g.classList.add('closed'); });
  }
  // 窄屏导航抽屉
  var burger=document.getElementById('nav-burger'), side=document.getElementById('side-nav');
  if(burger&&side) burger.addEventListener('click',function(){ side.classList.toggle('open'); });
  // 滚动时高亮当前小节（页内目录）
  var links=[...document.querySelectorAll('.toc a[href^="#"]')];
  if(links.length && 'IntersectionObserver' in window){
    var map={}; links.forEach(function(a){ map[a.getAttribute('href').slice(1)]=a; });
    var io=new IntersectionObserver(function(es){
      es.forEach(function(e){ if(e.isIntersecting){ links.forEach(function(l){l.classList.remove('on')}); var a=map[e.target.id]; if(a) a.classList.add('on'); } });
    },{rootMargin:'-10% 0px -80% 0px'});
    Object.keys(map).forEach(function(id){ var el=document.getElementById(id); if(el) io.observe(el); });
  }
})();
(function(){
  // 帮助页 chrome i18n：按站点语言偏好应用（首帧守卫脚本已保证偏好与页面语言一致，此处为幂等复核）
  var DICT=__CHROME_I18N__;
  var lang=(function(){try{return localStorage.getItem('fenix-harness-proto-lang')||'en'}catch(e){return 'en'}})();
  document.querySelectorAll('[data-i18n]').forEach(function(el){
    var v=(DICT[lang]||{})[el.getAttribute('data-i18n')];
    if(v!=null) el.textContent=v;
  });
  // 语言切换：跳转对应语言页（构建期写入相对地址；无对应语言版本时整组已隐藏）
  var box=document.querySelector('.lang');
  if(box&&!box.classList.contains('lang-off')){
    var z=box.getAttribute('data-href-zh')||'',e=box.getAttribute('data-href-en')||'';
    var here=location.pathname.split('/').pop();
    var bz=document.getElementById('lang-zh'),be=document.getElementById('lang-en');
    if(bz) bz.addEventListener('click',function(){ try{localStorage.setItem('fenix-harness-proto-lang','zh')}catch(x){}; if(z&&z!==here) location.href=z; });
    if(be) be.addEventListener('click',function(){ try{localStorage.setItem('fenix-harness-proto-lang','en')}catch(x){}; if(e&&e!==here) location.href=e; });
  }
  // 灯箱 = 原图查看器：始终加载原图；默认适配视口；滚轮缩放（以指针为中心）；双击 适配↔1:1；拖拽平移；按钮 +/−/适配；Esc 关闭
  var lb=document.getElementById('lb');
  if(lb){
    var limg=document.getElementById('lbImg'),lcap=document.getElementById('lbCap'),lbSvg=document.getElementById('lbSvg');
    var frame=lb.querySelector('.frame'),zoomEl=document.getElementById('lbZoom'),hintEl=document.getElementById('lbHint');
    var scale=1,minScale=.1,maxScale=8,tx=0,ty=0,fitScale=1,natural=[0,0],drag=null;
    function vp(){return [frame.clientWidth-16,frame.clientHeight-16];}
    function apply(){limg.style.transform='translate('+tx+'px,'+ty+'px) scale('+scale+')';if(zoomEl)zoomEl.textContent=Math.round(scale*100)+'%';}
    function fit(){var w=natural[0],h=natural[1];if(!w||!h)return;var v=vp();fitScale=Math.min(v[0]/w,v[1]/h,1);scale=fitScale;tx=(v[0]-w*scale)/2+8;ty=(v[1]-h*scale)/2+8;apply();}
    function zoomAt(cx,cy,f){var ns=Math.min(maxScale,Math.max(minScale,scale*f));f=ns/scale;tx=cx-(cx-tx)*f;ty=cy-(cy-ty)*f;scale=ns;apply();}
    function figCap(fig,fallback){var fc=fig&&fig.querySelector('figcaption');return fc?fc.textContent:(fallback||'');}
    document.querySelectorAll('figure.help-figure img').forEach(function(im){
      im.addEventListener('click',function(){
        if(lb.classList.contains('on'))return;
        lb.classList.remove('svg');lbSvg.innerHTML='';limg.style.display='';
        limg.onload=function(){natural=[limg.naturalWidth,limg.naturalHeight];fit();if(hintEl&&natural[0])hintEl.setAttribute('data-size',natural[0]+'×'+natural[1]);};
        limg.src=im.currentSrc||im.src;limg.alt=im.alt;
        lcap.textContent=figCap(im.closest('figure'),im.alt);
        scale=1;tx=ty=0;apply();lb.classList.add('on');
      });
    });
    // 语义 SVG 门面图：克隆内联 <svg> 到浅色面板（SVG 无颜色，须带页面 CSS 词表在内联形态展示）；按宽度适配
    if(lbSvg){
      document.querySelectorAll('figure.help-figure-svg .fenix-diagram-wrap').forEach(function(w){
        w.setAttribute('tabindex','0');w.setAttribute('role','button');
        var open=function(){var s=w.querySelector('svg');if(!s)return;lbSvg.innerHTML='';lbSvg.appendChild(s.cloneNode(true));limg.style.display='none';lcap.textContent=figCap(w.closest('figure'),'');lb.classList.add('on');lb.classList.add('svg');};
        w.addEventListener('click',open);
        w.addEventListener('keydown',function(ev){if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();open();}});
      });
    }
    frame.addEventListener('wheel',function(e){if(lb.classList.contains('svg'))return;e.preventDefault();var r=frame.getBoundingClientRect();zoomAt(e.clientX-r.left,e.clientY-r.top,e.deltaY<0?1.15:1/1.15);},{passive:false});
    frame.addEventListener('dblclick',function(e){if(lb.classList.contains('svg'))return;e.preventDefault();e.stopPropagation();var r=frame.getBoundingClientRect(),cx=e.clientX-r.left,cy=e.clientY-r.top;if(Math.abs(scale-1)<=.02){fit();}else{var f=1/scale;tx=cx-(cx-tx)*f;ty=cy-(cy-ty)*f;scale=1;apply();}});
    frame.addEventListener('pointerdown',function(e){if(e.target!==limg||e.button!==0)return;drag={x:e.clientX,y:e.clientY,tx:tx,ty:ty,moved:false,onImg:true};});
    frame.addEventListener('pointermove',function(e){if(!drag)return;var dx=e.clientX-drag.x,dy=e.clientY-drag.y;if(!drag.moved&&Math.abs(dx)+Math.abs(dy)<=3)return;if(!drag.moved){drag.moved=true;frame.classList.add('dragging');try{frame.setPointerCapture(e.pointerId)}catch(x){}}tx=drag.tx+dx;ty=drag.ty+dy;apply();});
    var lastGesture=null;function endDrag(){lastGesture=drag;drag=null;frame.classList.remove('dragging');}
    frame.addEventListener('pointerup',endDrag);frame.addEventListener('pointercancel',endDrag);
    var zin=document.getElementById('lbZoomIn'),zout=document.getElementById('lbZoomOut'),zfit=document.getElementById('lbZoomFit');
    if(zin)zin.addEventListener('click',function(){var v=vp();zoomAt(v[0]/2,v[1]/2,1.25);});
    if(zout)zout.addEventListener('click',function(){var v=vp();zoomAt(v[0]/2,v[1]/2,1/1.25);});
    if(zfit)zfit.addEventListener('click',fit);
    var close=function(){lb.classList.remove('on');lb.classList.remove('svg');limg.removeAttribute('src');lbSvg.innerHTML='';};
    document.getElementById('lbClose').addEventListener('click',close);
    frame.addEventListener('click',function(ev){var g=drag||lastGesture;lastGesture=null;if(ev.target===frame&&(!g||!g.moved)&&!(g&&g.onImg))close();});
    document.addEventListener('keydown',function(ev){
      if(!lb.classList.contains('on'))return;
      if(ev.key==='Escape')close();
      else if(ev.key==='+'||ev.key==='='){var v=vp();zoomAt(v[0]/2,v[1]/2,1.25);}
      else if(ev.key==='-'){var v=vp();zoomAt(v[0]/2,v[1]/2,1/1.25);}
      else if(ev.key==='0')fit();
    });
    window.addEventListener('resize',function(){if(lb.classList.contains('on'))fit();});
  }
})();
"""

MM_JS = r"""
(function(){
  // mermaid：配置与 Fenix Harness dashboard 帮助页同构（字号/字体双层设置，规避 sequence 级联覆写）
  var blocks=document.querySelectorAll('pre.mermaid');
  if(!blocks.length) return;
  // 渲染前锁定源码：mermaid 11 会把 <style> 注入 pre，事后再读 textContent 得到的是 CSS
  var sources=[...blocks].map(function(p){ return p.textContent; });

  function failAll(){
    blocks.forEach(function(pre,i){ pre.classList.add('mm-err'); pre.textContent=sources[i]; });
  }
  function renderAll(){
    mermaid.initialize({startOnLoad:false,theme:'neutral',securityLevel:'strict',
      fontFamily:getComputedStyle(document.body).fontFamily,fontSize:14,
      themeVariables:{fontSize:'14px'},
      sequence:{actorFontSize:14,messageFontSize:14,noteFontSize:14}});
    var pending=[];
    blocks.forEach(function(pre,i){
      pending.push(mermaid.render('mm-'+i, sources[i]).then(function(r){
        pre.innerHTML=r.svg; pre.setAttribute('data-processed','true');
      }).catch(function(){ pre.classList.add('mm-err'); pre.textContent=sources[i]; }));
    });
    Promise.all(pending).then(function(){
      if(location.hash){ var el=document.querySelector(location.hash); if(el) el.scrollIntoView(); }
    });
  }
  // 异步加载，不阻塞首屏。来源按序尝试：
  //   1. jsdelivr（同版本，gzip 传输约 0.98MB，5s 内完成）
  //   2. 本站兜底（自托管；路径前缀随页面深度构建期注入）
  if(window.mermaid){ renderAll(); return; }
  var SOURCES=[
    'https://cdn.jsdelivr.net/npm/mermaid@11.17.2/dist/mermaid.min.js',
    '__MERMAID_FALLBACK__'
  ];
  var idx=0;
  (function load(){
    if(idx>=SOURCES.length){ failAll(); return; }
    var sc=document.createElement('script');
    sc.src=SOURCES[idx]; sc.async=true;
    sc.onload=function(){ if(window.mermaid) renderAll(); else { idx++; load(); } };
    sc.onerror=function(){ idx++; load(); };
    document.head.appendChild(sc);
  })();
})();
"""

LB_HTML = ('<div class="lb" id="lb" role="dialog" aria-modal="true" aria-label="image viewer">'
           '<button class="close" type="button" id="lbClose" data-i18n="fig.close">关闭 ESC</button>'
           '<div class="frame"><img id="lbImg" src="" alt="" draggable="false"><div id="lbSvg" class="lb-svg"></div></div>'
           '<div class="bar">'
           '<button type="button" id="lbZoomOut" data-i18n="fig.zoomOut">缩小</button>'
           '<span class="zoom" id="lbZoom">100%</span>'
           '<button type="button" id="lbZoomIn" data-i18n="fig.zoomIn">放大</button>'
           '<button type="button" id="lbZoomFit" data-i18n="fig.zoomFit">适配</button>'
           '<span class="hint" id="lbHint" data-i18n="fig.hint">滚轮缩放 · 双击 1:1 · 拖拽平移</span>'
           '</div><div class="cap" id="lbCap"></div></div>')


def _esc(s: str) -> str:
    return _html.escape(s, quote=True)


def build_nav(docs: list[dict], current: str, lang: str,
              group_labels: list[tuple[str, dict]] | None = None,
              site_prefix: str = "../", page_dir: str = "") -> str:
    """生成左侧分组导航。docs: [{href(相对 help/),title,group}]；current: 当前页 href（相对 help/）；
    page_dir: 当前输出页相对 help/ 的目录（导航链接按其转为页面相对地址）。"""
    group_labels = group_labels or []
    by_group: dict[str, list[dict]] = {}
    for d in docs:
        by_group.setdefault(d.get("group", ""), []).append(d)
    out = ['<nav class="side" id="side-nav" aria-label="' + ("文档导航" if lang == "zh" else "Documentation") + '">']
    out.append('<a class="top" href="' + site_prefix + 'docs.html" data-i18n="help.docs">'
               + ("← 文档中心" if lang == "zh" else "← Documentation") + "</a>")
    for key, labels in group_labels:
        items = by_group.get(key, [])
        if not items:
            continue
        ik = "appendix" if key == "" else key
        out.append('<div class="grp">')
        out.append('<button type="button" aria-expanded="true"><span data-i18n="grp.%s.t">%s</span><span class="cnt">%d%s</span>'
                   % (ik, _esc(labels[lang]), len(items), " 篇" if lang == "zh" else " docs"))
        out.append('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><polyline points="6 9 12 15 18 9"/></svg>')
        out.append("</button><ul>")
        for d in items:
            cur = ' aria-current="page"' if d["href"] == current else ""
            href = posixpath.relpath(d["href"], page_dir or ".")
            # 无英文版的文档（zh_only）：英文导航里以英文标题链到中文页，并标 lang 提示
            note = ' <span class="zh-only" title="Chinese only">中文</span>' if d.get("zh_only") and lang == "en" else ""
            out.append('<li><a href="%s"%s hreflang="%s">%s%s</a></li>'
                       % (_esc(href), cur, "zh" if d.get("zh_only") else lang, _esc(d["title"]), note))
        out.append("</ul></div>")
    out.append("</nav>")
    return "".join(out)


def build_toc(body_html: str, lang: str) -> str:
    """从正文 h2/h3 生成页内目录（无标题则返回空串）。"""
    heads = re.findall(r'<h([23]) id="([^"]+)">(.*?)</h\1>', body_html, re.S)
    if len(heads) < 2:
        return ""
    items = []
    for lv, hid, inner in heads:
        txt = _esc(re.sub(r"<[^>]+>", "", inner))
        items.append('<li class="l%s"><a href="#%s">%s</a></li>' % (lv, hid, txt))
    label = "本页目录" if lang == "zh" else "On this page"
    return '<div class="toc"><b data-i18n="help.toc">%s</b><ul>%s</ul></div>' % (label, "".join(items))


def build_pager(docs: list[dict], current: str, lang: str, page_dir: str = "") -> str:
    """上一篇 / 下一篇（镜像 Dashboard 帮助中心 PrevNextNav：manifest 序邻接文档）。"""
    idx = next((i for i, d in enumerate(docs) if d["href"] == current), -1)
    if idx < 0:
        return ""
    prev = docs[idx - 1] if idx > 0 else None
    nxt = docs[idx + 1] if idx < len(docs) - 1 else None
    if not prev and not nxt:
        return ""

    def item(d: dict | None, dir_: str) -> str:
        if not d:
            return '<span class="pg ghost"></span>'
        href = posixpath.relpath(d["href"], page_dir or ".")
        label = "上一篇" if dir_ == "prev" else "下一篇"
        return ('<a class="pg %s" href="%s"><span class="dir" data-i18n="help.%s">%s</span>'
                '<span class="pt">%s</span></a>' % (dir_, _esc(href), dir_, label, _esc(d["title"])))

    return '<nav class="pager">' + item(prev, "prev") + item(nxt, "next") + "</nav>"


def _lang_switch(header: str, lang: str, chrome: dict) -> str:
    """页头语言切换改造：写入中英对应页相对地址 + 当前语言高亮；无对应版本时整组隐藏。"""
    anchor = '<span class="lang" role="group" aria-label="language">'
    if anchor not in header:
        return header
    cur = "lang-zh" if lang == "zh" else "lang-en"
    header = header.replace('id="%s" type="button"' % cur, 'id="%s" type="button" class="on"' % cur, 1)
    zh_href = chrome.get("zh_href") or ""
    en_href = chrome.get("en_href") or ""
    if zh_href and en_href:
        return header.replace(anchor, '<span class="lang" role="group" aria-label="language" data-href-zh="%s" data-href-en="%s">'
                              % (_esc(zh_href), _esc(en_href)), 1)
    # 无对应语言版本（如 CHANGELOG）：整组隐藏，页面保持当前语言内容
    return header.replace('<span class="lang"', '<span class="lang lang-off"', 1)


def render_page(*, body_html: str, title: str, fname: str, lang: str,
                header_html: str, docs: list[dict], current_href: str,
                updated: str = "", version: str = "", chrome: dict | None = None) -> str:
    """拼装完整帮助页。header_html 为从一级页提取的 <header> 片段（已含站点导航）；
    chrome 携带 chrome i18n 字典、分组标签、中英对应页相对地址、站点根/mermaid 前缀。"""
    chrome = chrome or {}
    toc = build_toc(body_html, lang)
    page_dir = chrome.get("page_dir", "")
    nav = build_nav(docs, current_href, lang, chrome.get("group_labels"),
                    chrome.get("site_prefix", "../"), page_dir)
    pager = build_pager(docs, current_href, lang, page_dir)
    header = _lang_switch(header_html, lang, chrome)
    # 标题行右侧弱化 aside：最后更新 / 适用版本（不再渲染正文引用块）
    meta_bits = []
    if updated:
        meta_bits.append(("最后更新：" if lang == "zh" else "Last updated: ") + _esc(updated))
    if version:
        meta_bits.append(("适用版本：" if lang == "zh" else "Applies to: ") + _esc(version))
    updated_html = '<aside class="updated">%s</aside>' % "".join("<span>%s</span>" % b for b in meta_bits) if meta_bits else ""
    foot = ("本页由 Fenix Harness 仓库 docs/help/%s 渲染生成。" if lang == "zh" else "Rendered from docs/help/%s in the Fenix Harness repository.") % _esc(fname)
    has_mm = 'class="mermaid"' in body_html
    lang_attr = "zh-CN" if lang == "zh" else "en"
    help_word = "帮助" if lang == "zh" else "Help"
    # chrome 引擎脚本恒带（i18n / 语言切换 / 灯箱）；mermaid 脚本仅图文页注入
    i18n_dict = json.dumps(chrome.get("i18n", {}), ensure_ascii=False)
    page_js = "<script>" + JS.replace("__CHROME_I18N__", i18n_dict) + "</script>"
    mm_js = ""
    if has_mm:
        mm_js = "<script>" + MM_JS.replace("__MERMAID_FALLBACK__",
                                           chrome.get("mermaid_prefix", "../") + "mermaid.min.js") + "</script>"
    # 用拼接而非 % 格式化：CSS/JS 里含大量 % 与花括号，会被 pyformat 误读
    return (
        '<!DOCTYPE html><html lang="' + lang_attr + '"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>' + _esc(title) + ' · Fenix Harness ' + help_word + '</title><style>' + CSS + '</style>'
        + LANG_GUARD_HEAD.replace('__PAGE_LANG__', lang).replace('__ZH_HREF__', _esc(chrome.get("zh_href") or ""))
                             .replace('__EN_HREF__', _esc(chrome.get("en_href") or ""))
        + '</head><body>'
        + header
        + '<div class="shell">' + nav + '<article><div class="title-row"><h1>' + _esc(title) + '</h1>' + updated_html + '</div>' + body_html
        + pager + '<p class="meta">' + foot + '</p></article>' + (toc or '<div class="toc-rail-spacer" aria-hidden="true"></div>') + '</div>'
        + LB_HTML + page_js + mm_js
        + '</body></html>'
    )
