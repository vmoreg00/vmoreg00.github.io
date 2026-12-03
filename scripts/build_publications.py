#!/usr/bin/env python3
"""Build the publication data for the website listing.

Reads the master bibliography (MyPublications.bib, never modified) and the
site selection (publications.yml), converts LaTeX markup to HTML and writes:
- generated/publications.yml: selected publications (templates/publications.ejs,
  templates/pub-compact.ejs);
- generated/presentations.yml: all @presentation entries, i.e. congress
  communications (templates/presentations.ejs).

Run automatically by Quarto as a pre-render step; can also be run by hand:
    python scripts/build_publications.py [--bib FILE] [--selection FILE] [--outdir DIR]

Input assumptions (fail with a clear message if violated):
- Every entry in publications.yml exists in the .bib, and every
  non-@presentation entry of the .bib is listed in publications.yml.
- Every @presentation entry (congress communication) is listed under
  `presentations:` in publications.yml, and only there. Presentations need
  author, title, titleaddon (e.g. "Poster presentation"), eventtitle, venue
  and a four-digit date.
- The site owner's name is wrapped in \\textbf{} in exactly one author of
  each shown entry.
- `year` is a four-digit year or a status word ("Accepted", "In press").
- Only the LaTeX commands handled in latex_to_html() appear in the fields
  used on the site; any other command stops the build.
"""

from __future__ import annotations

import argparse
import html
import re
import sys
import unicodedata
from pathlib import Path

try:
    import bibtexparser
    import yaml
except ImportError as exc:  # pragma: no cover
    sys.exit(f"ERROR: missing dependency ({exc.name}). Run: pip install -r requirements.txt")

# --------------------------------------------------------------------------
# Parameters
# --------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
BIB_FILE = ROOT / "MyPublications.bib"
SELECTION_FILE = ROOT / "publications.yml"
OUTPUT_DIR = ROOT / "generated"
PUBLICATIONS_OUT = "publications.yml"
PRESENTATIONS_OUT = "presentations.yml"

PRESENTATION_TYPES = {"presentation"}
PUBLICATION_TYPES = {"article", "inbook"}
STATUS_WORDS = {"accepted": "Accepted", "in press": "In press"}
LINK_KINDS = ("pdf", "data", "code")  # extra links allowed in publications.yml
SELECTION_ENTRY_FIELDS = {"show", "lines", "links"}
PRESENTATION_ENTRY_FIELDS = {"lines"}
SHORT_AUTHORS_MAX = 5   # Nature style: list all authors up to this number
SHORT_AUTHORS_KEEP = 3  # otherwise keep this many (plus the site owner) + et al.
PRESENTATION_REQUIRED = ("author", "title", "titleaddon", "eventtitle", "venue", "date")

# LaTeX accent command -> Unicode combining character.
ACCENTS = {
    "'": "\u0301", "`": "\u0300", "^": "\u0302", '"': "\u0308",
    "~": "\u0303", "=": "\u0304", ".": "\u0307", "u": "\u0306",
    "v": "\u030c", "H": "\u030b", "c": "\u0327", "k": "\u0328",
}
SYMBOLS = {
    r"\&": "&", r"\%": "%", r"\_": "_", r"\$": "$", r"\#": "#",
    r"\textregistered": "\u00ae", r"\ss": "\u00df", r"\o": "\u00f8",
    r"\O": "\u00d8", r"\ae": "\u00e6", r"\AE": "\u00c6", r"\l": "\u0142",
    r"\L": "\u0141",
}
# Private-use markers for formatting, replaced by HTML tags after escaping.
EM_OPEN, EM_CLOSE, ME_OPEN, ME_CLOSE = "\ue000", "\ue001", "\ue002", "\ue003"
CODE_OPEN, CODE_CLOSE = "\ue004", "\ue005"


class InputError(Exception):
    """Malformed or inconsistent input."""


# --------------------------------------------------------------------------
# LaTeX to HTML
# --------------------------------------------------------------------------
def _replace_command(text: str, command: str, open_marker: str, close_marker: str) -> str:
    """Replace \\command{...} (balanced braces) by markers around its content."""
    token = "\\" + command + "{"
    while (start := text.find(token)) != -1:
        depth, i = 1, start + len(token)
        while i < len(text) and depth:
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        if depth:
            raise InputError(f"unbalanced braces after \\{command}")
        inner = text[start + len(token): i - 1]
        text = text[:start] + open_marker + inner + close_marker + text[i:]
    return text


def latex_to_html(value: str, context: str) -> str:
    """Convert the subset of LaTeX used in the .bib to safe HTML."""
    text = " ".join(value.split())
    text = _replace_command(text, "emph", EM_OPEN, EM_CLOSE)
    text = _replace_command(text, "textit", EM_OPEN, EM_CLOSE)
    text = _replace_command(text, "textbf", ME_OPEN, ME_CLOSE)
    text = _replace_command(text, "texttt", CODE_OPEN, CODE_CLOSE)
    text = re.sub(r"\\upshape\s*", "", text)
    text = re.sub(r"\\i(?![A-Za-z])\s*", "i", text)  # dotless i in {\'\i}
    for latex, char in sorted(SYMBOLS.items(), key=lambda kv: -len(kv[0])):
        if latex[-1].isalpha():  # word command: one following space is a separator
            text = re.sub(re.escape(latex) + r"(?![A-Za-z]) ?", char, text)
        else:
            text = text.replace(latex, char)
    # Accents: \'a, \'{a}, {\'a}, \v{s}, \c c ...
    text = re.sub(
        r"\\([\'`^\"~=.])\s*\{?([A-Za-z])\}?",
        lambda m: m.group(2) + ACCENTS[m.group(1)], text)
    text = re.sub(
        r"\\([uvHck])(?:\{([A-Za-z])\}|\s+([A-Za-z]))",
        lambda m: (m.group(2) or m.group(3)) + ACCENTS[m.group(1)], text)
    text = text.replace("---", "\u2014").replace("--", "\u2013").replace("~", "\u00a0")
    leftover = re.search(r"\\[A-Za-z]+|\\.", text)
    if leftover:
        raise InputError(f"{context}: unsupported LaTeX command '{leftover.group(0)}'")
    text = text.replace("{", "").replace("}", "")
    text = unicodedata.normalize("NFC", text)
    text = html.escape(text, quote=False)
    return (text.replace(EM_OPEN, "<em>").replace(EM_CLOSE, "</em>")
                .replace(ME_OPEN, "").replace(ME_CLOSE, "")
                .replace(CODE_OPEN, "<code>").replace(CODE_CLOSE, "</code>"))


# --------------------------------------------------------------------------
# Authors
# --------------------------------------------------------------------------
def split_authors(value: str) -> list[str]:
    """Split a BibTeX name list on ' and ' outside braces."""
    names, depth, current = [], 0, []
    tokens = re.split(r"(\s+and\s+|[{}])", value)
    for tok in tokens:
        if tok == "{":
            depth += 1
        elif tok == "}":
            depth -= 1
        if depth == 0 and re.fullmatch(r"\s+and\s+", tok or ""):
            names.append("".join(current).strip())
            current = []
        else:
            current.append(tok or "")
    names.append("".join(current).strip())
    return [n for n in names if n]


def initials(given: str) -> str:
    """'Juan Manuel' -> 'JM'; 'Jean-Jacques Itzhak' -> 'J-JI'; 'J-JI' -> 'J-JI'.

    Lowercase particles in the given-name part ('Denis Coelho de') are skipped.
    """
    parts = []
    for word in given.replace(".", " ").split():
        if word[0].islower():  # particles such as 'de', 'dos', 'von'
            continue
        if re.fullmatch(r"[A-Z](?:-?[A-Z])*", word):  # already initials
            parts.append(word)
        else:
            parts.append("-".join(p[0].upper() for p in word.split("-") if p))
    return "".join(parts)


def format_author(raw: str, context: str) -> tuple[str, bool]:
    """Return ('Surname I', is_me) as HTML."""
    is_me = "\\textbf" in raw
    name = latex_to_html(raw, context)
    if name.strip().lower() == "others":
        return "et al.", False
    if "," in name:
        surname, given = (p.strip() for p in name.split(",", 1))
    else:  # 'Given Surname' form
        words = name.split()
        surname, given = words[-1], " ".join(words[:-1])
    formatted = f"{surname} {initials(given)}".strip()
    return formatted, is_me


def parse_authors(value: str, key: str, require_me: bool) -> list[tuple[str, bool]]:
    authors = [format_author(a, f"{key}.author") for a in split_authors(value)]
    if not authors:
        raise InputError(f"{key}: empty author field")
    n_me = sum(is_me for _, is_me in authors)
    if require_me and n_me != 1:
        raise InputError(
            f"{key}: expected the site owner's name in \\textbf{{}} in exactly one author, found {n_me}")
    return authors


def _author_html(name: str, is_me: bool) -> str:
    return f'<span class="pub-me">{name}</span>' if is_me else name


def format_author_list(value: str, key: str, require_me: bool) -> str:
    """Full list: 'A, B, C'."""
    return ", ".join(_author_html(n, me) for n, me in parse_authors(value, key, require_me))


def format_author_list_short(value: str, key: str) -> str:
    """Nature-style short list.

    Up to SHORT_AUTHORS_MAX authors: 'A, B & C'. More: the first
    SHORT_AUTHORS_KEEP authors, then the site owner if not among them, then 'et al.'.
    """
    authors = [(n, me) for n, me in parse_authors(value, key, require_me=True) if n != "et al."]
    truncated = len(authors) > SHORT_AUTHORS_MAX or len(authors) < len(split_authors(value))
    if not truncated:
        names = [_author_html(n, me) for n, me in authors]
        return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " & " + names[-1]
    kept = authors[:SHORT_AUTHORS_KEEP]
    names = [_author_html(n, me) for n, me in kept]
    if not any(me for _, me in kept):
        names.append("\u2026 " + _author_html(*next(a for a in authors if a[1])))
    return ", ".join(names) + " et al."


# --------------------------------------------------------------------------
# Entries
# --------------------------------------------------------------------------
def parse_year(value: str, key: str) -> tuple[int | None, str | None]:
    value = value.strip()
    if re.fullmatch(r"\d{4}", value):
        return int(value), None
    status = STATUS_WORDS.get(value.lower())
    if status is None:
        raise InputError(
            f"{key}: year '{value}' is neither a four-digit year nor one of {sorted(STATUS_WORDS.values())}")
    return None, status


def format_venue(fields: dict[str, str], entry_type: str, key: str) -> str:
    def get(name: str, required: bool = False) -> str:
        val = fields.get(name, "").strip()
        if required and not val:
            raise InputError(f"{key}: missing required field '{name}'")
        return latex_to_html(val, f"{key}.{name}") if val else ""

    pages = re.sub(r"^(\w+)-(\w+)$", "\\1\u2013\\2", get("pages"))  # 3-10 -> 3\u201310
    if entry_type == "article":
        venue = f"<em>{get('journal', required=True)}</em>"
        volume, number = get("volume"), get("number")
        if volume:
            venue += f" {volume}"
            if number:
                venue += f"({number})"
        if pages:
            venue += f": {pages}" if volume else f", {pages}"
        return venue
    # inbook
    editors = fields.get("editor", "").strip()
    venue = "In "
    if editors:
        eds = format_author_list(editors, key, require_me=False)
        venue += f"{eds} (Eds.), "
    venue += f"<em>{get('booktitle', required=True)}</em>"
    if pages:
        venue += f", pp. {pages}"
    publisher = get("publisher")
    if publisher:
        venue += f". {publisher}"
    return venue


def format_venue_short(fields: dict[str, str], entry_type: str, key: str,
                       year: int | None, status: str | None) -> str:
    """Nature style: '<em>Journal</em> <strong>12</strong>, 1–10 (2024)'."""
    def get(name: str) -> str:
        val = fields.get(name, "").strip()
        return latex_to_html(val, f"{key}.{name}") if val else ""

    pages = re.sub(r"^(\w+)-(\w+)$", "\\1\u2013\\2", get("pages"))
    when = f"({year})" if year else f"({status.lower()})"
    if entry_type == "article":
        venue = f"<em>{get('journal')}</em>"
        if get("volume"):
            venue += f" <strong>{get('volume')}</strong>"
        if pages:
            venue += f", {pages}"
        return f"{venue} {when}"
    # inbook: in <em>Book</em> (eds A & B) pages (Publisher, year)
    venue = f"in <em>{get('booktitle')}</em>"
    editors = fields.get("editor", "").strip()
    if editors:
        eds = [n for n, _ in parse_authors(editors, key, require_me=False)]
        venue += " (eds " + (eds[0] if len(eds) == 1 else ", ".join(eds[:-1]) + " & " + eds[-1]) + ")"
    if pages:
        venue += f" {pages}"
    publisher = get("publisher")
    inner = f"{publisher}, {year or status.lower()}" if publisher else str(year or status.lower())
    return f"{venue} ({inner})"


def validate_url(url: object, where: str) -> str:
    if not isinstance(url, str) or not re.fullmatch(r"https://\S+", url):
        raise InputError(f"{where}: expected an https:// URL, got {url!r}")
    return url


def check_lines(lines: object, tags: set[str], where: str, allow_empty: bool) -> None:
    if not isinstance(lines, list) or (not lines and not allow_empty):
        raise InputError(f"{where}: 'lines' must be a {'' if allow_empty else 'non-empty '}list")
    bad = set(lines) - tags
    if bad:
        raise InputError(f"{where}: unknown line tag(s) {sorted(bad)}; allowed: {sorted(tags)}")


def load_selection(path: Path, bib_keys: dict[str, str]) -> tuple[dict, dict]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    for section in ("publications", "presentations"):
        if not isinstance(data, dict) or not isinstance(data.get(section), dict):
            raise InputError(f"{path.name}: expected a top-level '{section}:' mapping")
    tags = data.get("tags")
    if not isinstance(tags, list) or not all(isinstance(t, str) for t in tags):
        raise InputError(f"{path.name}: expected a top-level 'tags:' list of strings")
    tags = set(tags)
    selection = data["publications"]
    talks = data["presentations"]

    for key, opts in selection.items():
        where = f"{path.name}: {key}"
        if key not in bib_keys:
            raise InputError(f"{where}: key not found in {BIB_FILE.name}")
        if bib_keys[key] in PRESENTATION_TYPES:
            raise InputError(f"{where}: @{bib_keys[key]} entry; move it under 'presentations:'")
        if not isinstance(opts, dict):
            raise InputError(f"{where}: expected a mapping like {{show: true, lines: [...]}}")
        unknown = set(opts) - SELECTION_ENTRY_FIELDS
        if unknown:
            raise InputError(f"{where}: unknown field(s) {sorted(unknown)}")
        if not isinstance(opts.get("show"), bool):
            raise InputError(f"{where}: 'show' must be true or false")
        check_lines(opts.get("lines"), tags, where, allow_empty=False)
        links = opts.get("links", {}) or {}
        if not isinstance(links, dict) or set(links) - set(LINK_KINDS):
            raise InputError(f"{where}: 'links' may only contain {list(LINK_KINDS)}")
        for kind, url in links.items():
            validate_url(url, f"{where}.links.{kind}")

    for key, opts in talks.items():
        where = f"{path.name}: presentations: {key}"
        if key not in bib_keys:
            raise InputError(f"{where}: key not found in {BIB_FILE.name}")
        if bib_keys[key] not in PRESENTATION_TYPES:
            raise InputError(f"{where}: @{bib_keys[key]} entry; move it under 'publications:'")
        if not isinstance(opts, dict) or set(opts) - PRESENTATION_ENTRY_FIELDS:
            raise InputError(f"{where}: expected a mapping like {{lines: [...]}}")
        check_lines(opts.get("lines"), tags, where, allow_empty=True)

    missing = [k for k, t in bib_keys.items() if t in PUBLICATION_TYPES and k not in selection]
    if missing:
        raise InputError(
            f"{path.name}: entries in {BIB_FILE.name} not listed under 'publications:' "
            "(add them with show: true/false): " + ", ".join(missing))
    missing = [k for k, t in bib_keys.items() if t in PRESENTATION_TYPES and k not in talks]
    if missing:
        raise InputError(
            f"{path.name}: @presentation entries not listed under 'presentations:' "
            "(add them with lines: [] or tags): " + ", ".join(missing))
    return selection, talks


def build_item(entry, opts: dict) -> dict:
    key = entry.key
    fields = {f.key.lower(): str(f.value) for f in entry.fields}
    for required in ("author", "title", "year"):
        if not fields.get(required, "").strip():
            raise InputError(f"{key}: missing required field '{required}'")

    year, status = parse_year(fields["year"], key)
    title = latex_to_html(fields["title"], f"{key}.title").rstrip(" .")
    doi = fields.get("doi", "").strip()
    if doi and not re.fullmatch(r"10\.\d{4,9}/\S+", doi):
        raise InputError(f"{key}: malformed DOI '{doi}'")

    item = {
        "key": key,
        "year": year,
        "status": status,
        "authors": format_author_list(fields["author"], key, require_me=True),
        "title": title,
        "venue": format_venue(fields, entry.entry_type, key),
        "authors_short": format_author_list_short(fields["author"], key),
        "venue_short": format_venue_short(fields, entry.entry_type, key, year, status),
        "doi": doi or None,
        "lines": list(opts["lines"]),
    }
    for kind in LINK_KINDS:
        item[kind] = (opts.get("links") or {}).get(kind)
    return item


def build_presentation(entry, opts: dict) -> dict:
    key = entry.key
    fields = {f.key.lower(): str(f.value) for f in entry.fields}
    for required in PRESENTATION_REQUIRED:
        if not fields.get(required, "").strip():
            raise InputError(f"{key}: missing required field '{required}'")
    date = fields["date"].strip()
    if not re.fullmatch(r"\d{4}", date):
        raise InputError(f"{key}: date '{date}' is not a four-digit year")
    return {
        "key": key,
        "year": int(date),
        "authors": format_author_list(fields["author"], key, require_me=True),
        "authors_short": format_author_list_short(fields["author"], key),
        "title": latex_to_html(fields["title"], f"{key}.title").rstrip(" ."),
        "kind": latex_to_html(fields["titleaddon"], f"{key}.titleaddon"),
        "event": latex_to_html(fields["eventtitle"], f"{key}.eventtitle"),
        "venue": latex_to_html(fields["venue"], f"{key}.venue"),
        "lines": list(opts["lines"]),
    }


def write_yaml(path: Path, items: list[dict]) -> None:
    header = (f"# GENERATED by scripts/{Path(__file__).name} from {BIB_FILE.name} and "
              f"{SELECTION_FILE.name}. Do not edit.\n")
    path.write_text(
        header + yaml.safe_dump(items, allow_unicode=True, sort_keys=False, width=1000),
        encoding="utf-8")


def main() -> int:
    global BIB_FILE, SELECTION_FILE
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--bib", type=Path, default=BIB_FILE)
    parser.add_argument("--selection", type=Path, default=SELECTION_FILE)
    parser.add_argument("--outdir", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args()
    BIB_FILE, SELECTION_FILE = args.bib, args.selection

    for path in (BIB_FILE, SELECTION_FILE):
        if not path.is_file():
            raise InputError(f"input file not found: {path}")

    library = bibtexparser.parse_string(BIB_FILE.read_text(encoding="utf-8"))
    if library.failed_blocks:
        details = "; ".join(
            f"line {b.start_line + 1}: {type(b).__name__}" for b in library.failed_blocks)
        raise InputError(f"{BIB_FILE.name}: could not parse all entries ({details})")

    entries = {}
    for e in library.entries:
        etype = e.entry_type.lower()
        if etype not in PRESENTATION_TYPES | PUBLICATION_TYPES:
            raise InputError(
                f"{BIB_FILE.name}: {e.key}: entry type @{etype} not supported "
                f"(supported: {sorted(PUBLICATION_TYPES | PRESENTATION_TYPES)})")
        entries[e.key] = e
    bib_keys = {k: e.entry_type.lower() for k, e in entries.items()}

    selection, talks = load_selection(SELECTION_FILE, bib_keys)

    items = [build_item(entries[k], opts) for k, opts in selection.items() if opts["show"]]
    # Accepted / in-press first, then by year (newest first); .bib order within a year.
    bib_order = {k: i for i, k in enumerate(entries)}
    items.sort(key=lambda it: (it["status"] is None, -(it["year"] or 0), bib_order[it["key"]]))

    presentations = [build_presentation(entries[k], opts) for k, opts in talks.items()]
    presentations.sort(key=lambda it: (-it["year"], bib_order[it["key"]]))

    args.outdir.mkdir(parents=True, exist_ok=True)
    write_yaml(args.outdir / PUBLICATIONS_OUT, items)
    write_yaml(args.outdir / PRESENTATIONS_OUT, presentations)
    print(f"build_publications: wrote {len(items)} publications and "
          f"{len(presentations)} presentations to {args.outdir}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except InputError as err:
        sys.exit(f"ERROR (build_publications): {err}")
