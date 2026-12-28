#!/usr/bin/env python3
"""Exact recovered V27 source keys from original source and independently
saved positive historical V27 source proof. No Blender, no old binaries.
This re-materializes actual known previous key bytes, not new local strict
or optical acceptance; source cache + old actual all39 proof still mandatory.
"""
import argparse,hashlib,json,os,resource
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
CACHE='6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb'
PINS={
 'actual_asymmetric_branch_collar_source.py':'fa424e4edc8cda0d3a1f20e6c60c3b5baf29c2c5762dc6dbf4fb1bd11e3adfc4',
 'actual_asymmetric_branch_collar_source_v12.py':'559ed8b22c6e120b79e5589c0ceaac08027ece221b0c563c4054675dcf1985c2',
 'actual_sweetgum_branch_collar_intersection_repair_v24.py':'1aa68371d2ff6bcecc9155bda9e850d4ddfb6d1b90cf74b891b2d71562d38a31',
 'actual_sweetgum_branch_collar_intersection_repair_v25_path.py':'c33348c415722abf2d75502574baaf51b5d8b65f849048a910e86806279c36d3',
 'replay_sweetgum_combined_branch_emergence_v26.py':'f94f471631bb7afa3b7224ee30515ae5b0798a543de90773a22e5c9d343ae862',
 'optimize_sweetgum_developmental_upper_collar_path_v27.py':'6d007ed3ec970b3e7a1f1d8e5482c61baabfe8bb7c821a5d4cdc7921d8eda83e',
 'replay_sweetgum_developmental_branch_v27_all28.py':'b25f98c3200f456c28451640cfb659a7720dedf674646978a68f04fdfa639e9b',
 'actual_ginkgo_branch_collar_intersection_repair_v21.py':'c6261aabdf53aed8e9fd7b02ed2d00cfbdbd702f86baea291bc22fe5598c9693',
 'diagnose_ginkgo_upper_collar_axial_folds_v4.py':'0f522ba62015b635a8a43cf336f1ed507e4194c78988e5262e8f1c05b640ec13',
 'Sweetgum-Actual-Asymmetric-Branch-Collar-V12-Source-Proof.json':'df3a327f813a82189b79d7159b181baa96c5b1db87aa684e3b62d85eefcd4c55',
 'Sweetgum-Actual-Seven-Branch-Collar-Intersection-Repair-V25-Path-Source-Proof.json':'601468fa4cb0018bcab01bfa4047630ffa2ffd326e33a7978b428d4da3a38b96',
 'Sweetgum-Actual-Combined-Branch-Emergence-V26-Source-Proof.json':'4986b3df837c7dfe66aa6214965ed3600d530d12f9c9db440f887669ec6930d0',
 'Sweetgum-Actual-Developmental-Upper-Collar-Path-V27-Source-Proof.json':'4f63838bf1c2e75afae6c6dedbb808ec6e89a0ddc8a85da2a3540c95ef3d9aad',
 'Sweetgum-V27-Actual-Cold-Replay-All28-Branch-Source-Proof.json':'d6216fb7903840a3e7c6c532a3b62c3955530e5eb11124f1f4455aa1cbe0f6f5',
 '../paired-native-source-reconstruction-basal-roots-v1/audit_exact_local_root_lifecycle.py':'3ee970df3049b6af5c55322d8c736005c55a71b07af53be3abf81a5e31e5a7b8',
 '../paired-native-source-reconstruction-basal-roots-v1/audit_reconstructed_basal_roots.py':'2d01b0f93301d70e444dcbe33fcb176c88393ebf1c55e701290dcc2b7aafeed1'
}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
def pin_all():
 for p,h in PINS.items():
  f=HERE/p;need(f.is_file() and not f.is_symlink() and sha(f)==h,'exact prior source dependency '+p)
def main():
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--scope',choices=('juvenile-key','all-keys'),required=True);p.add_argument('--permit',choices=('ROOT_COORDINATED_SWEETGUM_DEC28_V27_MOTHER_KEYS_ONLY',),required=True);a=p.parse_args()
 need(not a.out.exists() and a.out.parent.is_dir() and not a.out.parent.is_symlink(),'fresh local derived outputs only')
 os.sched_setaffinity(0,[min(os.sched_getaffinity(0))]);resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3));resource.setrlimit(resource.RLIMIT_FSIZE,(80000000,80000000));resource.setrlimit(resource.RLIMIT_CPU,(240,240))
 pin_all();need(sha(a.cache/'Reconstructed-Cambial-Source-Cache.json')==CACHE,'actual exact cold base cache')
 from actual_asymmetric_branch_collar_source import setup,digest
 from actual_sweetgum_branch_collar_intersection_repair_v24 import plans_for,PARAM
 from replay_sweetgum_developmental_branch_v27_all28 import replay
 prior=json.loads((HERE/'Sweetgum-V27-Actual-Cold-Replay-All28-Branch-Source-Proof.json').read_bytes())
 plan=json.loads((HERE/'Sweetgum-Actual-Developmental-Upper-Collar-Path-V27-Source-Proof.json').read_bytes())
 repair=json.loads((HERE/'Sweetgum-Actual-Seven-Branch-Collar-Intersection-Repair-V25-Path-Source-Proof.json').read_bytes())
 need(prior['actual_source_cache_sha256']==CACHE and not prior['held_new_actual_crossing_increases'] and len(prior['actual_source_keys'])==20 and len(prior['actual_39_date_all28_local_crossing_rows'])==39,'exact prior complete independent 20 key/39 source proof')
 need(plan['actual_source_cache_sha256']==CACHE and not plan['held_combined_new_increases'],'exact prior optimized source plan')
 ch,ages,keys,plans,_=setup(a.cache);need(ch==CACHE and len(ages)==20 and len(plans)==28,'all actual original source and 28 branch collar plans')
 trunk,rp=plans_for(a.cache,plans,len(keys[0]));sp=[x for x in plans if x[0]['id'] not in PARAM];need(len(rp)==7 and len(sp)==21,'exact distinct upper/lower V27 domains')
 a.out.mkdir(mode=0o700);rows=[]
 for i,age in enumerate(ages):
  if a.scope=='juvenile-key' and age!=.236:continue
  V=keys[i];rec=prior['actual_source_keys'][i];need(rec['age']==age and digest(V)==rec['actual_original_source_sha256'],'exact original key')
  B,W=replay(V,age,i,sp,trunk,rp,plan,repair)
  need(digest(B)==rec['actual_replayed_v26_sha256'] and digest(W)==rec['actual_replayed_v27_sha256'] and digest(W)==plan['source_key_rows'][i]['v27_sha256'],'independently regenerated exact prior V26/V27 key')
  need(W.shape==V.shape and W.dtype==np.float32 and np.isfinite(W).all(),'actual unchanged shape and finite material coordinates')
  need(int(np.count_nonzero(np.any(V!=W,axis=1)))==rec['actual_changed_source_vertices'],'exact original scoped coordinate change count')
  n='V27-Wood-Age-'+format(age,'.3f').replace('.','p')+'.f32le';f=a.out/n
  with f.open('xb') as h:h.write(np.ascontiguousarray(W,dtype='<f4').tobytes())
  need(f.stat().st_size==W.nbytes and sha(f)==rec['actual_replayed_v27_sha256'],'actual derived key disk readback exact to published prior')
  rows.append({'age':age,'original_sha256':digest(V),'v26_sha256':digest(B),'exact_v27_sha256':sha(f),'bytes':f.stat().st_size,'path':n});print(age,sha(f),flush=True)
 pin_all();need(len(rows)==(1 if a.scope=='juvenile-key' else 20),'exact requested key output count')
 j={'schema':'anuxeve.sweetgum.dec28-actual-v27-cold-mother-key-readback','exact_original_source_cache_sha256':CACHE,'scope':a.scope,'prior_independent_v27_39_date_source_proof_sha256':PINS['Sweetgum-V27-Actual-Cold-Replay-All28-Branch-Source-Proof.json'],'actual_regenerated_keys':rows,'all_requested_keys_exact':True,'native_executed':False,'historical_binary_recovery':False,'actual_new_strict_audit_executed':False,'claim_scope':'Actual V27 mother coordinate bytes independently rebuilt against saved prior full source proof, no new source contact or native/visual acceptance. Local derived arrays are not upload artifacts.'}
 f=a.out/'Sweetgum-Dec28-V27-Actual-Mother-Key-Reproduction-Receipt.json';f.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(f),len(rows),flush=True)
if __name__=='__main__':main()
