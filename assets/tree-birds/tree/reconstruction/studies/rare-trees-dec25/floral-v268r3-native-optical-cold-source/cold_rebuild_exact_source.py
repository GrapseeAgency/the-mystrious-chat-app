"""Independent cold rebuild of the V268R3 ordinary-source author chain
only, from exact restored immutable GitHub modules and four ordinary source
package manifests. No prior engine stage or native object is consumed.
"""
import argparse,hashlib,json,subprocess,sys,ast
from pathlib import Path
D=Path(__file__).resolve().parent
CHAIN=[
 ('floral-v268r-grounded-young-reconstruction-source','prepare_recovery_engine.py','--baseline','V268R-source-stage.json','ef7a8b6f2eef9e53d5d84ac3941c06fb38ac61fc49ec83ed4ea7fdbd5b62fc3e','c489c6b282829883991cfbc4ce40a501e49bab543d395d843cc28d2386e6bd47'),
 ('floral-v268r1-coupled-young-support-source','prepare_coupled_engine.py','--previous-engine','V268R1-source-stage.json','c0418ef7052dc6ff06726443cad6e8ffd1f6c492abacbabfb033d0d8910f2378','d9824a2a0e690f7ba7b33b7bea789bef5eda7eac036618e626979c81ff90c961'),
 ('floral-v268r2-living-site-mount-source','prepare_living_mount_engine.py','--previous-engine','V268R2-source-stage.json','4290ba10e5be86e4ce0967776624f4b961ff7efbddc9b8083db3aecd96b2b96a','96fcbe00a27ef1934ef74f78cb8564ce751f6304a780a2ab01b009ccfecf32e9'),
 ('floral-v268r3-raw-ring-fixed-owner-source','prepare_raw_ring_mount_engine.py','--previous-engine','V268R3-source-stage.json','7102604485660b3de0efc1f74c487c702a149dd68bd7af7cdc3468e14fdab520','947c4d10d7727337aeb2a575a6d4149f7fe244e6dba318a8f9fc68cbe41e5c87')
]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def exact(p,h):assert p.is_file() and not p.is_symlink() and sha(p)==h,str(p)

def main():
 p=argparse.ArgumentParser();p.add_argument('--rare-root',required=True,type=Path);p.add_argument('--output',required=True,type=Path);p.add_argument('--receipt',required=True,type=Path);a=p.parse_args()
 root=a.rare_root.resolve(strict=True);out=a.output.absolute();assert not out.exists() and not a.receipt.exists() and root not in out.parents and out not in root.parents
 initial=root/'floral-pair-engine-v2.3-root-ribs';assert initial.is_dir()
 # Verify all ordinary source before invoking any source prep.
 for n,s,flag,r,manifest_pin,script_pin in CHAIN:
  pack=root/n;exact(pack/'prepared-source-hashes.json',manifest_pin);exact(pack/s,script_pin)
 base=json.loads((root/CHAIN[0][0]/'prepared-source-hashes.json').read_text())
 for n,h in base['baseline_sha256'].items():exact(initial/n,h)
 out.mkdir(parents=True,exist_ok=False)
 previous=initial;proof=[]
 for i,(n,s,flag,receipt,mh,ph) in enumerate(CHAIN):
  pack=root/n;dst=out/f'engine-stage-{i}'
  # Ordinary deterministic source materialization only. No assets, local
  # Blender environment, user preferences or opaque data from old runtime.
  subprocess.run([sys.executable,'-B',str(pack/s),flag,str(previous),'--output',str(dst)],check=True,stdout=subprocess.DEVNULL)
  expected=json.loads((pack/'prepared-source-hashes.json').read_text())
  exact(dst/receipt,mh)
  assert set(x.name for x in dst.iterdir())==set(expected['prepared_source_sha256'])|{receipt}
  for fname,h in expected['prepared_source_sha256'].items():
   exact(dst/fname,h);ast.parse((dst/fname).read_text(),filename=fname)
  proof.append(dict(stage=i,source_package=n,previous_stage_source='immutable V2.3' if i==0 else f'fresh stage {i-1}',actual_stage_manifest_sha256=mh,actual_exact_prepared_source_count=len(expected['prepared_source_sha256']),actual_prepared_source_sha256=expected['prepared_source_sha256']))
  previous=dst
 result=dict(scope='Cold source-only reconstruction. All four actual source stages regenerated from exact immutable ordinary source only. No native Blender launch, prior stage use, or optical claim.',baseline_git_commit=base['baseline_github_commit'],actual_fresh_stages=proof,actual_final_stage_source_sha256=proof[-1]['actual_prepared_source_sha256'],old_native_or_prior_stage_inputs_used=False)
 a.receipt.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
 print('SEALED COLD REBUILD',sha(a.receipt),a.receipt.stat().st_size,flush=True)
if __name__=='__main__':main()
