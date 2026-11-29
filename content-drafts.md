# Website content drafts

Draft text for the site, written by Claude from Víctor's application materials
(CVs 01–06, CONTEXTO_CANDIDATURAS_CLAUDE.md) and the abstract of the accepted
GBE manuscript. Víctor reviews it; Claude Code may edit for length and
formatting but must not add facts.

Status of the Hyles/Rhodafra article: **"Accepted" in Genome Biology and
Evolution**. Never "in press" or "published"; no DOI yet.

---

## Home

**Descriptor (one line)**

Evolutionary biologist and bioinformatician working on the phylogenomics and evolutionary history of non-model insects.

**Bio**

I study how insect lineages diverge, exchange genes and spread across
landscapes, using genomic data from fresh tissue and historical museum
specimens. My recent work addresses the hawkmoth genera *Hyles* and
*Rhodafra* (Sphingidae), where I test whether discordance among gene trees
reflects hybridization or incomplete lineage sorting. I trained as a zoologist
and entomologist at the University of León (PhD 2024), working on aphid
taxonomy and aphid-induced galls, and hold an MSc in Bioinformatics from the
University of Valencia. I am also a member of the BioDatev team, which
provides biostatistics, bioinformatics and consulting services.

**Research cards (link to /research/)**

1. **Phylogenomics and reticulate evolution** — Hybridization and lineage sorting in hawkmoths, using historical DNA from museum specimens.
2. **Aphid systematics** — Species descriptions, morphs and distribution of aphids from the Iberian Peninsula and southern South America.
3. **Aphid-induced galls** — Structure, physiology and adaptive significance of galls induced by aphids of the tribes Fordini and Pemphigini.

---

## Research

### Current work

#### Phylogenomics and reticulate evolution of *Hyles* and *Rhodafra*

**Question.** How did the hawkmoth genera *Hyles* and *Rhodafra* diversify,
and does discordance among gene trees reflect gene flow or incomplete lineage
sorting?

**Study system.** *Hyles* and *Rhodafra* (Lepidoptera: Sphingidae): fresh
tissue of several *Hyles* species and historical DNA from museum specimens of
both *Rhodafra* species, including the endemic *Hyles* lineages of Hawaii.

**Approach.** Genome-wide SNP data from short-read sequencing; damage
assessment of historical DNA (mapDamage2); nuclear and mitochondrial
phylogenies; coalescent species trees (ASTRAL, SVDquartets) and concordance
factors; tests of introgression against incomplete lineage sorting (Dsuite,
HyDe, QuIBL, TWISST); ancestral range estimation (BioGeoBEARS). All analyses
run as reproducible Bash, R and Python workflows on a SLURM cluster.

**Main results.** *Hyles* and *Rhodafra* are reciprocally monophyletic sister
genera. Within *Hyles*, extensive mito-nuclear discordance and low concordance
factors indicate reticulate evolution: ancient admixture and incomplete
lineage sorting shaped the deep phylogeny, gene flow was detected between
*Rhodafra* and the *Hyles* lineage sister to *H. lineata*, and the Hawaiian
endemic clade may have a hybrid origin. Biogeographic analyses support subset
speciation, not founder-event speciation.

**Carried out at** Senckenberg Natural History Collections Dresden (2025–2026).

**Publications:** `moreno26rhodafra` · **Talks:** `smbe2026`, `iberico2025` ·
**Code:** Rhodafra-hyles repository.

**Image:** placeholder — specimen of *Hyles* or *Rhodafra*.

### Earlier work

#### Aphid systematics

**Question.** Which aphid species occur in poorly studied regions and on
which host plants, and how are they distinguished?

**Study system.** Aphids (Hemiptera: Aphididae): *Aphis* and *Uroleucon*
species from Argentina and Chile; Iberian records of *Hyalopterus*,
*Tinocallis*, *Prociphilus*, *Brachycolus* and *Longicaudinus*.

**Approach.** Morphological study of whole-mount preparations; descriptions
of new species and of previously unknown sexual morphs; COI-based
phylogenetic analyses within taxonomic studies.

**Publications:** `nafra2022genus`, `nafra2022aphis`, `nafria2019species`,
`moreno2018especies`, `Casiraghi03092025`, `Casiraghi2022Tinocallis`,
`casiraghipresence`, `casiraghi2020description`.

**Image:** placeholder — slide-mounted aphid.

#### Aphid-induced galls

**Question.** What is the adaptive significance of the galls induced by
aphids of the tribes Fordini and Pemphigini? (PhD thesis, University of León,
2024.)

**Study system.** Galls induced by Fordini and Pemphigini aphids, including
nine galls on *Populus nigra* in the Iberian Peninsula and galls of *Geoica
utricularia*.

**Approach.** Study of histological preparations under light and electron
microscopy; physiological analyses of gall tissue (starch, phenolics, amino
acids); statistical comparison of gall structure across hosts and host
varieties; effect of parasitoids (*Monoctonia pistaciaecola*) on gall
development.

**Publications:** `alvarez2025`, `alvarez2020microscopic`,
`martinez2018quantitative`, `martinez2021experimental` · **Talks:** `iberico2023monoctonia`, `aeento2017geoica`.

**Image:** placeholder — aphid gall.

#### *Lipara* and gall-inquiline chloropids

New distribution data for *Lipara* Meigen (Diptera: Chloropidae) and its
gall-inquiline chloropids in the Iberian Peninsula.

**Publications:** `moreno2018new` · **Talks:** `aeento2017lipara`.

---

## Software

| Repository | URL | Description |
|---|---|---|
| Rhodafra-hyles | https://github.com/vmoreg00/Rhodafra_Hyles_phylogenomics | Analysis code for the phylogenomics of *Hyles* and *Rhodafra* (Moreno-González et al., accepted, *Genome Biology and Evolution*). |
| mosquito |  https://github.com/vmoreg00/mosquito | Analysis of introgression between populations of *Culex pipiens* |
| taxonomist |  https://github.com/vmoreg00/taxonomy-R-package | R package to accelerate taxonomy (poster, XX Congreso Ibérico de Entomología, 2023). Hidden until the repository exists. |

---

## CV (web version)

Source: `cv_latex/CV_Victor_Moreno-Gonzalez_master.tex`. Use only:

- **Positions:** Senckenberg (Postdoctoral Researcher | Bioinformatician, May 2025 – October 2026); BioDatev (Bioinformatician | Co-founder, September 2021 – May 2025); University of León (Lecturer & Researcher, Zoology, January 2019 – April 2023). One or two bullets each, taken from the master.
- **Education:** PhD, MSc, BSc with thesis titles.
- **Teaching and supervision:** one-line summary.
- **Grants and awards.**
- **Skills:** programming languages and core methods (no skill-level dots).
- **Languages.**
- **Conference contributions:** from the .bib (`@presentation` entries), since the site has no Talks page.

Do **not** publish on the web: phone numbers, location, referees and their
contact details, courses list.

Downloadable PDF: compiled by Víctor from the master and placed in the site as
`cv.pdf`. TODO: decide whether the public PDF is the full master or a shorter
version without phone and referees.
