#!/bin/bash
set -euo pipefail
export MAGICK_THREAD_LIMIT=1
T=$(mktemp -d);trap 'find "$T" -maxdepth 1 -type f -delete; rmdir "$T"' EXIT
: "${FONT_ROOT:=/usr/share/fonts/truetype/artifacts}"
b="${CAPTION_FONT_BOLD:-$FONT_ROOT/dm-sans/DMSans_700Bold.ttf}"
f="${CAPTION_FONT:-$FONT_ROOT/dm-sans/DMSans_400Regular.ttf}"
h="${TITLE_FONT:-$FONT_ROOT/playfair-display/PlayfairDisplay_400Regular.ttf}"
p='#f8f6ef';ink='#1b352e'
board(){
 local title="$1" sub="$2" width="$3" n="$4" i=0 f0 cap
 shift 4
 local pics=()
 for t in "$@";do
  f0="${t%%:*}";cap="${t#*:}";i=$((i+1));pics+=("$T/img-$i.jpg")
  magick "Proof/$f0.png" -resize "${width}x" -background "$p" -gravity south -splice 0x54 -gravity southwest -font "$b" -fill "$ink" -pointsize 21 -annotate +3+17 "$cap" -quality 96 "${pics[-1]}"
 done
 magick montage "${pics[@]}" -background "$p" -tile "${n}x" -geometry +7+5 "$T/grid.jpg"
 magick "$T/grid.jpg" -background "$p" -gravity north -splice 0x144 -gravity south -splice 0x15 -bordercolor "$p" -border 24x0 -gravity northwest -font "$h" -fill "$ink" -pointsize 51 -annotate +28+14 "Yoshino  /  $title" -font "$f" -fill '#4c6558' -pointsize 21 -annotate +28+107 "$sub" -strip -sampling-factor 4:4:4 -quality 95 "Proof/${title// /-}.jpg"
}
board 'One life two springs' 'The same rooted canopy from planted graft to fall, winter and a fresh spring.' 405 3 \
 'whole/wall-0001:A planted shoot' 'whole/wall-1455:The grown green crown' 'whole/wall-1522:Leaves leave their own branches' \
 'whole/wall-1567:The bare tree' 'whole/wall-1623:Flowers above the older leaves' 'whole/wall-1702:Green returns overhead'
board 'After the fall' 'Previous left; current right. The same native garden camera at each date.' 480 2 \
 'old-wall/wall-1549:Autumn on the lawn · previous' 'whole/wall-1549:Same landed leaves · current' \
 'old-wall/wall-1567:Winter · previous' 'whole/wall-1567:Winter · current' \
 'old-wall/wall-1623:Spring · previous' 'whole/wall-1623:Spring · current'
board 'At the grass line' 'Older grass, original leaf seats, and the same low lens as the floor ages.' 505 2 \
 'old-floor/ground-1567:Winter · previous' 'floor/ground-1567:Winter · current' \
 'old-floor/ground-1623:Spring · previous' 'floor/ground-1623:Spring · current' \
 'old-detail/litter-1623:Close spring floor · previous' 'detail/litter-1623:Close spring floor · current'
board 'Through the phone' 'The same Blender profile framing. The established late autumn no longer vanishes at winter.' 315 3 \
 'phone/phone-0001:Small planted Yoshino' 'phone/phone-1456:The established canopy' 'phone/phone-1522:Gold at the crown' \
 'phone/phone-1567:Winter grass with last year’s leaves' 'phone/phone-1623:Flowers and the old floor' 'phone/phone-1702:Renewed summer'
