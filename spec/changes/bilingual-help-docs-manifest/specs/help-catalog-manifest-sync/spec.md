# Spec Delta: help-catalog-manifest-sync

## ADDED Requirements

### Requirement: Upstream copy carries the manifest and overlays

`tools/sync_upstream.py` SHALL copy the whole `docs/help` subtree of the Fenix Harness repository — all Markdown including `en/`, `diagrams/` (zh and en), `images/` and `manifest.json` — into `upstream/docs/help/`. `--check` SHALL fail when `manifest.json` is missing.

#### Scenario: Manifest and overlays present after sync
- **WHEN** `python3 tools/sync_upstream.py` completes successfully
- **THEN** `upstream/docs/help/manifest.json`, `upstream/docs/help/en/README.md`, `upstream/docs/help/diagrams/en/state-machine.svg` and `upstream/docs/help/images/01-app-wall.png` exist

#### Scenario: Integrity check rejects a copy without manifest
- **WHEN** `manifest.json` is deleted from `upstream/docs/help/` and `python3 tools/sync_upstream.py --check` runs
- **THEN** the check fails with a non-zero exit and names the missing file

### Requirement: Docs catalog follows the manifest

`build_site.py` SHALL build the docs.html cards, their grouping, tags and the help-page left navigation from `upstream/docs/help/manifest.json`: card order equals the manifest order, groups follow the manifest groups with their `label_zh` / `label_en` (order convention: the manifest `groups` array lists the appendix group `""` first, but it always renders last — getting-started / scenarios / guides / reference / runbooks / appendix), card titles are `title` (zh pack) and `title_en` (en pack). No document number or group may be hard-coded in `build_site.py`. When the manifest is missing the build falls back to inference and prints a WARN.

#### Scenario: Cards mirror the manifest
- **WHEN** `docs.html` is inspected after a build against the current upstream
- **THEN** it contains one card per manifest entry (34), grouped into getting-started / scenarios / guides / reference / runbooks / appendix in that order, and the `PROTO_I18N` zh pack holds the zh titles while the en pack holds `title_en`

#### Scenario: Restructure flows through without code changes
- **WHEN** a document is added to the upstream `docs/help` and `manifest.json` in a later sync
- **THEN** the next build emits its card and help pages without any change to `build_site.py`

### Requirement: Left navigation uses manifest order and language titles

Help pages SHALL list the documents in the left navigation in manifest order grouped by manifest group, titled per page language (zh pages: `title`, en pages: `title_en`), linking to the page in the same language.

#### Scenario: Navigation on an English page
- **WHEN** `help/en/getting-started/02-concepts.html` is opened
- **THEN** the left nav shows English group labels and English titles in manifest order and every link points into `help/en/`
