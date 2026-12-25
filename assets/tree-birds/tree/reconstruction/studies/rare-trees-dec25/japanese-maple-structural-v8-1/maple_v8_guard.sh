#!/usr/bin/env bash
# Japanese Maple V8.1 genuine continuous skin, corrected f88 seats, exact V7 source. Author+stock reopen.
# No render, retry, resource cap changes, network, or source overwrite.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}" || { echo 'Root must explicitly assign native lane.' >&2;exit 29; }
[ "$#" = 0 ] || exit 30
here="$(cd "$(dirname "$0")" && pwd)"
master="$base/japanese-maple/native-author-structural-v7-neutral/Japanese-Maple-Structural-V7.blend"
donor="$base/japanese-maple/maple-native-author-input.json"
old="$base/japanese-maple-structural-v7/author_structural_maple.py"
oldproof="$base/japanese-maple/native-reopen-structural-v7-clean/reopen-proof.json"
failed="$base/japanese-maple/native-author-guarded-structural-v8/author.log"
visualhold="$base/japanese-maple/native-structural-scout-v7-camera-v1/root-adult-camera-fixed/native-exposures.jsonl"
source="$here/maple_v8_author.py";core="$here/maple_v8_skin.py";mat="$here/maple_v8_material.py";audit="$here/maple_v8_forensic.py"
guard="$base/no_network_native_exec.py";helper="$base/maple-metadata-proof/clean_native_fileselect_metadata.py"
for p in "$master" "$donor" "$old" "$oldproof" "$failed" "$visualhold" "$source" "$core" "$mat" "$audit" "$guard" "$helper" /usr/bin/blender;do test -f "$p" && test ! -L "$p";done
printf '%s  %s\n' \
 89d3d3ddeb3754b34eb299332d73e14178a568d82090f9338d1acb8cdd822e96 "$master" \
 d736387b4351199787e559cde7b13ef6c6ee1ee411cbbf667b8545fa3ec5892b "$donor" \
 275e22fff5942cf7ed72a74814072051d5f52e370d8c1e2ed3ec433b66802ec2 "$old" \
 34f240e0c6cbb13aeddb3949a17482ceeb707ad4d23000d947de58805c6a7d90 "$oldproof" \
 4208cbdeebb4ad0abe176c26c6d63f06d1be5240f1df53d32b2fa2aea2d5451d "$failed" \
 eb370744e1e411672c73a6970dafd1491b52b2927161144db8f86f086cfe14aa "$visualhold" \
 e02561c2925dce0cd32c938b65491fca18ec2c02029a77b88643d3f98d271171 "$source" \
 d64c801f3cb741f2b35e1a07bfed7876fcb2f81f4824f303f5fac0656c3c45ba "$core" \
 008206217e8c661b2428ffea8603ec082d83185ef866a9c874435eed0e26dbfe "$mat" \
 878573ae6e91d39cb2587b438bb6d4c654ae6583edb1e9dcd47264644385d43b "$audit" \
 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$guard" \
 b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d "$helper" \
 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender | sha256sum -c -
test "$(df -B1 --output=avail "$base" | tail -1)" -gt 2000000000
test -d "$base/japanese-maple" && test ! -L "$base/japanese-maple"
work="$base/japanese-maple/native-author-guarded-structural-v8-1";test ! -e "$work" && test ! -L "$work"
mkdir -m700 "$work";mkdir -m700 "$work"/{home,tmp,config,cache}
out="$work/Japanese-Maple-Structural-V8-1.blend"
# Recompute actual immutable native V7 stored topology and all 15 poses
# without Blender; exact vertices/faces, six true side reroutes, shares.
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B "$audit" "$master" "$donor" "$helper" "$old" "$core" >"$work/forensic-source-audit.json"
python3 -B - "$work/forensic-source-audit.json" <<'PY'
import json,sys
q=json.load(open(sys.argv[1]))
assert q['new_candidate_topology_sha256']=='61ac4c7f6aaba59f3da9622e9b148b215b07f56d4b08b4661843d33538248126'
assert q['new_candidate_vertex_count']==52893 and q['new_candidate_faces']==49510 and q['new_candidate_edges']==98893
assert q['closed_no_boundary_edges'] and len(q['all_65_leader_endons_welded'])==65 and q['all_6_actual_redirect_grafts']==[6,14,15,23,26,171]
assert len(q['pose_observations'])==15 and q['source_old_appended_exact_pose_sha256']=='4c05a2fde8aa35012905d7fa393af5262efa74a8f2932ca00a5c9b8398a112f2'
assert q['actual_root_plate_connected_to_original_axis0']and max(p['root_tip_highest_above_grade_m']for p in q['pose_observations'])<-.0009
assert max(p['max_all_existing_graft_support_delta_m']for p in q['pose_observations'])<1e-7
special=next(p['prior_failed_f88_actual_support_witnesses']for p in q['pose_observations']if p['shape_key']=='Authored pose 088');assert {p['original_child']for p in special}=={88,195} and all(p['actual_seat_delta_m']==0. and p['exact_original_two_support_rings']for p in special)
PY
runner(){
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || return 86
 lim=$1;shift
 /usr/bin/timeout --kill-after=9s "$lim" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" BLENDER_USER_CONFIG="$work/config" XDG_CACHE_HOME="$work/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$guard" /usr/bin/blender --disable-autoexec --factory-startup "$@"
}
(
 flock -w 260 9
 date -u '+Japanese Maple V8.1 native author-only %FT%TZ'
 runner 120s --background "$master" --threads 2 --python-exit-code 17 -P "$source" -- author "$donor" "$old" "$oldproof" "$out" "$work/author-proof.json"
) 9>/tmp/anuxeve-native.lock >"$work/author.log" 2>&1
test -s "$out" && test -s "$work/author-proof.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Failed to |Traceback' "$work/author.log" || exit 87
(
 flock -w 260 9
 date -u '+Japanese Maple V8.1 independent native reopen %FT%TZ'
 runner 75s --background "$out" --threads 2 --python-exit-code 17 -P "$source" -- verify "$donor" "$old" "$oldproof" "$work/reopen-proof.json"
) 9>/tmp/anuxeve-native.lock >"$work/reopen.log" 2>&1
test -s "$work/reopen-proof.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Failed to |Traceback' "$work/reopen.log" || exit 87
python3 -B - "$work/author-proof.json" "$work/reopen-proof.json" "$out" <<'PY'
import json,sys,hashlib
from pathlib import Path
a,b=[json.loads(Path(p).read_bytes())for p in sys.argv[1:3]]
with Path(sys.argv[3]).open('rb')as f:h=hashlib.file_digest(f,'sha256').hexdigest()
assert a['native_sha256']==b['native_sha256']==h and b['independent_reopen']
assert {k:v for k,v in b.items()if k not in ('independent_reopen','actual_independently_reconstructed_pose_witnesses','actual_root_growth_and_season_readback','actual_all_15_stored_support_station_witnesses')}==a
assert len(b['actual_independently_reconstructed_pose_witnesses'])==5 and len(b['actual_root_growth_and_season_readback'])==7 and len(b['actual_all_15_stored_support_station_witnesses'])==15
PY
sha256sum "$out" "$work/forensic-source-audit.json" "$work/author-proof.json" "$work/reopen-proof.json" >"$work/EXACT_OUTPUTS.sha256"
cat "$work/EXACT_OUTPUTS.sha256"
