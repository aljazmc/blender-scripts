# Contributing to blender-scripts

Hello, and thank you for being here! Whether you found a bug, want a new format
or have a scene in mind, your help is welcome.

| You want to… | Do this |
| --- | --- |
| Report a bug | Look through the [issues](https://github.com/aljazmc/blender-scripts/issues) first. If it is new, open one with the command you ran, the whole output, what you expected, and your Blender version (`blender --version`). |
| Suggest an idea | Open an issue before you write the code. Tell us the problem it solves, and we will find the best way together. |
| Add a scene | See [Adding a project](#adding-a-project). |
| Add a format | See [Adding a format](#adding-a-format). |
| Improve the docs | Send a pull request right away. Typos count too. |

New to pull requests? You are welcome here. Open yours even if you are unsure
about something, and say what it is: we will sort it out together.

## Making a change

1. Fork the repository and create a branch from `main`, named after the change,
   such as `feat/usdz-export`.
2. Make **one change**. Two fixes are two pull requests.
3. Try it:

   ```sh
   ./project.sh cyberpunk-butterfly00 glb clean
   ./project.sh cyberpunk-butterfly00 glb

   shellcheck project.sh
   ruff check .
   ```

   Existing outputs are skipped, so `clean` comes first. You need
   [ShellCheck](https://github.com/koalaman/shellcheck#installing) and
   [Ruff](https://docs.astral.sh/ruff/installation/) for the last two.

4. Commit it as described in [Commits](#commits).
5. Open a pull request against `main`. Say what you changed, why, and how you
   tried it.

## Coding standards

We are easy-going about questions and strict about code. These rules hold for
every change, whoever makes it:

### Python

- **Ruff reports nothing.** `ruff check .` uses the rules in `ruff.toml`. Don't
  add exceptions to make a change pass.
- **Every script stands on its own.** It never imports from another script of
  this repository. If you change a function that others have a copy of, change
  every copy.
- **No new dependencies.** Blender, its own Python modules and FFmpeg are
  enough.
- **Small functions with plain names.** Write a docstring when the name doesn't
  say it all. Put numbers that mean something into constants at the top.

### Shell

- **ShellCheck reports nothing.** Fix what it finds; don't silence it. If it is
  wrong, disable that one check on that one line, with a comment that says why.
- **Quote every expansion**, `"$file"`, and declare the variables of a function
  `local`.
- **Fail loudly.** Say on stderr what went wrong and what to do about it, and
  exit with 1.
- **Indent with four spaces**, in Python too.

### Everywhere

- **Comments say why**, not what. The code already says what.
- **The README stays true.** A change that makes it wrong also corrects it, in
  the same pull request.
- **Never commit outputs.** `build/` and `blend/` are ignored by git for a
  reason. Only `gallery/` holds finished files.

## Adding a project

A project is one folder with one script, named after the last part of the
folder:

```
scripts/<theme>-<name>/<name>.py
```

Start from a copy of `scripts/cyberpunk-butterfly00/`. The script has to have:

| Function | What it does |
| --- | --- |
| `<name>()` | builds the whole scene in code: objects, materials, lights, camera and animation |
| `load_project(target)` | builds the scene for the exporters and returns the path of the output, without extension |
| `gltf_ready(scene)`, optional | replaces what glTF can't show, before `glb` and `gltf` are exported |

Look at it in Blender with `blender -P scripts/<theme>-<name>/<name>.py`, and
check the animation with `PREVIEW=1` before you render it in full. Then add a
GIF to `gallery/`, 480×270 at 15 frames per second, and show it in the README.

`.gitignore` keeps out folders of themes that are still in progress, and yours
may be among them. If `git status` doesn't show it, add it with `git add -f`.

## Adding a format

1. Copy the exporter that comes closest to `scripts/export<format>.py`, and
   change its last lines: the format and its options.
2. Add the format to `FORMATS` in `project.sh` and, if it renders, to the
   formats with a preview in the README.
3. Add it to the table of formats in the README, and raise the count in the
   badge and in the introduction.

## Commits

Commit messages follow [Conventional
Commits](https://www.conventionalcommits.org/en/v1.0.0/), **without exception**.
The history is our changelog, so it has to read like one. A pull request with
other messages waits until they are rewritten.

```
<type>(<optional scope>): <what the commit does>
```

| Type | For | Example |
| --- | --- | --- |
| `feat` | a new project, format or option | `feat: add previews for quick rendering` |
| `fix` | something that was broken | `fix: open the output folder before ffmpeg writes to it` |
| `docs` | only documentation | `docs: explain how to render without a GPU` |
| `refactor` | code that does the same as before | `refactor: split the long node builders` |
| `style` | formatting only | `style: sort the imports` |
| `chore` | versions, settings and housekeeping | `chore: move to Blender 5.3` |

1. **Pick the type by what changes for the user**, not by the size of the
   change. A new scene or format is a `feat`, a wrong colour a `fix`.
2. **Write an order, in lower case, without a full stop**: `add`, not `added` or
   `adds`.
3. **Be specific.** Someone who reads only this line should know what changed.
4. **Keep it to one line** of at most 72 characters. The reasons go into the
   pull request.
5. **One commit, one change.** If you need an "and", you probably need two
   commits.
6. **Name a scope only if it helps**: the project or the format, as in
   `fix(glb): …`.
7. **Mark a breaking change** with `!`, as in `feat!:`, and explain in the pull
   request what people have to do.

| Instead of | Write | Because |
| --- | --- | --- |
| `update butterfly05` | `fix(cyberpunk-butterfly05): keep the wings thin in older versions` | It has a type, and says what was wrong. |
| `feat: Added USDZ export.` | `feat: add the usdz format` | An order, in lower case, without a full stop. |
| `chore: fix crash, cleanup` | `fix: stop when ffmpeg is missing` | A bug fix is a `fix`. The cleanup is a commit of its own. |

Got one wrong? `git commit --amend` rewords the last commit, and
`git rebase -i main` the earlier ones.

## Before you open the pull request

- [ ] It builds: I ran `./project.sh <project> <format>` and looked at the result
- [ ] `shellcheck project.sh` and `ruff check .` report nothing
- [ ] No script imports another one, and copies of a function are still the same
- [ ] The README is still true, its tables and counts included
- [ ] No outputs are committed
- [ ] Every commit is a Conventional Commit, on one line

Thank you for taking the time. It makes a difference!
