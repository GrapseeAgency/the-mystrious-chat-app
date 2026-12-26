#!/usr/bin/env python3
"""Bind completed separately verified native R10C input only. No native launch."""
import argparse,json,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent;B=P.parent.parent;R=B/'paired-native-r9B-rooted-weathered-bark-convergence-source';O=B/'paired-native-r8L-stratified-live-bark-source-study/r9B-distinct-actual-bark-same-original-rays-source'
def info(p):
 assert p.is_file() and not p.is_symlink()
 with p.open('rb')as f:return {'bytes':p.stat().st_size,'sha256':hashlib.file_digest(f,'sha256').hexdigest()}
def main():
 a=argparse.ArgumentParser();a.add_argument('species',choices=('ginkgo',));a.add_argument('--master-sha',required=True);a.add_argument('--author-sha',required=True);a.add_argument('--author-guard-sha',required=True);a.add_argument('--stock-sha',required=True);a.add_argument('--stock-guard-sha',required=True);q=a.parse_args();k=q.species;mf=R/'source-manifest.json';assert info(mf)=={'bytes':45459,'sha256':'de2bfb6e858e1f885935d424d7048b6c21041df8999072b6d5973e7469c0af0a'};r=json.loads(mf.read_bytes())['species'][k];old=json.loads((O/f'{k}-actual-R9B-bark-band-config.json').read_bytes());base='autumn-gold-ginkgo-v52r10C-rooted-weathered-bark-native'if k=='ginkgo'else'american-sweetgum-v41r10C-rooted-weathered-bark-native';a=B/(base+'-author-first');s=B/'autumn-gold-ginkgo-v52r10C-composable-lifecycle-native-reopen-first';rn='R10C-Rooted-Weathered-Bark-Native-Guard-Receipt.json';files={}
 def pin(key,p,w=None):
  h=info(p)
  if isinstance(w,str):assert h['sha256']==w,(key,h,w)
  elif w is not None:assert h==w,(key,h,w)
  files[key]={'path':str(p.relative_to(B)),'pin':h}
 pin('source_manifest',mf,'de2bfb6e858e1f885935d424d7048b6c21041df8999072b6d5973e7469c0af0a');pin('master',a/r['new_master_name'],q.master_sha);pin('author',a/r['new_master_name'].replace('.blend','.author.json'),q.author_sha);pin('author_guard',Path(str(a)+'-state')/rn,q.author_guard_sha);pin('stock',s/'Native-Lifecycle-Readback.json',q.stock_sha);pin('stock_guard',Path(str(s)+'-state')/'R10C-Composable-Lifecycle-Native-Guard-Receipt.json',q.stock_guard_sha);sta=B/'autumn-gold-ginkgo-v52r10C-composable-static-native-reopen-first';pin('static_witness',sta/'Native-R10C-Static-Readback.json','9a488fd3a0a1295426dae5ab8e21b18119efb8886b8f3458acf7bbc803ea6398');pin('static_guard',Path(str(sta)+'-state')/'R10C-Composable-Static-Native-Guard-Receipt.json','51cd3b96f6f6025b391cd2b083ea458aa476ad4350ad9c55bd02d1854162f491');cc=B/'paired-native-r10C-composable-stock-source-study';pin('composable_wrapper',cc/'r10C_composable_native_stock.py','1d606ad36ef6d5241f6e7f6095c1fcd3be8316510897e6386279199a232234d0');pin('composable_guard',cc/'r10C_composable_stock_guard.py','6a8da29660c90a53fb41a6470294e16f4278b692c7162210755be7a9edfa30b7')
 for key in ('original_r8L_stock','plan','old_helper','previous_png','previous_receipt'):
  x=old['input_files'][key];pin(key,B/x['path'],x['pin'])
 x=old['input_files']['stock'];pin('prior_r9B_stock',B/x['path'],x['pin']);pre='autumn-gold-ginkgo-v52r9B-stratified-living-bark-native'if k=='ginkgo'else'american-sweetgum-v41r9B-stratified-living-bark-native';o=B/(pre+'-bark-band-diagnostic-f0506-first');p0=o/f'Cambial-{k}-R9B-bark-band-diagnostic-f0506.png';rece=o/'Native-Cambial-Review-Receipt.json'
 actual={'ginkgo':('5e345fc3e9b22ef434d558fccae84bf6b43349a2d5a49c1901b66c714b728103','c12a74770a6511f11d8db778c4319400a07aa47ddc37501fcf8170efeb523330'),'sweetgum':('0106dd5fb4ec07c25692eddb73228b8be98d7916714948ce62a2a65098672215','433acc2af1c1166a3820f88fb3c368884e8cd1a6aeed6305f9599cd77c33595a')}[k]
 pin('prior_bark_png',p0,actual[0]);pin('prior_bark_receipt',rece,actual[1]);pin('projection',P.parent/f'{k}-R10C-Decisive-Root-Crest-Bark-Original-Ray-Plan.json')
 z=json.loads((B/files['projection']['path']).read_bytes());ar=json.loads((B/files['author']['path']).read_bytes());rb=json.loads((B/files['stock']['path']).read_bytes());assert ar['actual_new_native_keys'][-1]['sha256']==rb['actual_new_native_keys'][-1]['sha256']==z['actual_proved_R10C_new_source_key_sha256']and ar['actual_true_crest_source_proof_sha256']==z['actual_R10C_source_gate_sha256'];c={'schema':'anuxeve.rare-tree.r10C-native-root-crest-bark-composable-stock-bound-inputs.v2','species':k,'input_files':files,'renderer':info(P.parent/'r10C_native_root_crest_bark_renderer.py'),'scope':'Independent actual R10C source, old actual root8spp and bark16spp comparison, exact same original f506 lens and native integer-ray ROI. Root and bark targeted new native candidate only. No whole tree/full quality acceptance.'};f=P/f'{k}-actual-R10C-root-crest-bark-config.json';f.open('x').write(json.dumps(c,sort_keys=True,indent=2)+'\n');out=P/f'root-run-{k}-r10C-root-crest-weathered-bark-local.sh';native=base+'-root-crest-bark-diagnostic-f0506-first';cmd=f'''#!/usr/bin/env bash
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
P="$B/{P.relative_to(B)}"
O="$B/{native}";T="$O-state"
test ! -e "$O";test ! -e "$T";mkdir -m 700 "$O" "$T"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$P/r10C_ginkgo_composable_root_crest_bark_guard.py" --config "$P/{f.name}" --config-sha {info(f)['sha256']} --authorization rare-r10C-exact-root-crest-weathered-bark-one-diagnostic-v1 --base "$B" --out "$O" --state "$T"
''';out.open('x').write(cmd);print(k,info(f),info(out),z['new_roi_pixels'],z['sample_ray_proxy_fraction_of_earlier_8spp_broad_native'],flush=True)
if __name__=='__main__':main()
