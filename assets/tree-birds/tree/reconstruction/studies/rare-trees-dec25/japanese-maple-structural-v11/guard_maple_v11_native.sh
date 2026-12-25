#!/usr/bin/env bash
# V11 exact additive generated fork/root/ground/cortex; unchanged 120s/75s
# author + stock independent reopen under original native safety caps.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25;test -n "${RARE_NATIVE_SLOT:-}"||exit 29
[ "$#" = 0 ]||exit 30
here="$(cd "$(dirname "$0")"&&pwd)";v9="$base/japanese-maple-structural-v9";v81="$base/japanese-maple-structural-v8-1";v10="$base/japanese-maple-structural-v10"
old="$base/japanese-maple/native-author-guarded-structural-v10-hash-fixed";master="$old/Japanese-Maple-Structural-V10.blend";prior="$old/reopen-proof.json";auth="$old/author-proof.json"
oldpure="$base/japanese-maple/native-author-guarded-structural-v10/forensic-source-audit.json";oldcache="$base/japanese-maple/v10-native-expectations"
v91master="$base/japanese-maple/native-author-guarded-structural-v9-1/Japanese-Maple-Structural-V9-1.blend";v91proof="$base/japanese-maple/native-author-guarded-structural-v9-1/reopen-proof.json"
v81proof="$base/japanese-maple/native-author-guarded-structural-v8-1/reopen-proof.json";v7master="$base/japanese-maple/native-author-structural-v7-neutral/Japanese-Maple-Structural-V7.blend";v7="$base/japanese-maple-structural-v7/author_structural_maple.py";v7proof="$base/japanese-maple/native-reopen-structural-v7-clean/reopen-proof.json";donor="$base/japanese-maple/maple-native-author-input.json"
optic="$base/japanese-maple/native-structural-scout-v10/root-adult-matched-v10";ray="$base/japanese-maple/native-v91-f366-ray-diagnostic/ray-proof.json";helper="$base/maple-metadata-proof/clean_native_fileselect_metadata.py";g="$base/no_network_native_exec.py"
cache="$base/japanese-maple/v11-native-expectations";pure="$cache/source-proof.json";ps=33a004036924bdab8d4412461e29b8b343d0976b48c742fad0dd52f8f750daf0
for p in "$master" "$prior" "$auth" "$oldpure" "$oldcache/wood-poses.f32" "$oldcache/wood-faces.json" "$oldcache/grass-points.f32" "$v91master" "$v91proof" "$v81proof" "$v7master" "$v7" "$v7proof" "$donor" "$optic/native-exposures.jsonl" "$optic/root-adult-matched-v10-f0366.png" "$optic/safe-archive/archive-receipt.json" "$ray" "$helper" "$g" /usr/bin/blender "$v9/maple_v9_author_cached.py" "$v9/maple_v9_skin.py" "$v9/maple_v9_forensic.py" "$v9/maple_v9_grass.py" "$v9/maple_v9_material.py" "$v9/forensic-source-expected.json" "$v81/maple_v8_author.py" "$v81/maple_v8_skin.py" "$v81/maple_v8_forensic.py" "$v81/maple_v8_material.py" "$v10/maple_v10_author_hash_fixed.py" "$v10/maple_v10_geometry.py" "$v10/maple_v10_material.py" "$v10/maple_v10_forensic.py" "$here/maple_v11_geometry.py" "$here/maple_v11_forensic.py" "$here/maple_v11_material.py" "$here/maple_v11_author.py" "$pure" "$cache/wood-poses.f32" "$cache/wood-faces.json" "$cache/grass-points.f32" "$cache/grass-topology.json" "$cache/bark-metric-chart.f32" "$cache/grass-tip-field.f32";do test -f "$p"&&test ! -L "$p";done
printf '%s %s\n' \
 5e20c6f0623c32af336b1cf7487128564436241a09608b82ff7ba5baef9d2db4 "$master" \
 38d9079666b1e3151fea54ae0b56b8041c99e60ee7cd06514575d30cb35128a7 "$prior" \
 31e439be4f7f4b28848ef12189ffaf12e42aeb5054ca660473e609c7efd3996a "$auth" \
 be431989b817a8472718fe4a2ce1fe4d84d846044f7bbe0623b5a2030e27e2e9 "$oldpure" \
 900f248214de332cbe00d0ff986f3fe50e5635e3552fb70b866a52181818decd "$oldcache/wood-poses.f32" \
 ee6f744e25995958c03c943dbdbbfdb43f1d440e1d6c8b2bf3c6d669c190799c "$oldcache/wood-faces.json" \
 b1f90d6c8967faa5f327995b96c35eeb2628dff4230759f59ac115209f3746e7 "$oldcache/grass-points.f32" \
 0ca302fbc07001b29cf9b79d590fc1f35a3ce3f60b786b23040e6da0874f8823 "$v91master" \
 8763711789731cad6f980dd87813103972f0a30c6067abbba02869eab4fbe7a0 "$v91proof" \
 6b8f986466aab46a4e96822bd1899c154dcd3cafafa9c8b5b6176f893cc8d764 "$v81proof" \
 89d3d3ddeb3754b34eb299332d73e14178a568d82090f9338d1acb8cdd822e96 "$v7master" \
 275e22fff5942cf7ed72a74814072051d5f52e370d8c1e2ed3ec433b66802ec2 "$v7" \
 34f240e0c6cbb13aeddb3949a17482ceeb707ad4d23000d947de58805c6a7d90 "$v7proof" \
 d736387b4351199787e559cde7b13ef6c6ee1ee411cbbf667b8545fa3ec5892b "$donor" \
 60d06d9fd0b4fcbf2b50c90e57949fab9c036737a11dc05771a68a0eb33c0f79 "$optic/native-exposures.jsonl" \
 debd2c576e197e80a0a6a029c0e06985d56d416154d9e26d4ec9de98ba577b41 "$optic/root-adult-matched-v10-f0366.png" \
 960a6271769c28663bb89620f322f9481849a3ccf1aba426316876a140894bed "$optic/safe-archive/archive-receipt.json" \
 048f89a24babf0e370bd12716f4e3f76e4df37243a4bed833cd51b96b77ae793 "$ray" \
 b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d "$helper" \
 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$g" \
 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender \
 1c38d814038e9bb55ac4ac8d971c67b7600e29062ff5dce3484fd0f22599d04c "$v9/maple_v9_author_cached.py" \
 fa1fe0bc0b6ac13b6323c9fd685177d752b92adf52ecd84093b41713176216a9 "$v9/maple_v9_skin.py" \
 fe599606178b7b50cb72685f5235496d4c68fb1f819bce245ef60e7d9e1734bf "$v9/maple_v9_forensic.py" \
 484718a547435e32e0f45f51762b796f80be3a3e03f5dd769be2883e428af6ea "$v9/maple_v9_grass.py" \
 59ae87047411c90e7c36630544fe0f7d31aefc798fc704040d99b4bd0312b2da "$v9/maple_v9_material.py" \
 f391748e56e5357bc31c615b03068472a9f7cb387ff63b46dcba74538d32685b "$v9/forensic-source-expected.json" \
 e02561c2925dce0cd32c938b65491fca18ec2c02029a77b88643d3f98d271171 "$v81/maple_v8_author.py" \
 d64c801f3cb741f2b35e1a07bfed7876fcb2f81f4824f303f5fac0656c3c45ba "$v81/maple_v8_skin.py" \
 878573ae6e91d39cb2587b438bb6d4c654ae6583edb1e9dcd47264644385d43b "$v81/maple_v8_forensic.py" \
 008206217e8c661b2428ffea8603ec082d83185ef866a9c874435eed0e26dbfe "$v81/maple_v8_material.py" \
 39cdb294e1da4c40052ea1c6e275e66d625c506963b4c43f44d24106944f3531 "$v10/maple_v10_author_hash_fixed.py" \
 75aeae6ea4aea681a29dece8ddd3474fe939124c8f871f9ccd86bbc9f73ba386 "$v10/maple_v10_geometry.py" \
 cb87e9532a9c590de98d3f1458b1b2b4528e8a29e51173eb8d6bdde483e5154e "$v10/maple_v10_material.py" \
 aa356c85c745b28864b05e8bc6db603cfd011b46e133f36e9a54d3ea76c31121 "$v10/maple_v10_forensic.py" \
 99213d64b5b5c8baff8cecd840b1fc0ba09493605bda510719f667cb6833facb "$here/maple_v11_geometry.py" \
 ae687a96846f0c3dcb779f264214a416c8562e45d28549cf8c104d24483942c6 "$here/maple_v11_forensic.py" \
 7e493e4e46469bc36a51585bbae40bad46525ca594911c43082013b19dd9ebea "$here/maple_v11_material.py" \
 4a462f011fabcfe42141650d259226f8c1f3b52c1b9cab790a1999b401f15520 "$here/maple_v11_author.py" \
 "$ps" "$pure" \
 e85a6ff1911ed4d5c66164ad7ade0a96aa5691ad839552f4aa002604fa771a52 "$cache/wood-poses.f32" \
 d6a3e3854d6a006f19416c80fe032614d2ee314240bcef5611af570b5c4005f2 "$cache/wood-faces.json" \
 e6a37dfc3a2b5e9dc9f98ff53dd8be8c95ded26da6496e03d3bc386eee9a93cf "$cache/grass-points.f32" \
 784f6eee0f4a89717cac8368775ea858771991ce8e6362d0e4efcb6dbbf5c3e2 "$cache/grass-topology.json" \
 ab9bef6af781e45f19cb9bc8919eb02be07efe03fe4d0d2535929a141608c1a4 "$cache/bark-metric-chart.f32" \
 fdda1151ee6e18f6dca2fdd1e7d01f6cdc09f56723e0eef407fc56825725ec32 "$cache/grass-tip-field.f32"|sha256sum --strict -c -
test "$(stat -c %s "$master")" = 28869218
test "$(stat -c %s "$pure")" = 66734
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000
# Full V11 source global-reference check; imports explicitly declared. No
# runtime/Blender use by this pure validation.
python3 -B - "$here" <<'PY'
import ast,symtable,builtins,sys
from pathlib import Path
for n in ('maple_v11_geometry.py','maple_v11_forensic.py','maple_v11_material.py','maple_v11_author.py'):
 s=(Path(sys.argv[1])/n).read_text();ast.parse(s);t=symtable.symtable(s,n,'exec')
 d={x.get_name()for x in t.get_symbols()if x.is_imported()or x.is_assigned()or x.is_namespace()}|set(dir(builtins))|{'__name__','__file__'}
 def check(t):assert not [(t.get_name(),x.get_name())for x in t.get_symbols()if x.is_global()and x.is_referenced()and x.get_name()not in d];[check(q)for q in t.get_children()]
 check(t)
PY
w="$base/japanese-maple/native-author-guarded-structural-v11";test ! -e "$w"&&test ! -L "$w";mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
runner(){
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || return 86
 lim=$1;shift
 /usr/bin/timeout --kill-after=9s "$lim" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup "$@"
}
out="$w/Japanese-Maple-Structural-V11.blend"
(
 flock -w 260 9
 date -u '+Maple V11 exact living generated fork and real root/grass/cortex source author %FT%TZ'
 runner 120s --background "$master" --threads 2 --python-exit-code 17 -P "$here/maple_v11_author.py" -- author "$base" "$pure" "$cache" "$out" "$w/author-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/author.log" 2>&1
test -s "$out"&&test -s "$w/author-proof.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/author.log"||exit 87
sha="$(sha256sum "$out"|cut -d' ' -f1)"
(
 flock -w 260 9
 printf '%s %s\n' "$sha" "$out" "$ps" "$pure"|sha256sum --strict -c -
 date -u '+Maple V11 exact independent growth/season source and prior-nine-ray continuity readback %FT%TZ'
 runner 75s --background "$out" --threads 2 --python-exit-code 17 -P "$here/maple_v11_author.py" -- verify "$base" "$pure" "$cache" "$w/reopen-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/reopen.log" 2>&1
test -s "$w/reopen-proof.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/reopen.log"||exit 87
python3 -B - "$w/author-proof.json" "$w/reopen-proof.json" "$sha" <<'PY'
import json,sys
a,b=[json.load(open(x))for x in sys.argv[1:3]]
assert a['native_sha256']==b['native_sha256']==sys.argv[3]and b['independent_reopen']
ignore=('independent_reopen','actual_native_root_growth_and_season_readback','actual_native_same_nine_ray_first_surfaces_exact','actual_native_new_local_fork_and_real_foreground_rays')
assert {k:v for k,v in b.items()if k not in ignore}==a
assert len(b['actual_native_root_growth_and_season_readback'])==8 and len(b['actual_native_same_nine_ray_first_surfaces_exact'])==9 and len(b['actual_native_new_local_fork_and_real_foreground_rays'])==3
PY
printf '%s %s\n' 5e20c6f0623c32af336b1cf7487128564436241a09608b82ff7ba5baef9d2db4 "$master" "$sha" "$out"|sha256sum --strict -c -
sha256sum "$out" "$pure" "$w/author-proof.json" "$w/reopen-proof.json" >"$w/EXACT_OUTPUTS.sha256"
cat "$w/EXACT_OUTPUTS.sha256"
