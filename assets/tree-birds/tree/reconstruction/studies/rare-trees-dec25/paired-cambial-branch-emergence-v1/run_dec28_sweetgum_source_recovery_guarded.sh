#!/usr/bin/env bash
# Root coordination only. Rebuild original exact source stage/cache/bark
# then in a separate guarded run materialize all20 old V27 mother keys.
# No Blender/network/PC/Library or old binary payload. Root chooses stage.
set -euo pipefail
test "$#" -eq 3 || { echo "usage: $0 [base|v27] ROOT_COORDINATED_SWEETGUM_DEC28_COLD_SOURCE_ONLY ABSOLUTE_SCRATCH_PARENT"; exit 2; }
stage="$1";permit="$2";W="$3"
test "$permit" = ROOT_COORDINATED_SWEETGUM_DEC28_COLD_SOURCE_ONLY || { echo 'HELD: explicit root source coordination missing'; exit 6; }
case "$stage" in base|v27) ;; *) exit 2;; esac
D=$(cd "$(dirname "$0")" && pwd -P)
R=$(cd "$D/.." && pwd -P)
S="$R/paired-native-source-reconstruction-basal-roots-v1"
test -d "$W" && test ! -L "$W" && test "$W" = "$(cd "$W" && pwd -P)" || { echo 'HELD: real absolute scratch parent required'; exit 6; }
case "$W/" in "$R/"*) echo 'HELD: source and output must remain disjoint'; exit 6;; esac
B="$W/sweetgum-dec28-cold-source"
V="$W/sweetgum-dec28-v27-exact-mother-keys"
hash(){ sha256sum "$1" | cut -d' ' -f1; }
need_hash(){ test "$(hash "$1")" = "$2" || { echo "HELD: exact source mismatch $1"; exit 6; }; }
need_hash "$S/reproduce_sweetgum_main872_source.py" 3ebf7755e4f94f0707eb9e4112d88cedec10f8233ffe8aa286c460f6bea62013
need_hash "$D/materialize_dec28_sweetgum_v27_exact_mother_keys.py" e4611e501c8b5184347b426c3ab02b3288927373a8d8d9340ae7888b83466f36
if [[ "$stage" = base ]]; then
 test ! -e "$B" || { echo 'HELD: base output already exists, preserve it'; exit 6; }
else
 test ! -e "$V" || { echo 'HELD: V27 output already exists, preserve it'; exit 6; }
 need_hash "$B/stage/source-stage-manifest.json" 90be7489da8dcb5c5b2dd5763491ea86b28f24059553744da936e503ddde91bb
 need_hash "$B/geometry/Reconstructed-Cambial-Source-Cache.json" 6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb
 need_hash "$B/bark/Reconstructed-Living-Bark-Source.json" 608278db77b4e19b77473f2577f994232822e31ecf044a4c2229ae3256fa7240
fi
avail=$(awk '/^MemAvailable:/{print $2}' /proc/meminfo)
test "$avail" -ge 8388608 || { echo "HELD: host available $avail KiB < 8GiB"; exit 6; }
exec 9>>/tmp/anuxeve-native.lock
flock -n 9 || { echo 'HELD: shared source/native lane occupied'; exit 6; }
avail=$(awk '/^MemAvailable:/{print $2}' /proc/meminfo)
test "$avail" -ge 8388608 || { echo "HELD: host under lane $avail KiB < 8GiB"; exit 6; }
echo "BEGIN exact bounded Sweetgum $stage source, host $avail KiB"
# The published cache generator independently enforces one CPU, 4GiB AS,
# 80MB/file and 240 CPU seconds; V27 materializer uses those same limits.
# Outer bounded shell additionally limits the other pure stages.
ulimit -c 0
ulimit -v 4194304
ulimit -t 240
ulimit -f 78125
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
if [[ "$stage" = base ]]; then
 timeout --kill-after=5s 540s python3 -B "$S/reproduce_sweetgum_main872_source.py" --source-root "$R" --out "$B"
 need_hash "$B/stage/source-stage-manifest.json" 90be7489da8dcb5c5b2dd5763491ea86b28f24059553744da936e503ddde91bb
 need_hash "$B/geometry/Reconstructed-Cambial-Source-Cache.json" 6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb
 need_hash "$B/bark/Reconstructed-Living-Bark-Source.json" 608278db77b4e19b77473f2577f994232822e31ecf044a4c2229ae3256fa7240
 sha256sum "$B/reproduction-receipt.json"
else
 timeout --kill-after=5s 540s python3 -B "$D/materialize_dec28_sweetgum_v27_exact_mother_keys.py" --cache "$B/geometry" --out "$V" --scope all-keys --permit ROOT_COORDINATED_SWEETGUM_DEC28_V27_MOTHER_KEYS_ONLY
 sha256sum "$V/Sweetgum-Dec28-V27-Actual-Mother-Key-Reproduction-Receipt.json"
fi
