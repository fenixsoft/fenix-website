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

- [x] 1.1 `tools/sync_upstream.py`: copy the whole `docs/help` subtree (all `.md` including `en/`, `diagrams/**/*.svg`, `images/*`, `manifest.json`, `*.txt`); `--check` requires `manifest.json` and counts zh docs; update the docstring layout section.
- [x] 1.2 Refresh the in-repo copy from the local Fenix Harness checkout: `FENIX_HARNESS_SRC_URL=/mnt/docker-nvme/root/fenix-harness python3 tools/sync_upstream.py` (network fallback to GitHub is allowed to fail; the local path is the source of truth for this SPEC), then `python3 tools/sync_upstream.py --check`.

## 2. Catalog from the manifest

- [x] 2.1 `build_site.py`: load `upstream/docs/help/manifest.json` (WARN + inference fallback when missing); replace `DOC_GROUPS`, `DOC_TAGS`, `HELP_GROUP_ORDER` and number-based key derivation with manifest-driven cards, groups, tags (tag by group: reference/runbooks → manual, appendix README → install, others → topic) and left-nav order; docs.html group DOM is generated at build time (the prototype's four static `docs-group-*` blocks and `grp.N.t` heading keys are replaced wholesale — drop the 4-block count assertion in `rebuild_doc_groups`), group-label i18n keys generated from the manifest groups; `build_doc_metas` keys from the manifest name (stable across renumbering).
- [x] 2.2 `update_i18n_docs`: zh pack = manifest `title` + zh digest (first paragraph); en pack = `title_en` (fallback zh title) + en digest; digest comes from the corresponding language source.
- [x] 2.3 Raise `EXPECTED_HELP_MIN` to 30 and keep the cross-directory duplicate check for the zh set only.

## 3. Bilingual rendering

- [x] 3.1 `discover_help_mds`: exclude `en/` from the zh set; build the en map `en/<rel>` → path for documents that have an English version.
- [x] 3.2 `md_to_html(..., lang=...)`: render zh to `help/<slug>.html` (`lang="zh-CN"`) and en to `help/en/<slug>.html` (`lang="en"`); nav titles per language; meta line (`> 最后更新：…` / `> Last updated: …`) rendered as the muted right-aligned aside of the title row instead of a blockquote.
- [x] 3.3 Images: `![alt](src)` → `<figure class="help-figure"><img …><figcaption>图-N/Figure N alt</figcaption></figure>`; resolve `src` relative to the document path (zh `../images/`, en `../../images/`; root-level docs use no `../` prefix), copy `help/images/` to the output; click opens the lightbox — prototype pages embed it inline, so the lightbox script/styles are copied into the help template (help pages have no lightbox today).
- [x] 3.4 Diagrams: inline `diagrams/*.svg` and `diagrams/en/*.svg` (strip XML declaration, keep class vocabulary), caption from the SVG `<title>` with the same figure numbering; copy the `.fd-*` vocabulary CSS into the help page CSS mapped to the site's CSS variables (light + dark), no animations.
- [x] 3.5 Links: `.md` links rewritten per language tree with anchors preserved; `spec/knowledge/…` (repo-root-relative) → `GITHUB_BLOB_BASE/<path>`; keep external links unchanged.
- [x] 3.6 Help page chrome: inject a `data-i18n` dictionary for group labels (from manifest), on-this-page title, related-documents heading and previous/next labels; show the language switch on help pages and make it navigate to the counterpart (hide when none); keep `set_default_lang` excluding help pages.
- [x] 3.7 Help CSS: figure ≤ 80% content width with centered 12px caption, `.fenix-diagram-wrap` ≤ 80%, blockquote left rule + tint (mirror the Dashboard help center rules), all colors via existing CSS variables.

## 4. Verification and docs

- [x] 4.1 `verify()`: expect zh + en page counts from the manifest/en map; check every `src`/`href` under `help/` resolves (images, diagrams inlined so no file refs); check `lang` attributes; fail if any raw `![` or `<pre class="mermaid">` without the vendor script remains.
- [x] 4.2 `smoke()`: open one zh and one en help page over the local HTTP server and assert the title and a figure caption are present.
- [x] 4.3 Build end to end: `FENIX_HARNESS_SRC_URL=/mnt/docker-nvme/root/fenix-harness python3 build_site.py` succeeds (verify + smoke green); then `FENIX_HARNESS_UPSTREAM_OFFLINE=1 python3 build_site.py` also succeeds from the refreshed copy.
- [x] 4.4 `README.md`: update the "上游内容" section (whole `docs/help` subtree incl. `en/`, `diagrams/`, `manifest.json`; output layout `help/<slug>.html` + `help/en/<slug>.html`; catalog driven by the manifest) and the help page count statement.
- [x] 4.5 `.github/workflows/deploy-pages.yml`: extend the warm-up URL list with a `help/en/*.html` glob (the current list globs `specs/.../prototype/help/*.html` only, which excludes the new en pages).

## 验证修复（原地打回第 1 轮）

- [x] 先复核失败有效性：逐条核对 `spec/changes/bilingual-help-docs-manifest/verification-report.md` 中失败场景的期望断言（状态字面量/选择器/前置数据）与产品实际行为是否相符——断言与产品不符属场景缺陷，修场景文件；确属产品行为不符才修产品代码（复核结论：场景断言与 tasks.md 2.1 及 help-catalog-manifest-sync spec「When the manifest is missing the build falls back to inference and prints a WARN」相符，产品 clone 步骤硬失败不符——真实产品 Bug，修产品代码）
- [x] 按复核结论修复：场景缺陷改场景文件，真实产品 Bug 改产品代码（verify_snapshot(require_manifest) 参数化：ensure() 构建期两路径容忍缺 manifest 仅 WARN，--check/--offline 校验门保持严格；commit d7e8e61）
- [x] 修复后重跑验证确认通过（探针复刻被修场景：缺 manifest 离线构建 BUILD_EXIT=0 且日志含 WARN；--check 缺 manifest 仍 exit 1 点名 manifest.json；恢复 manifest 离线重建回 manifest 驱动——34 卡片/34 zh/33 en，与第 1 轮 cli-build-bilingual-site 绿基线一致）
- 派单失败指纹（受理比对基线）：cli-build-manifest-fallback=1852daa035e1
- 修复申报探针义务（judge-repair-claim-gate）：product 修复申报前MUST 对被修场景做最小真机探针（针对修复后产物——重建/重载后实例或构建，不得对未加载修复的旧实例取证），并按 .fenix-run-result.json `verification.repair_probe` 字段（scenario_id/fingerprint/matches_dispatch）附探针签名与上述派单指纹的一致性标注；探针复现派单指纹不得申报成功（受理指纹门将拒收）
