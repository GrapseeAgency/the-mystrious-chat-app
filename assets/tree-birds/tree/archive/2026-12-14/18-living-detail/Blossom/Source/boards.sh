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
sheet One-Tree "Yoshino    /    One growing trunk" "From the first spring to a mature tree. The garden camera follows its growth." 2 500 \
 'Studio/wall-0022:First leaves' 'Studio/wall-0442:Early forks' 'Studio/wall-1072:Spreading' 'Studio/wall-1382:Flower' 'Studio/wall-1522:Autumn' 'Studio/wall-1702:Summer'
sheet Portrait "Yoshino    /    The profile" "Native Blender layout at 390 × 844. The existing grass and profile geometry are unchanged." 4 323 \
 'Portrait/profile-0489:Young tree' 'Portrait/profile-1382:Full flower' 'Portrait/profile-1528:Autumn' 'Portrait/profile-1702:Summer'
sheet One-Branch "Yoshino    /    Two summers" "One branch across two seasons of growth, with petal and leaf fall between." 2 492 \
 'Studio/tip-1327:Buds opening' 'Studio/tip-1391:First bloom' 'Studio/tip-1403:Petal fall' 'Studio/tip-1456:Summer' 'Studio/tip-1522:Turning gold' 'Studio/tip-1567:Wood in winter' 'Studio/tip-1623:Flowers return' 'Studio/tip-1702:The next summer'
sheet Difference "Yoshino    /    What stays behind" "Left: After the Leaf.  Right: Petals in Flight.  Same branch, frame, lens and lighting." 2 530 \
 'Before/face-1382:Earlier bloom' 'Studio/face-1382:A darkening throat' \
 'Before/face-1394.1:Earlier fade' 'Studio/face-1394.1:Two petals part' \
 'Before/face-1397.5:Flower recedes' 'Studio/face-1397.5:The cup stays' \
 'Before/face-1406:Earlier stalk' 'Studio/face-1406:Still on the twig'
sheet On-the-Stalk "Yoshino    /    Five petals" "The first flower on stalk 450. Follow the petals from their narrow bases out to the notched edges." 2 530 \
 'Studio/face-1362:Opening' 'Studio/face-1374:White petals' \
 'Studio/face-1382:At full size' 'Studio/face-1392:Deep pink at the base' \
 'Studio/face-1393.35:First release' 'Studio/face-1394.1:Second release' \
 'Studio/face-1395.25:Third release' 'Studio/face-1396.5:One left' \
 'Studio/face-1397.5:Bare cup' 'Studio/face-1406:Still attached'
sheet In-the-Air "Yoshino    /    One petal" "The lens leaves the flower and follows its first departing petal. No replacement card or painted trail." 2 542 \
 'Studio/air-1393.2:At the rim' 'Studio/air-1393.55:Breaking away' \
 'Studio/air-1394.1:In the air' 'Studio/air-1396:Turning' \
 'Studio/air-1401:Descending' 'Studio/air-1411:Below the crown' \
 'Studio/air-1417:Almost down' 'Studio/air-1419.3:At litter height'
sheet Next-Spring "Yoshino    /    The next spring" "A second set of flowers at the same position. The petals fall in a different order." 2 515 \
 'Studio/face-1382:First spring' 'Studio/face-1623:Next spring' \
 'Studio/face-1393.35:Petal five goes first' 'Studio/face-1634.4:Petal three goes first' \
 'Studio/face-1397.5:Five gone' 'Studio/face-1637.8:Five gone'
sheet On-the-Twig "Yoshino    /    After flowering" "The cup remains after its petals fall. The individual flower stalks let go before the shared stem." 2 520 \
 'Studio/rim-1382:From the side' 'Studio/rim-1395.75:Last petals' \
 'Studio/corymb-1391:Three flowers' 'Studio/corymb-1397.5:At different stages' \
 'Studio/corymb-1409:First stalk away' 'Studio/corymb-1414:Common stalk remains'
sheet At-the-Same-Fork "Yoshino    /    At the same fork" "The lens stays on the original flower station through the leaves and back into bloom." 2 515 \
 'Studio/corymb-1358:First buds' 'Studio/corymb-1391:Open flowers' \
 'Studio/corymb-1456:Summer' 'Studio/corymb-1522:Autumn' \
 'Studio/corymb-1567:Winter' 'Studio/corymb-1623:Returning bloom'
