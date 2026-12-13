#!/usr/bin/env bash
# Run in the folder containing the master and motion-frames directory.
set -eu
frames="${FRAMES:-motion-frames}"
ffmpeg -loglevel error -framerate 16 -pattern_type glob -i "$frames/Wisteria-*.png" -vf format=yuv420p -c:v libx264 -threads 2 -preset medium -crf 14 -movflags +faststart -an -y Kasane-Growth.mp4
python3 source/clip_check.py "$frames"
