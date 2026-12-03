# vmoreg00.github.io

Personal academic website of Víctor Moreno-González, built with
[Quarto](https://quarto.org) **1.12.3** (pinned; `quarto-required` in
`_quarto.yml` makes other versions fail).

## Layout

| File | Purpose |
|---|---|
| `_quarto.yml` | Single site config: name, links, email, navigation, enabled features |
| `_brand.yml` | Colors for light and dark mode (contrast values in comments) |
| `styles/site.scss` | Layout and typography rules (no literal colors) |
| `*.qmd` | Pages: index, research, publications, code, cv |
| `MyPublications.bib` | Master bibliography, shared with the LaTeX CV. Do not edit for the site |
| `publications.yml` | Site selection, research-line tags and extra links for publications |
| `scripts/build_publications.py` | Pre-render step: `.bib` + `publications.yml` → `generated/publications.yml` (not committed) |
| `templates/*.ejs` | Listing templates: publications, compact publications and conference contributions (Research page), code |
| `code.yml` | Repositories on the Code page (`show: false` hides one) |
| `shortcodes/social-links.lua` | `{{< social-links >}}`: GitHub/ORCID/Scholar/email buttons from `person:` in `_quarto.yml` (Home and footer) |
| `shortcodes/figure-placeholder.lua` | `{{< figure-placeholder "description" >}}`: gray box with crossed diagonals until a photo exists |
| `requirements.txt` | Exact versions of the Python packages used by the pre-render step |

Working files not rendered: `CLAUDE.md`, `site-spec.md`, `content-drafts.md`, `cv_latex/`.

## Local build and preview

One-time setup (Python ≥ 3.10):

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Build or preview with the virtual environment active, so that Quarto's
pre-render step finds the packages:

```bash
source .venv/bin/activate
quarto render      # writes the site to _site/
quarto preview     # live preview with reload
```

## Publications

- Add or edit entries in `MyPublications.bib` (shared with the LaTeX CV).
- Every non-`@presentation` entry must be listed under `publications:` in
  `publications.yml` with `show: true` or `show: false`, and at least one tag
  from `tags:`. Every `@presentation` entry must be listed under
  `presentations:` (`lines: []` if it belongs to no research line).
- The Research page shows, for each line, the publications and presentations
  tagged with it (`phylogenomics`, `aphids`, `galls`, `lipara`).
  Optional `links:` with `pdf`, `data`, `code` (https URLs only).
- The build stops with a message naming the entry if anything is missing or
  malformed.

Input assumptions checked by `scripts/build_publications.py`:

- Entry types: `@article`, `@inbook` (publications) and `@presentation`
  (congress communications; never on the Publications page). Presentations
  need `author`, `title`, `titleaddon`, `eventtitle`, `venue` and a
  four-digit `date`.
- Your name is wrapped in `\textbf{}` in exactly one author of each shown entry.
- `year` is a four-digit year, or `Accepted` / `In press`; those entries are
  shown in a block above the years.
- `doi`, if present, is a bare DOI (`10.xxxx/...`), not a URL.
- LaTeX in author, title, journal, book title, pages and publisher is limited
  to accents (`{\'a}`, `\v{s}`, ...), `\emph`, `\textit`, `\textbf`,
  `\texttt`, `\upshape`, `\&` and `\textregistered`. Any other command stops the build;
  add it to the script if needed.
- Author names are shown as surname plus initials (`Nieto Nafría JM`);
  lowercase particles in the given-name part (`de`, `dos`) are dropped.

## Checks

`scripts/check_site.sh` validates the rendered site:

- `internal` (default): HTML validation with the Nu Html Checker, plus
  internal links and anchors with lychee (offline). Errors in markup that
  Quarto itself writes in `<head>` (duplicate IDs `quarto-bootstrap` and
  `quarto-text-highlighting-styles`, the `append-hash` attribute on `<link>`)
  are filtered out.
- `external`: links to other sites. Hosts that block automated requests
  (HTTP 403/429) are accepted; Google Scholar is skipped. In CI this step
  reports only and does not block deployment.

To run it locally you need Java 11+, `vnu.jar` (npm package `vnu-jar`, version
in the workflow file) and `lychee` (version in the workflow file):

```bash
VNU_JAR=/path/to/vnu.jar scripts/check_site.sh internal
scripts/check_site.sh external
```

## Deployment

`.github/workflows/deploy.yml` runs on every push to `master`, on pull
requests and on manual dispatch:

1. Install Python packages (`requirements.txt`) and Quarto 1.12.3.
2. `quarto render` (runs the publications pre-render step).
3. Validate HTML and internal links; any error stops the workflow.
4. Check external links (report only).
5. On `master` only: deploy `_site/` to GitHub Pages.

One-time repository setting: **Settings → Pages → Build and deployment →
Source: GitHub Actions**.

To publish a change:

```bash
git add -A
git commit -m "Describe the change"
git push
```

Progress and errors: the repository's **Actions** tab. The site is served at
<https://vmoreg00.github.io>.

### Updating pinned versions

- Quarto: `QUARTO_VERSION` in the workflow, `quarto-required` in
  `_quarto.yml`, and this README.
- Python packages: `requirements.txt`.
- Validation tools: `VNU_VERSION`/`VNU_SHA1` and `LYCHEE_VERSION`/`LYCHEE_SHA256`
  in the workflow (checksums from the npm registry and the lychee release page).
- GitHub Actions are pinned by commit SHA, with the version in a comment.
