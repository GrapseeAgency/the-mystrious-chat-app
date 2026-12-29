"""Exact same-date rooted28/225 source from previously qualified185 and
actual 40 individual upper juvenile donor seats. Original held2186
preserved and remains explicitly separate. Reconstruct actual original
world/face and source fields from ordinary receipt/geometry, not large
binary or split generated JSON. No native/optical/lifecycle acceptance."""
import json,hashlib
from pathlib import Path
import numpy as np
from floral_ap3_camellia_core46_leaf2397_exact_dec29 import qualified_diagnostic as prior
from floral_ap3_camellia_typed_crown140_compact_exact_dec29 import load,donor,phash,fhash
from floral_ap3_camellia_typed_lossless_source_pack_dec29 import raw64
from floral_ap3_camellia_rooted28_185_material_dec29 import material as prior_material
from animation_plan import scale_rows,upper_individual_leaf_rows
from camellia_leaf_surface import cam_leaf_state_bounds
D=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def source():
 V,F,groups,held,ctx,base=prior();cfg,axes,sites,skin,M,org,rotation=ctx
 p=load('floral-ap3-camellia-upper-juvenile7-actualrings-f188-dec29-proof.json','d2c51e1e43b6c6f4d73cdc58d1eb373bbcdddbe2dffd12230ccfd1706ec4fbe1');old=load('floral-ap3-camellia-rooted28-185-composition-dec29-proof.json','ed5d12d3eb4f6e6ab6b2c8a5d76e818575c76e8236e731e952a15c1ad03fda65')
 assert p['pass_local'] and raw64(V)==old['actual_source_wood_float64_sha256'] and phash(V)==p['world_sha256']==old['world_sha256'] and fhash(F)==p['faces_sha256']==old['faces_sha256']
 earlier={n:x for g in groups.values()for n,x in g['actors'].items()};assert len(earlier)==185 and set(held)=={'leaf-2186'};oldrows={r['name']:r for r in old['actual_source_actors']};assert all(raw64(x['points'])==oldrows[n]['actual_float64_sha256']and phash(x['points'])==oldrows[n]['world_sha256']and fhash(x['faces'])==oldrows[n]['faces_sha256']for n,x in earlier.items());assert raw64(held['leaf-2186']['points'])==old['held_originals'][0]['actual_float64_sha256']
 new={}
 for r in p['actual_actors']:
  n=r['name'];m=p['actual_new_mounts'][n];i=m['original_site'];s=sites[i];g,L,k,w=donor(org,cfg,sites,M,i,188,rotation);assert k=='upper' and w==m['original_scale'] and s['station']==m['original_station'] and s['birth']==m['original_birth'] and s['axis']==m['original_axis'];x=m['actual_material_mount'];pivot=L[:6].mean(0);Q=L+(np.asarray(x['actual_center'])+np.asarray(x['radial'])*(x['radius_m']-x['inset_m'])-pivot);assert phash(Q)==r['world_sha256'] and fhash(g.f)==r['faces_sha256'];new[n]=dict(points=Q,faces=g.f)
 assert len(new)==40 and set(new).isdisjoint(earlier)and set(new).isdisjoint(held);groups['juvenile7_upper40']=dict(actors=new)
 return V,F,groups,held,ctx,base
def material(context,new):
 old=prior_material();b=(json.dumps(old,sort_keys=True,indent=2)+'\n').encode();assert len(b)==256860 and sha(b)=='7a27cc881c888c4adcb287d1a223be1abcf4479acbfb5e9f5ba917730d5f849b'
 cfg,axes,sites,skin,M,org,rotation=context;rows=list(old['actual_actors'])
 for n,x in new.items():
  i=int(n[5:]);s=sites[i];g,L,k,w=donor(org,cfg,sites,M,i,188,rotation);assert k=='upper' and fhash(g.f)==fhash(x['faces']) and len(g.v)==len(x['points']);reverse={v:k for k,v in M.items()};names=[reverse[j]for j in g.mi];vals={}
  for name,data in [('cam_leaf_metres',g.cam_leaf_metres),('cam_leaf_uv',g.cam_leaf_uv)]:
   arr=np.asarray([data.get(j,(0.,0.,0.))for j in range(len(g.v))],dtype='<f8');vals[name]=dict(count=len(data),float64_sha256=sha(arr.tobytes()),native_float32_sha256=sha(arr.astype('<f4').tobytes()))
  assert vals['cam_leaf_metres']['count']==vals['cam_leaf_uv']['count']>0
  rows.append(dict(name=n,original_site=i,original_axis=s['axis'],original_birth=s['birth'],original_station=s['station'],actual_source_scale=w,kind=k,actual_source_material_names_sha256=sha(json.dumps(names,separators=(',',':')).encode()),actual_material_names=sorted(set(names)),actual_leaf_local_fields=vals,actual_leaf_source_state=list(cam_leaf_state_bounds(scale_rows(upper_individual_leaf_rows(s)))),actual_original_blade_count=g.leaf_count,world_sha256=phash(x['points']),faces_sha256=fhash(x['faces'])))
 assert len(rows)==len({x['name']for x in rows})==225 and rows[:185]==old['actual_actors']
 return dict(scope='225 original exact material and leaf-local metric/UV/source state rows; previous185 intact, additional40 true upper juvenile actors, held2186 remains separate; no native claim',actual_actors=rows,world_sha256=old['world_sha256'],faces_sha256=old['faces_sha256'],native_acceptance=False)
def proof():
 V,F,groups,held,ctx,base=source();A={n:x for g in groups.values()for n,x in g['actors'].items()};m=material(ctx,groups['juvenile7_upper40']['actors']);rows={r['name']:r for r in m['actual_actors']};assert len(A)==225 and set(A)==set(rows) and all(phash(x['points'])==rows[n]['world_sha256']and fhash(x['faces'])==rows[n]['faces_sha256']for n,x in A.items());b=(json.dumps(m,sort_keys=True,indent=2)+'\n').encode()
 return dict(scope='Compact ordinary exact 225 original geometry and authentic material source; prior185 raw coordinate arrays intact, original held2186 exact. All40 extra actual foliage donors physically qualified against full prior186 actors, and each other, both original fans. Actual remaining84 visible actors=83 foliage+1 nonleaf. No native/whole canopy/lifecycle/optical claim.',actual_branch_count=28,actual_source_actor_count=225,actual_original_blades=sum(r['actual_original_blade_count']for r in rows.values()),actual_remaining_original_visible_actors=84,actual_remaining_original_visible_foliage=83,actual_remaining_original_visible_nonleaf=1,actual_source_wood_float64_sha256=raw64(V),world_sha256=phash(V),faces_sha256=fhash(F),actual_generated_material_bytes=len(b),actual_generated_material_sha256=sha(b),actual_actors=[dict(name=n,actual_world_float64_sha256=raw64(x['points']),world_sha256=phash(x['points']),faces_sha256=fhash(x['faces']),actual_material_row_sha256=sha(json.dumps(rows[n],sort_keys=True,separators=(',',':')).encode()))for n,x in sorted(A.items())],held_originals=[dict(name=n,actual_world_float64_sha256=raw64(x['points']),world_sha256=phash(x['points']),faces_sha256=fhash(x['faces']),not_retired=True)for n,x in held.items()],native_acceptance=False)
if __name__=='__main__':
 p=proof();o=D/'floral-ap3-camellia-rooted28-225-compact-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(sha(o.read_bytes()),p['actual_source_actor_count'],p['actual_original_blades'],p['actual_generated_material_sha256'])
