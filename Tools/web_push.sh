#!/bin/bash
# Publishes Web/Site as the gh-pages branch, always as one commit so old builds do not pile up in the repository.
set -e; cd "$(dirname "$0")/.."
# someone else may have changed the page meanwhile: publish only from a copy that already has everything on main
git fetch -q origin main; git merge-base --is-ancestor origin/main HEAD || { echo "origin/main has newer work: merge it, run web_pack.sh, then publish"; exit 1; }
cd Web/Site; rm -rf .git; git init -q -b gh-pages; git add -A; git commit -q -m "Browser build $(date '+%Y-%m-%d %H:%M')"; git push -q -f https://github.com/iamknow0ne/skate.git gh-pages; rm -rf .git; echo pushed
