# Spec Delta: bilingual-help-rendering

## ADDED Requirements

### Requirement: Every document renders in both languages

`build_site.py` SHALL render each zh document to `help/<slug>.html` with `<html lang="zh-CN">` and, when `upstream/docs/help/en/<same path>.md` exists, the English document to `help/en/<slug>.html` with `<html lang="en">`. Documents without an English version (CHANGELOG) get no en page.

#### Scenario: Page counts
- **WHEN** the site is built against the current upstream (34 zh docs, 33 en docs)
- **THEN** `site/dist/help/` holds 34 zh pages and `site/dist/help/en/` holds 33 en pages, and `verify()` accepts exactly those counts

#### Scenario: Language attribute
- **WHEN** any generated help page is parsed
- **THEN** pages under `help/en/` declare `lang="en"` and all other help pages declare `lang="zh-CN"`

### Requirement: Language switch on help pages

Help pages SHALL show the site's language switch; activating it navigates to the counterpart page in the other language, and it is hidden when no counterpart exists. Help-page chrome (group labels, on-this-page title, related-documents heading, previous/next) is localized through the site's `data-i18n` mechanism.

#### Scenario: Switch from zh to en
- **WHEN** the language switch is used on `help/02-concepts.html`
- **THEN** the browser lands on `help/en/02-concepts.html` with English chrome

#### Scenario: No counterpart
- **WHEN** `help/CHANGELOG.html` is opened in the English UI
- **THEN** the language switch is hidden and the page is the Chinese content

### Requirement: Figures with captions

Markdown images in documents SHALL render as `<figure>` containing the image and a centered `<figcaption>` with the alt text prefixed `图-N` (zh) or `Figure N` (en), numbered per document in source order; figures display at at most 80% of the content width and open the existing lightbox on click. Image sources resolve relative to the document's own path (zh: `../images/…`, en: `../../images/…`) and are copied to `help/images/`.

#### Scenario: Screenshot figure on an English page
- **WHEN** `help/en/README.html` is inspected
- **THEN** it contains `<figure>` elements whose images resolve to existing files under `help/images/` and whose captions read `Figure 1 …`, `Figure 2 …`

### Requirement: Inline semantic SVG diagrams

References to `diagrams/*.svg` (zh) and `diagrams/en/*.svg` (en) SHALL be inlined into the page as `<svg class="fenix-diagram">` at build time with the `.fd-*` class vocabulary defined in the help CSS (colors via the site's CSS variables, light and dark). Diagrams render at at most 80% of the content width, centered, with a caption taken from the SVG `<title>`.

#### Scenario: Diagram inlined and themed
- **WHEN** `help/en/getting-started/02-concepts.html` is inspected in light and dark themes
- **THEN** the four-step loop appears as an inline `<svg class="fenix-diagram">` with English labels, and its node and text colors follow the theme

### Requirement: Link rewriting per language and knowledge links to GitHub

`.md` links between help documents SHALL be rewritten to the `.html` page of the same language (zh links → `help/…`, en links → `help/en/…`) with anchors preserved; `spec/knowledge/…` links SHALL point at `GITHUB_BLOB_BASE/<path>`; external links stay unchanged.

#### Scenario: Links on an English page
- **WHEN** `help/en/getting-started/23-first-spec-tutorial.html` is inspected
- **THEN** its links to other documents point into `help/en/` and its `spec/knowledge/…` links point to `https://github.com/fenixsoft/fenix-harness/blob/main/spec/knowledge/…`

#### Scenario: Integrity
- **WHEN** `verify()` runs after the build
- **THEN** no page references a missing local file or an in-tree anchor that does not exist
