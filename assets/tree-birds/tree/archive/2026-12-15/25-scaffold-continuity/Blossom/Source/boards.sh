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
sheet 'Branch shoulder' 'The same wood on the same trunk. Left is the earlier model; right is the shaped shoulder.' 552 2 \
 'Before/S01-0537:Young fork, previous' 'Studio/S01-0537:Young fork, current' \
 'Before/S01-1327:Older seat, previous' 'Studio/S01-1327:Older seat, current' \
 'Before/S01-1567:Winter, previous' 'Studio/S01-1567:Winter, current' \
 'Before/S03-1567:Another fork, previous' 'Studio/S03-1567:Another fork, current'
sheet 'Around the fork' 'Matched from different sides of the moving wood. The original tip and bark charts stay attached.' 552 2 \
 'Before/S01-side-1567:Across the fork, previous' 'Studio/S01-side-1567:Across the fork, current' \
 'Before/S01-rear-1567:Far side, previous' 'Studio/S01-rear-1567:Far side, current' \
 'Before/S07-1567:Higher scaffold, previous' 'Studio/S07-1567:Higher scaffold, current'
sheet 'One crown' 'The root and trunk still support the same tree through all the seasons.' 498 3 \
 'Studio/wall-0022:First leaves' 'Studio/wall-0442:Young branches' 'Studio/wall-1072:Older scaffolds' \
 'Studio/wall-1382:Flower' 'Studio/wall-1456:Summer leaves' 'Studio/wall-1522:Gold' \
 'Studio/wall-1567:Winter rest' 'Studio/wall-1623:Flowers return' 'Studio/wall-1702:Summer again'
sheet 'Portrait' 'The inherited 390 × 844 native Blender mockup, not live app or device evidence.' 314 3 \
 'Portrait/phone-0127:Young leaves' 'Portrait/phone-0547:An early crown' 'Portrait/phone-1382:Full mature bloom' \
 'Portrait/phone-1522:Gold and falling' 'Portrait/phone-1567:Winter rest' 'Portrait/phone-1702:New summer'
sheet 'Bloom and foliage' 'The nursery bud, older flowers and petioles are the previously authored originals.' 549 2 \
 'Studio/swell-0203:An opening shoot' 'Studio/swell-0234:The base widens' \
 'Studio/tip-1391:Flowers open' 'Studio/face-1397.5:Petals depart' \
 'Studio/tip-1456:Summer leaves' 'Studio/tip-1522:Autumn colour' \
 'Studio/tip-1567:Rest' 'Studio/tip-1623:The next bloom'
