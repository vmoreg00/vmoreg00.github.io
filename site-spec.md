# Personal website: structure and style spec

Status: structure and style agreed 2026-11-28. Generator: Quarto, confirmed 2026-11-29, pinned to 1.12.3.

## Structure

Navigation: Home · Research · Publications · Code · CV

| Path | Content | Source |
|---|---|---|
| `/` | Name, one-line descriptor, portrait, 3–4 sentence bio (incl. one line on BioDatev), three research cards (reticulate evolution, aphid systematics, aphid galls), link row (GitHub, ORCID, Google Scholar, email) | `_quarto.yml` + `index.qmd` |
| `/research/` | Current work: one block, phylogenomics and reticulate evolution of *Hyles* and *Rhodafra* (historical DNA, introgression vs. ILS). Earlier work: aphid systematics; aphid-induced galls; *Lipara* and gall-inquiline chloropids. No population-genomics block (no public work to show yet). Each block: question, study system, approach/methods, related publications, related code, image. Text in `content-drafts.md` | `research.qmd` + generated publication data (filtered by `lines` tag) |
| `/publications/` | Selected publications only, grouped by year; own name highlighted; DOI/PDF/data/code links; accepted/in-press items in a separate block at the top; footer line pointing to Google Scholar and ORCID for the full list | `MyPublications.bib` + `publications.yml` |
| `/code.html` (renamed from Software, 2026-11-29) | Three repositories: Rhodafra-hyles, mosquito, taxonomist. One-line description, language, link. List `taxonomist` only once the repository exists (no dead links) | `code.yml` |
| `/cv/` | Short web CV + downloadable `cv.pdf`. BioDatev as one positions entry. Congress communications can go here (no Talks page) | `cv.qmd` + PDF |

- No separate Contact page; links on Home and in footer.
- No optional sections (news, talks, teaching) for now.
- Audience: academic (collaborators, PIs, hiring committees).
- BioDatev: CV entry + one sentence in Home bio. Not a main element.

## Style

- Feel: minimal, text-first, with light modern-clean touches.
- Layout: top nav bar (name left, links right), centered content column.
- Color: neutral black/gray/white base, one accent in deep teal / blue-green. Two accent values (darker for light mode, lighter for dark mode), both checked against WCAG AA.
- Typography: all sans-serif, system font stack (no web fonts, no external requests).
- Dark mode: follows OS setting, plus a manual toggle.
- Imagery: portrait; own specimen/insect photos; figures from papers (check reuse license per figure). Until photos exist, use clearly marked placeholder boxes (LaTeX-draft style: gray box, crossed diagonals, caption "Figure placeholder: <description>"), same aspect ratio for all research-line images.

## Generator comparison

Criteria: maintenance burden, dependency risk, ease of updating publications, fit with existing skills (Bash/Python/R), fit with the style spec (minimal, little JS).

| | Quarto | Jekyll (al-folio / academicpages) | Hugo (Hugo Blox) | Plain HTML + small Python build |
|---|---|---|---|---|
| Install / CI | One pinned binary (Pandoc bundled); official `quarto-dev/quarto-actions` | Ruby + gems; `jekyll-scholar` is not on the GitHub Pages plugin allowlist, so Actions build is needed anyway | One binary; Hugo Blox adds Go modules and its own CLI | Python + 3–4 pinned packages |
| Dependency risk | Low | High: al-folio is large (many JS libraries, frequent breaking updates); Ruby is outside your stack | Medium–high: Hugo Blox/Wowchemy has a history of breaking changes | Low |
| Publications from BibTeX | Needs a pre-render script (bib → YAML) + listing template | Native with jekyll-scholar (al-folio); academicpages uses one Markdown file per paper | Import via a separate CLI; one folder per paper | Needs the same bib → data script |
| Your skills | Markdown + YAML + Python/R; transferable to reports and papers | Ruby, Liquid templates: new | Go templates: new | Python, HTML/CSS |
| Fit with minimal style | Medium: ships Bootstrap CSS and some JS; theming through SCSS variables | Low with al-folio; medium with academicpages | Low with Hugo Blox | High: exactly the CSS and JS you write |
| Dark mode + toggle | Built in (`theme: light/dark` + `respect-user-color-scheme: true`, Quarto ≥ 1.7) | Theme-dependent | Theme-dependent | ~20 lines of own JS |
| Who maintains the generator | Upstream | Theme authors (forks drift) | Theme authors | You |

### Recommendation: Quarto

- Single pinned binary, content in Markdown, one config file (`_quarto.yml`). Low ongoing maintenance.
- The BibTeX step is required in any option except Jekyll + jekyll-scholar. In Quarto it is a short Python `pre-render` script you can read and modify.
- Dark mode with OS preference and toggle is built in; no custom JS needed.
- The skill transfers to your analysis reports and manuscripts.

Accepted cost: Bootstrap CSS/JS is loaded on every page. Keep it lean by disabling site search and unused features, and override styles with a small SCSS file. Verify page weight after the first build.

Choose plain HTML + Python instead if strict minimalism (no Bootstrap, full control of every byte) matters more than not owning the build code. Jekyll and Hugo are not recommended for this profile.

### Points to verify in the Quarto docs during the build
- Whether the navbar works without Bootstrap (`theme: none`); assumed no.
- Listing pages with custom EJS templates: verified (1.12.3). Quarto uses lodash templates (`<%=` raw, `<%-` escaped). Listing contents in folders starting with `_` are ignored, so generated data goes to `generated/`. Listings load `list.min.js` (~ 8 KB gzip).
- `project: pre-render:` for running the bib → YAML script: verified; a failing script stops the render.
- Verified 1.12.3: `search: false` removes the search UI and libraries; Bootstrap CSS (~70 KB gzip per theme) and JS are still loaded. Home page ≈ 220 KB gzip in total.

## Publications pipeline

- Master source: `MyPublications.bib` (also used for the LaTeX CV; keep it unchanged).
- Selection and site metadata: `publications.yml` (which keys to show, research-line tags, extra links).
- Pre-render script converts LaTeX markup (`\textbf`, `\emph`, accents, `\href`) and writes the data used by the listing.
- Assumptions about the .bib: own name wrapped in `\textbf{}`; `doi` present for most articles; `year` may be non-numeric (`Accepted`); `@presentation` entries (biblatex-apa) are congress communications and do not go on the Publications page.

## Decisions 2026-11-29

- Contact email: moreno95victor@gmail.com.
- Hyles/Rhodafra article: "Accepted" in Genome Biology and Evolution (never "in press"; no DOI yet).
- Publication selection: `publications.yml` reviewed by Víctor.
- Master CV source: `cv_latex/` (excluded from the site build).

## Decisions 2026-11-29

- Contact email: moreno95victor@gmail.com (in `_quarto.yml`).
- Hyles/Rhodafra article: label "Accepted"; no public PDF link.
- `publications.yml` selection approved as is.
- Repository URLs: see `content-drafts.md` (Software); descriptions/languages still TODO where missing.
- Colors live in `_brand.yml` (unified light/dark brand); names, links and nav in `_quarto.yml`. Inline `brand:` in `_quarto.yml` is not applied to website themes in Quarto 1.12.3.
- Page URLs are flat (`/research.html`), not `/research/`.

## Open items (needed from Víctor)

- Specimen photos (placeholders until then) and `cv.pdf`.
