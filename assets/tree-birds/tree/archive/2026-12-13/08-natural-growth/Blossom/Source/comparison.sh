#!/usr/bin/env bash
# Pair the previous main-branch video with the new Cycles sequence by leader stage,
# not calendar. Its three-frame sampling means native frames 1, 13, 49 are indices 0, 4, 16.
set -euo pipefail
old="${1:?supply old Wind MP4}"; sequence="${2:?supply scratch movie sequence}"
test "$(sha256sum "$old" |cut -d ' ' -f1)" = bd80e0336b91660036cfe2f303e88d99cbe55c56f3c5892e2716b3070fe58cf5
fonts="${FONT_ROOT:-/usr/share/fonts/truetype/artifacts}"
title="${TITLE_FONT:-$fonts/playfair-display/PlayfairDisplay_400Regular.ttf}"
body="${CAPTION_FONT:-$fonts/dm-sans/DMSans_400Regular.ttf}"
bold="${CAPTION_FONT_BOLD:-$fonts/dm-sans/DMSans_700Bold.ttf}"
export MAGICK_THREAD_LIMIT=1
temp=$(mktemp -d)
ffmpeg -v error -threads 1 -filter_threads 1 -i "$old" -vf 'select=eq(n\,0)+eq(n\,4)+eq(n\,16)' -fps_mode vfr -threads 1 "$temp/wind-%d.png"
paper='#f7f6ef';ink='#173b31';twig='#426858'
cards=();j=0
for label in 'Wind    /    f 001' 'First Branches    /    f 001' 'Wind    /    f 013' 'First Branches    /    f 049' 'Wind    /    f 049' 'First Branches    /    f 149';do
 if [ $((j%2)) -eq 0 ]; then source="$temp/wind-$((j/2+1)).png";else source="$sequence/follow-${label: -3}.png";fi
 magick "$source" -resize 340x408 -background "$paper" -gravity south -splice 0x51 -gravity southwest -font "$bold" -pointsize 21 -fill "$ink" -annotate +0+14 "$label" "$temp/tab-$j.png"
 cards+=("$temp/tab-$j.png")
 j=$((j+1))
done
magick montage "${cards[@]}" -tile 2x -geometry +8+4 -background "$paper" "$temp/tab.png"
magick "$temp/tab.png" -background "$paper" -gravity north -splice 0x134 -gravity south -splice 0x25 -bordercolor "$paper" -border 19x0 -gravity northwest -font "$title" -fill "$ink" -pointsize 47 -annotate +26+14 'Yoshino  /  Earlier and now' -font "$body" -pointsize 20 -fill "$twig" -annotate +27+84 'Matched stem stages. Seasons and camera angles differ.' -strip -sampling-factor 4:4:4 -quality 94 Proof/Earlier-and-now.jpg
