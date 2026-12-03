#!/bin/bash
#
# .github/release_notes.sh writes the notes of a release from the Conventional
# Commits since the version tag before it, by kind, in a throwaway git
# repository.
#
# Run from anywhere: bash tests/sh/test_release_notes.sh

SCRIPT="$(cd "$(dirname "$0")/../.." && pwd)/.github/release_notes.sh"
REPO=$(mktemp -d)
trap 'rm -rf "$REPO"' EXIT
cd "$REPO" || exit 1
git init -q
git config user.name test
git config user.email test@example.com
git config commit.gpgsign false
git config tag.gpgsign false
export REPOSITORY=owner/name

failures=0

commit() {

    git commit -q --allow-empty -m "$1"

}

# check <description> <command...>
check() {

    local description=$1
    shift
    if "$@"; then
        echo "ok: $description"
    else
        echo "FAIL: $description" >&2
        failures=$((failures + 1))
    fi

}

# has <text>: the notes hold a line that is exactly text
has() {

    grep -qxF -- "$1" notes.md

}

# items <title>: the items of a section of the notes, joined by commas
items() {

    awk -v title="### $1" '/^### /{inside = ($0 == title)} inside && /^- /' notes.md | paste -sd,

}

commit "feat: the first scene"
git tag v0.1.0
bash "$SCRIPT" v0.1.0 > notes.md
check "the first release says so" has "The first release of [owner/name](https://github.com/owner/name)."
check "and lists its commits" has "- the first scene ($(git rev-parse --short HEAD))"

commit "docs: explain the formats"
commit "fix(cyberpunk-butterfly05): sets Thin Wall only when the socket exists"
commit "feat: add a gallery"
commit "refactor!: rename the exporters"
commit $'perf: faster previews\n\nBREAKING CHANGE: previews are smaller'
commit "ci: pin actions by commit"
git tag v0.2.0
commit "feat: after the release"
bash "$SCRIPT" v0.2.0 > notes.md
check "it links the changes since the tag before" \
    has "[Changes since v0.1.0](https://github.com/owner/name/compare/v0.1.0...v0.2.0)"
check "it has the kinds that have commits, in order" \
    [ "$(grep '^### ' notes.md | paste -sd,)" = "### Breaking changes,### Features,### Fixes,### Other changes,### Attached" ]
check "a breaking change is breaking, not a fix" \
    [ "$(items "Breaking changes")" = "- rename the exporters ($(git rev-parse --short v0.2.0~2)),- faster previews ($(git rev-parse --short v0.2.0~1))" ]
check "it drops the type and keeps the text" has "- add a gallery ($(git rev-parse --short v0.2.0~3))"
check "with a scope too" has "- sets Thin Wall only when the socket exists ($(git rev-parse --short v0.2.0~4))"
check "the rest are other changes, oldest first" \
    [ "$(items "Other changes")" = "- explain the formats ($(git rev-parse --short v0.2.0~5)),- pin actions by commit ($(git rev-parse --short v0.2.0))" ]
check "commits after the tag are left out" bash -c '! grep -q "after the release" notes.md'
check "it says how to open the GLB" grep -q "glTF Viewer" notes.md

if bash "$SCRIPT" v9.9.9 > notes.md 2> error.log; then
    check "an unknown tag fails" false
else
    check "an unknown tag fails with a message" grep -q "v9.9.9 is not tagged" error.log
fi

if [ "$failures" -gt 0 ]; then
    echo "FAILED: $failures" >&2
    exit 1
fi
echo "PASS"
