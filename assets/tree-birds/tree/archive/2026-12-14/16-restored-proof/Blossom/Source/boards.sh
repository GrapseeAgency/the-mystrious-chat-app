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
sheet Winter-Wood "Yoshino    /    Under the scales" "One living bud. The lens follows last summer’s tip as new wood grows beyond it." 2 546 \
 'Studio/terminal-1567:Winter' 'Studio/terminal-1607:Swelling' 'Studio/terminal-1623:Another spring' 'Studio/terminal-1627:Edges lift' 'Studio/terminal-1629:Opening' 'Studio/terminal-1632:Folded leaf' 'Studio/terminal-1634:Scales part' 'Studio/terminal-1636:Stem advances' 'Studio/terminal-1640:Below the tip' 'Studio/terminal-1654:New extension'
sheet Difference "Yoshino    /    One twig, two studies" "A Flower Opens at left, Winter Wood at right. Identical lenses and light." 2 557 \
 'Before/terminal-1567:Before    /    terminal' 'Studio/terminal-1567:Winter scales' 'Before/terminal-1627:Before    /    swelling' 'Studio/terminal-1627:First opening' 'Before/scar-1567:Before    /    bare stem' 'Studio/scar-1567:Petiole trace' 'Before/axil-1627:Before    /    side bud' 'Studio/axil-1627:Axillary scales'
sheet Leaf-Scar "Yoshino    /    Where a leaf was" "The same part of the twig before and after the autumn leaf drop." 2 544 \
 'Studio/scar-1522:Autumn' 'Studio/scar-1542:Leaf fall' 'Studio/scar-1567:Winter' 'Studio/scar-1627:Next spring'
sheet Wood-Year "Yoshino    /    A new season" "An axillary bud above, the boundary between this year’s wood and last year’s below." 2 547 \
 'Studio/axil-1567:Side bud' 'Studio/axil-1627:Swelling' 'Studio/seam-1645:Fresh extension' 'Studio/seam-1702:Second summer'
sheet One-Tree "Yoshino    /    One growing trunk" "Diameter just above the roots, from the first spring to the second adult summer." 2 505 \
 'Studio/wall-0022:First leaves    ·    14.6 mm' 'Studio/wall-0442:Early forks    ·    64.4 mm' 'Studio/wall-1072:Spreading    ·    281.3 mm' 'Studio/wall-1382:Flower    ·    370.5 mm' 'Studio/wall-1522:Autumn    ·    383.7 mm' 'Studio/wall-1702:Summer    ·    395.9 mm'
sheet Portrait "Yoshino    /    The profile" "Native Blender layout at 390 × 844, with the existing verge and profile composition." 3 360 \
 'Portrait/profile-0489:Young tree' 'Portrait/profile-1382:Full flower' 'Portrait/profile-1702:Summer'

sheet One-Branch "Yoshino    /    Two summers" "One branch from buds through petal fall, winter and the following year." 2 432 \
 'Studio/tip-1327:Resting buds' 'Studio/tip-1391:First 2 mm of growth' 'Studio/tip-1403:Petal fall' 'Studio/tip-1456:Summer    ·    194 mm' 'Studio/tip-1522:Turning gold' 'Studio/tip-1567:Wood in winter' 'Studio/tip-1623:Flowers return' 'Studio/tip-1702:Another 179 mm'
sheet Tip-Study "Yoshino    /    Growing tip" "Early optics at left. Same light and lens at right." 2 352 \
 'Optics-Draft/terminal-1628:First surface' 'Optics-Refined/terminal-1628:Scale ridges' 'Optics-Draft/terminal-1636:Bare tip' 'Optics-Refined/terminal-1636:New folds' 'Optics-Draft/scar-1567:First trace' 'Optics-Refined/scar-1567:Bundle marks'
