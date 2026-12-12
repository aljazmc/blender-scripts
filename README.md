# blender-scripts

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Blender 5.2](https://img.shields.io/badge/Blender-5.2-e87d0d?logo=blender&logoColor=white)](https://www.blender.org/)
[![Outputs](https://img.shields.io/badge/outputs-32-0a7bbb)](#formats)
[![Conventional Commits](https://img.shields.io/badge/Conventional%20Commits-1.0.0-fe5196?logo=conventionalcommits&logoColor=white)](CONTRIBUTING.md#commits)

**Animated 3D scenes, written as code.** Python builds every mesh, shader,
light and keyframe in Blender, and one command renders the scene to an image,
a video or a 3D file.

![A neon butterfly flying over a synthwave grid](gallery/cyberpunk-butterfly00.gif)

Orbit every scene in the browser in the
[3D gallery](https://aljazmc.github.io/blender-scripts/), or download the
renders from the [latest release](https://github.com/aljazmc/blender-scripts/releases/latest).

## Quick start

```sh
git clone https://github.com/aljazmc/blender-scripts.git
cd blender-scripts
./project.sh cyberpunk-butterfly00 glb
```

The scene is now in `build/cyberpunk-butterfly00.glb`; open it in any
[glTF viewer](https://gltf-viewer.donmccurdy.com/). 3D files take seconds.
Videos are another matter: without a GPU, one can take hours.

## Requirements

| You need | Notes |
| --- | --- |
| Blender 5.2 | `blender` on the `PATH`. Take it from [blender.org](https://www.blender.org/download/) if your distribution's is older. |
| FFmpeg | `ffmpeg` on the `PATH`, checked on every run. |
| NumPy | For `fbx`, `glb` and `gltf`. Blender from blender.org includes it. |

**Or only Docker.** The image
[aljazmc/blender-debian](https://hub.docker.com/r/aljazmc/blender-debian) has
all three, and renders without a GPU:

```sh
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/repo" -w /repo \
    aljazmc/blender-debian ./project.sh cyberpunk-butterfly00 glb
```

## Usage

Run `./project.sh` from the root of the repository.

| Command | What it does |
| --- | --- |
| `./project.sh <project> <format>` | builds one format |
| `./project.sh <project> all` | builds every format |
| `./project.sh all <format>` | builds every project |
| `./project.sh <project> [<format>] clean` | removes the outputs of a project, or one of them |
| `./project.sh clean` | removes `build/` and `blend/` |

> [!IMPORTANT]
> Existing outputs are skipped. After you change a script, clean its output
> before you build it again.

**Previews.** `PREVIEW=1` renders at half resolution and every fourth frame
into `build/preview/`, always anew, so you can check a scene while you write it:

```sh
PREVIEW=1 ./project.sh cyberpunk-butterfly00 mp4
```

### Formats

| Kind | Formats | What you get |
| --- | --- | --- |
| Still images | `png` `png100` `jpg` `webp` `avif` `bmp` `tif` `tga` `jp2` `exr` `hdr` `dpx` `cin` `rgb` | one 1920×1080 frame: the middle one for `png`, frame 100 for the others |
| Videos | `mp4` `mkv` `webm` `mov` `avi` `ogv` `flv` `mpg` `vob` `dv` `gif` | the whole animation at 1920×1080; `dv` at 720×576, `gif` at 640×360 |
| Animated 3D | `glb` `gltf` `fbx` | the scene with its animation |
| Geometry | `obj` `ply` `stl` | the meshes of the first frame |
| Blender | `blend` | the scene, to keep editing, in `blend/` |

glTF has no shader nodes, so `glb` and `gltf` bake the colours into the meshes
and leave out fog, bloom and other effects of light. `dv`, `mpg`, `blend` and
the 3D formats have no preview.

## Gallery

Ten projects fly the same ten second flight. `cyberpunk-butterfly00`, at the
top, is the original; each of the others shows off one thing Blender can do.

| | | |
|:-:|:-:|:-:|
| ![The butterfly as a glitching hologram](gallery/cyberpunk-butterfly01.gif)<br>**01 Hologram**<br>Wireframe modifier,<br>Geometry Nodes glitch | ![Hexagonal armor plates swarm over the wings](gallery/cyberpunk-butterfly02.gif)<br>**02 Nano armor**<br>Geometry Nodes raycast<br>and Extrude Mesh | ![Wings of lightning, with strikes into the grid](gallery/cyberpunk-butterfly03.gif)<br>**03 Lightning**<br>Shortest Edge Paths,<br>curve noise, Object Info |
| ![Contrails, a curtain of light and sparks](gallery/cyberpunk-butterfly04.gif)<br>**04 Light trails**<br>Geometry Nodes particles,<br>motion blur | ![Glass wings and a chrome body over a wet grid](gallery/cyberpunk-butterfly05.gif)<br>**05 Glass and chrome**<br>EEVEE ray tracing,<br>thin film iridescence | ![Headlight beams sweeping through neon fog](gallery/cyberpunk-butterfly06.gif)<br>**06 Neon fog**<br>Volumetrics, scattering<br>lights, volumetric shadows |
| ![The wings dissolve into voxels and rebuild](gallery/cyberpunk-butterfly07.gif)<br>**07 Voxels**<br>Instancing on a voxel grid<br>with UVs passed on | ![The scene drawn like a comic book](gallery/cyberpunk-butterfly08.gif)<br>**08 Comic book**<br>Shader to RGB, halftone,<br>Freestyle ink | ![The flight played back from a worn VHS tape](gallery/cyberpunk-butterfly09.gif)<br>**09 VHS tape**<br>Compositor: Streaks glare,<br>Lens Distortion, glitches |

The same butterfly, with the same coordinates, is also a vector drawing in
[inkscape-scripts](https://github.com/aljazmc/inkscape-scripts) and a raster
painting in [gimp-scripts](https://github.com/aljazmc/gimp-scripts).

## How it works

```
project.sh ──> scripts/export<format>.py ──> scripts/<project>/<name>.py
               renders or exports            load_project() builds the scene
```

`project.sh` runs Blender in the background with the exporter of the format.
The exporter runs the project's script, which builds the scene in an empty
file, and then renders or exports it. Every script stands on its own and
imports nothing from another one.

To write a scene of your own, see
[Adding a project](CONTRIBUTING.md#adding-a-project).

## Troubleshooting

| What you see | What to do |
| --- | --- |
| `Skipping build/… (already exists)` | Clean the output first: `./project.sh <project> <format> clean`. |
| `Couldn't open libEGL.so.1`, then `Aborted` | EEVEE needs OpenGL, even without a screen. On Debian and Ubuntu, install `libegl1` and `libgl1-mesa-dri`. |
| `No module named 'numpy'` | Install `python3-numpy`, or use Blender from blender.org. |
| `enum "BLENDER_EEVEE" not found`, or another `TypeError` | Blender is too old. Check `blender --version`, and install 5.2 or use Docker. |
| A video takes hours | Without a GPU, a frame takes about 40 seconds and a flight has 300. Try `PREVIEW=1` or `png` first. |

## License

The scripts and the files in `gallery/` are under the [MIT License](LICENSE).
[Blender](https://www.blender.org/about/license/) (GNU GPL) and
[FFmpeg](https://ffmpeg.org/legal.html) (GNU LGPL or GPL) are not part of this
repository. What you render with Blender is yours.
