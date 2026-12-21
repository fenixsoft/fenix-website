#!/usr/bin/env python3
"""Apply the new Fenix Harness lockup (rounded FENIX, HARNESS pill, AI-NATIVE SDLC) to the five prototype pages.

- header lockup  : <svg class="logo-lockup" width="174" height="59" viewBox="0 0 124 40">  -> lockup-header.svg (223x59)
- footer lockup  : <svg class="logo-lockup" width="124" height="38" viewBox="0 0 124 38">  -> lockup-footer.svg (159x40)
- desktop CSS    : .brand .logo-mark{width:32.5px;height:32.5px} -> 34px
- mobile CSS     : logo-mark stays 26px; .brand .logo-lockup{width:139px} -> 126px
Idempotent: re-running on an already-updated page is a no-op.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
PROTO = os.path.join(ROOT, "specs", "website-home-primary-pages", "prototype")
PAGES = ["index", "why", "capabilities", "docs", "community"]

head_new = open(os.path.join(HERE, "lockup-header.svg"), encoding="utf-8").read()
foot_new = open(os.path.join(HERE, "lockup-footer.svg"), encoding="utf-8").read()
assert 'width="180" height="45"' in head_new and 'width="159" height="40"' in foot_new

HEAD_RE = re.compile(r'<svg class="logo-lockup" width="(?:174|223|212|200|190|180)" height="(?:59|56|53|50|48|45)" viewBox="0 0 (?:124|159.0) 40"[^>]*>.*?</svg>', re.S)
FOOT_RE = re.compile(r'<svg class="logo-lockup" width="124" height="38" viewBox="0 0 124 38"[^>]*>.*?</svg>', re.S)
CSS_DESK_OLD = ".brand .logo-mark{width:32.5px;height:32.5px;flex:none}"
CSS_DESK_NEW = ".brand .logo-mark{width:34px;height:34px;flex:none}"
CSS_MOB_OLD = "  .brand .logo-lockup{width:139px}\n"
CSS_MOB_NEW = "  .brand .logo-lockup{width:107px}\n"

changed = []
for p in PAGES:
    path = os.path.join(PROTO, p + ".html")
    s = open(path, encoding="utf-8").read()
    orig = s
    n_h = len(HEAD_RE.findall(s))
    n_f = len(FOOT_RE.findall(s))
    if (n_h, n_f) == (0, 0) and .width="212" height="53"' in s and 'width="159" height="40"' in s:
        print(f"{p}: already updated")
        continue
    assert n_h == 1 and n_f == 1, (p, n_h, n_f)
    s = HEAD_RE.sub(lambda m: head_new, s, count=1)
    s = FOOT_RE.sub(lambda m: foot_new, s, count=1)
    if CSS_DESK_OLD in s:
        s = s.replace(CSS_DESK_OLD, CSS_DESK_NEW, 1)
    else:
        assert CSS_DESK_NEW in s, (p, "desktop css rule not found")
    if CSS_MOB_OLD in s:
        s = s.replace(CSS_MOB_OLD, CSS_MOB_NEW, 1)
    else:
        assert CSS_MOB_NEW in s, (p, "mobile css rule not found")
    open(path, "w", encoding="utf-8").write(s)
    changed.append(p)
    print(f"{p}: header+footer lockups replaced, CSS 34px / 126px")
print("changed:", ", ".join(changed) or "(none)")
