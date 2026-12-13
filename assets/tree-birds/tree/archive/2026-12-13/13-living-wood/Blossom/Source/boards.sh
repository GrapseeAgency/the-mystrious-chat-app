#!/usr/bin/env bash
# Assemble analytic comparison sheets only. Labels are outside the native frames.
set -eu
: "${FONT_ROOT:=/usr/share/fonts/truetype/artifacts}"
head="${TITLE_FONT:-$FONT_ROOT/playfair-display/PlayfairDisplay_400Regular.ttf}"
body="${CAPTION_FONT:-$FONT_ROOT/dm-sans/DMSans_400Regular.ttf}"
bold="${CAPTION_FONT_BOLD:-$FONT_ROOT/dm-sans/DMSans_700Bold.ttf}"
paper='#f9f5ec';ink='#203e35';text='#466255'
export MAGICK_THREAD_LIMIT=1
tmp=$(mktemp -d)
sheet(){
 local out=$1 title=$2 sub=$3 cols=$4 width=$5 i=0
 shift 5
 local cards=()
 for spec in "$@";do
  local a="${spec%%:*}" label="${spec#*:}"
  local tag="${a##*-}" p="$tmp/$out-$i.png" path="Proof/$a.png"
  magick "$path" -resize "${width}x" -gravity south -background "$paper" -splice 0x64 -gravity southwest -font "$bold" -fill "$ink" -pointsize 23 -annotate +0+19 "$label" -gravity southeast -fill "$text" -font "$body" -pointsize 20 -annotate +0+20 "f  $tag" "$p"
  cards+=("$p");i=$((i+1))
 done
 magick montage "${cards[@]}" -tile "${cols}x" -geometry +10+2 -background "$paper" "$tmp/$out.png"
 magick "$tmp/$out.png" -background "$paper" -gravity north -splice 0x146 -gravity south -splice 0x15 -bordercolor "$paper" -border 23x0 -gravity northwest -fill "$ink" -font "$head" -pointsize 57 -annotate +30+16 "$title" -fill "$text" -font "$body" -pointsize 23 -annotate +33+99 "$sub" -strip -sampling-factor 4:4:4 -quality 95 "Proof/$out.jpg"
}
sheet Bark-and-Wood "Yoshino    /    Where a branch grew" "Watch the low shoot leave, then follow the lip of new wood toward the centre." 2 545 \
 'Studio/lower-0480:Low branch' 'Studio/lower-0488:Before the cut' 'Studio/lower-0494:Exposed wood' 'Studio/lower-0523:First growth' 'Studio/lower-0540:Edges drawing in' 'Studio/lower-0565:A narrow seam' 'Studio/lower-0642:The ridge settles' 'Studio/lower-0836:Older bark'
sheet Difference "Yoshino    /    The same stem" "A Single Leaf on the left. Bark and Wood on the right. Identical lenses and lighting." 2 538 \
 'Before/lower-0494:Before' 'Studio/lower-0494:Fresh cut' 'Before/lower-0642:Before' 'Studio/lower-0642:New wood' 'Before/lower-0836:Before' 'Studio/lower-0836:The old junction' 'Before/larger-0970:Before' 'Studio/larger-0970:A larger opening'
sheet Larger "Yoshino    /    The higher branch" "The edges of this larger opening need several growing seasons to meet." 2 510 \
 'Studio/larger-0904:Before release' 'Studio/larger-0914:Fresh wood' 'Studio/larger-0970:First season' 'Studio/larger-1084:Second season' 'Studio/larger-1189:Third season' 'Studio/larger-1382:At full bloom'
sheet First "Yoshino    /    A young stem" "One of the first two shoots leaves a mark just above the roots." 3 411 \
 'Studio/first-0084:Second low cut' 'Studio/first-0121:Wood begins to roll' 'Studio/first-0238:Another summer'
sheet One-Tree "Yoshino    /    One growing trunk" "Diameter just above the roots, from the first spring to the second adult summer." 2 505 \
 'Studio/wall-0022:First leaves    ·    14.6 mm' 'Studio/wall-0442:Early forks    ·    64.4 mm' 'Studio/wall-1072:Spreading    ·    281.3 mm' 'Studio/wall-1382:Flower    ·    370.5 mm' 'Studio/wall-1522:Leaf fall' 'Studio/wall-1702:Summer    ·    395.9 mm'
sheet Portrait "Yoshino    /    The profile" "Native Blender layout at 390 × 844, with the existing verge and profile composition." 3 360 \
 'Portrait/profile-0489:Young tree' 'Portrait/profile-1382:Full flower' 'Portrait/profile-1702:Summer'
