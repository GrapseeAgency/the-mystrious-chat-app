#!/usr/bin/env bash
set -euo pipefail
# Per-frame PNGs rendered by Blender, no optical flow or image interpolation.
ffmpeg -loglevel error -y -framerate 12 -i "$1/maple-%03d.png" -frames:v "${3:-112}" -an -c:v libx264 -threads 2 -preset slow -crf 15 -pix_fmt yuv420p -movflags +faststart "$2"
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,nb_frames,duration,avg_frame_rate -of json "$2"





