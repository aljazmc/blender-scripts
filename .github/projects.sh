#!/bin/bash

# Print the projects as a JSON array of names, for the matrix of the
# test-exports job of ci.yml: the folders of scripts/ that hold <name>.py,
# where <name> is the part of the folder name after its last hyphen.

cd "$(dirname "$0")/.." || exit 1

separator=""
printf '['
for dir in scripts/*/; do
    project=$(basename "$dir")
    [ -f "$dir/${project##*-}.py" ] || continue
    printf '%s"%s"' "$separator" "$project"
    separator=","
done
printf ']\n'
