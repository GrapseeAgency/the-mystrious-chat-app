"""Actual source-only Cam dual-root + compact crown, genuine current
measured owner relocation and supported pioneer petioles, preformed
alternate blade expansion. All old original sites and growth clocks exact.
Provides independent expected full actor worlds/owner translations for a
future native author; no Blender launch."""
import ast,hashlib,json,math,types
from pathlib import Path
import numpy as np
from floral_ap3_camellia_dual_root_compact_composed_dec28 import compose_root
from floral_ap3_camellia_young_free_shoot_internodes_dec28 import source as compact
from floral_ap3_camellia_existing_left_leaf_rest_dec28 import apply as rest,SITES
from floral_ap3_camellia_young_alternate_blade_unfold_dec28 import apply as unfold,TARGETS as PREFORMED
from floral_ap3_camellia_pioneer_actual_petiolar_seat_dec28 import seat,TARGETS as PIONEERS
from floral_ap3_camellia_left_rest_apex_native_source_dec28 import expected as previous_expected
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash,verify_actual_obj
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
PROOF=D/'floral-ap3-camellia-compact-crown-composed-dec28-proof.json'
def wood_source(skin,raw,frame,basal):
 geometry,root,full,restored,bridge,metrics=compose_root(skin,raw,frame,basal)
 before=np.asarray(root.points);after=before.copy();new,owner,shifts,meta=compact(skin,raw,frame);after[:len(raw)]+=new-np.asarray(raw)
 root.points=[tuple(x)for x in after]
 return geometry,root,owner
def reconstruct(engine,skin,raw,tracks,sites,M):
 assert skin.slug=='camellia-japonica'
 from plant_graph import depth_fraction
 from animation_plan import wind_bin,wind_samples,evaluated_scalar_rows
 from juvenile_artist_camera import source_rows
 from juvenile_arrangement import JUVENILE_ARRANGEMENT,flex_upper_blade
 from juvenile_foliage_spacing import JUVENILE_FOLIAGE_SPACING,flex_foliage_member
 from camellia_crown_orientation import camellia_crown_roll,cluster_signature
 geometry,root,owner=wood_source(skin,raw,115,skin.cfg['base_radius']*depth_fraction(skin.axes[0],115))
 src=(engine/'organs.py').read_text();assert src.count('from mathutils import Vector')==1
 organ=types.ModuleType('cam_actual_compact_independent_double')
 exec(compile(src.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),str(engine/'organs.py'),'exec'),organ.__dict__)
 pred=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py';assert sha(pred)=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7'
 names={'qt_mul','qt_normal','quat_xyz','matrix','rotation'};nodes=[n for n in ast.parse(pred.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names]
 rot=next(n for n in nodes if n.name=='rotation');s=ast.unparse(rot);assert s.count('matrix(host) @ matrix(wind)')==1
 nodes=[ast.parse(s.replace('matrix(host) @ matrix(wind)','matrix(wind) @ matrix(host)')).body[0]if n.name=='rotation'else n for n in nodes]
 ns=dict(np=np,math=math,wind_bin=wind_bin,wind_samples=wind_samples,evaluated_scalar_rows=evaluated_scalar_rows)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(pred)+' exact original Cam source native delta order','exec'),ns)
 upper=JUVENILE_ARRANGEMENT[skin.slug];fol=JUVENILE_FOLIAGE_SPACING.get(skin.slug,{});out={};moves={}
 for i,s in enumerate(sites):
  k,clock,w,hidden=source_rows(s)
  if hidden:continue
  v=s['variant'];g=organ.juvenile_upper_leaf_geo(False,skin.cfg,v,M)if k=='upper'else organ.pioneer_geo(False,skin.cfg,v,M)if k=='pioneer'else organ.adult_annual_foliage_geo(False,skin.cfg,v,M)[0]
  if i in upper:_,pitch,roll=upper[i];flex_upper_blade(g,pitch,roll)
  if i in fol:
   for member,pitch,roll in fol[i]:flex_foliage_member(g,False,member,pitch,roll)
  roll=s['real_leaf_azimuth']if k=='upper'else camellia_crown_roll(s,cluster_signature(g))if k=='foliage'else 0.
  if i in SITES:rest(g,i,s,w,115)
  if i in PREFORMED:unfold(g,i,s,w,115)
  off=dict(tracks[i])[115]if i in tracks else (0.,0.,0.);loc=np.asarray(s['point'])+np.asarray(off)
  world=w*np.asarray(g.v)@ns['rotation'](s,roll).T+loc
  delta,_=owner(s['axis'],loc);world=world+delta
  if i in PIONEERS:
   p,_=seat(skin,root.points,s['axis'],world);delta=delta+p;world=world+p
  out['leaf-'+str(i)]=dict(points=world,faces=g.f);moves[i]=tuple(delta)
 prior=previous_expected(engine,skin,raw,tracks,sites,M);out['main-meristem']=prior['main-meristem']
 assert len(out)==56
 return geometry,root,out,moves
def expected(engine,skin,raw,tracks,sites,M):
 q=json.loads(PROOF.read_text());assert q['pass_compose']
 geo,root,out,moves=reconstruct(engine,skin,raw,tracks,sites,M)
 assert phash(root.points)==q['actual_raw_sha256'] and fhash(root.faces)==q['actual_faces_sha256']
 by={x['name']:x for x in q['actual_actor_geometry']};assert set(by)==set(out)
 for n,x in out.items():
  y=by[n];assert phash(x['points'])==y['raw_f32_hash'] and fhash(x['faces'])==y['faces_sha256'] and len(x['points'])==y['vertex_count'] and len(x['faces'])==y['face_count'],n
 return geo,root,out,moves
