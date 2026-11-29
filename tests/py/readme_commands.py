"""Run the commands of README.md, in order, from the root of the repository.

Every ```sh block runs as one bash script that must exit with 0. Every
```console block is a session: each "$ " line runs on its own, and what it
prints must be the lines under it in the README. A block that follows the
comment <!-- readme: skip --> is not run, e.g. one with <placeholders>.

`git clone` of the repository clones this checkout instead, in a temporary
directory, so the quick start tests the commit under test rather than the
one on GitHub.

The commands render in Blender and write build/, so this is not one of the
test_*.py tests: CI runs it in its test-readme job, with Blender in draft
(see tests/draft/blender), and locally

    PATH="$PWD/tests/draft:$PATH" python3 tests/py/readme_commands.py
"""
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(
    __file__))))
README = os.path.join(ROOT, "README.md")
SKIP = "<!-- readme: skip -->"
# act runs this in an image without Docker, so blocks with docker run are left out
ACT = bool(os.environ.get("ACT"))
TIMEOUT = 30 * 60

# what every block runs with: a clone of this checkout in place of GitHub
PRELUDE = r"""
git() {
    if [ "$1" = clone ]; then
        command git clone -q "$README_ROOT" "$(basename "${2%.git}")"
    else
        command git "$@"
    fi
}
"""


def blocks(text):
    """The (line, language, body) of the sh and console blocks of the
    README that are not skipped."""
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        match = re.fullmatch(r"```(\w+)", lines[index])
        if not match:
            index += 1
            continue
        start = index
        end = lines.index("```", start + 1)
        before = next((line for line in reversed(lines[:start])
                       if line.strip()), "")
        body = "\n".join(lines[start + 1:end])
        if match[1] in ("sh", "console") and before.strip() != SKIP \
                and not (ACT and "docker run" in body):
            yield start + 1, match[1], body
        index = end + 1


def run(script, cwd):
    """The exit code and the output, stdout and stderr together, of a bash
    script."""
    result = subprocess.run(
        ["bash", "-o", "pipefail", "-c", PRELUDE + script], check=False,
        cwd=cwd,
        env={**os.environ, "README_ROOT": ROOT}, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, text=True, timeout=TIMEOUT)
    return result.returncode, result.stdout


def session(body):
    """The commands of a console block and the output each one shows."""
    steps = []
    for line in body.splitlines():
        if line.startswith("$ "):
            steps.append((line[2:], []))
        elif steps:
            steps[-1][1].append(line)
    return steps


def check(line, language, body, cwd):
    """The failures of one block, as messages."""
    if language == "sh":
        code, output = run("set -e\n" + body, cwd)
        return ([] if code == 0 else
                [f"README.md:{line}: exited with {code}\n{output}"])
    failures = []
    for command, expected in session(body):
        code, output = run(command, cwd)
        got = output.rstrip("\n").splitlines()
        if code != 0:
            failures.append(f"README.md:{line}: $ {command}\n"
                            f"exited with {code}\n{output}")
        elif got != expected:
            failures.append(f"README.md:{line}: $ {command}\nexpected:\n"
                            + "\n".join(expected) + "\ngot:\n"
                            + "\n".join(got))
    return failures


def main():
    with open(README, encoding="utf-8") as file:
        text = file.read()
    failures = []
    with tempfile.TemporaryDirectory() as scratch:
        for line, language, body in blocks(text):
            cwd = scratch if "git clone" in body else ROOT
            print(f"README.md:{line}: {body.splitlines()[0]}", flush=True)
            problems = check(line, language, body, cwd)
            print("  FAIL" if problems else "  ok", flush=True)
            failures += problems
    for failure in failures:
        print(f"\nFAIL: {failure}", file=sys.stderr)
    if failures:
        print(f"\nFAILED: {len(failures)}", file=sys.stderr)
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
