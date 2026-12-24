#!/usr/bin/env bash
# fetch_log.sh BRANCH FILE -- get FILE from a log branch (paper-log, live-log).
# Starts a new log only when the branch really doesn't exist. If GitHub can't
# be reached it fails, so a near-empty log never replaces the real one.
set -u
branch=$1 file=$2 remote=${LOG_REMOTE:-origin}
rm -f "$file"
for i in 1 2 3; do
  git ls-remote --exit-code --heads "$remote" "refs/heads/$branch" >/dev/null 2>&1
  rc=$?
  if [ $rc -eq 2 ]; then echo "no $branch branch yet: starting a new log"; exit 0; fi
  if [ $rc -eq 0 ] && git fetch -q --depth 1 "$remote" "refs/heads/$branch" \
      && git show "FETCH_HEAD:$file" > "$file.tmp"; then
    mv "$file.tmp" "$file"; exit 0
  fi
  rm -f "$file.tmp"
  sleep "${LOG_RETRY_WAIT:-5}"
done
echo "could not read $file from $branch; stopping so the saved log isn't overwritten" >&2
exit 1
