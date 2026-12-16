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
sheet 'The new blade' 'Matched on the same nursery shoots. Earlier edition at left; opening lamina at right.' 542 2 \
 'Before/stem-0212:First blade · earlier' 'Studio/stem-0212:First blade · current' \
 'Before/stem-0216:Margins lifting · earlier' 'Studio/stem-0216:Margins lifting · current' \
 'Before/stem-0224:Further open · earlier' 'Studio/stem-0224:Further open · current'
sheet 'The crown fills' 'The same grafted Yoshino builds permanent wood, then grows the next layers of foliage.' 445 3 \
 'Studio/wall-0022:Already in leaf' 'Studio/wall-0217:The narrow young form' 'Studio/wall-0533:First spreading crown' \
 'Studio/wall-0843:An older green-up' 'Studio/wall-0949:The crown getting fuller' 'Studio/wall-1382:Mature bloom before leaves' \
 'Studio/wall-1403:A new leaf flush' 'Studio/wall-1456:Summer leaf form' 'Studio/wall-1522:Autumn gold' \
 'Studio/wall-1567:Bare winter outline' 'Studio/wall-1623:Flowers return' 'Studio/wall-1702:Summer again'
sheet 'An older spring' 'The same mature branch before leaf-out, as the blades open, and in ordinary summer leaf.' 542 2 \
 'Studio/near-1382:Flower first' 'Studio/near-1403:New leaf tips' \
 'Studio/near-1411:Tight early leaves' 'Studio/near-1419:New margins opening' \
 'Studio/near-1431:Leaves settle flatter' 'Studio/near-1456:Full summer form'
sheet 'Portrait' 'Original 390 × 844 Blender view, not a live app screenshot.' 314 3 \
 'Portrait/phone-0104:Young spring' 'Portrait/phone-0843:A broader spring crown' 'Portrait/phone-0949:The upper crown fills' \
 'Portrait/phone-1382:Flower first' 'Portrait/phone-1403:New green following' 'Portrait/phone-1456:Summer leaf' \
 'Portrait/phone-1522:Autumn gold' 'Portrait/phone-1567:Rest' 'Portrait/phone-1646:Renewed leaves'
sheet 'Phone comparison' 'Left: prior. Right: current. Same camera and native dates.' 365 2 \
 'Portrait-Before/phone-0843:Opening canopy · earlier' 'Portrait/phone-0843:Opening canopy · current' \
 'Portrait-Before/phone-0949:Crown deepens · earlier' 'Portrait/phone-0949:Crown deepens · current' \
 'Portrait-Before/phone-1403:After bloom · earlier' 'Portrait/phone-1403:After bloom · current'
