"""Exact ordinary living 33/239 current-date source, five true tertiary
branches and terminal evergreen sprays; source correction proof used
to reconstruct actual wood, old leaf2235 root seat and original
anatomical material without large generated payload. Old rooted234 is
immutable, ten unresolved old actors retained as exact source."""
import json,hashlib,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/"ap3-integrated-engine-source"))
import numpy as np
from floral_ap3_camellia_parent72_tertiary_living_v3_dec29 import source as living
from floral_ap3_camellia_typed_crown140_compact_exact_dec29 import load,make_context,donor,phash,fhash
from floral_ap3_camellia_typed_lossless_source_pack_dec29 import raw64
from floral_ap3_camellia_rooted28_234_compact_dec29 import material as oldmaterial
from animation_plan import scale_rows,foliage_rows
from camellia_leaf_surface import cam_leaf_state_bounds
D=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def source():
 C,H,W,V,F,G,R,host,old,new,mounts,meta,prior,notes=living()
 p=load('floral-ap3-camellia-parent72-tertiary-living-v3-f188-dec29-proof.json','0553e7f12f0d67a51d2fca46aca51c318e704e750f964f47b7bf5e172d8349b4');prev=load('floral-ap3-camellia-rooted28-234-compact-dec29-proof.json','76b2a0b6cbf78fe3cd1045e1b14c5138c7e11dbdff2522a6285acf37f36ad430');assert p['pass_local'] and phash(V)==p['new_world']and fhash(F)==p['new_faces']and phash(C)==prev['world_sha256'] and fhash(H)==prev['faces_sha256'] and raw64(C)==prev['actual_source_wood_float64_sha256'] and np.array_equal(C,V[:len(C)])
 rows={r['name']:r for r in prev['actual_actors']};heldrows={r['name']:r for r in prev['held_originals']};assert set(prior)==set(rows)|set(heldrows);held={n:prior[n]for n in heldrows}
 assert all(raw64(x['points'])==heldrows[n]['actual_world_float64_sha256']and phash(x['points'])==heldrows[n]['world_sha256'] and fhash(x['faces'])==heldrows[n]['faces_sha256']for n,x in held.items())
 A={n:prior[n]for n in rows};assert all(raw64(x['points'])==rows[n]['actual_world_float64_sha256'] and phash(x['points'])==rows[n]['world_sha256'] and fhash(x['faces'])==rows[n]['faces_sha256']for n,x in A.items()if n!='leaf-2235')
 x=A['leaf-2235'];shift=np.asarray(notes['leaf2235']['actual_root_translation_m']);assert np.linalg.norm(shift)<2e-8 and fhash(x['faces'])==rows['leaf-2235']['faces_sha256'];assert p['actual_living_corrections']==notes
 rr={r['name']:r for r in p['actual_actors']};assert len(new)==5 and all(phash(x['points'])==rr[n]['world_sha256'] and fhash(x['faces'])==rr[n]['faces_sha256']for n,x in new.items());assert set(A).isdisjoint(new);A.update(new);assert len(A)==239
 return V,F,A,held,meta,notes
def material(A):
 # Geometry-independent original full earlier material source can be
 # reconstructed from actual known actor identities and local templates.
 ctx=make_context();cfg,axes,sites,skin,M,org,rotation=ctx
 p40=load('floral-ap3-camellia-upper-juvenile7-actualrings-f188-dec29-proof.json','d2c51e1e43b6c6f4d73cdc58d1eb373bbcdddbe2dffd12230ccfd1706ec4fbe1');p9=load('floral-ap3-camellia-crown-remaining-juvenile18-dec29-proof.json','3783ce204d0227407ad01aa814156effa3e1d1a3a509bc439709eef7868f04f1');q40={x['name']:A[x['name']]for x in p40['actual_actors']};good={n for n in p9['checks'][0]['actual_actor_rows']if all(x['actual_actor_rows'][n]['pass_local']for x in p9['checks'])};q9={n:A[n]for n in p9['actual_new_mounts']if n in good};assert len(q40)==40 and len(q9)==9
 # Preserve order used by the original 234 source recipe.
 old=oldmaterial(ctx,{'juvenile7_upper40':dict(actors=q40),'juvenile_sprays_and_pioneer9':dict(actors=q9)});b=(json.dumps(old,sort_keys=True,indent=2)+'\n').encode();assert len(b)==324346 and sha(b)=='35becc2585964a0a0eda95b52d8df3fb593499904c191b3423157c7ebe4bef20'
 rows=list(old['actual_actors']);prior={x['name'] for x in rows};next(x for x in rows if x['name']=='leaf-2235')['world_sha256']=phash(A['leaf-2235']['points'])
 for n,x in A.items():
  if n in prior:continue
  i=int(n[5:]);s=sites[i];g,L,k,w=donor(org,cfg,sites,M,i,188,rotation);assert k=='foliage' and fhash(g.f)==fhash(x['faces']) and len(g.v)==len(x['points']);reverse={v:k for k,v in M.items()};names=[reverse[j]for j in g.mi];vals={}
  for name,data in [('cam_leaf_metres',g.cam_leaf_metres),('cam_leaf_uv',g.cam_leaf_uv)]:
   ar=np.asarray([data.get(j,(0.,0.,0.))for j in range(len(g.v))],dtype='<f8');vals[name]=dict(count=len(data),float64_sha256=sha(ar.tobytes()),native_float32_sha256=sha(ar.astype('<f4').tobytes()))
  assert vals['cam_leaf_metres']['count']==vals['cam_leaf_uv']['count']>0
  rows.append(dict(name=n,original_site=i,original_axis=s['axis'],original_birth=s['birth'],original_station=s['station'],actual_source_scale=w,kind=k,actual_source_material_names_sha256=sha(json.dumps(names,separators=(',',':')).encode()),actual_material_names=sorted(set(names)),actual_leaf_local_fields=vals,actual_leaf_source_state=list(cam_leaf_state_bounds(scale_rows(foliage_rows(s)))),actual_original_blade_count=g.leaf_count,world_sha256=phash(x['points']),faces_sha256=fhash(x['faces'])))
 assert len(rows)==len({x['name']for x in rows})==239
 return dict(scope='Actual 239 original donor material/leaf state rows; five true tertiary sprays plus existing old leaf2235 actual seat update only; no native acceptance.',actual_actors=rows,native_acceptance=False)
def proof():
 V,F,A,held,meta,notes=source();m=material(A);rows={r['name']:r for r in m['actual_actors']};assert set(A)==set(rows) and all(phash(x['points'])==rows[n]['world_sha256'] and fhash(x['faces'])==rows[n]['faces_sha256']for n,x in A.items());m.update(world_sha256=phash(V),faces_sha256=fhash(F));b=(json.dumps(m,sort_keys=True,indent=2)+'\n').encode()
 return dict(scope='Compact ordinary exact root33/239 source, five actual new tertiary branches and five terminal evergreen sprays, true remounted existing leaf2235. All former234 raw actor arrays exact except real leaf2235 17nm root translation, previous old wood prefix exact, ten old held original donors preserved, actual remaining70 visible actors=69 foliage+1 nonleaf; no native/whole canopy/lifecycle acceptance.',actual_branch_count=33,actual_source_actor_count=239,actual_original_blades=sum(r['actual_original_blade_count']for r in rows.values()),actual_remaining_original_visible_actors=70,actual_remaining_original_visible_foliage=69,actual_remaining_original_visible_nonleaf=1,actual_source_wood_float64_sha256=raw64(V),world_sha256=phash(V),faces_sha256=fhash(F),actual_generated_material_bytes=len(b),actual_generated_material_sha256=sha(b),actual_actors=[dict(name=n,actual_world_float64_sha256=raw64(x['points']),world_sha256=phash(x['points']),faces_sha256=fhash(x['faces']),actual_material_row_sha256=sha(json.dumps(rows[n],sort_keys=True,separators=(',',':')).encode()))for n,x in sorted(A.items())],held_originals=[dict(name=n,actual_world_float64_sha256=raw64(x['points']),world_sha256=phash(x['points']),faces_sha256=fhash(x['faces']),not_retired=True)for n,x in sorted(held.items())],actual_original_new_branch_meta=meta,actual_living_corrections=notes,native_acceptance=False)
if __name__=='__main__':
 # Same graph replay optimization independently proved exact old raw64 arrays.
 from floral_ap3_camellia_immutable_graph_replay_dec29 import install
 cache,mods=install()
 p=proof();o=D/'floral-ap3-camellia-rooted33-239-compact-v2-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(sha(o.read_bytes()),p['actual_source_actor_count'],p['actual_original_blades'],p['actual_generated_material_sha256'])
