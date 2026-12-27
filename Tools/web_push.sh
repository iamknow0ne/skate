#!/bin/bash
# Publishes Web/Site as the gh-pages branch, always as one commit so old builds do not pile up in the repository.
set -e; cd "$(dirname "$0")/../Web/Site"; rm -rf .git; git init -q -b gh-pages; git add -A; git commit -q -m "Browser build $(date '+%Y-%m-%d %H:%M')"; git push -q -f https://github.com/iamknow0ne/skate.git gh-pages; rm -rf .git; echo pushed
