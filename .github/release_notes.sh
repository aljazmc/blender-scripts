#!/bin/bash

# Print the notes of the release of a version tag, in Markdown: a link to the
# changes since the version tag before it, the Conventional Commits in
# between by kind, and what the release attaches.
#
#   .github/release_notes.sh v0.3.0 > notes.md
#
# The kinds: Breaking changes (type!: or BREAKING CHANGE), Features (feat:),
# Fixes (fix: and perf:) and Other changes (anything else), each commit once,
# in the first kind it fits. Set REPOSITORY to owner/name for the links (by
# default $GITHUB_REPOSITORY, or aljazmc/blender-scripts).

tag="${1:?usage: release_notes.sh <version tag>}"
repository="${REPOSITORY:-${GITHUB_REPOSITORY:-aljazmc/blender-scripts}}"

git rev-parse -q --verify "refs/tags/$tag" > /dev/null || {
    echo "$tag is not tagged" >&2
    exit 1
}
previous=$(git describe --tags --abbrev=0 --match 'v[0-9]*.[0-9]*.[0-9]*' \
    "$tag^" 2>/dev/null)

breaking=()
features=()
fixes=()
others=()
while IFS= read -r -d '' commit; do
    hash=${commit%%$'\n'*}
    message=${commit#*$'\n'}
    subject=${message%%$'\n'*}
    text=$(sed -E 's/^[a-z]+(\([^)]*\))?!?: *//' <<< "$subject")
    line="- $text ($hash)"
    if [[ "$subject" =~ ^[a-z]+(\([^\)]*\))?!: ]] ||
        grep -Eq '^BREAKING[ -]CHANGE:' <<< "$message"; then
        breaking+=("$line")
    elif [[ "$subject" =~ ^feat(\([^\)]*\))?: ]]; then
        features+=("$line")
    elif [[ "$subject" =~ ^(fix|perf)(\([^\)]*\))?: ]]; then
        fixes+=("$line")
    else
        others+=("$line")
    fi
done < <(git log -z --reverse --format='%h%n%B' "${previous:+$previous..}$tag")

# section <title> <line...>: nothing when there are no lines
section() {

    local title=$1
    shift
    [ $# -eq 0 ] && return
    printf '\n### %s\n\n' "$title"
    printf '%s\n' "$@"

}

if [ -n "$previous" ]; then
    echo "[Changes since $previous](https://github.com/$repository/compare/$previous...$tag)"
else
    echo "The first release of [$repository](https://github.com/$repository)."
fi
section "Breaking changes" "${breaking[@]}"
section "Features" "${features[@]}"
section "Fixes" "${fixes[@]}"
section "Other changes" "${others[@]}"
cat << 'EOF'

### Attached

The GIF of the gallery, the still and the GLB of every project, and a zip
with all of them, the other 3D files and the `.blend` files, built from this
tag. A GLB opens with its animation and camera in any glTF viewer, such as
the [glTF Viewer](https://gltf-viewer.donmccurdy.com/) in the browser.
EOF
