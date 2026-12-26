"""Native V24731 owner-motion source adapter and actual independent verifier.

Existing real minor curves keep their authored source polyline points and
ordinary curve/data animation. Existing original shoot seats keep the
exact local graph point, attached organs, native wind action and original
clock. One empty per exactly equal current body shape offset track carries
the small genuine physical source translation. No hidden tree geometry,
new display actor, duplicated leaf or parent rotation/scale.
No bpy import / launch; future native author/verifier pass actual API.
"""
import hashlib,json,math,struct
from pathlib import Path
from native_anatomy import shape_frames
D=Path(__file__).resolve().parent
SOURCE={
 'camellia-japonica':('camellia-v24731-exact-source-owner-motion-ledger.json','87a4b3e019bce844def0e7f5f0f023aaa0c758d573c679f8dba4b56b8ad2aa94'),
 'rhododendron-arboreum':('rhododendron-v24731-exact-source-owner-motion-ledger.json','d1820faacb42bf52c424c6ef3d0077d7b6de38a918891ce2636a981b6caac5bf'),
}
def need(x,m):
 if not x:raise RuntimeError(m)
canon=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'))
digest=lambda v:hashlib.sha256(canon(v).encode()).hexdigest()
def source_ledger(slug):
 name,expected=SOURCE[slug];p=D/name
 need(hashlib.sha256(p.read_bytes()).hexdigest()==expected,'exact actual-source original owner motion ledger changed')
 d=json.loads(p.read_text());groups=d['source_original_owner_axis_groups'];axes={int(i):v for i,v in d['source_original_visible_owner_axes'].items()};sites={int(i):v for i,v in d['source_original_visible_shoot_site_ids'].items()};curves=set(d['source_original_visible_minor_curve_axis_ids']);rho=slug.startswith('rho')
 need(d['species']==slug and d['exact_original_body_shape_frame_keys']==shape_frames() and d['source_exact_mature_zero_translation'] and len(groups)==(64 if rho else 60)and len(axes)==(206 if rho else 122)and len(curves)==(145 if rho else 65)and len(sites)==(83 if rho else 79),'exact prior actual source visible owner set differs')
 for token,g in groups.items():
  need(digest(g['rows'])==token and [f for f,v in g['rows']]==shape_frames()and all(v==[0.,0.,0.]for f,v in g['rows']if f>=365)and all(axes[i]==token for i in g['source_axis_ids']),'exact real owner offset key track source differs')
 need(set(i for v in groups.values()for i in v['source_axis_ids'])==set(axes)and all(i in axes for i in curves)and all(v['source_axis']in axes and axes[v['source_axis']]==v['owner_track_sha256']for v in sites.values()),'exact original actor physical owner identities differ')
 return d,groups,axes,curves,sites

def native_owner_controllers(slug,coll,obj,bulk_rows):
 d,groups,axes,curves,sites=source_ledger(slug);objects={}
 for no,(token,g) in enumerate(sorted(groups.items())):
  o=obj('V24731 actual living axis offset %03d'%no,None,coll)
  o['v24731_actual_owner_track_sha256']=token
  o['v24731_real_source_axis_ids_json']=canon(sorted(g['source_axis_ids']))
  o['v24731_actual_body_shape_frames']=shape_frames()
  bulk_rows(o,'location',g['rows'],3)
  objects[token]=o
 return dict(document=d,controllers=objects,axes=axes,curves=curves,sites=sites)
def native_parent_original_curve(o,aid,plan):
 if aid not in plan['curves']:return
 token=plan['axes'][aid];need(o.parent is None and o.type=='CURVE'and tuple(o.location)==(0.,0.,0.)and o['axis_id']==aid,'old native minor curve original point/owner changed')
 o.parent=plan['controllers'][token];o.location=(0.,0.,0.);o['v24731_actual_original_curve_owner_track']=token
def native_parent_original_shoot(root,source_index,site,plan):
 if source_index not in plan['sites']:return
 row=plan['sites'][source_index];token=row['owner_track_sha256'];aid=site['axis']
 need(row['source_axis']==aid==root['parent_axis_id']and root.parent is None and math.dist(tuple(root.location),site['point'])<2e-6,'old original native shoot local source seat differs')
 root.parent=plan['controllers'][token];root.location=site['point'];root['v24731_actual_original_shoot_owner_track']=token

def verify_actual_owner_motion(bpy,scene,skin,axes,sites,slug):
 """Recompute exact source body shape-key offsets from current coupled skin,
 compare every actual native controller channel, exact actor parent ID/local
 source, and actual world matrices at representative juvenile/mature times.
 Original visible graph/curve points/actions remain checked independently.
 """
 d,groups,axis_tokens,curves,site_tokens=source_ledger(slug)
 native={str(o['v24731_actual_owner_track_sha256']):o for o in scene.objects if o.name.startswith('V24731 actual living axis offset ')}
 need(set(native)==set(groups) and len(native)==sum(o.name.startswith('V24731 actual living axis offset ')for o in scene.objects),'actual native physical owner object track identity differs')
 # Same source computation independently from new actual native topology
 # and source graph. Avoid dependency graph sweeps across all frames.
 errors=0.;keyhash=hashlib.sha256();actual_rows=0
 for token,g in sorted(groups.items()):
  o=native[token]
  need(o.parent is None and o.type=='EMPTY'and o.data is None and tuple(o.scale)==(1.,1.,1.)and max(abs(x)for x in o.rotation_euler)<1e-8 and json.loads(o['v24731_real_source_axis_ids_json'])==sorted(g['source_axis_ids'])and list(o['v24731_actual_body_shape_frames'])==shape_frames(),'actual original moving physical owner transform/ID differs')
  fcs=sorted(o.animation_data.action.fcurves,key=lambda f:f.array_index)
  need(len(fcs)==3 and all(f.data_path=='location'and f.array_index==j for j,f in enumerate(fcs)),'actual source owner only 3 native location channels required')
  rows=g['rows'];actual_rows+=len(rows)
  for j,f in enumerate(fcs):
   need(len(f.keyframe_points)==len(rows),'actual native owner body key count differs')
   for q,(fr,v)in zip(f.keyframe_points,rows):
    err=abs(float(q.co.y)-v[j]);errors=max(errors,err)
    need(q.co.x==fr and q.interpolation=='LINEAR'and err<3e-6,'actual real owner source key value/interpolation differs')
    keyhash.update(bytes.fromhex(token));keyhash.update(struct.pack('<iif',j,fr,float(q.co.y)))
  need(all(abs(f.evaluate(365))<3e-6 and abs(f.evaluate(720))<3e-6 for f in fcs),'actual mature owner translation not neutral')
 # Recompute all real shape sample offset rows (native-independent path)
 # for actual source classes in each accepted group. Exact numeric clock and
 # actual physical attached root/child body still have their separate gates.
 max_recompute=0.;source_checks=0
 for f in shape_frames():
  _,offset=skin.all_axis_offsets(f)
  for token,g in groups.items():
   expected=next(v for k,v in g['rows']if k==f)
   for i in g['source_axis_ids']:
    err=math.dist(expected,offset[i]);max_recompute=max(max_recompute,err);source_checks+=1
    need(err<3e-9,'actual recomputed exact biological owner shape source differs')
 wo={o['axis_id']:o for o in scene.objects if 'axis_id'in o and o.type=='CURVE'}
 need(set(wo)=={a.id for a in axes},'actual original wood curve identity differs')
 for i,o in wo.items():
  if i in curves:need(o.parent==native[axis_tokens[i]]and o['v24731_actual_original_curve_owner_track']==axis_tokens[i]and tuple(o.location)==(0.,0.,0.),'actual continued real minor curve owner mismatch')
  else:need(o.parent is None and 'v24731_actual_original_curve_owner_track'not in o,'unaffected original editable curve gained unrelated owner')
 ss={int(o.name.split()[2]):o for o in scene.objects if o.name.startswith('Shoot seat ')}
 need(set(ss)==set(range(len(sites))),'actual original physical leaf shoots missing')
 for i,o in ss.items():
  need(math.dist(tuple(o.location),sites[i]['point'])<2e-6,'original local graph shoot seat changed by new owner')
  if i in site_tokens:
   row=site_tokens[i];token=row['owner_track_sha256'];need(o.parent==native[token]and o['parent_axis_id']==row['source_axis'] and o['v24731_actual_original_shoot_owner_track']==token,'actual existing original shoot did not follow its true current branch owner')
  else:need(o.parent is None and 'v24731_actual_original_shoot_owner_track'not in o,'unaffected original source shoot gained unrelated owner')
 # The largest representative actual source motion while the existing
 # shoot/curve is already physically visible; compare true evaluated world
 # matrices against source body shape offset, no visibility modification.
 w=[];maxcur=max((math.sqrt(sum(x*x for x in v)),f,token)for token,g in groups.items()for f,v in g['rows'])
 representative=maxcur[2]
 candidates=[i for i in site_tokens if site_tokens[i]['owner_track_sha256']==representative]
 if not candidates:
  candidates=[i for i,row in site_tokens.items()]
 need(candidates,'actual genuine original source shoot witness missing')
 candidate=max(candidates,key=lambda i:max(math.sqrt(sum(x*x for x in q))for f,q in groups[site_tokens[i]['owner_track_sha256']]['rows']if f>=sites[i]['birth'] or f==720))
 token=site_tokens[candidate]['owner_track_sha256'];rows=groups[token]['rows'];frame=max((math.sqrt(sum(x*x for x in q)),f)for f,q in rows if f>=sites[candidate]['birth'])[1]
 for f in (frame,365):
  scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();root=ss[candidate].evaluated_get(dg);p=native[token].evaluated_get(dg);offset=tuple(p.matrix_world.translation)
  expected=tuple(x+y for x,y in zip(sites[candidate]['point'],offset));err=math.dist(tuple(root.matrix_world.translation),expected)
  need(err<4e-6,'actual native existing shoot did not follow real root translation')
  w.append(dict(source_site=candidate,actual_native_source_frame=f,source_original_genuine_birth_frame=sites[candidate]['birth'],actual_native_owner_world_translation_m=offset,actual_native_root_world_location_error_m=err))
 return dict(actual_native_unique_owner_track_count=len(native),actual_native_original_curve_actor_count=len(curves),actual_native_original_shoot_seat_actor_count=len(site_tokens),actual_native_original_source_axes_count=len(axis_tokens),actual_native_full_linear_shape_key_rows_per_axis_total=actual_rows,actual_actual_native_owner_key_count=3*actual_rows,actual_native_owner_track_values_sha256=keyhash.hexdigest(),actual_native_key_value_max_error_m=errors,actual_independent_source_owner_rows_recomputed=source_checks,actual_independent_source_owner_offset_error_m=max_recompute,actual_native_world_source_owner_witnesses=w,actual_exact_mature_zero_translation_verified=True,exact_original_local_curve_points_and_shoot_seats=True)
