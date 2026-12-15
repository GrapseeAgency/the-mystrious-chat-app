#!/bin/bash
# Review plates use original pixels. Captions are outside the frames.
set -euo pipefail
: "${FONT_ROOT:=/usr/share/fonts/truetype/artifacts}"
bold="${CAPTION_FONT_BOLD:-$FONT_ROOT/dm-sans/DMSans_700Bold.ttf}"
body="${CAPTION_FONT:-$FONT_ROOT/dm-sans/DMSans_400Regular.ttf}"
head="${TITLE_FONT:-$FONT_ROOT/playfair-display/PlayfairDisplay_400Regular.ttf}"
export MAGICK_THREAD_LIMIT=1
temp=$(mktemp -d); trap 'find "$temp" -maxdepth 1 -type f -delete; rmdir "$temp"' EXIT
paper='#f8f6ef'; text='#1b352e'; muted='#4c6558'
sheet(){
 local name="$1" subtitle="$2" width="$3" columns="$4" i=0
 shift 4
 local jpg=() f caption
 for item in "$@";do
  f="${item%%:*}";caption="${item#*:}"
  i=$((i+1)); jpg+=("$temp/$name-$i.jpg")
  magick "Proof/$f.png" -resize "${width}x" -background "$paper" -gravity south -splice 0x59 -gravity southwest -font "$bold" -fill "$text" -pointsize 23 -annotate +4+19 "$caption" -quality 98 "${jpg[-1]}"
 done
 magick montage "${jpg[@]}" -tile "${columns}x" -geometry +7+4 -background "$paper" "$temp/grid.jpg"
 magick "$temp/grid.jpg" -background "$paper" -gravity north -splice 0x151 -gravity south -splice 0x18 -bordercolor "$paper" -border 24x0 -gravity northwest -font "$head" -fill "$text" -pointsize 54 -annotate +31+20 "Yoshino    /    $name" -font "$body" -fill "$muted" -pointsize 21 -annotate +34+112 "$subtitle" -strip -sampling-factor 4:4:4 -quality 95 "Proof/${name// /-}.jpg"
}
sheet 'Copper to grey' 'One patch of bark in the same growing trunk. Left: the parent scene. Right: cork lines.' 560 2 \
 'Before/bole-0001:Sapling, previous' 'Studio/bole-0001:Sapling, current' \
 'Before/bole-0547:Young bark, previous' 'Studio/bole-0547:Young bark, current' \
 'Before/bole-1327:Older bark, previous' 'Studio/bole-1327:Older bark, current' \
 'Before/bole-1567:Winter, previous' 'Studio/bole-1567:Winter, current'
sheet 'Root and scaffold' 'The existing root flare and first permanent fork. New variation stays on the same old wood.' 560 2 \
 'Before/heel-1567:Root flare, previous' 'Studio/heel-1567:Root flare, current' \
 'Before/junction-1382:Branch collar, previous' 'Studio/junction-1382:Branch collar, current'
sheet 'One tree' 'Thickening from below, gaining a crown, then flowering again on the same branches.' 498 3 \
 'Studio/wall-0022:First leaves' 'Studio/wall-0442:Young branches' 'Studio/wall-0757:Crown' \
 'Studio/wall-1382:Flower' 'Studio/wall-1456:Dark summer leaves' 'Studio/wall-1522:Gold and falling' \
 'Studio/wall-1567:Resting wood' 'Studio/wall-1623:Returning flowers' 'Studio/wall-1702:New summer'
sheet 'Portrait' 'The existing 390 × 844 phone composition, rendered in Blender. The frame is not app UI proof.' 314 3 \
 'Portrait/profile-0127:Young leaves' 'Portrait/profile-0547:First crown' 'Portrait/profile-1382:Full spring' \
 'Portrait/profile-1522:Gold and falling' 'Portrait/profile-1567:Bare winter' 'Portrait/profile-1702:New summer'
sheet 'Carried through winter' 'The mature tip remains while flowers, leaves and their stalks change.' 552 2 \
 'Studio/tip-1391:Flowering' 'Studio/face-1393.35:Fresh petal' \
 'Studio/face-1397.5:Petals leaving' 'Studio/tip-1456:Full leaf' \
 'Studio/tip-1522:Changing colour' 'Studio/tip-1567:Now dormant' \
 'Studio/tip-1623:Return of flower'
