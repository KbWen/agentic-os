#!/usr/bin/env bash
# No-python credential pre-screen FLOOR (ADR-008).
#
# A deliberately NARROW, FP-free SUBSET of scan_credentials.py for hosts WITHOUT
# Python. It scans the STAGED content of each staged file for unambiguous credential
# prefixes and prints REDACTED `path:line: name` (NEVER the value); exit 1 on any
# hit, 0 clean, 3 on git failure (fail-closed — never a silent "clean").
#
# Scope (honest): narrow > recall. A blocking hook that false-positives gets
# `--no-verify`'d into uselessness, so this catches only the three prefixes that
# cannot plausibly collide with benign text. Full detection = scan_credentials.py
# (when Python is present) or CI TruffleHog (post-commit). Patterns are POSIX ERE
# only (no `\b` / PCRE) so the floor runs on macOS/BSD/busybox grep.
set -u
# Bytes, not letters: in a UTF-8 locale GNU grep skips a line with other bytes (Big5, UTF-16).
export LC_ALL=C

# name|ERE  (one per line; first '|' splits)
PATTERNS='aws-access-key-id|AKIA[0-9A-Z]{16}
pem-private-key|-----BEGIN[ A-Z]*PRIVATE KEY-----
github-token|ghp_[0-9A-Za-z]{36}'

ALLOW='pragma: allowlist secret'

# Optional --staged alias (staged scan is the default); ignore other args.
[ "${1:-}" = "--staged" ] && shift || true

# Staged blobs, one line each: `:<mode> <mode> <old id> <new id> <status><TAB><name>`.
# The content is read by its id: git writes a name with quotes, a backslash or (by
# default) other letters than ASCII in an escaped form that opens nothing.
# Fail-CLOSED on git error.
entries="$(git -c core.quotepath=off -c diff.relative=false diff --cached --raw --no-abbrev --no-renames 2>/dev/null)" || exit 3
[ -n "$entries" ] || exit 0

hit=0
unread=0
while IFS= read -r entry; do
  f="${entry#*$'\t'}"
  IFS=' ' read -r _ mode _ blob _ <<< "${entry%%$'\t'*}"
  case "$mode" in 000000|160000) continue ;; esac   # a deletion or a submodule: no content here
  content="$(set -o pipefail; git cat-file blob "$blob" 2>/dev/null | tr -d '\000')" || { unread=3; continue; }
  while IFS='|' read -r name re; do
    [ -n "$re" ] || continue
    while IFS= read -r match; do
      lno="${match%%:*}"
      printf '%s:%s: %s\n' "$f" "$lno" "$name" >&2
      hit=1
    done < <(printf '%s\n' "$content" | grep -nE -- "$re" | grep -viF -- "$ALLOW")
  done <<PATTERN_EOF
$PATTERNS
PATTERN_EOF
done <<FILE_EOF
$entries
FILE_EOF

if [ "$hit" -ne 0 ]; then
  printf 'ACX credential floor: high-confidence secret shape in staged content (redacted above). Rotate/remove it, then re-commit. (narrow no-python floor; a full scan needs the python scanner or CI secret scanning)\n' >&2
fi
[ "$hit" -ne 0 ] && exit 1
exit "$unread"
