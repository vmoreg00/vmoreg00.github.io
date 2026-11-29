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
| `publications.yml` | Site selection and research-line tags for publications |

Working files not rendered: `CLAUDE.md`, `site-spec.md`, `content-drafts.md`, `cv_latex/`.

## Local build and preview

```bash
quarto render      # writes the site to _site/
quarto preview     # live preview with reload
```

<!-- TODO (Phase 1, step 5): pre-render requirements, CI checks, deployment -->
