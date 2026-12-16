#!/bin/bash
set -euo pipefail
export MAGICK_THREAD_LIMIT=1
T=$(mktemp -d);trap 'find "$T" -maxdepth 1 -type f -delete; rmdir "$T"' EXIT
: "${FONT_ROOT:=/usr/share/fonts/truetype/artifacts}"
bold="${CAPTION_FONT_BOLD:-$FONT_ROOT/dm-sans/DMSans_700Bold.ttf}"
body="${CAPTION_FONT:-$FONT_ROOT/dm-sans/DMSans_400Regular.ttf}"
head="${TITLE_FONT:-$FONT_ROOT/playfair-display/PlayfairDisplay_400Regular.ttf}"
ink='#1b352e';paper='#f8f6ef';muted='#4c6558'
sheet(){
 local title="$1" subtitle="$2" w="$3" rows="$4" c=0 q label
 shift 4
 local jpg=()
 for i in "$@";do
  q="${i%%:*}";label="${i#*:}";c=$((c+1));jpg+=("$T/$c.jpg")
  magick "Proof/$q.png" -resize "${w}x" -background "$paper" -gravity south -splice 0x53 -gravity southwest -font "$bold" -fill "$ink" -pointsize 20 -annotate +3+18 "$label" -quality 98 "${jpg[-1]}"
 done
 magick montage "${jpg[@]}" -background "$paper" -tile "${rows}x" -geometry +6+4 "$T/grid.jpg"
 magick "$T/grid.jpg" -background "$paper" -gravity north -splice 0x143 -gravity south -splice 0x17 -bordercolor "$paper" -border 22x0 -gravity northwest -font "$head" -fill "$ink" -pointsize 49 -annotate +28+17 "Yoshino  /  $title" -font "$body" -fill "$muted" -pointsize 20 -annotate +31+104 "$subtitle" -strip -sampling-factor 4:4:4 -quality 95 "Proof/${title// /-}.jpg"
}
sheet 'Through the same years' 'One original trunk and crown, before leaf-out and after leaf fall.' 350 3 \
 'whole/wall-0001:The planted graft' 'whole/wall-0203:The first small forks' 'whole/wall-0843:A spreading young crown' \
 'whole/wall-1382:An established spring' 'whole/wall-1455:Summer air' 'whole/wall-1522:Leaves fall from their own seats' \
 'whole/wall-1567:Winter rest' 'whole/wall-1623:Bloom returns' 'whole/wall-1702:The green crown returns'
sheet 'The crown in the air' 'Previous wind at left, rooted weather response at right; each pair shares a garden camera.' 455 2 \
 'before/wall-0843:The young crown · previous' 'whole/wall-0843:The young crown · current' \
 'before/wall-1455:Full leaf · previous' 'whole/wall-1455:Full leaf · current' \
 'before/wall-1583:Resting shoots · previous' 'whole/wall-1583:Resting shoots · current'
sheet 'Close and grounded' 'The original camera views along the same Yoshino, not added branches or new flowers.' 385 3 \
 'detail/shoot-0001:The planted graft seam' 'detail/bud-0113:An early bud' 'detail/stem-0216:Leaf and stalk move with the twig' \
 'detail/near-1397:Developing bloom' 'detail/stalk-1528.46:The original fall separation' 'detail/near-1646:The new blade after winter'
