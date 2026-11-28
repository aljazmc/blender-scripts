#!/bin/bash

# Print the version tag the commit (HEAD by default) should get, from the
# Conventional Commits since the last version tag, or nothing when none of
# them changes the tools:
#
#   no version tag yet          v0.1.0
#   BREAKING CHANGE or type!:   next major (next minor before v1.0.0)
#   feat:                       next minor
#   fix: or perf:               next patch
#   anything else               no new version
#
# chore:, docs:, ci:, refactor:, test: and style: change no behaviour of
# the tools (see CONTRIBUTING.md), so they never make a release alone.

FIRST="v0.1.0"
commit="${1:-HEAD}"

last=$(git describe --tags --abbrev=0 --match 'v[0-9]*.[0-9]*.[0-9]*' \
    "$commit" 2>/dev/null)
if [ -z "$last" ]; then
    echo "$FIRST"
    exit 0
fi

bump=""
while IFS= read -r -d '' message; do
    subject=${message%%$'\n'*}
    if [[ "$subject" =~ ^[a-z]+(\([^\)]*\))?!: ]] ||
        grep -Eq '^BREAKING[ -]CHANGE:' <<< "$message"; then
        bump="major"
        break
    elif [[ "$subject" =~ ^feat(\([^\)]*\))?: ]]; then
        bump="minor"
    elif [[ "$subject" =~ ^(fix|perf)(\([^\)]*\))?: ]] && [ -z "$bump" ]; then
        bump="patch"
    fi
done < <(git log -z --format=%B "$last..$commit")

[ -z "$bump" ] && exit 0

IFS=. read -r major minor patch <<< "${last#v}"
# before 1.0.0 a breaking change is a new minor version
[ "$bump" = "major" ] && [ "$major" -eq 0 ] && bump="minor"
case "$bump" in
    major) echo "v$((major + 1)).0.0" ;;
    minor) echo "v$major.$((minor + 1)).0" ;;
    patch) echo "v$major.$minor.$((patch + 1))" ;;
esac
