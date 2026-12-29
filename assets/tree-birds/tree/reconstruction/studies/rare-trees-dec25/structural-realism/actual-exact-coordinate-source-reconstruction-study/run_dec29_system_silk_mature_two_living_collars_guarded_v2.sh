#!/usr/bin/env bash
# Root coordinated only. Distinct installed system runtime, no render.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(author|stock)$ && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ ]]
mode="$1";ms="$2";rs="$3";permit="$4";[[ "$permit" == "ROOT_COORDINATED_DEC29_SILK_MATURE_TWO_LIVING_COLLARS_V2_${mode^^}_ONLY" ]]
D="$(cd "$(dirname "$0")" && pwd -P)";G="$D/no_network_dec29_system_silk_mature_two_living_collars_exec_v2.py";P="$D/native_dec29_silk_mature_two_living_collars_author_stock_v2.py";O="$D/dec29-silk-mature-two-living-collars-native-v2";I="$D/dec28-silk-fresh-mature-graded-habitat-v4";state="$O-$mode-state"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == d6ccdadef4c837077a6e4daeb3de774b07b207a5fb848411504915094a228119 ]]
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 68d6d33f8aac7dd201b6f3affa4d8477b928da3a5aafee83f3b40207d62aee52 ]]
[[ "$(sha256sum "$I/fresh-silk-mature-graded-habitat-receipt.json"|cut -d' ' -f1)" == 976614db647d2b040871c18be106b06876fc06736985edcbe0eccf28fac29f82 ]]
[[ "$(sha256sum "$I/fresh-silk-mature-graded-habitat.npz"|cut -d' ' -f1)" == c8b7609a42df5374c657c1c4232f976966d6233e5b0f5a9f01e9e6979ca02c3a ]]
[[ ! -e "$state" ]]
master="$O/Persian-Silk-Mature-Two-Living-Collars-v2.blend";ar="$O/fresh-native-author-receipt.json";sr="$O/fresh-native-stock-receipt.json"
if [[ "$mode" == author ]];then
 [[ ! -e "$O" && "$ms" == "$(printf '%064d' 0)" && "$rs" == "$ms" ]]
else
 [[ -d "$O" && ! -L "$O" && ! -e "$sr" && "$(sha256sum "$master"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$ar"|cut -d' ' -f1)" == "$rs" && "$(cat "$O-author-state/exit-code.txt")" == 0 ]]
fi
base="$D/dec28-silk-fresh-mature-leafy-whole-diagnostic-native-v1"
[[ "$(sha256sum "$base/Persian-Silk-Fresh-Mature-Leafy-Whole-Diagnostic-v1.blend"|cut -d' ' -f1)" == 7897b1c0008fb378da84233b3815766255df66486fd7f4f40b89e1ee374895a4 && "$(sha256sum "$base/fresh-native-author-receipt.json"|cut -d' ' -f1)" == c568f62de16d8b1ba7e121346f0a897b4c7a1bb9dbd81a9d9f8182592ac0284c && "$(sha256sum "$base/fresh-native-stock-receipt.json"|cut -d' ' -f1)" == ec1aa24c823151dc85154fb62e0a75c23ad401d2a3e876f841b79e5ffa294add && "$(cat "$base-author-state/exit-code.txt")" == 0 && "$(cat "$base-stock-state/exit-code.txt")" == 0 ]]
base2="$D/dec28-silk-fresh-mature-habitat-whole-native-v1"
[[ "$(sha256sum "$base2/Persian-Silk-Fresh-Mature-Habitat-Whole-v1.blend"|cut -d' ' -f1)" == 5031570397c4e0fbbc3f9aa0225357730c2f95be3ebf9f53927695b1b3535438 && "$(sha256sum "$base2/fresh-native-author-receipt.json"|cut -d' ' -f1)" == 575e1d9f99045e5bb54922dd2805b75deff358ef4229f59f43697478e536c608 && "$(sha256sum "$base2/fresh-native-stock-receipt.json"|cut -d' ' -f1)" == b333bce5b52204e89110a60f2bc228fed9e7a5503d95663e2007f26d0aa45d28 && "$(cat "$base2-author-state/exit-code.txt")" == 0 && "$(cat "$base2-stock-state/exit-code.txt")" == 0 ]]
base3="$D/dec28-silk-fresh-mature-crown-soil-groundsafe-native-v1"
[[ "$(sha256sum "$base3/Persian-Silk-Fresh-Mature-Crown-Soil-Groundsafe-v1.blend"|cut -d' ' -f1)" == ec99a3804e58d3cfb5f5e3aba600c820edcf57d3ed61ca1860925c31566fc589 && "$(sha256sum "$base3/fresh-native-author-receipt.json"|cut -d' ' -f1)" == 87e462bc32edeaa26ac526abe97cff6d2c64f7fc598b74fd1d940e0f887827d1 && "$(sha256sum "$base3/fresh-native-stock-receipt.json"|cut -d' ' -f1)" == b3b392554db73b91c52a8bfab001f911c06323fc96a01300dd8c18583d77c199 && "$(cat "$base3-author-state/exit-code.txt")" == 0 && "$(cat "$base3-stock-state/exit-code.txt")" == 0 ]]
base4="$D/dec29-silk-mature-actual-bole-bark-native-v1"
[[ "$(sha256sum "$base4/Persian-Silk-Mature-Actual-Bole-Bark-v1.blend"|cut -d' ' -f1)" == cb052d10a5215fb89ee272c7138df8c9285bd262697951a3eaa00c6b63fca09f && "$(sha256sum "$base4/fresh-native-author-receipt.json"|cut -d' ' -f1)" == 05e12d969ffc25e1cb0c48e93494ec59f3583f2b87ae14f87735a52061edafe0 && "$(sha256sum "$base4/fresh-native-stock-receipt.json"|cut -d' ' -f1)" == 447b6a72ce7c7aa2bdd2a43e6f099490f7d651d8277fa64d81e795600e9ac6c7 && "$(cat "$base4-author-state/exit-code.txt")" == 0 && "$(cat "$base4-stock-state/exit-code.txt")" == 0 ]]
base5="$D/dec29-silk-mature-measured-root-shoulder-native-v1"
[[ "$(sha256sum "$base5/Persian-Silk-Mature-Measured-Root-Shoulder-v1.blend"|cut -d' ' -f1)" == ef5ec74e970a82508a919cbe970bef7f0c93a9c33f2d9732f9b06fe4988842c8 && "$(sha256sum "$base5/fresh-native-author-receipt.json"|cut -d' ' -f1)" == 0c08bf81441d4ae6934e12b00d7faadb48a1b5073586dc37c67a4db0f3225bf0 && "$(sha256sum "$base5/fresh-native-stock-receipt.json"|cut -d' ' -f1)" == 505aee91cb59f4e47499529947fde0c7c67e2287539c1c91c14febb915f5ae1f && "$(cat "$base5-author-state/exit-code.txt")" == 0 && "$(cat "$base5-stock-state/exit-code.txt")" == 0 ]]
exec 9>/tmp/anuxeve-native.lock
flock -n -x 9
avail=$(awk '$1=="MemAvailable:"{print $2}' /proc/meminfo)
[[ "$avail" =~ ^[0-9]+$ && "$avail" -ge 6815744 ]] || { echo "HELD: shared host memory below 6.5GiB after lock";exit 6; }
if [[ "$mode" == author ]];then mkdir -m700 "$O";fi
mkdir -m700 "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 175s python3 -B "$G" "$mode" "$ms" "$rs" "$permit" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$state/exit-code.txt"
sha256sum "$state/native.log"
[[ "$rc" == 0 ]]
if [[ "$mode" == author ]];then
 [[ -f "$master" && -f "$ar" && ! -e "$sr" && "$(find "$O" -type f|wc -l)" == 2 ]]
else
 [[ -f "$sr" && "$(sha256sum "$master"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$ar"|cut -d' ' -f1)" == "$rs" && "$(find "$O" -type f|wc -l)" == 3 ]]
fi
sha256sum "$O"/*
