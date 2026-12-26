#!/bin/bash
# One actual matched candidate macro after exact native author, stock reopen
# and actual original baseline. Same root-owned bounded native slot, no save.
set -euo pipefail
umask 077
test "$#" -eq 7;slug="$1";scope="$2";M="$3";A="$4";R="$5";BR="$6";BG="$7"
case "$scope" in root|combined) ;;*)exit 64;;esac
for q in "$M" "$A" "$R" "$BR" "$BG";do [[ "$q" =~ ^[0-9a-f]{64}$ ]];done
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)";base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
bedfolder="$base/structural-realism/jacaranda-v33-opaque-continued-bed-study"
case "$slug" in
 jac)
  d="$base/cerrado-jacaranda-study/v33-opaque-bed-root-crest-$scope-author-attempt1";master="$d/cerrado-jacaranda-native-v33-opaque-bed-root-crest-$scope-study.blend"
  baseline_root="$base/cerrado-jacaranda-study/v33-opaque-continued-bed-rna-v2-author-attempt2/native-original-root-crest-macro-attempt1"
  bed="$bedfolder/jacaranda-v33-actual-opaque-bed-candidate-proof.json";B=b8388435440b8b2c5b025e81e127f0351c15d475e3619fd66ced60408387eac4
  P=71123066439ed7feff760e8b02e59beacee8ec1bbab924215f737836b805a56b;;
 silk)
  d="$base/persian-silk-tree/v42-root-crest-$scope-author-attempt1";master="$d/persian-silk-tree-native-v42-root-crest-$scope-study.blend"
  baseline_root="$base/persian-silk-tree/v42-supported-emergence-clean-native-source/native-original-root-crest-macro-attempt1"
  bed="$bedfolder/persian-v42-actual-bed-and-camera-limit-proof.json";B=a335d2461e0a060a8f72e5bd348f851541b4e73762997a301e60624a353ad1ad
  P=41d124ca8d379e390785a1af12c752af7b4e3ae5e4ed9cc26daedbdaeb6fb5f9;;
 *)exit 64;;
esac
stock="$d/independent-stock-root-crest-$scope-attempt1/native-root-crest-stock-reopen.json"
baseline="$baseline_root/frames/$slug-original-root-crest-macro.json";baselinegeom="$baseline_root/frames/$slug-original-root-crest-macro-geometry.json"
author="${master%.blend}.author.json";plan="$work/actual-root-crest-macro-plan-attempt1/$slug-fixed-root-crest-macro-camera-plan.json"
src="$work/render_actual_candidate_root_crest_macro.py";helper="$bedfolder/author_jac_v33_opaque_continued_bed_study_rna_v2.py"
guard="$base/no_network_official_blender_432_exec.py";binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
out="$d/native-candidate-root-crest-$scope-macro-attempt1";stem="$slug-$scope-candidate-root-crest-macro"
lock=/tmp/anuxeve-native.lock;test -f "$lock";test ! -L "$lock"
verify(){
 for p in "$master" "$author" "$plan" "$stock" "$bed" "$src" "$helper" "$guard" "$binary" "$baseline" "$baselinegeom";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' "$M" "$master" "$A" "$author" "$P" "$plan" "$R" "$stock" "$B" "$bed" "$BR" "$baseline" "$BG" "$baselinegeom" \
 '1e8cd13b527c84d2537e6ffc59769d904e148ad6be907aa152f71cda44919681' "$src" \
 '05e4906f082cee31898b9f0b40cdae11fe5a863e851f5157140902ff16aa0a0b' "$helper" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" |sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared native lane busy; no candidate root macro render';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m700 "$out";mkdir -m700 "$out/home" "$out/tmp" "$out/cache" "$out/config" "$out/frames"
 trap 'date -u "+Candidate root macro native lane released %FT%TZ"' EXIT
 date -u '+Candidate root macro native lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$src" -- "$slug" "$scope" "$M" "$A" "$plan" "$stock" "$R" "$bed" "$baseline" "$BR" "$baselinegeom" "$BG" "$out/frames"
 } >"$out/native-render.log" 2>&1
 verify
 /usr/bin/python3 -B - "$out/frames" "$stem" "$M" "$A" "$P" "$R" "$scope" "$BR" "$BG" <<'PY'
from pathlib import Path
import json,hashlib,sys
p=Path(sys.argv[1]);s=sys.argv[2];r=json.loads((p/(s+'.json')).read_text());g=p/(s+'-geometry.json');raw=p/(s+'.png')
def h(x):
 with x.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert [r[k]for k in ('native_source_sha256','native_author_sha256','actual_fixed_macro_plan_sha256','actual_native_candidate_stock_sha256','actual_author_scope','actual_baseline_receipt_sha256','actual_baseline_geometry_receipt_sha256')]==sys.argv[3:]
assert r['actual_native_geometry_sha256']==h(g)and r['raw_native_png_sha256']==h(raw)
assert r['dimensions']==[512,512] and r['samples']==16 and r['native_seed']==579 and r['native_denoising']=='OPENIMAGEDENOISE'
assert r['source_actor_omissions']==0 and not r['source_scene_saved'] and r['only_temporary_native_camera_and_render_settings_changed']
q=json.loads(g.read_text());assert len(q['actual_nine_native_soil_hits'])==9 and len(q['actual_root_and_basal_native_geometry'])==7
PY
 sha256sum "$out/frames/$stem.png" "$out/frames/$stem.json" "$out/frames/$stem-geometry.json" >"$out/EXACT_OUTPUTS.sha256";cat "$out/EXACT_OUTPUTS.sha256"
) 9<>"$lock"
