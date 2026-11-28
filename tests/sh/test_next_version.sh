#!/bin/bash
#
# .github/next_version.sh picks the next version tag from the Conventional
# Commits since the last one, in a throwaway git repository.
#
# Run from anywhere: bash tests/sh/test_next_version.sh

SCRIPT="$(cd "$(dirname "$0")/../.." && pwd)/.github/next_version.sh"
REPO=$(mktemp -d)
trap 'rm -rf "$REPO"' EXIT
cd "$REPO" || exit 1
git init -q
git config user.name test
git config user.email test@example.com
git config commit.gpgsign false
git config tag.gpgsign false

failures=0

commit() {

    git commit -q --allow-empty -m "$1"

}

# expect <tag> <description>, for HEAD
expect() {

    local got
    got=$(bash "$SCRIPT")
    if [ "$got" != "$1" ]; then
        echo "FAIL: $2: got '$got', expected '$1'" >&2
        failures=$((failures + 1))
    else
        echo "ok: $2${1:+ -> $1}"
    fi

}

commit "chore: start"
expect v0.1.0 "no tag yet"
git tag v0.1.0

commit "docs: explain" && commit "ci: build" && commit "refactor: split"
expect "" "docs, ci and refactor only"

commit "fix(report): wrap"
expect v0.1.1 "fix"

commit "feat: add a chart"
expect v0.2.0 "feat after fix"

commit "perf: faster"
expect v0.2.0 "the largest bump wins"

commit "feat!: drop a format"
expect v0.2.0 "breaking before 1.0.0 is minor"
git tag v0.2.0

commit $'fix: rename\n\nBREAKING CHANGE: the old name is gone'
expect v0.3.0 "BREAKING CHANGE footer before 1.0.0"
git tag v1.0.0

commit "refactor(typesetting)!: new API"
expect v2.0.0 "breaking after 1.0.0 is major"
git tag v2.0.0

commit "featx: not a type" && commit "Fix: not lower case"
expect "" "an unknown type"

git tag not-a-version
commit "fix: after a tag that is no version"
expect v2.0.1 "only version tags count"

if [ "$failures" -gt 0 ]; then
    echo "FAILED: $failures" >&2
    exit 1
fi
echo "PASS"
