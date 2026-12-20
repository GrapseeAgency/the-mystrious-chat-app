#!/usr/bin/env bash
# Reproduce the non-destructive, native Maple R10 master into a new directory.
set -euo pipefail
if [ "$#" -ne 5 ]; then
  echo "usage: $0 R9.blend fit_whiteeye_grip.py archive_wide.py validate_portable.py NEW_OUTPUT_DIR" >&2
  exit 2
fi
src="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
base="$(realpath -e -- "$1")"
fit="$(realpath -e -- "$2")"
codec="$(realpath -e -- "$3")"
portable="$(realpath -e -- "$4")"
out="$(realpath -m -- "$5")"
test "$out" != "$(dirname -- "$base")"
mkdir -- "$out"
mkdir -- "$out/Packed"
base_sha='858adeffb63c18721584be1f9569d7d6adbe0cea0ec96d7b89852c14d6d71406'
printf '%s  %s\n' "$base_sha" "$base" | sha256sum --check --strict
test "$(git hash-object --no-filters "$fit")" = '4fe8b82a1d05a73c005fd5a5c6dc105a0c36a816'
test "$(git hash-object --no-filters "$codec")" = 'bfbbe7112dce66cc88cd17d49e7014fdc4c028ae'
test "$(git hash-object --no-filters "$portable")" = '87e064c42d4aaac72ea1999bc412949a013d32c6'
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
raw="$out/Maple-R10-author.blend"
master="$out/Packed/Maple-Where-the-Toes-Hold-R10-Rebuilt.blend"
receipt="$out/Packed/maple-r10-reopen-receipt.json"
author="$out/maple-r10-author-receipt.json"
baseline="$out/maple-r10-baseline-witnesses.json"
pack="$out/Packed/maple-r10-codec.json"
native() {
  local asset="$1" script="$2"
  shift 2
  timeout 600 blender -b --factory-startup --disable-autoexec "$asset" -t 1 --python-exit-code 17 --python "$script" -- "$@"
}
native "$base" "$src/author_grip_r10.py" "$base" "$fit" "$raw" "$author" >"$out/author.log" 2>&1 ||
  { cat "$out/author.log" >&2; exit 1; }
native "$base" "$src/audit_grip_r10.py" baseline "$fit" unused >"$out/baseline.log" 2>&1 ||
  { cat "$out/baseline.log" >&2; exit 1; }
sed -n 's/^MAPLE_R10_AUDIT //p' "$out/baseline.log" >"$baseline"
test -s "$baseline"
python3 "$codec" "$raw" "$master" "$pack" 17 40
python3 "$portable" "$master" "$pack"
native "$master" "$src/audit_grip_r10.py" candidate "$fit" "$baseline" "$author" >"$out/reopen.log" 2>&1 ||
  { cat "$out/reopen.log" >&2; exit 1; }
sed -n 's/^MAPLE_R10_AUDIT //p' "$out/reopen.log" | python3 -m json.tool >"$receipt"
test -s "$receipt"
python3 - "$master" "$author" "$pack" "$receipt" <<'PY'
import hashlib,json,pathlib,sys
master,author,pack,reopen=(pathlib.Path(x) for x in sys.argv[1:])
with master.open("rb") as f:
    content=hashlib.file_digest(f,"sha256").hexdigest()
a,c,r=(json.loads(p.read_text()) for p in (author,pack,reopen))
assert a["candidate_sha256"]==c["input_sha256"]
assert c["archive_sha256"]==content==r["candidate_sha256"]
assert c["bytes"]==master.stat().st_size==r["candidate_bytes"]<104857600
assert r["authored_native_contact_count"]==15360 and r["reopened_contacts"]==1120
print("Maple R10 native master accepted locally:", content, master.stat().st_size)
PY
