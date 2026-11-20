#!/usr/bin/env bash
# Run tests with the production code of the PR (github/) reverted to the merge base, keeping the PR's tests and
# replay data. Restores the PR's production code afterwards, also on failure or interrupt.
#
# Usage (from a checkout of the PR head):
#   run-tests-without-fix.sh <base-ref> tests/<Class>.py -k "<newTest1> or <newTest2>"
set -u

if [ $# -lt 2 ]; then
  echo "usage: $0 <base-ref> <pytest arguments>…" >&2
  exit 2
fi

if ! git diff --quiet HEAD -- github/; then
  echo "github/ has uncommitted changes, which would be lost; commit or remove them first" >&2
  exit 2
fi

base=$(git merge-base "$1" HEAD) || exit 2
shift

echo "Production changes of the PR (reverted for this run):"
git diff --name-only "$base" HEAD -- github/

trap 'git checkout HEAD -- github/' EXIT
git checkout "$base" -- github/
pytest "$@"
