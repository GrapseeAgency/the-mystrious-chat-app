#!/usr/bin/env bash
# Root only. One mature matched no-save physical geometry diagnostic.
set -euo pipefail
umask 077
[[ $# == 6 && "$1" =~ ^(v1|v3)$ && "$2" == ROOT_COORDINATED_SILK_INTEGRATED_ROOT_CROWN_MATURE_OPTIC_MATERIALFIX_V2_ONLY && "$3" =~ ^[a-f0-9]{64}$ && "$4" =~ ^[a-f0-9]{64}$ && "$5" =~ ^[a-f0-9]{64}$ && "$6" =~ ^[a-f0-9]{64}$ ]]
ver="$1";permit="$2";ms="$3";ss="$4";ps="$5";cs="$6"
D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)"
P="$D/render_actual_silk_integrated_root_crown_mature_optic_v2.py";G="$B/no_network_official_blender_432_exec.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == d012bb027da3bc7ac39ca251e355b4cf6b34031f08969dbf742bbe6b928ab08b ]]
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL"|cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
master="$D/actual-silk-root-upper-diagnostic-native-v1/Persian-Silk-Rebuilt-Root-Upper-Diagnostic-v1.blend";stock="$D/actual-silk-root-upper-diagnostic-native-stock-v4/actual-root-upper-diagnostic-native-stock-receipt.json"
if [[ "$ver" == v1 ]];then
 plan="$D/actual-silk-integrated-root-crown-mature-f738-v1/actual-silk-integrated-root-crown-mature-f738-source.json"
else
 plan="$D/actual-silk-integrated-root-crown-mature-f738-v3/actual-silk-integrated-root-crown-mature-f738-source-v3.json"
fi
contact="$D/actual-silk-integrated-root-crown-mature-f738-contacts-$ver.json"
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$stock"|cut -d' ' -f1)" == "$ss" && "$(sha256sum "$plan"|cut -d' ' -f1)" == "$ps" && "$(sha256sum "$contact"|cut -d' ' -f1)" == "$cs" ]]
python3 -c 'import json,sys;p=json.load(open(sys.argv[1]));c=json.load(open(sys.argv[2]));assert p["actual_topology_closed_oriented_manifold_euler"]==2 and c["actual_all_actual_mature_geometry_contacts_pass"]' "$plan" "$contact"
[[ "$ver" == v3 ]]
failed="$D/actual-silk-integrated-root-crown-mature-rootmacro-native-v3-state"
[[ "$(cat "$failed/exit-code.txt")" == 17 && "$(sha256sum "$failed/native.log"|cut -d' ' -f1)" == 5ddb2fdc83dab9e9a4efa93a4b412154e8b41bb47fb2e1fa263281fd38809ba5 ]]
[[ "$(sha256sum "$D/actual-silk-physical-native-wood-material-inventory-pure-v1.json"|cut -d' ' -f1)" == 4ea2e2172ed8c0c8ef05dd2f96ab2b3bda8dc196e5855ca8fd5c8d91ea8ce764 ]]
out="$D/actual-silk-integrated-root-crown-mature-rootmacro-native-v3-materialfix-v2";state="$out-state";[[ ! -e "$out" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock;flock -n -x 9
mkdir -m700 "$out" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 175s python3 -B "$G" "$BL" --background --disable-autoexec --threads 1 "$master" --python-exit-code 17 --python "$P" -- "$master" "$ms" "$stock" "$ss" "$plan" "$ps" "$contact" "$cs" "$out" "$permit" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$state/exit-code.txt";sha256sum "$state/native.log"
[[ "$rc" == 0 && -f "$out/actual-native-integrated-root-crown.png" && -f "$out/actual-native-integrated-root-crown-optic-receipt.json" ]]
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$stock"|cut -d' ' -f1)" == "$ss" ]]
[[ "$(find "$out" -type f | wc -l)" == 2 ]]
sha256sum "$out"/*
