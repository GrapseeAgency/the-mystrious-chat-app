"""Exact root28/234 diagnostic from prior225 and nine physically
qualified original juvenile donors. Full original held source retained
separately (one older mixed collar + nine new preflight/contact holds).
Three terminal sprays retain every leaf source point; actual existing
woody tube alone scales to measured current parent cap. Ordinary source
and compact proof, no generated material file transfer."""
import json,hashlib
from pathlib import Path
import numpy as np
from floral_ap3_camellia_rooted28_225_compact_dec29 import source as prior,material as prior_material
from floral_ap3_camellia_typed_crown140_compact_exact_dec29 import load,donor,phash,fhash
from floral_ap3_camellia_typed_lossless_source_pack_dec29 import raw64
from floral_ap3_camellia_terminal_woody_neck_dec28 import taper_existing_tube
from floral_ap3_camellia_coherent_young_stage_source_v6_dec28 import old_free
from plant_graph import source_mounted_tracks
from animation_plan import scale_rows,foliage_rows,pioneer_rows
from camellia_leaf_surface import cam_leaf_state_bounds
D=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def source():
 V,F,groups,held,ctx,base=prior();cfg,axes,sites,skin,M,org,rotation=ctx
 p=load('floral-ap3-camellia-crown-remaining-juvenile18-dec29-proof.json','3783ce204d0227407ad01aa814156effa3e1d1a3a509bc439709eef7868f04f1');old=load('floral-ap3-camellia-rooted28-225-compact-dec29-proof.json','d4cf8410908ac20329e70df44f6038db4870cf7814e38bd2d24c6e3891a7cb5e');c=load('floral-ap3-camellia-typed-remaining-actors-dec29-proof.json','072ed4f6d7f879b2800f59ea84f1ae48960df1c8e12318bd44fe0e29e345e1fe')
 assert phash(V)==p['world_sha256']==old['world_sha256'] and fhash(F)==p['faces_sha256']==old['faces_sha256'] and raw64(V)==old['actual_source_wood_float64_sha256']
 earlier={n:x for g in groups.values()for n,x in g['actors'].items()};rows={x['name']:x for x in old['actual_actors']};assert len(earlier)==225 and all(raw64(x['points'])==rows[n]['actual_world_float64_sha256'] and phash(x['points'])==rows[n]['world_sha256']and fhash(x['faces'])==rows[n]['faces_sha256']for n,x in earlier.items());assert raw64(held['leaf-2186']['points'])==old['held_originals'][0]['actual_world_float64_sha256']
 good={n for n in p['checks'][0]['actual_actor_rows']if all(q['actual_actor_rows'][n]['pass_local']for q in p['checks'])};assert len(good)==9;new={};pr={x['name']:x for x in p['actual_actors']};cr={x['name']:x for x in c['actors']};raw=np.asarray(skin.positions(188));tracks=source_mounted_tracks(skin,axes,sites,skin.slug,[188]);oldraw,shift,_,_=old_free(skin,raw,188)
 for n,m in p['actual_new_mounts'].items():
  i=m['original_site'];s=sites[i];g,L,k,w=donor(org,cfg,sites,M,i,188,rotation);assert k==m['actual_kind'] and w==m['original_scale'] and s['station']==m['original_station']and s['birth']==m['original_birth']and s['axis']==m['original_axis'];loc=np.asarray(s['point'])+np.asarray(dict(tracks[i])[188]if i in tracks else(0.,0.,0.));z,_=shift(s['axis'],loc);P=L+loc+z;assert phash(P)==cr[n]['original_world_sha256'] and fhash(g.f)==cr[n]['faces_sha256']
  if n not in good:
   held[n]=dict(points=P,faces=g.f);continue
  x=m['actual_material_mount']
  if k=='pioneer':
   pivot=L[:6].mean(0);Q=L+(np.asarray(x['actual_center'])+np.asarray(x['radial'])*(x['radius_m']-x['inset_m'])-pivot)
  else:
   L2,factor=taper_existing_tube(L,x['actual_parent_cap_radius_m']);assert factor==x['actual_neck_factor'] and np.array_equal(L[32:],L2[32:]);Q=L2+np.asarray(x['actual_translation'])
  assert phash(Q)==pr[n]['world_sha256'] and fhash(g.f)==pr[n]['faces_sha256'];new[n]=dict(points=Q,faces=g.f)
 assert len(new)==9 and len(held)==10;groups['juvenile_sprays_and_pioneer9']=dict(actors=new)
 return V,F,groups,held,ctx,base
def material(ctx,groups):
 old=prior_material(ctx,groups['juvenile7_upper40']['actors']);b=(json.dumps(old,sort_keys=True,indent=2)+'\n').encode();assert len(b)==311727 and sha(b)=='6f5be5b01a011fb9b8d9aebed179e75e285b7381ee0925e4df0fe730aebeeba1'
 cfg,axes,sites,skin,M,org,rotation=ctx;rows=list(old['actual_actors'])
 for n,x in groups['juvenile_sprays_and_pioneer9']['actors'].items():
  i=int(n[5:]);s=sites[i];g,L,k,w=donor(org,cfg,sites,M,i,188,rotation);assert k in ('pioneer','foliage') and fhash(g.f)==fhash(x['faces']) and len(g.v)==len(x['points']);reverse={v:k for k,v in M.items()};names=[reverse[j]for j in g.mi];vals={}
  for name,data in [('cam_leaf_metres',g.cam_leaf_metres),('cam_leaf_uv',g.cam_leaf_uv)]:
   arr=np.asarray([data.get(j,(0.,0.,0.))for j in range(len(g.v))],dtype='<f8');vals[name]=dict(count=len(data),float64_sha256=sha(arr.tobytes()),native_float32_sha256=sha(arr.astype('<f4').tobytes()))
  assert vals['cam_leaf_metres']['count']==vals['cam_leaf_uv']['count']>0;state=cam_leaf_state_bounds(scale_rows(pioneer_rows(s)if k=='pioneer' else foliage_rows(s)))
  rows.append(dict(name=n,original_site=i,original_axis=s['axis'],original_birth=s['birth'],original_station=s['station'],actual_source_scale=w,kind=k,actual_source_material_names_sha256=sha(json.dumps(names,separators=(',',':')).encode()),actual_material_names=sorted(set(names)),actual_leaf_local_fields=vals,actual_leaf_source_state=list(state),actual_original_blade_count=g.leaf_count,world_sha256=phash(x['points']),faces_sha256=fhash(x['faces'])))
 assert len(rows)==len({r['name']for r in rows})==234 and rows[:225]==old['actual_actors']
 return dict(scope='234 exact actual original source materials; nine new pioneer/spray donors and prior225 unchanged. Original ten holds preserved separately. No native acceptance.',actual_actors=rows,world_sha256=old['world_sha256'],faces_sha256=old['faces_sha256'],native_acceptance=False)
def proof():
 V,F,groups,held,ctx,base=source();A={n:x for g in groups.values()for n,x in g['actors'].items()};m=material(ctx,groups);rows={r['name']:r for r in m['actual_actors']};assert len(A)==234 and set(A)==set(rows) and all(phash(x['points'])==rows[n]['world_sha256'] and fhash(x['faces'])==rows[n]['faces_sha256']for n,x in A.items());b=(json.dumps(m,sort_keys=True,indent=2)+'\n').encode()
 return dict(scope='Actual compact rooted28/234 diagnostic, prior225 byte-exact, nine original current physical juvenile foliage donors; ten unresolved original held actors retained separately. Actual remaining75 visible actors=74 foliage+1 nonleaf; no whole canopy/native/lifecycle/optical acceptance.',actual_branch_count=28,actual_source_actor_count=234,actual_original_blades=sum(r['actual_original_blade_count']for r in rows.values()),actual_remaining_original_visible_actors=75,actual_remaining_original_visible_foliage=74,actual_remaining_original_visible_nonleaf=1,actual_source_wood_float64_sha256=raw64(V),world_sha256=phash(V),faces_sha256=fhash(F),actual_generated_material_bytes=len(b),actual_generated_material_sha256=sha(b),actual_actors=[dict(name=n,actual_world_float64_sha256=raw64(x['points']),world_sha256=phash(x['points']),faces_sha256=fhash(x['faces']),actual_material_row_sha256=sha(json.dumps(rows[n],sort_keys=True,separators=(',',':')).encode()))for n,x in sorted(A.items())],held_originals=[dict(name=n,actual_world_float64_sha256=raw64(x['points']),world_sha256=phash(x['points']),faces_sha256=fhash(x['faces']),not_retired=True)for n,x in sorted(held.items())],native_acceptance=False)
if __name__=='__main__':
 p=proof();o=D/'floral-ap3-camellia-rooted28-234-compact-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(sha(o.read_bytes()),p['actual_source_actor_count'],p['actual_original_blades'],p['actual_generated_material_sha256'],len(p['held_originals']))
