#!/usr/bin/env bash
# Root coordinated only. Distinct installed system runtime, no render.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(author|stock)$ && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ ]]
mode="$1";ms="$2";rs="$3";permit="$4";[[ "$permit" == "ROOT_COORDINATED_DEC29_JAC_MATURE_INTERROOT_PHYSICAL_CORTEX_V1_${mode^^}_ONLY" ]]
D="$(cd "$(dirname "$0")" && pwd -P)";G="$D/no_network_dec29_system_jac_mature_interroot_physical_cortex_exec_v1.py";P="$D/native_dec29_jac_mature_interroot_physical_cortex_author_stock_v1.py";O="$D/dec29-jac-mature-interroot-physical-cortex-native-v1";I="$D/dec29-jac-fresh-mature-whole-specimen-source-v1";state="$O-$mode-state"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 3100b9a8c47cd12fecd46f2e52f1418fc359bd1b24b0c52de20dbc41b21ab9d4 ]]
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == d7de2ef39d3085082497b706688a30736f3925da9b0c2f7f98f3554a37cf2322 ]]
[[ "$(sha256sum "$I/fresh-jac-mature-whole-specimen-source-receipt.json"|cut -d' ' -f1)" == 81814bce7866db251bb1cc20b0aaea7be93045339fca4a20190a5e7b1fc2805b ]]
[[ "$(sha256sum "$I/fresh-jac-mature-whole-specimen-source.npz"|cut -d' ' -f1)" == 3da08d91419e8973bf87980a9b08714864cf90145d748c8f07fa2ceec39b33f9 ]]
[[ ! -e "$state" ]]
master="$O/Provisional-Jac-Mature-Interroot-Physical-Cortex-v1.blend";ar="$O/fresh-native-author-receipt.json";sr="$O/fresh-native-stock-receipt.json"
if [[ "$mode" == author ]];then
 [[ ! -e "$O" && "$ms" == "$(printf '%064d' 0)" && "$rs" == "$ms" ]]
else
 [[ -d "$O" && ! -L "$O" && ! -e "$sr" && "$(sha256sum "$master"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$ar"|cut -d' ' -f1)" == "$rs" && "$(cat "$O-author-state/exit-code.txt")" == 0 ]]
fi
base="$D/dec29-jac-fresh-mature-whole-specimen-native-v2"
[[ "$(sha256sum "$base/Provisional-Jac-Mature-Whole-Specimen-v2.blend"|cut -d' ' -f1)" == e93738fae54360444661bd5fcec6c34f516d26c6327c510b0d2af48831fe4c4b && "$(sha256sum "$base/fresh-native-author-receipt.json"|cut -d' ' -f1)" == 5114a5233daaa630c97ce6f9e1cf62735eccbe12ecc0ebcc4ae0461220fa877f && "$(sha256sum "$base/fresh-native-stock-receipt.json"|cut -d' ' -f1)" == 575c6b63a7c6be2712f0dfabfe23c9ec1dacaec80ba5c99b8e1aaa5f3db13b86 && "$(cat "$base-author-state/exit-code.txt")" == 0 && "$(cat "$base-stock-state/exit-code.txt")" == 0 ]]
base2="$D/dec29-jac-mature-measured-root-shoulder-native-v1"
[[ "$(sha256sum "$base2/Provisional-Jac-Mature-Measured-Root-Shoulder-v1.blend"|cut -d' ' -f1)" == afe4c102d7330bb7dafc615040aabbca078fde45fde5466c6a1288cf0cd835fe && "$(sha256sum "$base2/fresh-native-author-receipt.json"|cut -d' ' -f1)" == 704e7c7e48d54cb9aefa0fad03b9efa9bc5137ebac37a0cbb99964a0b6037a17 && "$(sha256sum "$base2/fresh-native-stock-receipt.json"|cut -d' ' -f1)" == b955847a4cff8aa5204f0e328105a266de418b48ce86b4e93127fa71dd58bc4a && "$(cat "$base2-author-state/exit-code.txt")" == 0 && "$(cat "$base2-stock-state/exit-code.txt")" == 0 ]]
base3="$D/dec29-jac-mature-graded-herbaceous-habitat-native-v1"
[[ "$(sha256sum "$base3/Provisional-Jac-Mature-Graded-Herbaceous-Habitat-v1.blend"|cut -d' ' -f1)" == 1ce805d09cd67ba02907285a3bbd450c2d774ed2ec32c39376e48536b2e00a52 && "$(sha256sum "$base3/fresh-native-author-receipt.json"|cut -d' ' -f1)" == d49da5b641194bbfbcb37d3ac8ed4d8b2a9951f71fa57aa30587a14777f0ffcb && "$(sha256sum "$base3/fresh-native-stock-receipt.json"|cut -d' ' -f1)" == 64ba0a07a0c3e750710105db5b3273ff94a84de993b42015c6e3f3f809a63330 && "$(cat "$base3-author-state/exit-code.txt")" == 0 && "$(cat "$base3-stock-state/exit-code.txt")" == 0 ]]
base4="$D/dec29-jac-mature-measured-root-shoulder-habitat-native-v3"
[[ "$(sha256sum "$base4/Provisional-Jac-Mature-Measured-Root-Shoulder-Habitat-v3.blend"|cut -d' ' -f1)" == 72bc042bc52a5d7d0e7a13a8789726a49a87d82785676a8794f069aaae5faee7 && "$(sha256sum "$base4/fresh-native-author-receipt.json"|cut -d' ' -f1)" == 19a7182e35d3a07f369002fe491df891b950d2f7bfaa39b4e35ba910d1b84d9c && "$(sha256sum "$base4/fresh-native-stock-receipt.json"|cut -d' ' -f1)" == 6aede7be7edf4d47f1f3755b60c89270e17e986997f16b7aa441be3157e78f7d && "$(cat "$base4-author-state/exit-code.txt")" == 0 && "$(cat "$base4-stock-state/exit-code.txt")" == 0 ]]
base5="$D/dec29-jac-mature-four-lower-living-collars-habitat-native-v1"
[[ "$(sha256sum "$base5/Provisional-Jac-Mature-Four-Lower-Living-Collars-Habitat-v1.blend"|cut -d' ' -f1)" == a54c77b4cbdbe4b0d1b916139f7681a91fef60d02fa5026b3abbb718acdb5806 && "$(sha256sum "$base5/fresh-native-author-receipt.json"|cut -d' ' -f1)" == a2464ab6be76922b0ec9a12abf72bef584bd665c8c384c7e73ae61df84620e36 && "$(sha256sum "$base5/fresh-native-stock-receipt.json"|cut -d' ' -f1)" == af1dec9d3872b9156d923109cac55ec889db59cb1a23986f86dbb1dfed659e84 && "$(cat "$base5-author-state/exit-code.txt")" == 0 && "$(cat "$base5-stock-state/exit-code.txt")" == 0 ]]
base6="$D/dec29-jac-mature-moving-ray-root-directional-bark-litter-native-v2"
[[ "$(sha256sum "$base6/Provisional-Jac-Mature-Moving-Ray-Root-Directional-Bark-Litter-v2.blend"|cut -d' ' -f1)" == 2b1f7b0a57c3fa2a1ab15b26bdd1ceb7456275462bb7ddd131095f5f0df6cce3 && "$(sha256sum "$base6/fresh-native-author-receipt.json"|cut -d' ' -f1)" == 366779d6e821b3ce69716e55fb86bf9908f4cde3fe4fe13258e76e5043e1e004 && "$(sha256sum "$base6/fresh-native-stock-receipt.json"|cut -d' ' -f1)" == ed203c69b4e67e932a3443b03fc3a770052df78a530ae4a3c31c3912d67f61e8 && "$(cat "$base6-author-state/exit-code.txt")" == 0 && "$(cat "$base6-stock-state/exit-code.txt")" == 0 ]]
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
