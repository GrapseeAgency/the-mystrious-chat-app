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
read -r lifting freed out < <(python3 - <<'PY'
import json,runpy
L=runpy.run_path('Source/shots.py');p=L['read']()['pivot_frames']
print(*(L['frame_tag'](p[i])for i in (2,4,6)))
PY
)
sheet The-Release "Yoshino    /    After the leaf" "The third leaf of one shoot. Slow motion reveals where the stalk lifts from its own bark." 2 566 \
 'Studio/stalk-1456:Summer' 'Studio/stalk-1508:Autumn colour' \
 'Studio/stalk-1528:Last contact' "Studio/stalk-$lifting:Beginning to lift" \
 "Studio/stalk-$freed:Leaving the bark" "Studio/stalk-$out:Clear of the twig" \
 'Studio/stalk-1533:Exposed cork' 'Studio/stalk-1567:Winter'
sheet Difference "Yoshino    /    One leaf, two studies" "Winter Wood at left. After the Leaf at right. Same tree, frame, lens and light." 2 557 \
 'Before/stalk-1456:Before    /    petiole' 'Studio/stalk-1456:Grooved stalk' \
 'Before/honey-1456:Before    /    glands' 'Studio/honey-1456:Paired glands' \
 'Before/stalk-1528:Before    /    attachment' 'Studio/stalk-1528:Stalk meets bark' \
 'Before/trace-1567:Before    /    trace' 'Studio/trace-1567:Where the stalk met wood'
sheet Under-the-Leaf "Yoshino    /    A closer look" "Two sides of the same leaf in summer and autumn. The midrib continues into its stalk." 2 564 \
 'Studio/honey-1456:Glands    /    summer' 'Studio/honey-1522:Glands    /    autumn' \
 'Studio/fibre-1456:Lower vein    /    summer' 'Studio/fibre-1522:Lower vein    /    autumn'
sheet A-Trace "Yoshino    /    A mark in the bark" "One socket. The new scar remains on last year’s twig as the tree flowers again." 2 564 \
 'Studio/trace-1528:Attached' 'Studio/trace-1533:Newly exposed' \
 'Studio/trace-1567:Winter' 'Studio/trace-1623:Next spring'
sheet Landing "Yoshino    /    At ground level" "As the leaf settles, the same twig retains a record of its attachment." 2 560 \
 'Studio/rest-1541:Over the grass' 'Studio/rest-1542:At rest'
sheet One-Tree "Yoshino    /    One growing trunk" "From the first spring to a mature tree. The garden camera follows its growth." 2 500 \
 'Studio/wall-0022:First leaves' 'Studio/wall-0442:Early forks' 'Studio/wall-1072:Spreading' 'Studio/wall-1382:Flower' 'Studio/wall-1522:Autumn' 'Studio/wall-1702:Summer'
sheet Portrait "Yoshino    /    The profile" "Native Blender layout at 390 × 844. The existing grass and profile geometry are unchanged." 4 323 \
 'Portrait/profile-0489:Young tree' 'Portrait/profile-1382:Full flower' 'Portrait/profile-1528:Autumn' 'Portrait/profile-1702:Summer'
sheet One-Branch "Yoshino    /    Two summers" "One branch across two seasons of growth, with petal and leaf fall between." 2 492 \
 'Studio/tip-1327:Buds opening' 'Studio/tip-1391:First bloom' 'Studio/tip-1403:Petal fall' 'Studio/tip-1456:Summer' 'Studio/tip-1522:Turning gold' 'Studio/tip-1567:Wood in winter' 'Studio/tip-1623:Flowers return' 'Studio/tip-1702:The next summer'
