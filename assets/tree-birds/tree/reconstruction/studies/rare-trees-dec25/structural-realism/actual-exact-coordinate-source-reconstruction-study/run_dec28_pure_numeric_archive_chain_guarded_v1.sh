#!/usr/bin/env bash
# Root-only exact corrected/owner numeric reconstruction after actual full raw
# proof. No Blender/native/render. Original correction and owner algorithms unchanged.
set -euo pipefail
umask 077
[[ $# == 5 && "$1" =~ ^(corrected_first|corrected_resume|owner)$ && "$2" =~ ^(jac|silk)$ && "$3" == ROOT_COORDINATED_DEC28_EXACT_PURE_NUMERIC_ARCHIVE_CHAIN_ONLY && "$4" =~ ^[a-f0-9]{64}$ && "$5" =~ ^[0-9]{2}$ ]]
mode="$1";sp="$2";compat="$4";run="$5";D="$(cd "$(dirname "$0")" && pwd -P)"
G="$D/no_network_dec28_pure_numeric_archive_chain_exec_v1.py";V="$D/verify_dec28_numeric_archive_chain_v1.py"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == f39fc24d257ea21eee25ed3846315e8d49d9931dabec2b381858fca331928bff ]]
[[ "$(sha256sum "$V"|cut -d' ' -f1)" == ffc3f989ec60b640f614c63dcff5ebc26635c22846af0806d4359eb381ae773d ]]
[[ "$(sha256sum "$D/preflight_dec28_system_mathutils_full_after_probe_v1.py"|cut -d' ' -f1)" == cd1fbf741a4886ce1a432d1831fb00a8a2452fed06716f39ab73486f45ad7ca2 ]]
[[ "$(sha256sum "$D/reconstruct_archived_prior_wood_key_coordinates_v1.py"|cut -d' ' -f1)" == 0bc1d5b3a13d8c5d160ed79b48a1edb6f841e25937f9e39c21791dc163c82635 ]]
[[ "$(sha256sum "$D/reconstruct_corrected_ring_archive_bounded_resume_v2.py"|cut -d' ' -f1)" == 9d24c3256a41e03ef1915d221c85fdd4e60c93ff190e5db900c312c6afa88bd5 ]]
[[ "$(sha256sum "$D/reconstruct_corrected_ring_archive_from_exact_values_v1.py"|cut -d' ' -f1)" == 1d7751f88891b7eb28837e1f127ddded0356b87f17bb4a1a56dc3feb3d2a66e9 ]]
[[ "$(sha256sum "$D/reconstruct_archived_owner_curves_from_exact_ring_archive_v1.py"|cut -d' ' -f1)" == b097e7627136a7cb9fe1174c113a34df57fd84fa9ac5ee28788e53f0e9e96b39 ]]
if [[ "$mode" == owner ]];then
 stage=owner;out="$D/dec28-system-owner-curve-source-$sp-v1";gate=corrected_gate;post=owner_post
 [[ ! -e "$out" ]]
else
 stage=corrected;out="$D/dec28-system-corrected-ring-source-$sp-v1";gate=raw_gate;post=corrected_post
 if [[ "$mode" == corrected_first ]];then [[ ! -e "$out" ]]
 else
  [[ -d "$out" && ! -L "$out" && ! -e "$out/corrected-coordinate-reconstruction-candidate.npz" && ! -e "$out/corrected-coordinate-reconstruction-receipt.json" ]]
 fi
fi
state="$out-state-run$run";[[ ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock
flock -n -x 9
avail=$(awk '$1=="MemAvailable:"{print $2}' /proc/meminfo)
[[ "$avail" =~ ^[0-9]+$ && "$avail" -ge 6815744 ]] || { echo "HELD: shared host memory below 6.5GiB after lock";exit 6; }
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -B "$V" "$gate" "$sp" "$compat"
if [[ ! -d "$out" ]];then mkdir -m700 "$out";fi
mkdir -m700 "$state" "$state/home" "$state/tmp" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" XDG_CACHE_HOME="$state/cache" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=6s 150s python3 -B "$G" "$stage" "$sp" "$compat" >"$state/numeric.log" 2>&1
rc=$?
set -e
echo "$rc" > "$state/exit-code.txt"
sha256sum "$state/numeric.log"
[[ "$rc" == 0 ]]
if [[ "$stage" == corrected && ! -f "$out/corrected-coordinate-reconstruction-receipt.json" ]];then
 echo "HELD: original bounded correction exited with exact per-axis checkpoints, no completed archive. Root may separately authorize resume."
 exit 4
fi
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -B "$V" "$post" "$sp" "$compat"
