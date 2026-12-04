#!/bin/bash
#
# Run the Python tests under coverage, in the Blenders they start too (see
# tests/py/blender.py), and print how much of scripts/ they reach; in CI also
# in the job summary. Needs coverage.py, python3-coverage of Debian or Ubuntu,
# for the python3 here; Blender imports it from the same folder, and runs it
# without its C tracer when its Python is of another version. See .coveragerc.
#
# Run from anywhere: .github/coverage.sh

cd "$(dirname "$0")/.." || exit 1

python3 -c "import coverage" 2> /dev/null || {
    echo "coverage.py is required (python3-coverage)" >&2
    exit 1
}

# the folder coverage is installed in, for Blender's Python to import it from
COVERAGE_PACKAGES=$(python3 -c 'import coverage, os; print(os.path.dirname(os.path.dirname(coverage.__file__)))')
export COVERAGE_PACKAGES COVERAGE_PROCESS_START="$PWD/.coveragerc" COVERAGE_FILE="$PWD/.coverage"

rm -f .coverage .coverage.*
python3 -m coverage run -m unittest discover tests/py
status=$?
python3 -m coverage combine -q
python3 -m coverage report
if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then
    {
        echo "### Coverage of scripts/"
        echo
        python3 -m coverage report --format=markdown
    } >> "$GITHUB_STEP_SUMMARY"
fi
exit "$status"
