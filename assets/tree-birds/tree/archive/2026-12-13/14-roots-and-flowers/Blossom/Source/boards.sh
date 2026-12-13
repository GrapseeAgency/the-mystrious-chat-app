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
sheet A-Flower-Opens "Yoshino    /    A flower opens" "One flower on the outer branch, from folded petals to the first signs of wear." 2 545 \
 'Studio/cup-1358:First glimpse' 'Studio/cup-1362:The cup' 'Studio/cup-1366:Petals part' 'Studio/cup-1370:Light reaches the centre' 'Studio/cup-1374:The inner whorl' 'Studio/cup-1378:Edges turn back' 'Studio/cup-1382:Open to the sun' 'Studio/cup-1396:Late bloom'
sheet Difference "Yoshino    /    The same flower" "Bark and Wood at left. A Flower Opens at right. Same lenses, site and light." 2 538 \
 'Before/cup-1366:Before' 'Studio/cup-1366:One head opens first' 'Before/cup-1382:Before' 'Studio/cup-1382:Petal edges' 'Before/side-1382:Before' 'Studio/side-1382:Calyx and sepals' 'Before/heart-1382:Before' 'Studio/heart-1382:Filaments and pollen'
sheet Underneath "Yoshino    /    Under the petals" "The same flower from behind. Watch how the sepals fold away from the cup." 2 533 \
 'Studio/side-1362:The base' 'Studio/side-1370:Sepals parting' 'Studio/side-1378:Outer arch' 'Studio/side-1382:Full opening' 'Studio/side-1390:Turning back' 'Studio/side-1396:Late bloom'
sheet Pollen "Yoshino    /    Inside a blossom" "Another cluster on the same tree. Notice the different angles around the centre." 2 534 \
 'Studio/heart-1366:Inner whorl' 'Studio/heart-1374:First pollen' 'Studio/heart-1382:Anthers in light' 'Studio/heart-1390:The last days'
sheet One-Tree "Yoshino    /    One growing trunk" "Diameter just above the roots, from the first spring to the second adult summer." 2 505 \
 'Studio/wall-0022:First leaves    ·    14.6 mm' 'Studio/wall-0442:Early forks    ·    64.4 mm' 'Studio/wall-1072:Spreading    ·    281.3 mm' 'Studio/wall-1382:Flower    ·    370.5 mm' 'Studio/wall-1522:Leaf fall' 'Studio/wall-1702:Summer    ·    395.9 mm'
sheet Portrait "Yoshino    /    The profile" "Native Blender layout at 390 × 844, with the existing verge and profile composition." 3 360 \
 'Portrait/profile-0489:Young tree' 'Portrait/profile-1382:Full flower' 'Portrait/profile-1702:Summer'

sheet One-Branch "Yoshino    /    Two summers" "One branch from buds through petal fall, winter and the following year." 2 432 \
 'Studio/tip-1327:Resting buds' 'Studio/tip-1391:First 2 mm of growth' 'Studio/tip-1403:Petal fall' 'Studio/tip-1456:Summer    ·    194 mm' 'Studio/tip-1522:Turning gold' 'Studio/tip-1567:Wood in winter' 'Studio/tip-1623:Flowers return' 'Studio/tip-1702:Another 179 mm'
