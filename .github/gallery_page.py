"""Write the 3D gallery of GitHub Pages into a folder: a page showing every
build/<project>.glb in a <model-viewer>, next to gallery/<project>.gif when
there is one. Run from the root of the repository, after
./project.sh all glb:

    python3 .github/gallery_page.py site
"""
import html
import json
import shutil
import struct
import sys
from pathlib import Path

# pinned, with the hash of this very file, so the page can't change by itself
VIEWER = "https://cdn.jsdelivr.net/npm/@google/model-viewer@4.4.0/dist/model-viewer.min.js"
INTEGRITY = "sha384-wjsPzEO+lXOf7d9csIDfAQpPt2OKuUU3m0K9qsdKIuzX4N8czSF6hdh23eAbZa3p"

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>blender-scripts: 3D gallery</title>
<script type="module" src="{viewer}" integrity="{integrity}" crossorigin="anonymous"></script>
<style>
  body {{ margin: 0 auto; max-width: 70rem; padding: 1rem; background: #14101f; color: #eee;
         font-family: system-ui, sans-serif; }}
  a {{ color: #6cf; }}
  model-viewer {{ width: 100%; height: 30rem; background: #0a0714; }}
  img {{ max-width: 100%; }}
</style>
</head>
<body>
<h1>blender-scripts</h1>
<p>The GLB exports of the scenes of
<a href="https://github.com/aljazmc/blender-scripts">blender-scripts</a>,
built in CI. Drag to orbit, scroll to zoom. GLB keeps the geometry, the
animation and the colours, unlit; effects such as bloom, fog and the
compositor show only in Blender's own renders.</p>
{projects}
</body>
</html>
"""

PROJECT = """<h2>{name}</h2>
<model-viewer src="{name}.glb" alt="{name} in 3D" camera-controls autoplay{view}></model-viewer>
<p><a href="{name}.glb" download>{name}.glb</a></p>
"""


def view(model):
    """The model-viewer attributes of the view the scene asks for, in the
    extras of its glTF scene (see scripts/gltf_ready.py), if any."""
    data = model.read_bytes()
    length = struct.unpack_from("<I", data, 12)[0]  # the JSON chunk comes first
    gltf = json.loads(data[20:20 + length])
    asked = gltf["scenes"][gltf.get("scene", 0)].get("extras", {}).get(
        "gallery_view", {})
    return "".join(f' camera-{key}="{html.escape(asked[key])}"'
                   for key in ("target", "orbit") if key in asked)


def main(target):
    site = Path(target)
    site.mkdir(parents=True, exist_ok=True)
    models = sorted(Path("build").glob("*.glb"))
    if not models:
        sys.exit("no build/*.glb: run ./project.sh all glb first")
    parts = []
    for model in models:
        name = html.escape(model.stem)
        shutil.copy(model, site)
        part = PROJECT.format(name=name, view=view(model))
        gif = Path("gallery", model.stem + ".gif")
        if gif.exists():
            shutil.copy(gif, site)
            part += f'<img src="{name}.gif" alt="{name}, rendered in Blender">\n'
        parts.append(part)
    (site / "index.html").write_text(PAGE.format(
        viewer=VIEWER, integrity=INTEGRITY, projects="\n".join(parts)), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: gallery_page.py <folder>")
    main(sys.argv[1])
