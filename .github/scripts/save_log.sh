#!/usr/bin/env bash
# save_log.sh BRANCH FILE MESSAGE -- push FILE to a log branch.
# Needs LOG_REMOTE (the push URL). After a failed push the commit is rebuilt on
# the branch's newest version before trying again, and the script only reports
# success once the new content is really on the branch.
set -u
branch=$1 file=$2 msg=$3
[ -f "$file" ] || { echo "no $file to save"; exit 0; }
work=$(mktemp -d)
cp "$file" "$work/" && cd "$work" || exit 1
git init -q -b "$branch"
git config user.name "forecast-bot"
git config user.email "forecast-bot@users.noreply.github.com"
git remote add origin "$LOG_REMOTE"
for i in 1 2 3 4; do
  if git fetch -q --depth 1 origin "refs/heads/$branch" 2>/dev/null; then git reset -q --soft FETCH_HEAD; fi
  git add "$file"
  if git rev-parse -q --verify HEAD >/dev/null && git diff --cached --quiet; then
    # Nothing new to commit. Done, unless this is our own commit that never got pushed.
    [ "$(git rev-parse HEAD)" = "$(git rev-parse -q --verify FETCH_HEAD)" ] && { echo "$branch is up to date"; exit 0; }
  else
    git commit -q -m "$msg" || exit 1
  fi
  git push -q origin "HEAD:refs/heads/$branch" && { echo "saved $file to $branch"; exit 0; }
  sleep "${LOG_RETRY_WAIT:-5}"
done
echo "could not save $file to $branch" >&2
exit 1
