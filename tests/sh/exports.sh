#!/bin/bash
#
# Every format of project.sh really exports: runs ./project.sh <project> all
# with the real Blender in draft (see tests/draft/blender), in a temporary
# copy of the scripts, and checks every output by what is inside it: images
# and videos decode to the expected size (and images to their own codec) with
# ffprobe, 3D files start with their format's signature, and glTF and GLB
# show their scene in any viewer (tests/py/gltf_shows.py). Every format needs
# a check of its own here, so a new format can't go untested.
#
# Needs blender, ffmpeg and ffprobe. It renders, so it is not one of the
# test_*.sh tests. Run from anywhere:
#   bash tests/sh/exports.sh [project...]     # all projects by default

# shellcheck source=tests/sh/lib.sh
. "$(dirname "$0")/lib.sh"

WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
cp -r "$ROOT/project.sh" "$ROOT/scripts" "$WORK/"
cd "$WORK" || exit 1
for tool in blender ffmpeg ffprobe; do
    command -v "$tool" > /dev/null || { echo "$tool is required but was not found" >&2; exit 1; }
done

mapfile -t known < <(formats)

# only a folder holding <name>.py is a project
projects=("$@")
if [ "${#projects[@]}" -eq 0 ]; then
    for dir in scripts/*/; do
        project=$(basename "$dir")
        [ -f "$dir/${project##*-}.py" ] && projects+=("$project")
    done
fi
[ "${#projects[@]}" -gt 0 ] || { echo "no projects" >&2; exit 1; }

# picture <file> <width>x<height>: the first frame decodes, at that size
picture() {

    [ "$(ffprobe -v error -select_streams v:0 -show_entries frame=width,height \
        -read_intervals '%+#1' -of csv=p=0:s=x "$1" | head -n 1 | sed 's/x*$//')" = "$2" ]

}

# codec <file>: how the picture is stored, as ffprobe names it
codec() {

    ffprobe -v error -select_streams v:0 -show_entries stream=codec_name \
        -of csv=p=0 "$1" | head -n 1 | tr -d ,

}

# codec_of <format>: how it should be
codec_of() {

    case "$1" in
        png100) echo png ;;
        jpg) echo mjpeg ;;
        tif) echo tiff ;;
        tga) echo targa ;;
        jp2) echo jpeg2000 ;;
        rgb) echo sgi ;;
        avif) echo av1 ;;
        *) echo "$1" ;;
    esac

}

# frames <file>: how many frames a video or GIF decodes to
frames() {

    ffprobe -v error -count_frames -select_streams v:0 \
        -show_entries stream=nb_read_frames -of csv=p=0 "$1" | head -n 1 | tr -d ,

}

# starts <file> <text>
starts() {

    [ "$(head -c "${#2}" "$1" | tr -d '\0')" = "$2" ]

}

# blend files are plain or zstd-compressed (28 b5 2f fd)
is_blend() {

    starts "$1" BLENDER || [ "$(head -c 4 "$1" | od -An -tx1 | tr -d ' ')" = 28b52ffd ]

}

# a glTF is JSON whose .bin exists; both show their scene in any viewer
is_gltf() {

    [ -s "${1%.gltf}.bin" ] && python3 "$ROOT/tests/py/gltf_shows.py" "$1"

}

is_obj() {

    grep -q '^v ' "$1" && grep -q '^f ' "$1" && [ -s "${1%.obj}.mtl" ]

}

# a binary STL is an 80 byte header, a count and 50 bytes a triangle
is_stl() {

    local count
    count=$(od -An -tu4 -j 80 -N 4 "$1" | tr -d ' ')
    [ "$count" -gt 0 ] && [ "$(stat -c %s "$1")" -eq $((84 + 50 * count)) ]

}

# valid <format> <file>
valid() {

    case "$1" in
        # ffprobe knows no Cineon; its magic number is 80 2a 5f d7
        cin) [ "$(head -c 4 "$2" | od -An -tx1 | tr -d ' ')" = 802a5fd7 ] ;;
        png | png100 | jpg | webp | avif | bmp | tif | tga | jp2 | exr | hdr | dpx | rgb)
            picture "$2" 192x108 && [ "$(codec "$2")" = "$(codec_of "$1")" ] ;;
        gif) picture "$2" 64x36 && [ "$(frames "$2")" -gt 1 ] ;;
        dv) picture "$2" 720x576 && [ "$(frames "$2")" -gt 1 ] ;;
        mp4 | mkv | webm | mov | avi | ogv | flv | mpg | vob)
            picture "$2" 192x108 && [ "$(frames "$2")" -gt 1 ] ;;
        glb) starts "$2" glTF && python3 "$ROOT/tests/py/gltf_shows.py" "$2" ;;
        gltf) is_gltf "$2" ;;
        fbx) starts "$2" "Kaydara FBX Binary" && grep -aq AnimationCurve "$2" ;;
        obj) is_obj "$2" ;;
        ply) starts "$2" ply ;;
        stl) is_stl "$2" ;;
        blend) is_blend "$2" ;;
        *) echo "no check for $1 in tests/sh/exports.sh" >&2; return 1 ;;
    esac

}

for project in "${projects[@]}"; do
    for format in "${known[@]}" blend; do
        case "$format" in
            blend) file="blend/$project.blend" ;;
            png100) file="build/${project}100.png" ;;
            *) file="build/$project.$format" ;;
        esac
        if ! PATH="$ROOT/tests/draft:$PATH" ./project.sh "$project" "$format" > export.log 2>&1; then
            fail "$project $format: project.sh failed"
            tail -n 20 export.log >&2
        elif [ ! -s "$file" ]; then
            fail "$project $format: $file is missing or empty"
            tail -n 20 export.log >&2
        else
            check "$project $format -> $file ($(stat -c %s "$file") bytes)" valid "$format" "$file"
        fi
    done
done

finish
