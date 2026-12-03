#!/bin/bash

FORMATS=(
    avi avif bmp cin dpx dv exr fbx flv gif glb gltf hdr jp2 jpg
    mkv mov mp4 mpg obj ogv ply png png100 rgb stl tga tif vob webm webp
)

# no preview: 3D files and the scene are not rendered, DV has one picture size
# only and MPEG-1 no frame rate that low
NO_PREVIEW=(blend dv fbx glb gltf mpg obj ply stl)

# PREVIEW=1: half resolution and every fourth frame (see scripts/common.py)
case "$PREVIEW" in
    "" | 0) PREVIEW="" ;;
    *) PREVIEW=1 ;;
esac
export PREVIEW

status=0

require() {

    local bin
    if bin=$(command -v "$1"); then
        echo "$1 found at: $bin"
    else
        echo "$1 is required but was not found" >&2
        exit 1
    fi

}

projects() {

    find scripts -mindepth 1 -maxdepth 1 -type d ! -name __pycache__ -printf '%f\n' | sort

}

output() {

    case "$2" in
        blend) echo "blend/$1.blend" ;;
        png100) echo "build/${1}100.png" ;;
        *) echo "build/$1.$2" ;;
    esac

}

has_preview() {

    local format
    for format in "${NO_PREVIEW[@]}"; do
        [ "$1" = "$format" ] && return 1
    done
    return 0

}

preview() {

    local file
    file=$(output "$1" "$2")
    echo "build/preview/${file#build/}"

}

run() {

    local script file
    script="export$2"
    [ "$2" = "blend" ] && script="saveblend"
    file=$(output "$1" "$2")

    # previews are for a scene in the making, so they are always made again
    if [ -n "$PREVIEW" ]; then
        has_preview "$2" || { echo "Skipping $file ($2 has no preview)"; return; }
    elif [ -e "$file" ]; then
        echo "Skipping $file (already exists)"
        return
    fi

    blender -b --python-exit-code 1 -P "scripts/$script.py" -- "$1" || {
        echo "FAILED: $script for $1" >&2
        status=1
    }

}

remove() {

    local file files=()
    has_preview "$2" && files+=("$(preview "$1" "$2")")
    if [ -z "$PREVIEW" ]; then
        files+=("$(output "$1" "$2")")
        case "$2" in
            gltf) files+=("build/$1.bin") ;;
            obj) files+=("build/$1.mtl") ;;
        esac
    fi

    for file in "${files[@]}"; do
        if [ -e "$file" ]; then
            rm -f "$file"
            echo "Removed $file"
        fi
    done

}

process() {

    local format formats=("$2")
    [ "$2" = "all" ] && formats=("${FORMATS[@]}" blend)

    for format in "${formats[@]}"; do
        case "$3" in
            run) run "$1" "$format" ;;
            remove) remove "$1" "$format" ;;
        esac
    done

}

clean() {

    find . -type d -name __pycache__ -prune -exec rm -rf {} +
    rm -rf build blend .cache .config .ruff_cache

}

taken() {

    # needs python3; without it every name passes
    command -v python3 > /dev/null || return 1
    python3 -I scripts/name_taken.py "$1"

}

new() {

    # the part of the folder name after its last hyphen is the module and the
    # function, so it must be a Python name that no other module has
    local LC_ALL=C dir="scripts/$1" folder=$1 name
    name=${folder##*-}

    if ! [[ "$folder" =~ ^[A-Za-z0-9][A-Za-z0-9_-]*$ && "$name" =~ ^[A-Za-z][A-Za-z0-9_]*$ ]]; then
        echo "Bad project name: $1 (use letters, digits, _ and -, and a Python name after the last -)" >&2
        exit 1
    fi

    case "$1" in
        all|clean|new)
            echo "Bad project name: $1 is a command" >&2
            exit 1
            ;;
    esac

    # the names the template uses itself
    case "$name" in
        add_*|animate|bpy|clear_scene|setup_scene|FPS|FRAMES)
            echo "Bad project name: the template uses $name" >&2
            exit 1
            ;;
    esac

    if taken "$name"; then
        echo "Bad project name: $name is a Python keyword or another module" >&2
        exit 1
    fi

    if [ -e "$dir" ]; then
        echo "$dir already exists" >&2
        exit 1
    fi

    mkdir "$dir" || exit 1

    # the template is a module, scripts/template.py, whose function takes the
    # project's name
    sed "s/^def template():\$/def $name():/" scripts/template.py > "$dir/$name.py" || exit 1

    echo "Created $dir/$name.py"
    echo "Build it with: $0 $1 png"

}

usage() {

    local IFS="|"
    echo "You should use: $0 clean" >&2
    echo "            or: $0 new <project>" >&2
    echo "            or: $0 {all|<project>} {all|blend|${FORMATS[*]}}" >&2
    echo "            or: $0 {all|<project>} clean" >&2
    echo "            or: $0 {all|<project>} {blend|${FORMATS[*]}} clean" >&2
    echo "PREVIEW=1 $0 ... renders at half resolution and every fourth frame" >&2
    echo "Projects: $(projects | head | paste -sd'\n' )" >&2
    exit 1

}

valid_format() {

    local format
    [ "$1" = "all" ] || [ "$1" = "blend" ] && return 0
    for format in "${FORMATS[@]}"; do
        [ "$1" = "$format" ] && return 0
    done
    return 1

}

[ "$1" = "clean" ] && [ $# -eq 1 ] && { clean; exit; }
[ "$1" = "new" ] && [ $# -eq 2 ] && { new "$2"; exit; }

if [ $# -eq 2 ] && [ "$2" = "clean" ]; then
    format="all"
    action="remove"
elif [ $# -eq 3 ] && [ "$3" = "clean" ]; then
    format="$2"
    action="remove"
elif [ $# -eq 2 ]; then
    format="$2"
    action="run"
else
    usage
fi

valid_format "$format" || usage

if [ "$1" = "all" ]; then
    mapfile -t targets < <(projects)
elif [ -d "scripts/$1" ]; then
    targets=("$1")
else
    usage
fi

if [ "$action" = "run" ]; then
    require blender
    require ffmpeg
fi

for project in "${targets[@]}"; do
    process "$project" "$format" "$action"
done

exit "$status"
