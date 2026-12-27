#!/usr/bin/env bash
# Build models at the same time: tools/blender/build.sh houses.py farmhouse cabin ... (six at once at most)
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.2/blender.exe}"; D="$(dirname "$0")"; S="$1"; shift
printf '%s\n' "$@" | xargs -P 6 -I{} "$B" -b --factory-startup -P "$D/$S" -- {} 2>&1 | tee "$D/.built" | grep -vE "^Blender|quit|^\s*$"
# Two surfaces in the same place flicker: one of them is pushed 4 mm back.
L="$(sed -n 's/^PACK \([^ ]*\) .*/\1/p' "$D/.built" | sed "s/\$/${FF_SUMMER:+_s}/")"; rm -f "$D/.built"
# Surfaces that look the wrong way (closed bodies turned inside out) are turned first.
# Without a name the two would go over every model there is.
if [ -n "$L" ]; then "$B" -b --factory-startup -P "$D/faces.py" -- $L 2>&1 | grep -E "^FACES|Error"; python "$D/apart.py" $L; else echo "Nothing was built: is the name right?"; exit 1; fi
