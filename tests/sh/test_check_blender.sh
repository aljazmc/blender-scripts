#!/bin/bash
#
# .github/check_blender.sh accepts any patch release of Blender 5.0, 5.1 and 5.2
# and nothing else, with a stand-in for blender.
#
# Run from anywhere: bash tests/sh/test_check_blender.sh

# shellcheck source=tests/sh/lib.sh
. "$(dirname "$0")/lib.sh"
sandbox
unset GITHUB_STEP_SUMMARY

# expect <exit code> <what blender --version prints>
expect() {

    local code
    printf '#!/bin/bash\necho "%s"\n' "$2" > bin/blender
    bash "$ROOT/.github/check_blender.sh" > output.log 2>&1
    code=$?
    check "'$2' exits with $1" [ "$code" -eq "$1" ]

}

for version in 5.0.1 5.1 5.1.0 5.1.2 5.2.0 "5.2.3 LTS" "5.2.10 LTS"; do
    expect 0 "Blender $version"
done
for version in 4.3.2 5.3.0 5.10.0 5.20.1 6.1.0 15.1.2; do
    expect 1 "Blender $version"
done
expect 1 "no version"

finish
