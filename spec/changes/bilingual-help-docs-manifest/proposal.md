## Why

The website already refreshes `upstream/docs/help` from the Fenix Harness repository at build time and discovers the document list from the file tree, but two gaps make the docs area stale and Chinese-only:

1. The Fenix Harness help docs now ship an English overlay (`docs/help/en/<same path>`), five semantic SVG diagrams (`docs/help/diagrams/`, plus `diagrams/en/`), 26 screenshots under `images/`, and a machine-readable catalog `docs/help/manifest.json` (HELP_DOC_ORDER order, groups with zh/en labels, zh/en titles). The website ignores all of it: `discover_help_mds` would even abort on the `en/` mirror ("跨目录重名"), `md_to_html` renders no images at all, and the English UI shows Chinese card titles because `update_i18n_docs` writes the zh title into both language packs.
2. The docs catalog is only half-derived: the file tree is discovered, but the card groups are hard-coded by legacy numbers (`DOC_GROUPS` → `start/operate/deep/ops`, `DOC_TAGS`), so a restructure (five groups, docs 22–35, a new `scenarios/` group) can never be reflected, and the left nav group order (`HELP_GROUP_ORDER`) misses `scenarios`.

Fenix Harness now exports `docs/help/manifest.json` as the single source of truth for order, groups and bilingual titles (guarded by a `--check` test in Fenix Harness). The website should consume that manifest instead of inferring, and render every document twice.

## What Changes

- `tools/sync_upstream.py`: copy the whole `docs/help` subtree including `en/`, `diagrams/`, `images/` and `manifest.json`; integrity check counts zh docs and requires the manifest.
- `build_site.py`:
  - `render_docs` reads `manifest.json` (fallback to inference with a warning); docs.html cards, groups, tags and the help-page left nav follow the manifest (order, groups, bilingual titles). `DOC_GROUPS`, `DOC_TAGS` and the 4-entry `HELP_GROUP_ORDER` are removed.
  - Each document renders twice: `help/<slug>.html` (`lang="zh-CN"`) and `help/en/<slug>.html` (`lang="en"`) when the English source exists; CHANGELOG (no English) gets no en page.
  - Help pages join the site i18n: chrome strings (groups, "On this page", "Related documents", language switch) via the `data-i18n` dictionary; the language switch navigates between the zh and en counterparts and is hidden when no counterpart exists.
  - `md_to_html` gains images (`<figure>` + centered `<figcaption>` with `图-N` / `Figure N`), inline semantic SVG diagrams (build-time inlining with the `.fd-*` class vocabulary and its CSS), `.md` → `.html` link rewriting per language tree, and `spec/knowledge/…` links pointing at the GitHub blob URL.
  - `update_i18n_docs`: zh pack gets manifest zh titles and zh digests; en pack gets `title_en` and en digests.
  - `verify()` / `smoke()`: page counts (zh + en), every referenced asset exists, en pages carry `lang="en"`, no raw `![` remains, one en help page is smoke-opened. `EXPECTED_HELP_MIN` raised to 30.
- Help page CSS: figures at ≤ 80% content width with captions, `.fd-*` diagram vocabulary, blockquote styling (mirrors the Dashboard help center rules).
- `README.md`: upstream section describes `en/`, `diagrams/`, `manifest.json` and the bilingual output layout.

## Capabilities

### New Capabilities

- `bilingual-help-rendering`: help documents rendered in zh and en from the upstream overlay with language-following chrome, figures, inline diagrams and per-language link rewriting.
- `help-catalog-manifest-sync`: the website docs catalog (cards, groups, nav) generated from `docs/help/manifest.json` carried by the upstream copy.

### Modified Capabilities

(none — the website has no prior capability specs for the docs pipeline.)

## Impact

`build_site.py`, `tools/sync_upstream.py`, `tools/help_template.py`, the help-page CSS in the prototype output, `upstream/` (refreshed copy), `README.md`. No runtime dependency is added (Python standard library only, as today). Production builds keep pulling Fenix Harness from GitHub; the new structure becomes visible there once Fenix Harness `main` is pushed (local verification uses `FENIX_HARNESS_SRC_URL=<local Fenix Harness path>`).

## Docs Impact

```yaml
impacted_docs: []
knowledge_pages: []
no_impact: "This project has no docs/help or spec/knowledge tree; the website itself is the deliverable and its README is updated as a task."
```
