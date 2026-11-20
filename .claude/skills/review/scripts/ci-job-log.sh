#!/usr/bin/env bash
# Print the relevant part of a "Check verbs", "Add schemas", "Implement schemas" or "Sort classes" CI job log:
# the difference between base and head. With --full, print the whole log (e.g. to inspect a traceback).
#
# Usage: ci-job-log.sh <run-id> <job-id> [--full]
#   job ids: gh run view <run-id> -R PyGithub/PyGithub --json jobs -q '.jobs[] | "\(.databaseId) \(.name)"'
set -u

if [ $# -lt 2 ]; then
  echo "usage: $0 <run-id> <job-id> [--full]" >&2
  exit 2
fi

log() {
  gh run view "$1" -R PyGithub/PyGithub --job "$2" --log | cut -f3- | sed -E 's/^\xEF\xBB\xBF//; s/^[0-9-]+T[0-9:.]+Z //'
}

if [ "${3:-}" = "--full" ]; then
  log "$1" "$2"
else
  log "$1" "$2" | awk '/^Difference:|^Changes:/{p=1} /^Run the following commands|^To fix this/{p=0} p'
fi
