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
sheet First-Spring "Yoshino    /    A bud becomes a branch" "Watch the fork, not the tip. The same patch of bark stays in view as the new wood pushes through." 2 565 \
 'Studio/swell-0173:Closed scales' 'Studio/swell-0199:Swelling at the base' \
 'Studio/swell-0203:First green' 'Studio/swell-0207:Clearing the bark' \
 'Studio/swell-0219:A short shoot' 'Studio/swell-0234:New fork'
sheet Difference "Yoshino    /    Where the shoot begins" "Left: Petals in Flight.  Right: A Bud Becomes a Branch.  Same tree, time, lens and lighting." 2 565 \
 'Before/swell-0173:Before' 'Studio/swell-0173:A bud in winter' \
 'Before/swell-0203:Before' 'Studio/swell-0203:The scales part' \
 'Before/swell-0207:Before' 'Studio/swell-0207:Wood emerges' \
 'Before/swell-0234:Before' 'Studio/swell-0234:The fork broadens' \
 'Before/swell-0391:Before' 'Studio/swell-0391:Older bark'
sheet One-Tree "Yoshino    /    From the garden wall" "One trunk across the years. The garden camera follows its growth." 2 500 \
 'Studio/wall-0022:First leaves' 'Studio/wall-0224:New branches' \
 'Studio/wall-0442:Early crown' 'Studio/wall-0736:Higher forks' \
 'Studio/wall-1072:Spreading' 'Studio/wall-1382:Flower' \
 'Studio/wall-1522:Autumn' 'Studio/wall-1702:Summer'
sheet One-Branch "Yoshino    /    Two seasons of flower" "Later in life. The same mature tip through summer and leaf fall to the next spring." 2 528 \
 'Studio/tip-1327:Buds' 'Studio/tip-1391:First bloom' \
 'Studio/tip-1456:Summer' 'Studio/tip-1522:Turning gold' \
 'Studio/tip-1567:Resting' 'Studio/tip-1623:Flowers return'
sheet Portrait "Yoshino    /    The profile" "A 390 × 844 Blender layout study. The garden and interface stay in place." 3 352 \
 'Portrait/profile-0113:New spring' 'Portrait/profile-0234:Forks' 'Portrait/profile-0489:Young tree' \
 'Portrait/profile-1382:Full flower' 'Portrait/profile-1528:Autumn' 'Portrait/profile-1702:Summer'
sheet Opening "Yoshino    /    The scales part" "The lens looks back along the fork. The bud opens around the end of the same shoot." 2 560 \
 'Studio/angle-echo-0173:Closed' 'Studio/angle-echo-0204:Between the scales' \
 'Studio/angle-echo-0208:Out in the light' 'Studio/angle-echo-0234:At the joint'
sheet Wood "Yoshino    /    From green to wood" "The new lateral broadens at the shoulder. Its bark ages against the older stem." 2 560 \
 'Studio/swell-0211:Fresh growth' 'Studio/swell-0234:First season' \
 'Studio/swell-0307:Early spring' 'Studio/swell-0391:Thickening' \
 'Studio/swell-0454:Late in its life' 'Studio/angle-echo-0234:Reverse angle'
sheet Another-Fork "Yoshino    /    Two more openings" "A different branch in each column. Their buds open on different dates." 2 565 \
 'Studio/early-0070:Low on the stem' 'Studio/angle-late-0643:Higher in the crown' \
 'Studio/early-0113:First movement' 'Studio/angle-late-0653:First movement' \
 'Studio/early-0117:Unfolding' 'Studio/angle-late-0655:Unfolding' \
 'Studio/early-0122:New shoot' 'Studio/angle-late-0732:Growing on'
sheet New-Wood "Yoshino    /    One small branch" "A wider view of the same junction. The scale stays fixed as the shoot lengthens." 2 560 \
 'Studio/arch-0173:Rest' 'Studio/arch-0207:A new tip' \
 'Studio/arch-0219:Extending' 'Studio/arch-0234:First season' \
 'Studio/arch-0307:Early spring' 'Studio/arch-0391:Another season'
