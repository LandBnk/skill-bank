#!/usr/bin/env bash
set -euo pipefail

repo=LandBnk/LandBnk
branch=codex/skill-bank-sync
ref="refs/heads/$branch"
title="Sync shared skills from Skill Bank"
source_sha=$(git -C ../source rev-parse HEAD)
body="Sync shared skills from [LandBnk/skill-bank@${source_sha:0:12}](https://github.com/LandBnk/skill-bank/commit/$source_sha)."

pull=$(gh api "repos/$repo/pulls" --method GET \
  -f state=open -f base=main -f "head=LandBnk:$branch" --jq '.[0] // empty')
number=$(jq -r '.number // empty' <<< "$pull")

if git diff --cached --quiet; then
  if [[ -n $number ]]; then
    gh api "repos/$repo/pulls/$number" --method PATCH -f state=closed --jq .html_url
  fi
  echo "LandBnk main already matches Skill Bank."
  exit 0
fi

previous=$(git ls-remote origin "$ref" | cut -f1)
previous_tree=
if [[ -n $previous ]]; then
  git fetch --no-tags --depth=1 origin "$previous"
  previous_tree=$(git rev-parse 'FETCH_HEAD^{tree}')
fi

if [[ $(git write-tree) != "$previous_tree" ]]; then
  git -c user.name='Skill Bank Sync' -c user.email='skill-bank-sync@users.noreply.github.com' \
    commit -m "$title" -m "Source: LandBnk/skill-bank@$source_sha"
  # Rebuild the dedicated bot branch from LandBnk main, with a lease on its observed tip.
  git push --force-with-lease="$ref:$previous" origin "HEAD:$ref"
fi

if [[ -z $number ]]; then
  gh pr create --repo "$repo" --head "$branch" --base main --draft --title "$title" --body "$body"
elif [[ $(jq -r '.body // empty' <<< "$pull") != "$body" ]]; then
  gh api "repos/$repo/pulls/$number" --method PATCH -f "body=$body" --jq .html_url
else
  jq -r .html_url <<< "$pull"
fi
