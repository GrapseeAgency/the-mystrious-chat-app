#!/usr/bin/env bash
# Assemble analytic comparison sheets only. Labels are outside the native frames.
set -eu
old="${1:?supply First Branches directory}"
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
  if [[ "$a" == OLD* ]];then path="$old/Proof/Leader/${a#OLD/}.png";fi
  magick "$path" -resize "${width}x" -gravity south -background "$paper" -splice 0x64 -gravity southwest -font "$bold" -fill "$ink" -pointsize 23 -annotate +0+19 "$label" -gravity southeast -fill "$text" -font "$body" -pointsize 20 -annotate +0+20 "f  $tag" "$p"
  cards+=("$p");i=$((i+1))
 done
 magick montage "${cards[@]}" -tile "${cols}x" -geometry +10+2 -background "$paper" "$tmp/$out.png"
 magick "$tmp/$out.png" -background "$paper" -gravity north -splice 0x146 -gravity south -splice 0x15 -bordercolor "$paper" -border 23x0 -gravity northwest -fill "$ink" -font "$head" -pointsize 57 -annotate +30+16 "$title" -fill "$text" -font "$body" -pointsize 23 -annotate +33+99 "$sub" -strip -sampling-factor 4:4:4 -quality 95 "Proof/$out.jpg"
}
sheet Growing-up "Yoshino    /    Growing up" "The lens follows one trunk from its first two shoots to the flowering crown." 2 452 \
 'Studio/follow-001:First two side shoots' 'Studio/follow-015:A new flush' 'Studio/follow-129:Upper forks' 'Studio/follow-195:First sparse flowers' 'Studio/follow-232:Permanent branches' 'Studio/follow-307:Crown spreading'
sheet Late-Light "Yoshino    /    Late light" "One crown through petal fall, summer, autumn and its next bloom." 2 452 \
 'Studio/follow-440:Full flower' 'Studio/follow-461:Petal drift' 'Studio/follow-514:Summer leaves' 'Studio/follow-580:Gold and leaf fall' 'Studio/follow-625:Winter outline' 'Studio/follow-681:Spring returns'
sheet Detail "Yoshino    /    Under the bough" "The same branch seen up close, from opening cups to the dark summer fruit." 2 548 \
 'Detail/petal-420:Opening cups' 'Detail/petal-440:Open petals' 'Detail/petal-451:Petals turn back' 'Detail/spray-440:A neighboring spray' 'Detail/fruit-481:After petal fall' 'Detail/fruit-514:Small summer cherries'
sheet Portrait "Yoshino    /    The profile" "Blender portrait study, 390 × 844. Original grass strip and profile layout." 3 360 \
 'Portrait/profile-228:Young tree' 'Portrait/profile-440:Spring light' 'Portrait/profile-514:Summer'
sheet Continuation "Yoshino    /    Same tree" "First Branches on the left. Late Light on the right, at matching frames." 2 452 \
 'OLD/follow-015:First Branches' 'Studio/follow-015:Late Light' 'OLD/follow-440:First Branches' 'Studio/follow-440:Late Light' 'OLD/follow-580:First Branches' 'Studio/follow-580:Late Light'
