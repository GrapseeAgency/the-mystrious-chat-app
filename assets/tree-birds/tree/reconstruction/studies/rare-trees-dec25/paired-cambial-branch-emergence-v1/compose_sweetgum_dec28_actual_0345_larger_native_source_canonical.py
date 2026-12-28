"""Exact float32-world composition; original float64 diagnostic bounds and held native retained.
Geometry remains identically pinned, canonical bounds reduce exact float32 world bytes.
No numeric tolerances, no source/native restart."""
import argparse, json
from pathlib import Path
import numpy as np
from compose_sweetgum_dec28_actual_0345_larger_native_source import compose, manifest, dig, proof, sha, need
D=Path(__file__).resolve().parent
ORIGINAL='14eb77fc98b123eb99214d574c9122ea752f562889b2ed288787ba286e554845'
HELD_GUARD='dde48e260098d2e7b1f90b4fb5e4d88c8034250d02a1444cb933593ca9018833'
HELD_LOG='8952b2ee4d65ebfa6531704dafa00987c56934ff65ae8d143543f9a6ba639a57'
def canonical_manifest(*x):
 V,off,flat,mat,fid,bfields,grass,actors=x
 j=manifest(*x);orig=proof('Sweetgum-Dec28-Actual-0345-Larger-Native-Source-Composition.json',ORIGINAL)
 for current,old,a in zip(j['actual_leaf_actor_rows'],orig['actual_leaf_actor_rows'],actors,strict=True):
  # Source identity, clocks, rest matrices, exact geometry bytes, colors and all other metadata are still bit/exact requirements.
  old_bound=old['actual_source_world_bounds_m'];current.pop('actual_source_world_bounds_m');base={k:v for k,v in old.items()if k!='actual_source_world_bounds_m'}
  need(current==base,'non-diagnostic source row mismatch')
  r=a['row'];P=np.asarray(a['vertices']*a['weight']@a['matrix'].T+V[r['host']],dtype='<f4')
  need(dig(P,'<f4')==old['actual_source_world_sha256'],'exact original native source world bytes, not rounded substitute')
  current['actual_source_world_float32_bounds_m']=[P.min(0).tolist(),P.max(0).tolist()];current['original_primary_runtime_float64_diagnostic_bounds_m']=old_bound
 need({k:v for k,v in j.items()if k!='actual_leaf_actor_rows'}=={k:v for k,v in orig.items()if k!='actual_leaf_actor_rows'},'exact all original source manifests and physical scope')
 j['schema']='anuxeve.sweetgum.dec28.actual_0345_larger_native_source_canonical_composition'
 j['actual_immutable_original_diagnostic_manifest_sha256']=ORIGINAL;j['actual_immutable_original_native_author_hold']={'guard_sha256':HELD_GUARD,'native_log_sha256':HELD_LOG,'exit':17,'scene_mutated':False}
 j['bounds_contract']='Canonical exact float32 world coordinates are the same exact source world byte SHA already required by original proof. Original full-float64 primary runtime diagnostic bounds retained per actor as provenance, not a geometry acceptance substitute. No tolerance.'
 return j
def main():
 p=argparse.ArgumentParser()
 for n in ('cold','anchor','key','donordir','barkdir','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh distinct canonical receipt');x=compose(a.cold,a.anchor,a.key,a.donordir,a.barkdir);j=canonical_manifest(*x)
 with a.out.open('x')as fp:json.dump(j,fp,indent=2,sort_keys=True);fp.write('\n')
 print(sha(a.out),j['actual_visible_leaf_count'],j['actual_scoped_physical_target_count'],flush=True)
if __name__=='__main__':main()
