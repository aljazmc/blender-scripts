#!/bin/bash
#
# project.sh new <project> makes scripts/<project>/ with a template that is
# valid Python and has the function named after the project. It rejects names
# that can't be a module, and never touches a folder that exists.
#
# Runs in a sandbox (see lib.sh), so it never touches the real scripts/.
# Run from anywhere: bash tests/sh/test_new.sh

# shellcheck source=tests/sh/lib.sh
. "$(dirname "$0")/lib.sh"
sandbox
# the real python3, which checks the names and parses the templates
rm -f bin/python3
touch scripts/common.py

parses() {
    python3 -c 'import ast, sys; ast.parse(open(sys.argv[1]).read())' "$1"
}

# expect_rejected <name> <part of the message>
expect_rejected() {

    local before after
    before=$(find scripts | sort)
    if ./project.sh new "$1" > output.log 2>&1; then
        fail "new $1 should fail"
    else
        pass "new $1 fails"
    fi
    after=$(find scripts | sort)
    check "and says why" grep -qF -- "$2" output.log
    check "and changes nothing" [ "$before" = "$after" ]

}

check "new exits with 0" ./project.sh new toys-gadget00
script=scripts/toys-gadget00/gadget00.py
check "it has its function" grep -qx "def gadget00():" "$script"
check "it is valid Python" parses "$script"
check "the usage lists it as a project" grep -q toys-gadget00 <(./project.sh 2>&1)

echo "# mine" > "$script"
expect_rejected toys-gadget00 "already exists"
check "and keeps its script" grep -qx "# mine" "$script"
expect_rejected ../toys "Bad project name"
expect_rejected "" "Bad project name"
expect_rejected toys-00 "Bad project name"
expect_rejected "toys gadget" "Bad project name"
expect_rejected all "is a command"
expect_rejected toys-class "Python keyword"
expect_rejected toys-json "another module"
expect_rejected toys-common "another module"
expect_rejected toys-animate "the template uses"

finish
