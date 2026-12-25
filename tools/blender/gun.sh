#!/usr/bin/env bash
# Build weapons at the same time (three at most): tools/blender/gun.sh guns.py [fast|shape] name name ...  fast = no textures, shape = only save the shapes
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.2/blender.exe}"; D="$(dirname "$0")"; S="$1"; shift; F=""; case "$1" in fast|shape) F="$1"; shift;; esac
printf '%s\n' "$@" | xargs -P 3 -I{} "$B" -b --factory-startup -P "$D/$S" -- {} $F 2>&1 | grep -vE "^Blender|quit|^\s*$|Saved:|Fra:|^[0-9:.]+ +(render|bake|cycles|gltf|io)|INFO|Bake|Starting GLTF|Finished|Extracting|Primitives"
[ -z "$F" ] && python "$D/webp.py" "${SET:-guns}" "$@"; true
