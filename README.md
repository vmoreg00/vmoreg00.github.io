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
| `*.qmd` | Pages: index, research, publications, software, cv |
| `MyPublications.bib` | Master bibliography, shared with the LaTeX CV. Do not edit for the site |
| `publications.yml` | Site selection, research-line tags and extra links for publications |
| `scripts/build_publications.py` | Pre-render step: `.bib` + `publications.yml` → `generated/publications.yml` (not committed) |
| `templates/*.ejs` | Listing templates: publications, compact publications and conference contributions (Research page), software |
| `software.yml` | Repositories on the Software page (`show: false` hides one) |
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

<!-- TODO (Phase 1, step 5): pre-render requirements, CI checks, deployment -->
