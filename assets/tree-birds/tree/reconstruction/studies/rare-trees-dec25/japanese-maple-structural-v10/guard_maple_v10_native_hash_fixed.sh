#!/usr/bin/env bash
# V10 hash-literal correction only; exact existing forensic audit and cache reused; original native 120s author/75s
# independent stock readback, no render, transfer, retry or overwritten source.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25;test -n "${RARE_NATIVE_SLOT:-}"||exit 29
[ "$#" = 0 ]||exit 30
here="$(cd "$(dirname "$0")"&&pwd)";old="$base/japanese-maple-structural-v9";v81="$base/japanese-maple-structural-v8-1"
master="$base/japanese-maple/native-author-guarded-structural-v9-1/Japanese-Maple-Structural-V9-1.blend";prior="$base/japanese-maple/native-author-guarded-structural-v9-1/reopen-proof.json"
v81proof="$base/japanese-maple/native-author-guarded-structural-v8-1/reopen-proof.json"
v7master="$base/japanese-maple/native-author-structural-v7-neutral/Japanese-Maple-Structural-V7.blend";v7="$base/japanese-maple-structural-v7/author_structural_maple.py";v7proof="$base/japanese-maple/native-reopen-structural-v7-clean/reopen-proof.json";donor="$base/japanese-maple/maple-native-author-input.json"
optic="$base/japanese-maple/native-structural-scout-v91/root-adult-matched-v91";ray="$base/japanese-maple/native-v91-f366-ray-diagnostic/ray-proof.json";helper="$base/maple-metadata-proof/clean_native_fileselect_metadata.py";g="$base/no_network_native_exec.py"
for p in "$master" "$prior" "$v81proof" "$v7master" "$v7" "$v7proof" "$donor" "$optic/native-exposures.jsonl" "$optic/root-adult-matched-v91-f0366.png" "$ray" "$helper" "$g" /usr/bin/blender "$old/maple_v9_author_cached.py" "$old/maple_v9_skin.py" "$old/maple_v9_forensic.py" "$old/maple_v9_grass.py" "$old/maple_v9_material.py" "$old/forensic-source-expected.json" "$v81/maple_v8_author.py" "$v81/maple_v8_skin.py" "$v81/maple_v8_forensic.py" "$here/maple_v10_geometry.py" "$here/maple_v10_forensic.py" "$here/maple_v10_material.py" "$here/maple_v10_author_hash_fixed.py";do test -f "$p"&&test ! -L "$p";done
printf '%s %s\n' \
 0ca302fbc07001b29cf9b79d590fc1f35a3ce3f60b786b23040e6da0874f8823 "$master" \
 8763711789731cad6f980dd87813103972f0a30c6067abbba02869eab4fbe7a0 "$prior" \
 6b8f986466aab46a4e96822bd1899c154dcd3cafafa9c8b5b6176f893cc8d764 "$v81proof" \
 89d3d3ddeb3754b34eb299332d73e14178a568d82090f9338d1acb8cdd822e96 "$v7master" \
 275e22fff5942cf7ed72a74814072051d5f52e370d8c1e2ed3ec433b66802ec2 "$v7" \
 34f240e0c6cbb13aeddb3949a17482ceeb707ad4d23000d947de58805c6a7d90 "$v7proof" \
 d736387b4351199787e559cde7b13ef6c6ee1ee411cbbf667b8545fa3ec5892b "$donor" \
 498ce1da744e697e37f8d27210f7a64b2d33f816655bfd864d9d505195d40d2e "$optic/native-exposures.jsonl" \
 e31b0b3ce0c5c5aff5bdd58b45a6e5e92e430b74405595eee2a87997acb90f16 "$optic/root-adult-matched-v91-f0366.png" \
 048f89a24babf0e370bd12716f4e3f76e4df37243a4bed833cd51b96b77ae793 "$ray" \
 b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d "$helper" \
 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$g" \
 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender \
 1c38d814038e9bb55ac4ac8d971c67b7600e29062ff5dce3484fd0f22599d04c "$old/maple_v9_author_cached.py" \
 fa1fe0bc0b6ac13b6323c9fd685177d752b92adf52ecd84093b41713176216a9 "$old/maple_v9_skin.py" \
 fe599606178b7b50cb72685f5235496d4c68fb1f819bce245ef60e7d9e1734bf "$old/maple_v9_forensic.py" \
 484718a547435e32e0f45f51762b796f80be3a3e03f5dd769be2883e428af6ea "$old/maple_v9_grass.py" \
 59ae87047411c90e7c36630544fe0f7d31aefc798fc704040d99b4bd0312b2da "$old/maple_v9_material.py" \
 f391748e56e5357bc31c615b03068472a9f7cb387ff63b46dcba74538d32685b "$old/forensic-source-expected.json" \
 e02561c2925dce0cd32c938b65491fca18ec2c02029a77b88643d3f98d271171 "$v81/maple_v8_author.py" \
 d64c801f3cb741f2b35e1a07bfed7876fcb2f81f4824f303f5fac0656c3c45ba "$v81/maple_v8_skin.py" \
 878573ae6e91d39cb2587b438bb6d4c654ae6583edb1e9dcd47264644385d43b "$v81/maple_v8_forensic.py" \
 75aeae6ea4aea681a29dece8ddd3474fe939124c8f871f9ccd86bbc9f73ba386 "$here/maple_v10_geometry.py" \
 aa356c85c745b28864b05e8bc6db603cfd011b46e133f36e9a54d3ea76c31121 "$here/maple_v10_forensic.py" \
 cb87e9532a9c590de98d3f1458b1b2b4528e8a29e51173eb8d6bdde483e5154e "$here/maple_v10_material.py" \
 39cdb294e1da4c40052ea1c6e275e66d625c506963b4c43f44d24106944f3531 "$here/maple_v10_author_hash_fixed.py"|sha256sum --strict -c -
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000
failed="$base/japanese-maple/native-author-guarded-structural-v10";w="$base/japanese-maple/native-author-guarded-structural-v10-hash-fixed";cache="$base/japanese-maple/v10-native-expectations";test ! -e "$w"&&test ! -L "$w"&&test -d "$cache"&&test ! -L "$cache"
test ! -e "$failed/Japanese-Maple-Structural-V10.blend"&&test ! -e "$failed/author-proof.json"
printf '%s %s\n' d3786dc7e9feb92a103e92d15a222a1462d972decf492468552ae5d1927718d8 "$failed/author.log" 3e05496db7cedfbb4d214b8c678f30facad749d1bef7b228d75d979d117d4c07 "$here/maple_v10_author.py" cb626f762864d41ceb2cbdd7828acacef98600a3dec3732f5688b8aa82ab2f12 "$here/guard_maple_v10_native.sh"|sha256sum --strict -c -
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
pure="$failed/forensic-source-audit.json";ps=be431989b817a8472718fe4a2ce1fe4d84d846044f7bbe0623b5a2030e27e2e9
for p in "$pure" "$cache/wood-poses.f32" "$cache/grass-points.f32" "$cache/wood-faces.json";do test -f "$p"&&test ! -L "$p";done
test "$(stat -c %s "$pure")" = 75597
printf '%s %s\n' "$ps" "$pure" 900f248214de332cbe00d0ff986f3fe50e5635e3552fb70b866a52181818decd "$cache/wood-poses.f32" b1f90d6c8967faa5f327995b96c35eeb2628dff4230759f59ac115209f3746e7 "$cache/grass-points.f32" ee6f744e25995958c03c943dbdbbfdb43f1d440e1d6c8b2bf3c6d669c190799c "$cache/wood-faces.json"|sha256sum --strict -c -
runner(){
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || return 86
 lim=$1;shift
 /usr/bin/timeout --kill-after=9s "$lim" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup "$@"
}
out="$w/Japanese-Maple-Structural-V10.blend"
(
 flock -w 260 9
 date -u '+Maple V10 hash-corrected exact additive cambial seat/contour source author %FT%TZ'
 runner 120s --background "$master" --threads 2 --python-exit-code 17 -P "$here/maple_v10_author_hash_fixed.py" -- author "$base" "$pure" "$cache" "$out" "$w/author-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/author.log" 2>&1
test -s "$out"&&test -s "$w/author-proof.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/author.log"||exit 87
sha="$(sha256sum "$out"|cut -d' ' -f1)"
(
 flock -w 260 9
 printf '%s %s\n' "$sha" "$out" "$ps" "$pure"|sha256sum --strict -c -
 date -u '+Maple V10 hash-corrected exact independent source and actual slit ray/lifecycle readback %FT%TZ'
 runner 75s --background "$out" --threads 2 --python-exit-code 17 -P "$here/maple_v10_author_hash_fixed.py" -- verify "$base" "$pure" "$cache" "$w/reopen-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/reopen.log" 2>&1
test -s "$w/reopen-proof.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/reopen.log"||exit 87
python3 -B - "$w/author-proof.json" "$w/reopen-proof.json" "$sha" <<'PY'
import json,sys
a,b=[json.load(open(x))for x in sys.argv[1:3]]
assert a['native_sha256']==b['native_sha256']==sys.argv[3]and b['independent_reopen']
ignore=('independent_reopen','actual_native_root_growth_and_season_readback','actual_native_same_old_camera_slit_surface_rays')
assert {k:v for k,v in b.items()if k not in ignore}==a
assert len(b['actual_native_root_growth_and_season_readback'])==8 and len(b['actual_native_same_old_camera_slit_surface_rays'])==9
PY
printf '%s %s\n' 0ca302fbc07001b29cf9b79d590fc1f35a3ce3f60b786b23040e6da0874f8823 "$master" "$sha" "$out"|sha256sum --strict -c -
sha256sum "$out" "$pure" "$w/author-proof.json" "$w/reopen-proof.json" >"$w/EXACT_OUTPUTS.sha256"
cat "$w/EXACT_OUTPUTS.sha256"
