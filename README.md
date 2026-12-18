# blender-scripts

[![license: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Blender: 5.2](https://img.shields.io/badge/Blender-5.2-e87d0d?logo=blender&logoColor=white)](#requirements)
[![Python: bpy, headless (blender -b)](https://img.shields.io/badge/Python-bpy%2C%20headless%20%28blender%20--b%29-3776ab?logo=python&logoColor=white)](#how-it-works)
[![FFmpeg: required](https://img.shields.io/badge/FFmpeg-required-007808?logo=ffmpeg&logoColor=white)](#requirements)
[![renderer: EEVEE · Cycles, CPU or GPU](https://img.shields.io/badge/renderer-EEVEE%20%C2%B7%20Cycles%2C%20CPU%20or%20GPU-e87d0d)](#how-it-works)
[![video: 1920×1080 · 30 fps](https://img.shields.io/badge/video-1920%C3%971080%20%C2%B7%2030%20fps-0a7bbb)](#formats)
[![3D: GLB · glTF · FBX · OBJ · STL · PLY](https://img.shields.io/badge/3D-GLB%20%C2%B7%20glTF%20%C2%B7%20FBX%20%C2%B7%20OBJ%20%C2%B7%20STL%20%C2%B7%20PLY-0a7bbb)](#formats)
[![media: MP4 · WebM · GIF · PNG · EXR · AVIF](https://img.shields.io/badge/media-MP4%20%C2%B7%20WebM%20%C2%B7%20GIF%20%C2%B7%20PNG%20%C2%B7%20EXR%20%C2%B7%20AVIF-0a7bbb)](#formats)
[![preview: PREVIEW=1: half size, every 4th frame](https://img.shields.io/badge/preview-PREVIEW%3D1%3A%20half%20size%2C%20every%204th%20frame-6b4fbb)](#usage)
[![Docker: aljazmc/blender-debian](https://img.shields.io/badge/Docker-aljazmc%2Fblender--debian-2496ed?logo=docker&logoColor=white)](https://hub.docker.com/r/aljazmc/blender-debian)
[![3D gallery: GitHub Pages](https://img.shields.io/badge/3D%20gallery-GitHub%20Pages-222222?logo=github&logoColor=white)](https://aljazmc.github.io/blender-scripts/)
[![Latest release](https://img.shields.io/github/v/release/aljazmc/blender-scripts?logo=github&logoColor=white)](https://github.com/aljazmc/blender-scripts/releases/latest)
[![lint: Ruff · ShellCheck](https://img.shields.io/badge/lint-Ruff%20%C2%B7%20ShellCheck-4b5563)](CONTRIBUTING.md)
[![Conventional Commits: 1.0.0](https://img.shields.io/badge/Conventional%20Commits-1.0.0-fe5196?logo=conventionalcommits&logoColor=white)](CONTRIBUTING.md#commits)
[![Last commit](https://img.shields.io/github/last-commit/aljazmc/blender-scripts?logo=github&logoColor=white)](https://github.com/aljazmc/blender-scripts/commits/main)

**Animated 3D scenes, written as code.** Python builds every mesh, shader,
light and keyframe in Blender, and a single command renders the scene to an
image, a video or a 3D file.

![A neon butterfly flying over a synthwave grid](gallery/cyberpunk-butterfly00.gif)

Every scene can be viewed interactively in the browser in the
[3D gallery](https://aljazmc.github.io/blender-scripts/), or download the
renders can be downloaded from the [latest release](https://github.com/aljazmc/blender-scripts/releases/latest).

## Quick start

```sh
git clone https://github.com/aljazmc/blender-scripts.git
cd blender-scripts
./project.sh cyberpunk-butterfly00 glb
```

The scene is written to `build/cyberpunk-butterfly00.glb`; open it in any
[glTF viewer](https://gltf-viewer.donmccurdy.com/). 3D files take seconds to
build, whereas a video can take hours without a GPU.

## Requirements

| Requirement | Notes |
| --- | --- |
| Blender 5.2 | `blender` on the `PATH`. Download it from [blender.org](https://www.blender.org/download/) if your distribution ships an older version. |
| FFmpeg | `ffmpeg` on the `PATH`; its presence is checked on every run. |
| NumPy | Required for `fbx`, `glb` and `gltf`. Blender from blender.org includes it. |

**Alternatively, Docker alone.** The image
[aljazmc/blender-debian](https://hub.docker.com/r/aljazmc/blender-debian)
contains all three and renders without a GPU:

```sh
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/repo" -w /repo \
    aljazmc/blender-debian:5.2.3 ./project.sh cyberpunk-butterfly00 glb
```

## Usage

`project.sh` can be run from any directory and always writes into the repository.

| Command | Description |
| --- | --- |
| `./project.sh <project> <format>` | Builds one format of a project. |
| `./project.sh <project> all` | Builds every format of a project. |
| `./project.sh all <format>` | Builds one format of every project. |
| `./project.sh <project> [<format>] clean` | Removes all outputs of a project, or only the given format. |
| `./project.sh clean [-n]` | Removes `build/`, `blend/`, the caches and Python's bytecode; `-n` only lists them. |

Without a project, `clean` removes only files that git ignores and does not
track, so it never touches a committed file or a secret. It works from any
directory and prints nothing unless something fails. Your own scripts in
`scripts/` that git ignores are kept.

> [!IMPORTANT]
> Existing outputs are skipped. After changing a script, clean its output before
> building it again.

**Previews.** `PREVIEW=1` renders at half resolution and only every fourth
frame into `build/preview/`, always overwriting earlier previews, so a scene can
be checked while it is being written:

```sh
PREVIEW=1 ./project.sh cyberpunk-butterfly00 mp4
```

### Formats

| Kind | Formats | Output |
| --- | --- | --- |
| Still images | `png` `png100` `jpg` `webp` `avif` `bmp` `tif` `tga` `jp2` `exr` `hdr` `dpx` `cin` `rgb` | one 1920×1080 frame: the middle frame for `png`, frame 100 for the others |
| Videos | `mp4` `mkv` `webm` `mov` `avi` `ogv` `flv` `mpg` `vob` `dv` `gif` | the whole animation at 1920×1080; `dv` at 720×576, `gif` at 640×360 |
| Animated 3D | `glb` `gltf` `fbx` | the scene with its animation |
| Geometry | `obj` `ply` `stl` | the meshes at the first frame |
| Blender | `blend` | the scene, saved in `blend/` for further editing |

glTF does not support shader nodes, so `glb` and `gltf` bake the colours into
the meshes and omit fog, bloom and other lighting effects. `dv`, `mpg`, `blend`
and the 3D formats have no preview mode.

## Gallery

All ten projects animate the same ten-second flight. `cyberpunk-butterfly00`,
shown at the top, is the original; each of the others showcases one Blender
feature.

| | | |
|:-:|:-:|:-:|
| ![The butterfly as a glitching hologram](gallery/cyberpunk-butterfly01.gif)<br>**01 Hologram**<br>Wireframe modifier,<br>Geometry Nodes glitch | ![Hexagonal armor plates swarm over the wings](gallery/cyberpunk-butterfly02.gif)<br>**02 Nano armor**<br>Geometry Nodes raycast<br>and Extrude Mesh | ![Wings of lightning, with strikes into the grid](gallery/cyberpunk-butterfly03.gif)<br>**03 Lightning**<br>Shortest Edge Paths,<br>curve noise, Object Info |
| ![Contrails, a curtain of light and sparks](gallery/cyberpunk-butterfly04.gif)<br>**04 Light trails**<br>Geometry Nodes particles,<br>motion blur | ![Glass wings and a chrome body over a wet grid](gallery/cyberpunk-butterfly05.gif)<br>**05 Glass and chrome**<br>EEVEE ray tracing,<br>thin film iridescence | ![Headlight beams sweeping through neon fog](gallery/cyberpunk-butterfly06.gif)<br>**06 Neon fog**<br>Volumetrics, scattering<br>lights, volumetric shadows |
| ![The wings dissolve into voxels and rebuild](gallery/cyberpunk-butterfly07.gif)<br>**07 Voxels**<br>Instancing on a voxel grid<br>with UVs passed on | ![The scene drawn like a comic book](gallery/cyberpunk-butterfly08.gif)<br>**08 Comic book**<br>Shader to RGB, halftone,<br>Freestyle ink | ![The flight played back from a worn VHS tape](gallery/cyberpunk-butterfly09.gif)<br>**09 VHS tape**<br>Compositor: Streaks glare,<br>Lens Distortion, glitches |

The same butterfly, with identical coordinates, also exists as a vector drawing in
[inkscape-scripts](https://github.com/aljazmc/inkscape-scripts) and a raster
painting in [gimp-scripts](https://github.com/aljazmc/gimp-scripts).

## How it works

```
project.sh ──> scripts/export<format>.py ──> scripts/<project>/<name>.py
               renders or exports            load_project() builds the scene
```

`project.sh` runs Blender in background mode with the exporter for the
requested format. The exporter runs the project's script, which builds the scene
in an empty file, and then renders or exports it. Every script is self-contained
and imports nothing from another script.

To create a scene of your own, see
[Adding a project](CONTRIBUTING.md#adding-a-project).

## Troubleshooting

| Symptom | Solution |
| --- | --- |
| `Skipping build/… (already exists)` | Clean the output first with `./project.sh <project> <format> clean`. |
| `Couldn't open libEGL.so.1`, then `Aborted` | EEVEE requires OpenGL, even without a display. On Debian and Ubuntu, install `libegl1` and `libgl1-mesa-dri`. |
| `No module named 'numpy'` | Install `python3-numpy`, or use Blender from blender.org. |
| `enum "BLENDER_EEVEE" not found`, or another `TypeError` | The installed Blender is too old. Check `blender --version`, then install 5.2 or use Docker. |
| A video takes hours | Without a GPU, each frame takes about 40 seconds, and a flight has 300 frames. Try `PREVIEW=1` or `png` first. |

## License

The scripts and the files in `gallery/` are released under the [MIT License](LICENSE).
[Blender](https://www.blender.org/about/license/) (GNU GPL) and
[FFmpeg](https://ffmpeg.org/legal.html) (GNU LGPL or GPL) are not part of this
repository. Renders you create with Blender belong to you.
