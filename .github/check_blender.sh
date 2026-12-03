#!/bin/bash

# Fail unless the blender on the PATH is of a supported series. Any patch
# release of a series matches:
#
#   5.2   blender.org on ubuntu-latest (.github/actions/setup-blender),
#         Debian forky, aljazmc/blender-debian (act)

SERIES=(5.2)

# "Blender 5.2.3 LTS"
version=$(blender --version | awk '/^Blender [0-9]/ && !found {print $2; found = 1}')
if [ -z "$version" ]; then
    echo "::error::blender --version printed no version"
    exit 1
fi

for series in "${SERIES[@]}"; do
    if [[ "$version" == "$series" || "$version" == "$series".* ]]; then
        echo "Blender $version (supported: ${SERIES[*]})" |
            tee -a "${GITHUB_STEP_SUMMARY:-/dev/null}"
        exit 0
    fi
done
echo "::error::Blender $version is not of a supported series: ${SERIES[*]}"
exit 1
