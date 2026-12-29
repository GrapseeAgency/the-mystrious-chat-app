#!/usr/bin/env bash
# Root coordinated only. Distinct installed system runtime, no render.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(author|stock)$ && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ ]]
mode="$1";ms="$2";rs="$3";permit="$4";[[ "$permit" == "ROOT_COORDINATED_DEC29_SILK_MATURE_SUBORDINATE_BROADLEAF_V1_${mode^^}_ONLY" ]]
D="$(cd "$(dirname "$0")" && pwd -P)";G="$D/no_network_dec29_system_silk_mature_subordinate_broadleaf_exec_v1.py";P="$D/native_dec29_silk_mature_subordinate_broadleaf_author_stock_v1.py";O="$D/dec29-silk-mature-subordinate-broadleaf-native-v1";I="$D/dec28-silk-fresh-mature-graded-habitat-v4";state="$O-$mode-state"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 8c3429c7223258700e957af789c5f7d5d68171d90007748e0b53c0d63a993e7f ]]
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 512b0f529c71766ffa6718a9973bef614db407fedf509af0b9c2520719ace224 ]]
[[ "$(sha256sum "$I/fresh-silk-mature-graded-habitat-receipt.json"|cut -d' ' -f1)" == 976614db647d2b040871c18be106b06876fc06736985edcbe0eccf28fac29f82 ]]
[[ "$(sha256sum "$I/fresh-silk-mature-graded-habitat.npz"|cut -d' ' -f1)" == c8b7609a42df5374c657c1c4232f976966d6233e5b0f5a9f01e9e6979ca02c3a ]]
[[ ! -e "$state" ]]
master="$O/Persian-Silk-Mature-Subordinate-Broadleaf-v1.blend";ar="$O/fresh-native-author-receipt.json";sr="$O/fresh-native-stock-receipt.json"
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
base5="$D/dec29-silk-asymmetric-root-two-qualified-collars-native-v1"
[[ "$(sha256sum "$base5/Persian-Silk-Asymmetric-Root-Two-Qualified-Collars-v1.blend"|cut -d' ' -f1)" == ee7dea08da84cd79345ac56d5953e77dc042725d955c24e58a2041a7724ee7b0 && "$(sha256sum "$base5/fresh-native-author-receipt.json"|cut -d' ' -f1)" == da629084ca7796eb8c85bbb14963e7553cfeb2ae52bedbfbc534bcaecb45ebda && "$(sha256sum "$base5/fresh-native-stock-receipt.json"|cut -d' ' -f1)" == 10f3c367b4f4fda7820bebff550e5ccedd8c256f26d8c6f52040c253012a5bd6 && "$(cat "$base5-author-state/exit-code.txt")" == 0 && "$(cat "$base5-stock-state/exit-code.txt")" == 0 ]]
base6="$D/dec29-silk-mature-ground-litter-differentiated-canopy-native-v1"
[[ "$(sha256sum "$base6/Persian-Silk-Mature-Ground-Litter-Differentiated-Canopy-v1.blend"|cut -d' ' -f1)" == 99f24cbcb6a12a3a1cde3f8e7b6a3f89b184c456bffdc61a82e34b65f12ff762 && "$(sha256sum "$base6/fresh-native-author-receipt.json"|cut -d' ' -f1)" == f370c1e3436390bdccf7d590bfef6552b9351a3412b33a4b7c095397150ba738 && "$(sha256sum "$base6/fresh-native-stock-receipt.json"|cut -d' ' -f1)" == d8993f8921abcdbb73d8e9551dda743dd69c42ff36ee52c9005c757dc2c9cdbd && "$(cat "$base6-author-state/exit-code.txt")" == 0 && "$(cat "$base6-stock-state/exit-code.txt")" == 0 ]]
base7="$D/dec29-silk-mature-moving-ray-physical-cortex-native-v1"
[[ "$(sha256sum "$base7/Persian-Silk-Mature-Moving-Ray-Physical-Cortex-v1.blend"|cut -d' ' -f1)" == a438d0557ecb81a67586053678cd8cabd3ca4532cae2f1c6e5ef8f9c1e03fec2 && "$(sha256sum "$base7/fresh-native-author-receipt.json"|cut -d' ' -f1)" == 488a6d32751b0f79a069bbc2becaf6aa736a2d848a85816f7528a1012b1c586d && "$(sha256sum "$base7/fresh-native-stock-receipt.json"|cut -d' ' -f1)" == edc9ecd892d7bfc42f184a83827bdb9446720d2a0d17e639a9bb4a8c0d13aafd && "$(cat "$base7-author-state/exit-code.txt")" == 0 && "$(cat "$base7-stock-state/exit-code.txt")" == 0 ]]
base8="$D/dec29-silk-mature-physical-cortex-crown-habitat-native-v1"
canonical="$D/dec29-silk-mature-physical-cortex-crown-habitat-canonical-stock-v2"
[[ "$(sha256sum "$base8/Persian-Silk-Mature-Physical-Cortex-Crown-Habitat-v1.blend"|cut -d' ' -f1)" == f6ecb5250c099293b02fe33b088a887e4f9a3bffc99af36fd3844bee4ffa7552 && "$(sha256sum "$base8/fresh-native-author-receipt.json"|cut -d' ' -f1)" == 6dc928a7a27bfa8de148959a37f147bfda35731ecd96562e2d7859df1dbfea9b && "$(sha256sum "$canonical/fresh-native-stock-receipt.json"|cut -d' ' -f1)" == cf5b3c96ea4300316f5df2f3fc83e8e17a41d15bdf1563449652393cdd2a5ddb && "$(cat "$base8-author-state/exit-code.txt")" == 0 && "$(cat "$base8-stock-state/exit-code.txt")" == 17 && "$(cat "$canonical-state/exit-code.txt")" == 0 && "$(sha256sum "$canonical-state/native.log"|cut -d' ' -f1)" == 40adbd19153569a58d7db04c0615446f412418e58edea4cf69e4811f05aad8ab ]]
base9="$D/dec29-silk-mature-taper-cork-lenticels-native-v1"
[[ "$(sha256sum "$base9/Persian-Silk-Mature-Taper-Cork-Lenticels-v1.blend"|cut -d' ' -f1)" == 80efe7ea1b5300dcb38bba5ee7959cf13a7390fadddd2cc91f3422f1b0156e71 && "$(sha256sum "$base9/fresh-native-author-receipt.json"|cut -d' ' -f1)" == 0b3e2c4c6b7206518fee347896118f41ee7fb14b1565e2dae1f9e242264850c8 && "$(sha256sum "$base9/fresh-native-stock-receipt.json"|cut -d' ' -f1)" == 7c5f09b7b13967643adb8b179d76c5a7aca5dd31630c5f39d80b7feecbc627c6 && "$(cat "$base9-author-state/exit-code.txt")" == 0 && "$(cat "$base9-stock-state/exit-code.txt")" == 0 ]]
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
