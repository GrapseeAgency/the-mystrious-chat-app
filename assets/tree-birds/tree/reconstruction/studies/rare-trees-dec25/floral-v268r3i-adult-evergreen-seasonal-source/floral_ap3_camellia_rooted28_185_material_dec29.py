"""Exact 185 original material/leaf field source, unchanged prior140
rows and45 physically qualified original donors from actual184 and
new2397 hinge proof. Existing held2186 remains explicitly separate.
No native claim."""
import json,hashlib
from pathlib import Path
import numpy as np
from floral_ap3_camellia_typed_crown140_compact_exact_dec29 import load,make_context,donor,fhash
from animation_plan import scale_rows,pioneer_rows
from camellia_leaf_surface import cam_leaf_state_bounds
D=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def material():
 prior=load('floral-ap3-camellia-typed-crown140-compact-material-dec29-proof.json','270fcf475a445d23b776bb8209246dcbd6794e985daf8552469b7c19158fa5c2');p184=load('floral-ap3-camellia-rooted28-184-composition-dec29-proof.json','a7b5c1f2df60d1bdf5dcfe5dbff2d67ef7974a000697b0c6a984b2fda49d6d4a');p2397=load('floral-ap3-camellia-core46-leaf2397-living-hinge-dec29-proof.json','25ae2099d8cd4c3eb54e339aa0c71a317cfc148edf35df88bd8044c70063423d');assert p2397['pass_local'];rows=list(prior['actual_actors']);old={x['name']:x for x in rows};new={x['name']:x for x in p184['actual_source_actors']if x['name']not in old};new['leaf-2397']=next(x for x in p2397['actual_actors']if x['name']=='leaf-2397');assert len(new)==45 and 'leaf-2186'not in new
 cfg,axes,sites,skin,M,org,rotation=make_context()
 for n,x in new.items():
  i=int(n[5:]);s=sites[i];g,L,k,w=donor(org,cfg,sites,M,i,188,rotation);assert k=='pioneer' and fhash(g.f)==x['faces_sha256'];reverse={v:k for k,v in M.items()};names=[reverse[j]for j in g.mi];vals={}
  for name,data in [('cam_leaf_metres',g.cam_leaf_metres),('cam_leaf_uv',g.cam_leaf_uv)]:
   arr=np.asarray([data.get(j,(0.,0.,0.))for j in range(len(g.v))],dtype='<f8');vals[name]=dict(count=len(data),float64_sha256=sha(arr.tobytes()),native_float32_sha256=sha(arr.astype('<f4').tobytes()))
  assert vals['cam_leaf_metres']['count']==vals['cam_leaf_uv']['count']>0
  rows.append(dict(name=n,original_site=i,original_axis=s['axis'],original_birth=s['birth'],original_station=s['station'],actual_source_scale=w,kind=k,actual_source_material_names_sha256=sha(json.dumps(names,separators=(',',':')).encode()),actual_material_names=sorted(set(names)),actual_leaf_local_fields=vals,actual_leaf_source_state=list(cam_leaf_state_bounds(scale_rows(pioneer_rows(s)))),actual_original_blade_count=g.leaf_count,world_sha256=x['world_sha256'],faces_sha256=x['faces_sha256']))
 assert len(rows)==len({r['name']for r in rows})==185 and rows[:140]==prior['actual_actors']
 return dict(scope='185 exact original material and leaf-local field rows; prior140 unchanged plus45 new physical source actors; original leaf2186 held separately; no native acceptance.',actual_actors=rows,world_sha256=prior['world_sha256'],faces_sha256=prior['faces_sha256'],native_acceptance=False)
if __name__=='__main__':
 p=material();o=D/'floral-ap3-camellia-rooted28-185-material-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(sha(o.read_bytes()),len(p['actual_actors']),sum(x['actual_original_blade_count']for x in p['actual_actors']))
