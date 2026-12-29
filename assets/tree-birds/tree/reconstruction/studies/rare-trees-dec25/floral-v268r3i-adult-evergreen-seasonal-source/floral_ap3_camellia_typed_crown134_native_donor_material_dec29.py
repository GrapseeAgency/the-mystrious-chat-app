"""Source-only original f188 donor material and leaf-local field recipe.
Actual current geometry remains typed exact, with original donor
polygon materials and authentic local per-leaf attributes, not flat cards."""
import json,hashlib,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
from floral_ap3_camellia_coherent_young_stage_source_v6_dec28 import make_context,donor
from floral_ap3_camellia_typed_rooted_crown_dec29 import source as rooted
from floral_ap3_camellia_typed_main_leader_original_foliage_dec29 import source as upper
def source():
 V,F,groups,old,new,detail,skin=upper();groups["main_leader20"]=dict(actors=new);return V,F,groups,detail,None
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from animation_plan import scale_rows,upper_individual_leaf_rows,pioneer_rows,foliage_rows
from camellia_leaf_surface import cam_leaf_state_bounds
def sha(b):return hashlib.sha256(b).hexdigest()
def actor_context(V,F,groups):
 cfg,axes,sites,skin,M,org,rotation=make_context();A={n:x for v in groups.values()for n,x in v['actors'].items()};assert len(A)==134;all_rows=[]
 for n,x in A.items():
  assert n.startswith('leaf-');i=int(n[5:]);s=sites[i];g,L,k,w=donor(org,cfg,sites,M,i,188,rotation);assert fhash(g.f)==fhash(x['faces'])and len(g.v)==len(x['points']);reverse={v:k for k,v in M.items()};m=[reverse[j]for j in g.mi];assert len(m)==len(g.f)
  vals={}
  for name,data in [('cam_leaf_metres',g.cam_leaf_metres),('cam_leaf_uv',g.cam_leaf_uv)]:
   arr=np.asarray([data.get(j,(0.,0.,0.))for j in range(len(g.v))],dtype='<f8');vals[name]=dict(count=len(data),float64_sha256=sha(arr.tobytes()),native_float32_sha256=sha(arr.astype('<f4').tobytes()))
  assert vals['cam_leaf_metres']['count']==vals['cam_leaf_uv']['count']>0
  rows=scale_rows(upper_individual_leaf_rows(s)if k=='upper'else pioneer_rows(s)if k=='pioneer'else foliage_rows(s));state=cam_leaf_state_bounds(rows)
  all_rows.append(dict(name=n,original_site=i,original_axis=s['axis'],original_birth=s['birth'],original_station=s['station'],actual_source_scale=w,kind=k,actual_source_material_names_sha256=sha(json.dumps(m,separators=(',',':')).encode()),actual_material_names=sorted(set(m)),actual_leaf_local_fields=vals,actual_leaf_source_state=list(state),actual_original_blade_count=g.leaf_count,world_sha256=phash(x['points']),faces_sha256=fhash(x['faces'])))
 return all_rows
if __name__=='__main__':
 V,F,groups,meta,base=source();rows=actor_context(V,F,groups);p=dict(scope='Original 134 actual source actor face materials, leaf-local metric geometry fields and current original growth state; native source-only, not optical or lifecycle acceptance',actual_actors=rows,world_sha256=phash(V),faces_sha256=fhash(F),native_acceptance=False);o=D/'floral-ap3-camellia-typed-crown134-native-donor-material-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(sha(o.read_bytes()),len(rows),sum(x['actual_original_blade_count']for x in rows),flush=True)
