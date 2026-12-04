# blender-scripts

[![CI](https://github.com/aljazmc/blender-scripts/actions/workflows/ci.yml/badge.svg)](https://github.com/aljazmc/blender-scripts/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Blender](https://img.shields.io/badge/Blender-bpy-e87d0d?logo=blender&logoColor=white)](https://www.blender.org/)
[![Python](https://img.shields.io/badge/Python-Blender's%20own-3776ab?logo=python&logoColor=white)](https://docs.blender.org/api/current/)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-gif%20webp%20avif-007808?logo=ffmpeg&logoColor=white)](https://ffmpeg.org/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![ShellCheck](https://img.shields.io/badge/ShellCheck-checked-4eaa25?logo=gnubash&logoColor=white)](https://www.shellcheck.net/)
[![Conventional Commits](https://img.shields.io/badge/Conventional%20Commits-1.0.0-fe5196?logo=conventionalcommits&logoColor=white)](https://www.conventionalcommits.org/)

Animated 3D scenes written as code. Python scripts build every object,
material, light, camera and keyframe in Blender through its `bpy` API, and a
shell script renders and exports them to images, videos and 3D formats, 32
in all.

![cyberpunk-butterfly00: a neon butterfly flying over a synthwave grid](gallery/cyberpunk-butterfly00.gif)

See every scene in 3D, to orbit and zoom, in the
[3D gallery](https://aljazmc.github.io/blender-scripts/).

## Features

- **Scenes from code.** A project builds its whole scene, from meshes and
  shaders to the camera's flight path, in Blender's empty startup file.
- **32 outputs.** Still images, videos, an animated GIF, 3D formats for
  other programs, and the `.blend` file to keep editing in Blender.
- **One command per output.** `./project.sh <project> <format>` runs
  Blender in the background and fails when the script fails.
- **Little to install.** Blender and FFmpeg, or only Docker. Blender from
  blender.org brings its own Python and NumPy.
- **One subject in three tools.** The butterfly is also an SVG drawing in
  [inkscape-scripts](https://github.com/aljazmc/inkscape-scripts) and a
  raster painting in [gimp-scripts](https://github.com/aljazmc/gimp-scripts),
  with the same coordinates.

## Quick start

```sh
git clone https://github.com/aljazmc/blender-scripts.git
cd blender-scripts
./project.sh cyberpunk-butterfly00 mp4
```

The video is written to `build/cyberpunk-butterfly00.mp4`.

### With Docker

The image [aljazmc/blender-debian](https://hub.docker.com/r/aljazmc/blender-debian)
holds Blender and FFmpeg. From the root of the repository:

```sh
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/repo" -w /repo \
    aljazmc/blender-debian ./project.sh cyberpunk-butterfly00 glb
```

The container renders without a GPU, so the 3D formats take seconds, a still
about a minute and a video hours (see
[Troubleshooting](#troubleshooting)). Only formats that work in the image and
with Blender from blender.org are supported, so there is no Alembic or USD.

### In 3D

The GLB of the flight, with its animation and camera, is
`build/cyberpunk-butterfly00.glb` after the command above, and is attached to
every [release](https://github.com/aljazmc/blender-scripts/releases). Open it
in any glTF viewer, such as the
[glTF Viewer](https://gltf-viewer.donmccurdy.com/) in the browser, or see
them all in the [3D gallery](https://aljazmc.github.io/blender-scripts/).
Its colours are unlit, as bright as in the renders under any light; the
bloom, fog and other effects of light show only in Blender's own renders.

## Requirements

| Requirement | Notes |
| --- | --- |
| Blender | any 5.2 release, as `blender` on the `PATH`; the scenes use the EEVEE renderer. CI tests 5.2.5 (blender.org) on GitHub and 5.2.3 (Debian forky) locally with act |
| NumPy | for `fbx`, `glb` and `gltf`; Blender from blender.org includes it, distribution packages may not |
| FFmpeg | `ffmpeg` on the `PATH`; makes the `gif`, `webp` and `avif`, but `project.sh` checks for it on every run |

On Ubuntu 26.04, whose own `blender` package is 5.0, take Blender from
[blender.org](https://www.blender.org/download/), as CI does (see
[.github/actions/setup-blender](.github/actions/setup-blender/install.sh)):

<!-- readme: skip -->
```sh
sudo apt install ffmpeg libegl1 libgl1 libgl1-mesa-dri libxi6 libxkbcommon0 libxrender1 libxxf86vm1
curl -fLO https://download.blender.org/release/Blender5.2/blender-5.2.5-linux-x64.tar.xz
sudo mkdir -p /opt/blender
sudo tar -xJf blender-5.2.5-linux-x64.tar.xz -C /opt/blender --strip-components=1
sudo ln -sf /opt/blender/blender /usr/local/bin/blender
```

## Usage

<!-- readme: skip -->
```sh
./project.sh new <project>             # make a project from a template
./project.sh <project> <format>        # build one format
./project.sh <project> all             # build every format
./project.sh all <format>              # build every project
./project.sh <project> <format> clean  # remove one output
./project.sh <project> clean           # remove all outputs of a project
./project.sh clean                     # remove build/ and blend/
```

Outputs go to `build/<project>.<format>`, and `blend` outputs to
`blend/<project>.blend`. Existing outputs are skipped, so clean them to
rebuild. Run `./project.sh` from the repository root. Without arguments, it
prints the usage with every format and the first ten projects.

### Previews

`PREVIEW=1` renders at half resolution and every fourth frame, for a quick
look while a scene is being written:

```sh
PREVIEW=1 ./project.sh cyberpunk-butterfly00 mp4
```

Previews go to `build/preview/`, so they never replace the real outputs, and
are made again each time. A video lasts as long as the whole one, at a quarter
of its frame rate; a still is only smaller. The 3D formats and `blend`, which
are not rendered, and `dv` and `mpg`, which allow no such size or frame rate,
have no preview and are skipped. Cleaning an output removes its preview too;
with `PREVIEW=1` it removes only the preview.

### Formats

| Kind | Formats |
| --- | --- |
| Still images | `png` `png100` `jpg` `webp` `avif` `bmp` `tif` `tga` `jp2` `exr` `hdr` `dpx` `cin` `rgb` |
| Videos | `mp4` `mkv` `webm` `mov` `avi` `ogv` `flv` `mpg` `vob` `dv` `gif` |
| 3D scenes | `glb` `gltf` `fbx` `obj` `ply` `stl` |
| Blender | `blend` |

- **Still images** render one 1920×1080 frame: `png` the middle frame of
  the animation, the others frame 100 (`png100` is written as
  `build/<project>100.png`). `webp` and `avif` are encoded by FFmpeg, because
  not every Blender can write them.
- **Videos** render the whole animation at 1920×1080, except `dv`, which is
  PAL DV at 720×576 and 25 fps. `gif` renders it at 640×360 and assembles
  the frames with FFmpeg, using a palette made from the animation itself.
- **3D scenes** export the scene for other 3D programs. `fbx`, `glb` and
  `gltf` keep the animation, and `glb` and `gltf` bake
  it and include the camera. `obj`, `ply` and `stl` hold only the geometry
  of the first frame. `gltf` writes `build/<project>.bin` next to it and
  `obj` writes `build/<project>.mtl`.
- **`glb` and `gltf`** are made to show in any glTF viewer, as glTF has no
  shader nodes ([scripts/gltf_ready.py](scripts/gltf_ready.py)): the colours
  of every mesh are baked into its vertices with Cycles and its materials
  made unlit, the animation is one, and what glTF can't animate, such as
  Geometry Nodes, curves and text, is frozen as it looks in the still
  (`png`), the middle frame. Fog and other volumes are left out. Baking adds
  a minute or so.
- **`blend`** saves the generated scene, to open and edit it in Blender.

## How it works

```
project.sh ──> blender -b -P scripts/export<format>.py -- <project>
                                    │
                                    ▼
                             scripts/common.py
                                    │ load_project()
                                    ▼
           scripts/<project>/<name>.py: <name>() builds the scene
                                    │
                                    ▼
                bpy.ops.render.render() or a bpy.ops exporter
```

- `project.sh` checks the arguments and runs Blender in the background
  (`-b`) with `scripts/export<format>.py` (or `scripts/saveblend.py`),
  passing the project after `--`. `--python-exit-code 1` makes a failing
  script fail the build.
- `scripts/common.py` imports the project, calls its function to build the
  scene in Blender's empty startup file and returns the output path.
- Each `scripts/export<format>.py` sets the render settings or calls the
  exporter for one format; `exportglb.py` and `exportgltf.py` first make the
  scene fit glTF with `scripts/gltf_ready.py`.

## Projects

A project is a folder `scripts/<theme>-<name>/` holding `<name>.py` with a
function `<name>()`, which builds the whole scene (objects, materials,
lights, camera, world and animation) from code:

```
scripts/cyberpunk-butterfly00/
└── butterfly00.py   # butterfly00() clears the scene and builds it
```

The last part of the folder name is the module and function name, so it
must be a valid Python name. A project may import the modules of other
projects: `scripts/common.py` puts every project folder on `sys.path`.

A project may also define `gltf_ready(scene)`, which the glTF exports call
before they bake, to swap what glTF can't show for what it can:
`butterfly00` swaps its grid, a shader 1,800 m wide, for real lines around
the flight, brings the sun closer at the same size and stores the view of
the 3D gallery in `scene["gallery_view"]`.

`./project.sh new example-shape00` starts a project: it makes
`scripts/example-shape00/` with a minimal `shape00.py`, copied from
`scripts/template.py`, that builds right away
(a lit, swaying monkey head with a camera), to be changed into the real thing.

`cyberpunk-butterfly00` is a ten second, 30 fps flight of a neon butterfly
over a synthwave grid towards a striped sun. It is the 3D version of the
drawing in [inkscape-scripts](https://github.com/aljazmc/inkscape-scripts),
whose pixel coordinates it keeps: the wings are meshes that flap and bend,
the glow comes from emission shaders and bloom, and the camera follows a
smoothed flight path. The GIF above was exported with
`./project.sh cyberpunk-butterfly00 gif` and reduced to 480×270 at 15 fps
with FFmpeg to keep the file small.

### Gallery

`cyberpunk-butterfly01` to `cyberpunk-butterfly09` fly the same flight in
the same colors, each showing off one thing Blender can do. Every script
imports the scene, the butterfly and the flight from `butterfly00.py` and
holds only its effect section. Their GIFs were made like the
one above.

| | | |
|:-:|:-:|:-:|
| ![cyberpunk-butterfly01: the butterfly as a glitching hologram](gallery/cyberpunk-butterfly01.gif)<br>**01 Hologram**<br>Wireframe modifier,<br>Geometry Nodes glitch | ![cyberpunk-butterfly02: hexagonal armor plates swarm over the wings](gallery/cyberpunk-butterfly02.gif)<br>**02 Nano armor**<br>Geometry Nodes raycast<br>and Extrude Mesh | ![cyberpunk-butterfly03: wings of lightning, with strikes into the grid](gallery/cyberpunk-butterfly03.gif)<br>**03 Lightning**<br>Shortest Edge Paths,<br>curve noise, Object Info |
| ![cyberpunk-butterfly04: contrails, a curtain of light and sparks](gallery/cyberpunk-butterfly04.gif)<br>**04 Light trails**<br>Geometry Nodes particles,<br>motion blur | ![cyberpunk-butterfly05: glass wings and a chrome body over a wet grid](gallery/cyberpunk-butterfly05.gif)<br>**05 Glass and chrome**<br>EEVEE ray tracing,<br>thin film iridescence | ![cyberpunk-butterfly06: headlight beams sweeping through neon fog](gallery/cyberpunk-butterfly06.gif)<br>**06 Neon fog**<br>Volumetrics, scattering<br>lights, volumetric shadows |
| ![cyberpunk-butterfly07: the wings dissolve into voxels and rebuild](gallery/cyberpunk-butterfly07.gif)<br>**07 Voxels**<br>Instancing on a voxel grid<br>with UVs passed on | ![cyberpunk-butterfly08: the scene drawn like a comic book](gallery/cyberpunk-butterfly08.gif)<br>**08 Comic book**<br>Shader to RGB, halftone,<br>Freestyle ink | ![cyberpunk-butterfly09: the flight played back from a worn VHS tape](gallery/cyberpunk-butterfly09.gif)<br>**09 VHS tape**<br>Compositor: Streaks glare,<br>Lens Distortion, glitches |

Themes such as `cyberpunk`, `steampunk`, `nature` and historical eras are
work in progress and kept out of the repository by `.gitignore` until they
are ready.

## Troubleshooting

**`Skipping build/cyberpunk-butterfly00.glb (already exists)`, and nothing is
built.** Existing outputs are kept, with exit code 0, even after their scripts
change. Clean the output first:

```sh
./project.sh cyberpunk-butterfly00 glb clean
./project.sh cyberpunk-butterfly00 glb
```

**`Couldn't open libEGL.so.1`, then `Aborted` and `FAILED: exportpng`.** Every
render fails, while exports to 3D formats may work. EEVEE needs OpenGL through
EGL, also without a screen. On Debian and Ubuntu install `libegl1` and
`libgl1-mesa-dri`, which renders in software when there is no GPU.

**`ModuleNotFoundError: No module named 'numpy'`, then `FAILED: exportglb`.**
Blender's glTF and FBX exporters need NumPy, which a distribution's Blender
takes from the system Python. Install `python3-numpy`, or use Blender from
[blender.org](https://www.blender.org/download/).

**`enum "BLENDER_EEVEE" not found`, or another `TypeError` about an enum or a
keyword.** Blender is too old, such as 4.3.2 in Debian 13. Check it with
`blender --version` and install a 5.2 release, or use Docker.

**A video takes hours.** Without a GPU, a 1920×1080 frame takes about 40
seconds on four CPU cores, and `cyberpunk-butterfly00` has 300. Render on a
machine with a GPU, or check the scene with `png` first.

## Tests

```sh
for test in $(find tests/sh -name 'test_*.sh'); do bash "$test"; done   # project.sh
python3 -m unittest discover tests/py   # the scripts and the scenes
.github/test_per_fix.sh                 # every fix since 4 December 2026 has a test
```

The tests are split by language: `tests/sh/` tests `project.sh` with bash,
`tests/py/` tests the Python scripts and the scenes they build. None of them
writes outputs into the repository.

The tests of `project.sh` run it in a temporary sandbox, with a few fake
projects and stand-ins for `blender` and `ffmpeg` (see `tests/sh/lib.sh`),
so they render nothing and never touch `build/` or `blend/`:

- `tests/sh/test_project.sh` checks that `project.sh` rejects bad arguments
  with its usage and exit code 1.
- `tests/sh/test_new.sh` checks that `project.sh new` makes a valid project and
  rejects names that can't be one.
- `tests/sh/test_formats.sh` checks that the formats of `project.sh`, the
  exporters in `scripts/` and this README agree: every format has an
  exporter that writes its own file, every exporter is listed, the Formats
  table names every format, and the count of outputs is right.
- `tests/sh/test_outputs.sh` checks the names of the outputs, as described
  under Usage, through the `clean` commands, with the files some exporters
  write next to them (`.bin` for `gltf`, `.mtl` for `obj`) and the previews.
- `tests/sh/test_run.sh` checks that `project.sh` runs Blender in the
  background with `--python-exit-code 1`, the right exporter and the project
  after `--`, for one project and for `all`; that it skips existing outputs,
  makes previews again and skips the formats without one, reports a failed export with exit code 1 and stops when `blender` or
  `ffmpeg` is missing.
- `tests/sh/github/test_per_fix/` checks `.github/test_per_fix.sh`, which CI
  runs: every `fix:` commit since 4 December 2026 changes a file under
  `tests/`, the test that failed before the fix. One test a file, in a
  throwaway git repository (`tests/sh/helpers/history.sh`).

The Python tests run on plain Python, one test a file in `tests/py/tests/`;
run one with e.g. `python3 -m unittest discover tests/py -p test_nothing_flips.py`.
The tests of `scripts/common.py` need nothing else; the others build every
project in Blender in the background, from its factory startup file, and are
skipped when `blender` is not on the `PATH`. A probe builds the scene,
measures it inside Blender and the tests check the measurements outside it
(see `tests/py/blender.py`). The tests that check the same measurements share
one probe of each project per run (`tests/py/probe_*.py`), so together they
take seconds per project, and a project that fails to build fails on its own:

- `scripts/common.py`: `load_project()` stops with a message when the project
  is missing or unknown (`test_exits_with_a_message_on_a_bad_project.py`), and
  sets up a preview only when asked (`test_preview_*.py`,
  `test_without_preview_*.py`).
- The scene (`probe_scene.py`): a camera and the EEVEE renderer, 1920×1080 at
  a common frame rate, valid meshes without NaN coordinates, a material on
  every mesh, shaders and a world connected to their outputs (an unconnected
  output renders black), no missing image files (they render magenta), no
  objects outside the scene (they are neither rendered nor exported), and the
  same scene on every build.
- The animation (`probe_animation.py`), through every frame: keyframes stay in
  the frame range, nothing jumps (a step much longer than the usual ones),
  the camera never turns more than 15° from one frame to the next, and the
  subject (what is animated, apart from the camera and lights) stays in
  front of the camera, with its centre inside the picture and big enough to
  see.
- The renders (`probe_render.py`) of five frames across the animation at
  160×90: neither black nor washed out, few blown-out pixels, enough
  contrast, frames that differ from each other, and a subject that shows:
  hiding it must change the picture.
- What `project.sh new` builds on (`tests/py/tests/new/`): the names
  `scripts/name_taken.py` refuses (a keyword, a module of Python or of
  `scripts/`) and lets pass (a free name, a folder without `__init__.py`),
  run in the test's own process (`name_taken.py`) so coverage counts them,
  and `test_the_template_builds_an_animated_scene`, which builds
  `scripts/template.py` in Blender and checks its settings and its sway.
- `scripts/gltf_ready.py` (`tests/py/tests/gltf/`): after it, the scene of
  `cyberpunk-butterfly00` has no curve, text or modifier left, and every
  mesh shows its baked colours unlit.

`.github/coverage.sh` runs the Python tests under
[coverage.py](https://coverage.readthedocs.io/) (`python3-coverage`), in
Blender's Python too: `tests/py/blender.py` starts it in every Blender it
runs, and Blender imports it from the folder of the `python3` that runs the
tests. CI writes the coverage of `scripts/` into the job summary of
`test-python`. The exporters and `saveblend.py` are left out (see
`.coveragerc`): `exports.sh` runs every one of them.

Lint the code with [ShellCheck](https://www.shellcheck.net/) and
[Ruff](https://docs.astral.sh/ruff/):

```sh
shellcheck project.sh tests/sh/fake/* tests/draft/blender .github/*.sh .github/actions/*/*.sh
find tests/sh -name '*.sh' -print0 | xargs -0 shellcheck -x
ruff check .
```

`bash tests/sh/exports.sh [project...]` builds every format with the real
Blender in draft (10% resolution, two frames, see `tests/draft/blender`) in a
temporary copy of the scripts, and checks each file by what is inside it:
images and videos decode at the expected size, 3D files have their format's
signature and contents. It takes minutes, so it is not one of the
`test_*.sh` tests.

GitHub Actions runs the linters and the tests on every push and pull
request, see [.github/workflows/ci.yml](.github/workflows/ci.yml). The jobs
that need Blender check that it is a 5.2 release (see
`.github/check_blender.sh`) and render without a GPU. They install Blender
5.2 from blender.org, checked against its SHA-256 and cached between runs,
with [.github/actions/setup-blender](.github/actions/setup-blender/action.yml).
`test-exports` runs `exports.sh`, and `test-readme`
runs the commands of this README with `tests/py/readme_commands.py`, also in
draft: every `sh` block must succeed, except one after
`<!-- readme: skip -->`, and the quick start clones the commit under test
instead of GitHub. The exports can be checked in the Debian image locally:
`docker run --rm --user root -v "$PWD:/repo:ro" -w /repo aljazmc/blender-debian bash tests/sh/exports.sh`.
Dependabot proposes updates of the actions every month.

### CI on localhost

[act](https://github.com/nektos/act) runs the same jobs on localhost, e.g. as the
`gh act` extension of the GitHub CLI:

<!-- readme: skip -->
```sh
gh act                    # every job
gh act -j test-python     # one job
```

The jobs that need Blender run in `aljazmc/blender-debian`, with the Blender
5.2.3 of Debian forky, the others in `aljazmc/actions-debian`, both pinned
by tag and digest in `.actrc`: raise them there by hand, to the tags and
digests on Docker Hub. On GitHub every job runs on `ubuntu-26.04`, and the
actions are pinned by commit.

## Releases

When CI passes on a push to `main`, [tag.yml](.github/workflows/tag.yml) tags
the commit with the next version its
[Conventional Commits](https://www.conventionalcommits.org/) ask for (see
`.github/next_version.sh`), and
[release.yml](.github/workflows/release.yml) publishes a release with the
GIF and a zip of the still and the 3D files built from that commit. Its notes
list the commits since the version before by kind (breaking changes,
features, fixes and other changes) and say how to open the GLB (see
`.github/release_notes.sh`, and `tests/sh/test_release_notes.sh` for what it
writes):

| Commits since the last version | Next version |
| --- | --- |
| `feat:` | minor |
| `fix:`, `perf:` | patch |
| `feat!:`, `BREAKING CHANGE:` | major, or minor before `v1.0.0` |
| only `chore:`, `docs:`, `ci:`, `refactor:`, `test:`... | no release |

The first version is `v0.1.0`. [pages.yml](.github/workflows/pages.yml)
publishes the [3D gallery](https://aljazmc.github.io/blender-scripts/), a
page that shows the GLB of every project in 3D, on every push to `main`
(Pages is set to Settings > Pages > Source: GitHub Actions).

## License

The scripts are licensed under the [MIT License](LICENSE). The files in
`gallery/` were made with them and are under the same license.

The scripts drive software that is not part of this repository and has
licenses of its own:

- [Blender](https://www.blender.org/about/license/) is free software under
  the GNU General Public License, version 2 or later; the Blender binaries
  as a whole are distributed under version 3 or later. These scripts use
  the `bpy` API and run inside Blender; Blender's license FAQ treats such
  scripts as covered by the GPL when they are distributed together with
  Blender, and the MIT license is compatible with the GPL. Whatever you
  render or export with Blender is yours, and the GPL does not apply to it.
- [FFmpeg](https://ffmpeg.org/legal.html) is licensed under the GNU LGPL,
  version 2.1 or later, or the GNU GPL, version 2 or later, depending on
  how it was built.
