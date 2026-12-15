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
sheet 'The same graft' 'Matched views before and after. Watch the old graft line and the shoulders beneath it.' 552 2 \
 'Before/heel-0001:Sapling, previous' 'Studio/heel-0001:Sapling, corrected' \
 'Before/heel-0547:Growing roots, previous' 'Studio/heel-0547:Growing roots, corrected' \
 'Before/heel-1327:Older roots, previous' 'Studio/heel-1327:Older roots, corrected' \
 'Before/heel-1567:Winter, previous' 'Studio/heel-1567:Winter, corrected' \
 'Before/heel-1702:Next summer, previous' 'Studio/heel-1702:Next summer, corrected'
sheet 'In the round' 'A fixed root group from three sides. Changes are on the wood, not in the camera.' 558 2 \
 'Before/side-1567:Across, previous' 'Studio/side-1567:Across, corrected' \
 'Before/rear-1567:Far side, previous' 'Studio/rear-1567:Far side, corrected' \
 'Before/bole-1567:Low on the trunk, previous' 'Studio/bole-1567:Low on the trunk, corrected'
sheet 'One crown' 'Above the repaired roots, the same growing shoots keep the same dates and seasonal sequence.' 498 3 \
 'Studio/wall-0022:First leaves' 'Studio/wall-0442:Young branches' 'Studio/wall-0757:Higher forks' \
 'Studio/wall-1382:Flower' 'Studio/wall-1456:Summer leaves' 'Studio/wall-1522:Gold and falling' \
 'Studio/wall-1567:Bare branches' 'Studio/wall-1623:Returning flowers' 'Studio/wall-1702:New summer'
sheet 'Portrait' 'The established 390 × 844 portrait remains a Blender planning view, not live app UI.' 314 3 \
 'Portrait/profile-0127:Sapling' 'Portrait/profile-0547:New crown' 'Portrait/profile-1382:Full spring' \
 'Portrait/profile-1522:Falling leaves' 'Portrait/profile-1567:Winter' 'Portrait/profile-1702:New summer'
sheet 'Flower and leaf' 'Mature wood carries a new bloom after the old leaves and their stalks leave.' 548 2 \
 'Studio/tip-1391:Flowering' 'Studio/face-1393.35:Fresh petals' \
 'Studio/face-1397.5:Leaving the cup' 'Studio/tip-1456:Full leaf' \
 'Studio/tip-1522:Turning gold' 'Studio/tip-1567:Rest' \
 'Studio/tip-1623:Next bloom' 'Studio/junction-1382:One actual older fork'
