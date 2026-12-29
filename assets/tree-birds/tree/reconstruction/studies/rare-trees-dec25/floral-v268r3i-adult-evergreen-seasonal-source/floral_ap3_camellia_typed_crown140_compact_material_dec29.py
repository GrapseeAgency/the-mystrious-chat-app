"""Exact ordinary 134+6 original donor material closure. No repeated
nested geometry stage; independent original six donor templates, exact
material/leaf local arrays, and qualified physical same-date world rows."""
import json,hashlib
from pathlib import Path
import numpy as np
from floral_ap3_camellia_typed_crown140_compact_exact_dec29 import add_actors,load,make_context,donor,phash,fhash
from animation_plan import scale_rows,pioneer_rows
from camellia_leaf_surface import cam_leaf_state_bounds
D=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def material_rows():
 previous=load('floral-ap3-camellia-typed-crown134-native-donor-material-dec29-proof.json','68c33aae2f84747225e2acac1cd57dccbb8bc1f354199b4307a9a9bdbe7f3993')
 context=make_context();cfg,axes,sites,skin,M,org,rotation=context;groups,proof=add_actors(context);rows=list(previous['actual_actors'])
 for n,x in groups['pioneer_main_leader']['actors'].items():
  i=int(n[5:]);s=sites[i];g,L,k,w=donor(org,cfg,sites,M,i,188,rotation);assert k=='pioneer' and fhash(g.f)==fhash(x['faces']) and len(g.v)==len(x['points']);reverse={v:k for k,v in M.items()};m=[reverse[j]for j in g.mi];vals={}
  for name,data in [('cam_leaf_metres',g.cam_leaf_metres),('cam_leaf_uv',g.cam_leaf_uv)]:
   arr=np.asarray([data.get(j,(0.,0.,0.))for j in range(len(g.v))],dtype='<f8');vals[name]=dict(count=len(data),float64_sha256=sha(arr.tobytes()),native_float32_sha256=sha(arr.astype('<f4').tobytes()))
  assert vals['cam_leaf_metres']['count']==vals['cam_leaf_uv']['count']>0
  rows.append(dict(name=n,original_site=i,original_axis=s['axis'],original_birth=s['birth'],original_station=s['station'],actual_source_scale=w,kind=k,actual_source_material_names_sha256=sha(json.dumps(m,separators=(',',':')).encode()),actual_material_names=sorted(set(m)),actual_leaf_local_fields=vals,actual_leaf_source_state=list(cam_leaf_state_bounds(scale_rows(pioneer_rows(s)))),actual_original_blade_count=g.leaf_count,world_sha256=phash(x['points']),faces_sha256=fhash(x['faces'])))
 assert len(rows)==len({r['name']for r in rows})==140 and rows[:134]==previous['actual_actors']
 return dict(scope='All134 earlier original rows byte-exact plus six original pioneer donors with material names, metric/UV leaf arrays and exact same-date geometry; no native claim',actual_actors=rows,world_sha256=previous['world_sha256'],faces_sha256=previous['faces_sha256'],native_acceptance=False)
if __name__=='__main__':
 p=material_rows();o=D/'floral-ap3-camellia-typed-crown140-compact-material-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(sha(o.read_bytes()),len(p['actual_actors']),sum(x['actual_original_blade_count']for x in p['actual_actors']))
