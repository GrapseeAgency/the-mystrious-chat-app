#!/usr/bin/env bash
# Assemble analytic comparison sheets only. Labels are outside the native frames.
set -eu
old="${1:?supply Late Light directory}"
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
  if [[ "$a" == OLD* ]];then path="$old/Proof/Studio/${a#OLD/}.png";fi
  magick "$path" -resize "${width}x" -gravity south -background "$paper" -splice 0x64 -gravity southwest -font "$bold" -fill "$ink" -pointsize 23 -annotate +0+19 "$label" -gravity southeast -fill "$text" -font "$body" -pointsize 20 -annotate +0+20 "f  $tag" "$p"
  cards+=("$p");i=$((i+1))
 done
 magick montage "${cards[@]}" -tile "${cols}x" -geometry +10+2 -background "$paper" "$tmp/$out.png"
 magick "$tmp/$out.png" -background "$paper" -gravity north -splice 0x146 -gravity south -splice 0x15 -bordercolor "$paper" -border 23x0 -gravity northwest -fill "$ink" -font "$head" -pointsize 57 -annotate +30+16 "$title" -fill "$text" -font "$body" -pointsize 23 -annotate +33+99 "$sub" -strip -sampling-factor 4:4:4 -quality 95 "Proof/$out.jpg"
}
sheet Orchard-Years "Yoshino    /    The orchard years" "One growing tree. The same camera eases back as its canopy fills the frame." 2 452 \
 'Studio/wall-0022:First summer' 'Studio/wall-0232:A young leader' 'Studio/wall-0442:Side shoots' 'Studio/wall-0652:New forks' 'Studio/wall-0862:The crown lifts' 'Studio/wall-1072:Long boughs' 'Studio/wall-1282:Summer shade' 'Studio/wall-1382:Full bloom'
sheet First-Boughs "Yoshino    /    First boughs" "Closer through the growing years. The camera follows the leading shoot." 2 452 \
 'Studio/follow-0001:Two small shoots' 'Studio/follow-0015:The first leaves' 'Studio/follow-0319:New twigs' 'Studio/follow-0510:First flowers' 'Studio/follow-0742:Upper forks' 'Studio/follow-0950:Spreading crown'
sheet Return "Yoshino    /    A year in flower" "From a mature blush of pink through winter to the next flush of green." 2 452 \
 'Studio/wall-1382:In flower' 'Studio/wall-1403:Drifting pink' 'Studio/wall-1456:Summer canopy' 'Studio/wall-1522:Leaves turning' 'Studio/wall-1567:Winter boughs' 'Studio/wall-1702:Another summer'
sheet Portrait "Yoshino    /    The profile" "Blender portrait study, 390 × 844. The original verge and layout are intact." 3 360 \
 'Portrait/profile-0742:Young tree' 'Portrait/profile-1382:Spring light' 'Portrait/profile-1702:Next summer'
sheet Continuation "Yoshino    /    Same trunk" "Late Light on the left. Orchard Years on the right, at comparable stages." 2 452 \
 'OLD/follow-129:Late Light' 'Studio/follow-0319:Orchard Years' 'OLD/follow-195:Late Light' 'Studio/follow-0510:Orchard Years' 'OLD/follow-232:Late Light' 'Studio/follow-0742:Orchard Years'

sheet One-Tree "Yoshino    /    One growing tree" "Trunk diameter above the roots. The camera eases back as the tree grows." 2 452 \
 'Studio/wall-0022:Young stem    ·    14.6 mm' 'Studio/wall-0442:First forks    ·    64.4 mm' 'Studio/wall-1072:Outer boughs    ·    281.3 mm' 'Studio/wall-1382:In flower    ·    370.5 mm'
