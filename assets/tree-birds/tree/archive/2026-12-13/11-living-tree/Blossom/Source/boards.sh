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
sheet One-Shoot "Yoshino    /    One shoot, two summers" "Watch the bud near the middle. The lens follows the same wood through winter." 2 536 \
 'Studio/tip-1327:Resting bud' 'Studio/tip-1391:First green tip' 'Studio/tip-1403:Shoot extends' 'Studio/tip-1456:First leaves' 'Studio/tip-1522:Autumn' 'Studio/tip-1567:Winter wood' 'Studio/tip-1623:Flowers on that wood' 'Studio/tip-1702:Second summer'
sheet Continuation "Yoshino    /    What winter keeps" "Left: Orchard Years. Right: Two Summers. Same branch, camera, date and light." 2 556 \
 'Before/tip-1456:First summer' 'Studio/tip-1456:New leaves' 'Before/tip-1567:Winter' 'Studio/tip-1567:The shoot remains' 'Before/tip-1623:Following spring' 'Studio/tip-1623:New flower cluster' 'Before/tip-1702:Following summer' 'Studio/tip-1702:New lateral spurs'
sheet Two-Summers "Yoshino    /    What the bud becomes" "Orchard Years at left. Two Summers at right. Look for the fork in the middle." 2 560 \
 'Before/fork-1567:Winter' 'Studio/fork-1567:One new shoot' 'Before/fork-1623:Next spring' 'Studio/fork-1623:Flowers on that shoot'
sheet Fork "Yoshino    /    At the fork" "Close to the branch, a flower cluster opens near last summer’s first node." 2 540 \
 'Studio/fork-1382:First spring' 'Studio/fork-1567:Winter buds' 'Studio/fork-1623:Next spring' 'Studio/fork-1650:Leafing out'
sheet Stem "Yoshino    /    Beneath the forks" "Bark remembers the lower shoots. The stem thickens in the two adult summers." 2 536 \
 'Studio/stem-1072:Young trunk' 'Studio/stem-1382:First adult bloom' 'Studio/stem-1567:After one summer' 'Studio/stem-1702:After two summers'
sheet One-Tree "Yoshino    /    The growing tree" "Diameter just above the roots. One trunk, from its first leaves into old wood." 2 460 \
 'Studio/wall-0022:First leaves    ·    14.6 mm' 'Studio/wall-0442:Early forks    ·    64.4 mm' 'Studio/wall-1072:Spreading    ·    281.3 mm' 'Studio/wall-1382:Flower    ·    370.5 mm' 'Studio/wall-1567:Winter    ·    383.7 mm' 'Studio/wall-1702:Summer    ·    395.9 mm'
sheet Seasons "Yoshino    /    Under the same sky" "Two summers, with a bare winter between them. The outer shoots keep growing." 2 472 \
 'Studio/wall-1382:First bloom' 'Studio/wall-1456:Early cherries' 'Studio/wall-1522:Leaves fall' 'Studio/wall-1567:Bare wood' 'Studio/wall-1623:Return to flower' 'Studio/wall-1702:Summer canopy'
sheet Portrait "Yoshino    /    The profile" "Blender portrait study, 390 × 844. The verge and the original framing are intact." 3 360 \
 'Portrait/profile-1382:Spring light' 'Portrait/profile-1456:First summer' 'Portrait/profile-1702:Next summer'
