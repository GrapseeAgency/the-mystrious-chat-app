#!/bin/bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VIPS_CONCURRENCY=1
MOTION=${1:-../work/movie}
node source/profile.cjs
node source/plates.cjs
node source/beneath.cjs
cp "$MOTION"/shots.json shots.json
node source/film.cjs "$MOTION"
ffmpeg -nostdin -v error -framerate 12 -i "$MOTION"/labelled/%03d.png -c:v libx264 -threads 2 -crf 15 -pix_fmt yuv420p -movflags +faststart Magnolia-Unfurl.mp4
python3 source/evidence.py
python3 source/playback.py "$MOTION"



