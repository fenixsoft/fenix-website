## Deliverables

```yaml
- path: build_site.py
  kind: modify
- path: tools/sync_upstream.py
  kind: modify
- path: tools/help_template.py
  kind: modify
- path: upstream/.source.json
  kind: modify
- path: README.md
  kind: modify
- path: .github/workflows/deploy-pages.yml
  kind: modify
```

## 1. Upstream copy

- [ ] 1.1 `tools/sync_upstream.py`: copy the whole `docs/help` subtree (all `.md` including `en/`, `diagrams/**/*.svg`, `images/*`, `manifest.json`, `*.txt`); `--check` requires `manifest.json` and counts zh docs; update the docstring layout section.
- [ ] 1.2 Refresh the in-repo copy from the local fenixd checkout: `FENIXD_SRC_URL=/mnt/docker-nvme/root/fenixd python3 tools/sync_upstream.py` (network fallback to GitHub is allowed to fail; the local path is the source of truth for this SPEC), then `python3 tools/sync_upstream.py --check`.

## 2. Catalog from the manifest

- [ ] 2.1 `build_site.py`: load `upstream/docs/help/manifest.json` (WARN + inference fallback when missing); replace `DOC_GROUPS`, `DOC_TAGS`, `HELP_GROUP_ORDER` and number-based key derivation with manifest-driven cards, groups, tags (tag by group: reference/runbooks → manual, appendix README → install, others → topic) and left-nav order; docs.html group DOM is generated at build time (the prototype's four static `docs-group-*` blocks and `grp.N.t` heading keys are replaced wholesale — drop the 4-block count assertion in `rebuild_doc_groups`), group-label i18n keys generated from the manifest groups; `build_doc_metas` keys from the manifest name (stable across renumbering).
- [ ] 2.2 `update_i18n_docs`: zh pack = manifest `title` + zh digest (first paragraph); en pack = `title_en` (fallback zh title) + en digest; digest comes from the corresponding language source.
- [ ] 2.3 Raise `EXPECTED_HELP_MIN` to 30 and keep the cross-directory duplicate check for the zh set only.

## 3. Bilingual rendering

- [ ] 3.1 `discover_help_mds`: exclude `en/` from the zh set; build the en map `en/<rel>` → path for documents that have an English version.
- [ ] 3.2 `md_to_html(..., lang=...)`: render zh to `help/<slug>.html` (`lang="zh-CN"`) and en to `help/en/<slug>.html` (`lang="en"`); nav titles per language; meta line (`> 最后更新：…` / `> Last updated: …`) rendered as the muted right-aligned aside of the title row instead of a blockquote.
- [ ] 3.3 Images: `![alt](src)` → `<figure class="help-figure"><img …><figcaption>图-N/Figure N alt</figcaption></figure>`; resolve `src` relative to the document path (zh `../images/`, en `../../images/`; root-level docs use no `../` prefix), copy `help/images/` to the output; click opens the lightbox — prototype pages embed it inline, so the lightbox script/styles are copied into the help template (help pages have no lightbox today).
- [ ] 3.4 Diagrams: inline `diagrams/*.svg` and `diagrams/en/*.svg` (strip XML declaration, keep class vocabulary), caption from the SVG `<title>` with the same figure numbering; copy the `.fd-*` vocabulary CSS into the help page CSS mapped to the site's CSS variables (light + dark), no animations.
- [ ] 3.5 Links: `.md` links rewritten per language tree with anchors preserved; `spec/knowledge/…` (repo-root-relative) → `GITHUB_BLOB_BASE/<path>`; keep external links unchanged.
- [ ] 3.6 Help page chrome: inject a `data-i18n` dictionary for group labels (from manifest), on-this-page title, related-documents heading and previous/next labels; show the language switch on help pages and make it navigate to the counterpart (hide when none); keep `set_default_lang` excluding help pages.
- [ ] 3.7 Help CSS: figure ≤ 80% content width with centered 12px caption, `.fenix-diagram-wrap` ≤ 80%, blockquote left rule + tint (mirror the Dashboard help center rules), all colors via existing CSS variables.

## 4. Verification and docs

- [ ] 4.1 `verify()`: expect zh + en page counts from the manifest/en map; check every `src`/`href` under `help/` resolves (images, diagrams inlined so no file refs); check `lang` attributes; fail if any raw `![` or `<pre class="mermaid">` without the vendor script remains.
- [ ] 4.2 `smoke()`: open one zh and one en help page over the local HTTP server and assert the title and a figure caption are present.
- [ ] 4.3 Build end to end: `FENIXD_SRC_URL=/mnt/docker-nvme/root/fenixd python3 build_site.py` succeeds (verify + smoke green); then `FENIXD_UPSTREAM_OFFLINE=1 python3 build_site.py` also succeeds from the refreshed copy.
- [ ] 4.4 `README.md`: update the "上游内容" section (whole `docs/help` subtree incl. `en/`, `diagrams/`, `manifest.json`; output layout `help/<slug>.html` + `help/en/<slug>.html`; catalog driven by the manifest) and the help page count statement.
- [ ] 4.5 `.github/workflows/deploy-pages.yml`: extend the warm-up URL list with a `help/en/*.html` glob (the current list globs `specs/.../prototype/help/*.html` only, which excludes the new en pages).
