"""Actual full eight donor source composition readback, not native.
Independent exact original role and clock/source material custody."""
import ast,hashlib,json,sys,math,types,collections
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
q=D/'audit_floral_ap3_rhodo_original_ovary_fruit_mapping_dec28.py'
exec(compile(q.read_text().split('for v in range(8):')[0],str(q),'exec'))
from floral_ap3_rhodo_actual_fruit_role_prepared_composition_dec28 import prepare,compose_prepared
from floral_ap3_rhodo_true_ovary_capsule_reseat_v2_dec28 import reseat
from floral_ap3_rhodo_variant6_central_capsule_clearance_dec28 import correct
from animation_plan import flower_schedule,flower_rows,scale_rows,evaluated_scalar_rows
pins={'floral-ap3-rhodo-all-inner-and-first-seed-source-closure-dec28.json':'7208b838b2d257254c9a1602f042dbfc3cfb50135c6f62f3a277a0c8c6433ac5','floral-ap3-rhodo-all-remaining-style-common-surface-source-closure-dec28.json':'71968485d74eb6de04534474fdcdcc7d7f155f030b175e66f4d8345bbea0a3c6','floral-ap3-rhodo-all-remaining-young-seed-source-closure-dec28.json':'999c10395b5751850760fd32e646e8c4304878e8fc168a57b78341916a3e9aad','floral-ap3-rhodo-all-remaining-style-retained-stigma-source-closure-dec28.json':'032d0c4fd3d7e9b7405a9966b9d52c4e35d4c87244d946dd50d62dffe2972db4','floral-ap3-rhodo-all-young-seed-outer-containment-source-closure-dec28.json':'09459dfd32da2f9f532834c80ee409d89d09aa86ce35e8568b398e304374d92e'}
assert all(sha(D/n)==h for n,h in pins.items())
def h(p):return hashlib.sha256(np.asarray(p,dtype='<f4').tobytes()).hexdigest()
rows=[]
for v in range(8):
 b=org.local_anthesis_donor(cfg,v,True,M);f=org.fruit_geo(True,cfg,v,M);g=org.capsule_dehiscence_geo(True,cfg,v,M);Q,G,R=reseat(b,f,g)
 if v==6:Q,G,_=correct(Q,G,R,np.asarray(b.v[:36]))
 fruit_sites=[(i,s)for i,s in enumerate(sites)if s['flower']and s['phase']<.32 and s['variant']==v];assert fruit_sites
 i,s=fruit_sites[len(fruit_sites)//2];e=flower_schedule(s,True)[2];growth=scale_rows(flower_rows(s,True)[2]);pose=[];prepared=prepare(b,f,g,v)
 for frame in (e,e+45,548):
  scale=evaluated_scalar_rows(growth,frame);c=compose_prepared(prepared,scale);parts=c['parts'];assert len(parts)==9
  assert np.array_equal(c['actual_original_bloom_points'],np.asarray(b.v))
  assert np.array_equal(c['closed_body_target'],G)
  support=set(c['actual_original_support_faces']);assert len(support)==29+14*9
  allbody=[];allval=[];allseed=[];roles=[]
  for p,r in zip(parts,R):
   k=p['role'];assert k==r['role'] and p['original_flower']==r['original_flower']
   assert p['actual_true_pedicel_faces']==r['true_pedicel_faces'] and set(p['actual_true_pedicel_faces'])<=support
   assert set(p['original_body_faces'])|set(p['original_replaced_style_faces'])==set(r['body_faces'])
   assert not(set(p['original_body_faces'])&set(r['old_support_faces']))
   assert p['original_body_materials']==[g.mi[fi]for fi in p['original_body_faces']]
   assert len(p['style_points'])==50 and len(p['style_faces'])==96
   assert (p['stigma_points'] is None)==(frame==548)
   assert len(p['stigma_faces'])==28 and len(p['bridge_points'])==16 and len(p['bridge_faces'])==16
   allbody+=p['original_body_faces'];allval+=p['original_valve_roles'];allseed+=p['original_seed_roles']
   if frame==548:assert np.array_equal(c['original_closed_body_points'],Q)
   roles.append(dict(role=k,flower=p['original_flower'],actual_style_f32_sha256=h(p['style_points']),actual_stigma_f32_sha256=h(p['stigma_points'])if p['stigma_points']is not None else None,actual_bridge_f32_sha256=h(p['bridge_points']),actual_body_face_count=len(p['original_body_faces']),original_replaced_style_face_count=len(p['original_replaced_style_faces']),original_valves=len(p['original_valve_roles']),original_seeds=len(p['original_seed_roles'])))
  assert len(allbody)==len(set(allbody))and allval==g.capsule_valves and allseed==g.capsule_seed_ids
  pose.append(dict(frame=frame,original_scale=scale,maturity=c['maturity'],actual_support_faces=len(support),actual_body_f32_sha256=h(c['original_closed_body_points']),actual_mature_targets_f32_sha256=h(c['closed_body_target']),actual_roles=roles))
 rows.append(dict(variant=v,actual_original_site_count=len(fruit_sites),actual_original_site_clocks=[(i,flower_schedule(s,True)[2])for i,s in fruit_sites],actual_selected_site=i,poses=pose));o=D/('floral-ap3-rhodo-actual-fruit-role-prepared-variant%d-dec28-proof.json'%v);assert not o.exists();o.write_text(json.dumps(rows[-1],sort_keys=True,indent=2)+'\n');print(v,'complete source composition',sha(o),flush=True)
out=dict(scope='Actual all eight Rhodo original fruit donor source composition including exact original source supports, real 9×5 valves, 9×15 representative seeds, shared style endpoint and preserved source clock. No full native/life/visual closure; source component gates previously measured.',source_sha256=sha(D/'floral_ap3_rhodo_actual_fruit_role_prepared_composition_dec28.py'),audit_sha256=sha(Path(__file__)),prior_pins=pins,actual_original_site_count=sum(r['actual_original_site_count']for r in rows),rows=rows,pass_compose=True,native_acceptance=False)
o=D/'floral-ap3-rhodo-actual-fruit-role-prepared-composition-dec28-proof.json';assert not o.exists();o.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(o),flush=True)
