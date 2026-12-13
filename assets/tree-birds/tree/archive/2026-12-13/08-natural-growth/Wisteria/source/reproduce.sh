#!/usr/bin/env bash
# Pass the original Noda .blend, optionally the approved Verge .blend. Use an
# empty working directory to produce a new copy, never overwrite a checked file.
# Blender 4.3.2, FFmpeg + ffprobe, Python 3 with numpy, Pillow, reportlab.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
: "${1:?Usage: bash reproduce.sh /path/to/Wisteria-Noda.blend [/path/to/Anuxeve-Verge-Front.blend]}"
source_scene=$(realpath "$1")
if [ -n "${2:-}" ]; then
 export GROUND=$(realpath "$2")
 echo "741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476  $GROUND" | sha256sum -c -
fi
dest="${OUTPUT:-$PWD/Kasane-reproduction}"
if [[ -e "$dest" ]]; then echo 'Choose a new OUTPUT directory first.' >&2; exit 1; fi
mkdir -p "$dest"
cp -r "$here" "$dest/source"
cp "$here/../README.md" "$dest/"
cd "$dest"
export TARGET=$PWD/Wisteria-Kasane.blend
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
t="${THREADS:-2}"
blender -t "$t" -b --disable-autoexec "$source_scene" --python-exit-code 1 -P source/kasane.py
blender -t "$t" -b --disable-autoexec "$TARGET" --python-exit-code 1 -P source/audit.py
blender -t "$t" -b --disable-autoexec "$TARGET" --python-exit-code 1 -P source/gauge.py
end=1092
if [[ -n "${SHORT_PROOF:-}" ]]; then end=810; unset GROUND; fi
bash source/proofs.sh
mkdir -p motion-frames
blender -t "$t" -b --disable-autoexec "$TARGET" --python-exit-code 1 -P source/film.py -- motion-frames 1:527:4
blender -t "$t" -b --disable-autoexec "$TARGET" --python-exit-code 1 -P source/film.py -- motion-frames "531:$end:9"
bash source/encode.sh
python3 source/folio.py
