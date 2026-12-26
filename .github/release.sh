#!/usr/bin/env bash
set -euo pipefail

git fetch --no-tags https://github.com/martj42/international_results.git master
base=$(git merge-base HEAD FETCH_HEAD)
# Upstream code and changes to our squad file need human review.
git diff --exit-code --name-only "$base" FETCH_HEAD -- . ':!results.csv' ':!goalscorers.csv' \
    ':!shootouts.csv' ':!former_names.csv' ':!README.md' ':!LICENSE'
git switch --detach
git -c user.name=github-actions -c user.email=41898282+github-actions[bot]@users.noreply.github.com \
    merge --no-edit FETCH_HEAD

# A retry after a successful push must still publish the missing release.
tag=data-$(git log -1 --format=%H -- '*.csv')
draft=$(gh release view "$tag" --json isDraft --jq '.isDraft' || true)
if [[ $draft == false ]]; then
    if ! git diff --quiet origin/master HEAD; then git push origin HEAD:master; fi
    exit 0
fi
python3 .github/package.py
sha256sum results.zip > SHA256SUMS
git push origin HEAD:master
if [[ $draft == true ]]; then
    # A previous upload may have stopped after GitHub created the draft.
    gh release upload "$tag" results.zip SHA256SUMS --clobber
    gh release edit "$tag" --draft=false
    exit 0
fi
gh release create "$tag" results.zip SHA256SUMS --target "$(git rev-parse HEAD)" \
    --title "International results $tag" --notes-file release-notes.txt
