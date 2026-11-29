#!/bin/bash
#
# Run CI on localhost with act. The jobs that need Blender run in
# aljazmc/blender-alpine, the others in aljazmc/actions-alpine (see .actrc). If a
# job fails, all jobs run again in the -debian images, as act itself can't fall
# back. A run that only passes there says so. GitHub runs the same workflow on
# ubuntu-latest.
#
# Arguments go to act, e.g. .github/act.sh -j test-python

cd "$(dirname "$0")/.." || exit 1

# run <alpine|debian> [argument...]
run() {

    local system=$1
    shift
    gh act -P "ubuntu-latest=aljazmc/actions-$system:latest" \
        -P "blender=aljazmc/blender-$system:latest" "$@"

}

run alpine "$@"
code=$?
# done, or stopped with Ctrl+C
if [ "$code" -eq 0 ] || [ "$code" -gt 128 ]; then
    exit "$code"
fi

echo "FAILED in the Alpine images (exit code $code), trying the Debian ones" >&2
run debian "$@"
code=$?
if [ "$code" -eq 0 ]; then
    echo "PASSED in the Debian images, but FAILED in the Alpine ones" >&2
else
    echo "FAILED in the Alpine and the Debian images" >&2
fi
exit "$code"
