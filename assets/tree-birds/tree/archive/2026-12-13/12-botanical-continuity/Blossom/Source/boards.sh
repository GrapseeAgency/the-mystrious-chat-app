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
sheet A-Single-Leaf "Yoshino    /    A single leaf" "The third leaf on the new shoot unfurls, turns gold and lets go." 2 536 \
 'Studio/fan-1407:New petiole' 'Studio/fan-1411:The blade opens' 'Studio/fan-1417:Taking light' 'Studio/fan-1456:Summer green' 'Studio/fan-1499:Green turns olive' 'Studio/fan-1518:Edges curling' 'Studio/fan-1525:Before release' 'Studio/grass-1542:Resting in grass'
sheet Difference "Yoshino    /    The leaf up close" "Two Summers on the left. A Single Leaf on the right. Same lenses, same light." 2 560 \
 'Before/fan-1456:Summer before' 'Studio/fan-1456:Paired teeth and veins' 'Before/fan-1518:Autumn before' 'Studio/fan-1518:Drying margins' 'Before/grass-1542:Earlier leaf litter' 'Studio/grass-1542:Resting flat'
sheet Anatomy "Yoshino    /    From bud to blade" "Two leaves grow from the same shoot. The upper one opens later." 2 540 \
 'Studio/fan-1411:Third node' 'Studio/blade-1433:Seventh node' 'Studio/fan-1456:Third node' 'Studio/blade-1456:Seventh node' 'Studio/fan-1518:Third node' 'Studio/blade-1518:Seventh node'
sheet Settling "Yoshino    /    Returning to earth" "After the blade detaches, the camera moves down to the autumn grass." 2 540 \
 'Studio/fan-1525:Before release' 'Studio/fan-1530:In flight' 'Studio/floor-1542:Under the crown' 'Studio/grass-1542:In the grass'
sheet One-Tree "Yoshino    /    The growing tree" "Diameter near the roots. From the first spring to the second adult summer." 2 460 \
 'Studio/wall-0022:First leaves    ·    14.6 mm' 'Studio/wall-0442:Early forks    ·    64.4 mm' 'Studio/wall-1072:Spreading    ·    281.3 mm' 'Studio/wall-1382:Flower    ·    370.5 mm' 'Studio/wall-1567:Winter    ·    383.7 mm' 'Studio/wall-1702:Summer    ·    395.9 mm'
sheet Seasons "Yoshino    /    A year on the bough" "From flowers through green and gold into the resting season." 2 490 \
 'Studio/wall-1382:Spring bloom' 'Studio/wall-1456:Summer leaf' 'Studio/wall-1522:Leaves fall' 'Studio/wall-1567:Winter'
sheet Portrait "Yoshino    /    The profile" "Blender portrait study, 390 × 844. The verge and the original framing are intact." 3 360 \
 'Portrait/profile-1456:Summer' 'Portrait/profile-1522:Autumn' 'Portrait/profile-1702:Next summer'
