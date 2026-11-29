# Personal academic website — Víctor Moreno-González

Read `site-spec.md` first: it holds the agreed structure, style, generator decision and open items.
Site text comes from `content-drafts.md` (drafted by Claude, under review by Víctor). Edit for length and markup only; do not add facts.

## Context
- Private project, not BioDatev work. Converse in American English. Code, comments, file names and commit messages in English.
- Do not apply BioDatev branding or voice. BioDatev appears only as one CV entry and one sentence in the Home bio.
- Site content in English.

## Content rules
- Use only information Víctor provides or that is in this folder (`MyPublications.bib`, `publications.yml`, `content-drafts.md`, `portrait.jpeg`, `cv_latex/`).
- `cv_latex/` holds the extended master CV (LaTeX, compiled by Víctor). It is a source, not site content: exclude it from the Quarto render and never publish phone numbers, location or referees from it.
- Never invent publications, DOIs, journals, dates, awards, affiliations, grants, IDs or metrics. Missing content → visible placeholder plus an HTML comment, e.g. `<!-- TODO: add DOI -->`, and list what is needed.
- Do not describe the Hyles/Rhodafra manuscript status beyond what Víctor confirms.
- No personal circumstances (employment status, residence, private contact details). The former institutional email is inactive; use only the email Víctor provides.
- Writing style: sober, precise, short sentences, no promotional language or superlatives. Research described as question, organisms, approach, methods.

## Known identifiers
- GitHub: https://github.com/vmoreg00 (site repo: `vmoreg00.github.io`)
- ORCID: https://orcid.org/0000-0003-0094-1559
- Google Scholar: https://scholar.google.es/citations?user=Rnpt8PUAAAAJ

## Technical rules
- Generator: Quarto (see `site-spec.md` for the comparison). Pin the Quarto version in CI and in the README.
- Deploy to GitHub Pages via GitHub Actions.
- All configurable values (name, links, colors, paths) in `_quarto.yml` or one top-level config file, not scattered in templates.
- Keep dependencies minimal and pinned (`requirements.txt` with exact versions for the pre-render script). No JS beyond what Quarto ships; disable unused features (e.g. search).
- `MyPublications.bib` is the master bibliography and is also used for a LaTeX CV: do not modify it. Site-specific selection and tags live in `publications.yml`.
- Shell scripts: `set -euo pipefail`, input checks, parameters at the top. Python scripts: check inputs exist and have the expected format; fail with clear messages.
- CI: build, then validate output (link check, HTML validation).
- Requirements: responsive, accessible (semantic HTML, alt text, WCAG AA contrast in both light and dark mode), fast, valid metadata (title, description, Open Graph), no tracking.
- State assumptions about input formats in the README.
- `README.md`: local build/preview and deployment procedure.

## Working with Víctor
- Question decisions when there is a better option; say so directly.
- If unsure about a Quarto or GitHub Pages behavior, say so and point to the docs.
- No preambles or closing summaries.
