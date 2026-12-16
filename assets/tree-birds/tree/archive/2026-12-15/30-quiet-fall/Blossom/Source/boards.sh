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
sheet 'An autumn window' 'The same tree and optics. The previous autumn is at left; the shorter descent is at right.' 505 2 \
 'Before/wall-1514:Early fall · previous' 'Studio/wall-1514:Early fall · current' \
 'Before/wall-1522:Gold at its peak · previous' 'Studio/wall-1522:Gold at its peak · current' \
 'Before/wall-1536:Further thinning · previous' 'Studio/wall-1536:Further thinning · current'
sheet 'In the phone crop' 'The exact phone framing, rendered in Blender.' 350 2 \
 'Phone-Before/phone-1514:Early fall · previous' 'Portrait/phone-1514:Early fall · current' \
 'Phone-Before/phone-1522:Autumn · previous' 'Portrait/phone-1522:Autumn · current' \
 'Phone-Before/phone-1536:Late fall · previous' 'Portrait/phone-1536:Late fall · current'
sheet 'Under the crown' 'Existing Yoshino leaves come to rest across the same grass; the close stalk study remains untouched.' 530 2 \
 'Before/ground-1522:Ground view · previous' 'Studio/ground-1522:Ground view · current' \
 'Before/ground-1536:Later · previous' 'Studio/ground-1536:Later · current' \
 'Before/litter-1538:At grass level · previous' 'Studio/litter-1538:At grass level · current' \
 'Weather/no-settled-leaf-toning:Same pose · fresh tone retained' 'Weather/simulated-maturity:Same pose · older fallen leaves tone down'
sheet 'The same Yoshino' 'One grafted tree through maturity, autumn, winter and another spring.' 425 3 \
 'Studio/wall-0001:The planted shoot' 'Studio/wall-1456:The grown summer crown' 'Studio/wall-1514:Autumn starts' \
 'Studio/wall-1522:A quieter descent' 'Studio/wall-1536:Thinning branches' 'Studio/wall-1545:Late fall' \
 'Studio/wall-1567:Bare crown' 'Studio/wall-1623:Bloom returns' 'Studio/wall-1702:Summer again'
