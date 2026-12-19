#!/bin/bash
set -euo pipefail

slot=$1
phase=$2
master=$3
threads=2
if [ "$slot" = wisteria ]; then threads=1; fi
scene=(blender --background --factory-startup --disable-autoexec "/input/$master" -t "$threads" --python-exit-code 17)
zstd_native() {
  zstd --long=27 --quiet --decompress --stdout -- "$1"
}

audit() {
  local saved=$1 result=$2
  case "$slot" in
    yoshino-studio|yoshino-profile)
      "${scene[@]}" --python /input/verify_yoshino.py -- "$saved" /out/author.log "$result" ;;
    magnolia)
      "${scene[@]}" --python /input/reopen_magnolia.py -- "$saved" | tee "$result.log" ;;
    wisteria)
      env -u YASUMI_ISOLATED_AUDIT -u YASUMI_SAVE \
        "${scene[@]}" --python /input/reopen_wisteria.py -- "$saved" | tee "$result.log" ;;
    *) exit 64 ;;
  esac
}

if [ "$phase" = remote ]; then
  python3 /input/validate_portable.py /fresh/master.blend /fresh/codec.json
  audit /fresh/master.blend /verify/reopened
  echo "FRESH SAVED MASTER VERIFIED $slot"
  exit
fi
test "$phase" = build
case "$slot" in
  yoshino-studio|yoshino-profile)
    "${scene[@]}" --python /input/yoshino_r8_rebuild.py -- \
      --r7-dir /input --write /out/author.blend | tee /out/author.log ;;
  magnolia)
    "${scene[@]}" --python /input/taper.py -- --check-native --output /out/author.blend |
      tee /out/author.log ;;
  wisteria)
    env -u YASUMI_ISOLATED_AUDIT YASUMI_SAVE=/out/author.blend \
      "${scene[@]}" --python /input/yasumi.py | tee /out/author.log ;;
  *) exit 64 ;;
esac

zstd_native /out/author.blend >/out/author.native
case "$slot" in
  wisteria)
    python3 /input/pack_wisteria.py /out/author.blend /out/author.native /out/master.blend /out/codec.json ;;
  *)
    python3 /input/archive_wide.py /out/author.blend /out/master.blend /out/codec.json 17 40 ;;
esac
test "$(stat -c %s /out/master.blend)" -le 104857600
python3 /input/validate_portable.py /out/master.blend /out/codec.json
zstd_native /out/master.blend >/out/packed.native
cmp /out/author.native /out/packed.native
sha256sum /out/packed.native | tee /out/decoded.sha
stat -c %s /out/packed.native >/out/native.size
audit /out/master.blend /out/reopened
echo "LOCAL SAVED MASTER VERIFIED $slot"
