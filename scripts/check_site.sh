#!/usr/bin/env bash
# Validate the rendered site: HTML validation (Nu Html Checker) and link check
# (lychee). Used by CI after `quarto render`; can also be run locally.
#
# Usage: scripts/check_site.sh [internal|external]
#   internal (default): HTML validation + internal links and anchors (offline).
#   external:           links to other sites (network; may hit rate limits).
#
# Requires: java (11+) and VNU_JAR pointing to vnu.jar; lychee on PATH.
set -euo pipefail

# ---- Parameters -----------------------------------------------------------
SITE_DIR="${SITE_DIR:-_site}"
VNU_JAR="${VNU_JAR:-vnu.jar}"
MODE="${1:-internal}"
# Errors in markup that Quarto itself writes in <head> for the light/dark
# stylesheet links (duplicate IDs, non-standard `append-hash` attribute);
# not fixable from site sources. Anything else fails the check.
VNU_FILTER='.*(Duplicate ID .quarto-(bootstrap|text-highlighting-styles).|Attribute .append-hash. not allowed on element .link.).*'
# Sites that block automated requests (403/429) are accepted, not failed.
LYCHEE_ACCEPT='200..=299,403,429'
LYCHEE_EXCLUDE='scholar\.google\.'

# ---- Input checks ---------------------------------------------------------
die() { echo "ERROR (check_site): $*" >&2; exit 1; }

[[ -d "$SITE_DIR" ]] || die "site directory '$SITE_DIR' not found; run 'quarto render' first"
compgen -G "$SITE_DIR/*.html" > /dev/null || die "no HTML files in '$SITE_DIR'"
command -v lychee > /dev/null || die "lychee not found on PATH"

case "$MODE" in
  internal)
    command -v java > /dev/null || die "java not found on PATH"
    [[ -f "$VNU_JAR" ]] || die "vnu.jar not found at '$VNU_JAR' (set VNU_JAR)"

    echo "== HTML validation (Nu Html Checker)"
    java -jar "$VNU_JAR" --skip-non-html --errors-only \
      --filterpattern "$VNU_FILTER" "$SITE_DIR"

    echo "== Internal links and anchors"
    lychee --offline --include-fragments --no-progress \
      --root-dir "$(cd "$SITE_DIR" && pwd)" "$SITE_DIR"/*.html
    ;;
  external)
    echo "== External links"
    lychee --no-progress --max-retries 3 --accept "$LYCHEE_ACCEPT" \
      --exclude "$LYCHEE_EXCLUDE" "$SITE_DIR"/*.html
    ;;
  *)
    die "unknown mode '$MODE' (use 'internal' or 'external')"
    ;;
esac

echo "check_site: $MODE checks passed"
