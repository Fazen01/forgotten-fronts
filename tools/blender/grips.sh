#!/usr/bin/env bash
# Solve the hand holds of weapons, two at a time: tools/blender/grips.sh "suomi hold+fore mag+hold" "l35 hold+fore" ...
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.2/blender.exe}"; D="$(dirname "$0")"
printf '%s\0' "$@" | xargs -0 -P "${JOBS:-2}" -I{} bash -c '"$0" -b --factory-startup -P "$1/grips.py" -- $2 2>&1 | grep -E "Error|error|line [0-9]+, in|miss|off by|  hold" | sed "s/^/${2%% *}: /"' "$B" "$D" {}
