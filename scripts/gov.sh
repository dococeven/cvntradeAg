#!/usr/bin/env bash
# Governance helper: runs one capability of the owner's private governance
# tooling (documentation/process/GOVERNANCE_TOOLING.md, A0011, A0012).
#
# Usage: scripts/gov.sh <capability> [args...]
#   capability: obs-check | committee | story-create | story-import | story-sync | story-state | meeting
#
# The Makefile passes GOV_DIR and the command of each capability from the
# git-ignored .governance.mk. Nothing here names or prints the tooling's location.
set -euo pipefail

refuse() {
  echo "event=gov_refused capability=${capability:-none} reason=$1" >&2
  exit 2
}

capability="${1:-}"
[ -n "$capability" ] || refuse missing_capability
shift

case "$capability" in
  obs-check)    command="${GOV_OBS_CHECK:-}" ;;
  committee)    command="${GOV_COMMITTEE:-}" ;;
  story-create) command="${GOV_STORY_CREATE:-}" ;;
  story-import) command="${GOV_STORY_IMPORT:-}" ;;
  story-sync)   command="${GOV_STORY_SYNC:-}" ;;
  story-state)  command="${GOV_STORY_STATE:-}" ;;
  meeting)      command="${GOV_MEETING:-}" ;;
  *) refuse unknown_capability ;;
esac

[ -n "${GOV_DIR:-}" ] || refuse no_governance_mk
[ -d "$GOV_DIR" ] || refuse governance_dir_missing
[ -n "$command" ] || refuse capability_not_configured

export OP_PROJECT="${OP_PROJECT:-cvntradeag}"
export CVNTRADEAG_ROOT
CVNTRADEAG_ROOT="$(cd "$(dirname "$0")/.." && pwd)"

cd "$GOV_DIR"
# The command comes from the owner's private .governance.mk; it is split on
# spaces on purpose (a program and its fixed arguments).
if [ "$capability" = obs-check ]; then
  # The probe id is generated here, not by the tooling, and the answer must
  # echo it within an outer timeout.
  # shellcheck disable=SC2086
  exec python3 "$CVNTRADEAG_ROOT/scripts/gov_probe.py" -- $command "$@"
fi
# Lines containing a string of the git-ignored .forbidden-strings are masked,
# and the tooling's location is shown as <governance>, so neither can be copied
# into a commit, a PR or an issue (A0009, A0011). Fails closed: without a usable
# list (missing, unreadable or empty) the command is not run, and a failure of
# the filter is an error (A0007).
patterns="$(grep -vE '^[[:space:]]*(#|$)' "$CVNTRADEAG_ROOT/.forbidden-strings" 2>/dev/null)" || refuse forbidden_strings_unavailable
set +e
# shellcheck disable=SC2086
$command "$@" 2>&1 | GOV_PATTERNS="$patterns" awk -v home="$GOV_DIR" '
  BEGIN { n = split(tolower(ENVIRON["GOV_PATTERNS"]), pat, "\n") }
  { while ((k = index($0, home)) > 0) $0 = substr($0, 1, k - 1) "<governance>" substr($0, k + length(home)); l = tolower($0); for (i = 1; i <= n; i++) if (index(l, pat[i])) { print "[line masked: contained a forbidden string]"; next } print }'
status=("${PIPESTATUS[@]}")
[ "${status[1]}" -eq 0 ] || refuse output_filter_failed
exit "${status[0]}"
