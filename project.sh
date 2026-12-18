#!/bin/bash

FORMATS=(
    avi avif bmp cin dpx dv exr fbx flv gif glb gltf hdr jp2 jpg
    mkv mov mp4 mpg obj ogv ply png png100 rgb stl tga tif vob webm webp
)

# no preview: 3D files and the scene are not rendered, DV has one picture size
# only and MPEG-1 no frame rate that low
NO_PREVIEW=(blend dv fbx glb gltf mpg obj ply stl)

# PREVIEW=1: half resolution and every fourth frame (see load_project() in
# each project's script)
case "$PREVIEW" in
    "" | 0) PREVIEW="" ;;
    *) PREVIEW=1 ;;
esac
export PREVIEW

status=0

cd "$(dirname "$0")" || exit 1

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

    ## Removes what renders and runs leave behind: build/, blend/, the caches
    ## and settings the tools write, Ruff's cache and Python's bytecode:
    ## ./project.sh clean [-n], -n listing them only; without -n it prints
    ## nothing unless something fails. It works in the repository of this
    ## script whichever directory it runs from, and removes only files git
    ## ignores and does not track, so never a committed file, a script of
    ## scripts/ git ignores or the editor's and Claude's files.
    local dry=""
    case "${1:-}" in
        "") ;;
        -n | --dry-run) dry=1 ;;
        *)
            echo "usage: ./project.sh clean [-n]" >&2
            exit 1
            ;;
    esac

    local root
    root=$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")
    cd "$root" || exit 1
    if [[ "$(git rev-parse --show-toplevel 2> /dev/null)" != "$root" ]]; then
        echo "clean: $root is not the root of a git repository, nothing removed" >&2
        exit 1
    fi

    # whole folders, each only if git ignores it and tracks nothing in it
    local folders=(build blend .cache .config .ruff_cache) folder
    # Python's bytecode, wherever it was written
    while IFS= read -r -d '' folder; do
        folders+=("${folder#./}")
    done < <(find . \( -name .git -o -name node_modules \) -prune -o -type d -name __pycache__ -print0)

    # generated files anywhere else, by name
    local files=() file
    while IFS= read -r -d '' file; do
        case "${file##*/}" in
            *.pyc)
                files+=("$file")
                ;;
        esac
    done < <(git ls-files -z --others --ignored --exclude-standard -- . "${folders[@]/#/:!:}")

    local remove=()
    for folder in "${folders[@]}"; do
        [[ -e "$folder" ]] || continue
        if ! git check-ignore -q "$folder/"; then
            echo "clean: keeping $folder, git does not ignore it" >&2
        elif [[ -n "$(git ls-files -- "$folder")" ]]; then
            echo "clean: keeping $folder, git tracks files in it" >&2
        else
            remove+=("$folder")
        fi
    done
    remove+=("${files[@]}")

    if [[ -n "$dry" ]]; then
        for file in "${remove[@]}"; do
            echo "would remove $file"
        done
        return 0
    fi

    for file in "${remove[@]}"; do
        rm -rf -- "$file"
    done

}

usage() {

    local IFS="|"
    echo "You should use: $0 clean [-n]" >&2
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

[ "$1" = "clean" ] && [ $# -le 2 ] && { clean "${@:2}"; exit; }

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
