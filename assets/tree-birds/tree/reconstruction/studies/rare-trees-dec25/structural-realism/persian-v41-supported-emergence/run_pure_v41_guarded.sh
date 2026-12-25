#!/bin/bash
# One root-assigned pure Persian V4.1 materialization, no native launch.
set -euo pipefail
umask 077
test "$#" -eq 0
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)"
python=/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12
script="$work/pure_supported_emergence.py"
guard="$work/no_network_pure_v41_exec.py"
author="$work/author_supported_emergence.py"
helper="$base/neutral_factory_ui.py"
prior="$base/persian-silk-tree/v4-structural-clean-native-source"
master="$prior/persian-silk-tree-native-v4-living-junctions.blend"
keys="$prior/independent-stock-v4-keys-attempt1/native-v4-keys-reopen.json"
proof="$prior/neutral-factory-ui-identity-proof.json"
arrays="$base/structural-realism/persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz"
out="$work/persian-v41-offline-emergence-attempt1";log="$out.supervised.log"
lock=/tmp/anuxeve-native.lock
test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$python" "$script" "$guard" "$author" "$helper" "$master" "${master%.blend}.author.json" "$keys" "$proof" "$arrays";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796' "$python" \
 '8bbb035f4c1185e6483649436643c65f6e41c13a88558d34d581ac685bcb0eb9' "$script" \
 'd7fbf7b128cf7802e16c43d6192db4f6a34f971dea83dc4114b2467a4f6dae67' "$guard" \
 '0eab5ecbf2004615235ae9d4c6ec62439dcd05ccc6734f0f35f89c4a3b7209bb' "$author" \
 '61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d' "$helper" \
 'bc5db4765cee193f3cbcd136cdce977d9c70efa31a1890c18152826da1339a28' "$master" \
 '0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe' "${master%.blend}.author.json" \
 '8eee0f10a5286fba7bb975a2df1a293a7a2e52bd45478bfb07d63152cbe804d1' "$keys" \
 '42974c94ad8272a34ee4781075536c3d73300e3d3f2dfed4ebb2ca7fd4565f2b' "$proof" \
 '2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a' "$arrays" | sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared native lane busy; no pure V4.1 job launched';exit 75; }
 test -w "$work";test ! -e "$out";test ! -L "$out";test ! -e "$log";test ! -L "$log"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 4194304
 test "$(df -B1 --output=avail "$work"|tail -1)" -ge 805306368
 verify
 trap 'date -u "+Pure V4.1 materialization lane released %FT%TZ"' EXIT
 date -u '+Pure V4.1 materialization acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i \
 PATH=/usr/bin:/bin LANG=C.UTF-8 LC_ALL=C.UTF-8 HOME="$work" TMPDIR="$work" \
 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 \
 "$python" -B "$guard" "$script" "$master" "$helper" "$arrays" "$out"
 } >"$log" 2>&1
 test -s "$out/persian-v41-actual-emergence-receipt.json";test -s "$out/persian-v41-actual-emergence-transform-curves.npz"
 verify
 "$python" -B - "$out" <<'PY'
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);a=p/'persian-v41-actual-emergence-transform-curves.npz'
r=json.loads((p/'persian-v41-actual-emergence-receipt.json').read_text())
with a.open('rb')as f:d=hashlib.file_digest(f,'sha256').hexdigest()
assert r['actual_transform_archive_sha256']==d and r['actual_transform_archive_bytes']==a.stat().st_size
assert r['source_script_sha256']=='8bbb035f4c1185e6483649436643c65f6e41c13a88558d34d581ac685bcb0eb9'
assert r['actual_float32_transform_knots']==51131 and r['corrected_native_object_transform_axes']==569
assert r['integer_frame_check']['max_native_axis_seat_gap_m']==0. and not r['integer_frame_check']['unsupported_parent_axes']
assert r['midpoint_frame_check']['max_native_axis_seat_gap_m']<.001 and not r['midpoint_frame_check']['unsupported_parent_axes']
assert r['organ_actors_to_bind_to_actual_wood']==4607 and r['organs_needing_premature_visibility_gate_change']==518
PY
 sha256sum "$out/persian-v41-actual-emergence-receipt.json" "$out/persian-v41-actual-emergence-transform-curves.npz"
) 9<>"$lock"
