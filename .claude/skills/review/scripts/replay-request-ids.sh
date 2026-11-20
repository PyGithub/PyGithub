#!/usr/bin/env bash
# Report X-GitHub-Request-Id values of the given replay data files that occur more than once in the same file, or
# also occur in other replay data files. Every real response has its own request id, so a repeated id is a strong
# sign of a copied request / response block.
#
# Usage (from the repository root): replay-request-ids.sh tests/ReplayData/<Class>.<test>.txt …
set -u

dir=tests/ReplayData
pattern="('x-github-request-id', '[^']*')"

for file in "$@"; do
  echo "== $file"
  grep -ohi "$pattern" "$file" | sort | uniq -d | sed 's/^/repeated within file: /'
  grep -ohi "$pattern" "$file" | sort -u | while read -r id; do
    grep -lFi -- "$id" "$dir"/*.txt | xargs -n1 basename | grep -vxF -- "$(basename "$file")"
  done | sort | uniq -c | sed 's/^ */shared ids with: /'
done
