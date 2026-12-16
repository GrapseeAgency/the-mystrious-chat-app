#!/bin/sh
# Native resources: one width-fitted pair of edge plates per choice.
set -eu
cd "$(dirname "$0")"
out=../../../apps/shared/message-effects
mkdir -p "$out"
x=0
for id in petal moon return; do
    inkscape paper-seasons.svg --export-area="$x:0:$((x+360)):320" --export-background-opacity=0 \
        --export-width=1080 --export-filename="$out/anuxeve-paper-$id.png"
    x=$((x+360))
done
