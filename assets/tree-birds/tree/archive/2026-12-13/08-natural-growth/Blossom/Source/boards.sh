#!/usr/bin/env bash
# Native proof index only. ImageMagick lays out the unchanged direct PNGs with captions;
# nothing is painted into the Blender renders. Use the PNGs for full-resolution inspection.
set -euo pipefail
fonts="${FONT_ROOT:-/usr/share/fonts/truetype/artifacts}"
headfont="${TITLE_FONT:-$fonts/playfair-display/PlayfairDisplay_400Regular.ttf}"
bodyfont="${CAPTION_FONT:-$fonts/dm-sans/DMSans_400Regular.ttf}"
boldfont="${CAPTION_FONT_BOLD:-$fonts/dm-sans/DMSans_700Bold.ttf}"
export MAGICK_THREAD_LIMIT=1
out=Proof
temp=$(mktemp -d)
paper='#f7f6ef';ink='#173b31';twig='#426858'
index_sheet(){
 local name=$1 src=$2 title=$3 subtitle=$4
 shift 4
 local i=0
 local cards=()
 for x in "$@";do
  local f="${x%%:*}" label="${x#*:}" p="$temp/$name-$(printf %02d "$i").png"
  magick "$out/$src-$f.png" -resize 440x528 -gravity south -background "$paper" -splice 0x62 -gravity southwest -font "$boldfont" -fill "$ink" -pointsize 24 -annotate +0+18 "$label" -gravity southeast -fill "$twig" -font "$bodyfont" -pointsize 22 -annotate +0+19 "f $f" "$p"
  cards+=("$p")
  i=$((i+1))
 done
 magick montage "${cards[@]}" -background "$paper" -tile 2x -geometry +9+5 "$temp/$name.png"
 magick "$temp/$name.png" -background "$paper" -gravity north -splice 0x150 -gravity south -splice 0x18 -gravity center -background "$paper" -bordercolor "$paper" -border 22x0 -gravity northwest -fill "$ink" -font "$headfont" -pointsize 59 -annotate +29+15 "$title" -fill "$twig" -font "$bodyfont" -pointsize 24 -annotate +31+99 "$subtitle" -strip -sampling-factor 4:4:4 -quality 94 "$out/$name.jpg"
}
if [ "${1:-all}" != scale ];then
 index_sheet First-Branches Leader/follow "Yoshino  /  First branches" "The camera follows one tree as its trunk thickens and new shoots emerge." \
 '001:Two lateral shoots' '015:Leaves unfold' '032:First canopy' '129:Scaffolds emerge' '195:First light bloom' '232:A branching crown' '307:New flower trusses' '440:Full bloom'
 index_sheet Seasons Leader/follow "Yoshino  /  The turning year" "The same mature crown, through summer and back to blossom." \
 '514:Summer foliage' '580:Amber and leaf fall' '625:Winter structure' '681:Blossom returns'
fi
if [ "${1:-all}" != detail ];then
 index_sheet Fixed-Scale Scale/wide "Yoshino  /  One fixed camera" "Same lens and framing throughout. The sapling starts small on purpose." \
 '001:First shoots' '032:Young stem' '109:Second flush' '129:First upper forks' '149:Woody framework' '232:Crown widening' '307:Flowering canopy' '440:Mature specimen'
fi
