#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 2 ]]; then
    printf 'Usage: %s <blender-frame-directory> <export-directory>\n' "$0" >&2
    exit 2
fi
plates=$1
out=$2
mkdir -p "$out"
encode() {
    local cue=$1 start=$2 count=$3 plays=$4
    local master="$out/$cue.webm"
    ffmpeg -nostdin -y -hide_banner -loglevel error -threads 1 -filter_threads 1 \
        -framerate 24 -start_number "$start" -i "$plates/cinder-%04d.png" -frames:v "$count" \
        -c:v libvpx-vp9 -threads 1 -pix_fmt yuva420p -b:v 0 -lossless 1 -auto-alt-ref 0 -an "$master"
    # Explicitly use the alpha-aware libvpx decoder, not the default VP9 decoder
    # that can ignore the WebM alpha data. This master feeds both app exports.
    ffmpeg -nostdin -y -hide_banner -loglevel error -threads 1 -filter_threads 1 \
        -c:v libvpx-vp9 -i "$master" -vf format=rgba -c:v apng -threads 1 -plays "$plays" "$out/$cue.apng"
    ffmpeg -nostdin -y -hide_banner -loglevel error -threads 1 -filter_threads 1 \
        -c:v libvpx-vp9 -i "$master" -c:v libwebp_anim -threads 1 -pix_fmt yuva420p \
        -lossless 1 -compression_level 5 -loop "$plays" "$out/$cue.webp"
}
encode cinder-impact 1 20 1
encode cinder-afterglow 21 30 0
cp "$plates/cinder-0030.png" "$out/cinder-poster.png"
