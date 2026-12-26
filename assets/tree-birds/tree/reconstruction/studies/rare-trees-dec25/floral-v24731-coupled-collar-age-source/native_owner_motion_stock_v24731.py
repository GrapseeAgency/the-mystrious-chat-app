"""V24731 future native independent exact full source body bytes and actual owner
physical FCurve/world readback. Preserve the separate original author adapter;
avoid redundant pure source generation during bounded stock inspection.
"""
import hashlib,json,math,struct
from native_owner_motion_v24731 import source_ledger,need,SOURCE
from native_anatomy import shape_frames
from body_native_contract_v24731 import verify_all_native_body_keys
def verify_actual_owner_motion_stock(bpy,scene,core,skin,axes,sites,slug):
 """Recompute exact source body shape-key offsets from current coupled skin,
 compare every actual native controller channel, exact actor parent ID/local
 source, and actual world matrices at representative juvenile/mature times.
 Original visible graph/curve points/actions remain checked independently.
 """
 d,groups,axis_tokens,curves,site_tokens=source_ledger(slug)
 body=verify_all_native_body_keys(core,slug)
 need(body['exact_source_owner_motion_ledger_sha256']==SOURCE[slug][1]and body['actual_native_all_shape_coord_bytes_equal_exact_source'],'actual whole living body and corresponding same-epoch owner source contract differs')
 native={str(o['v24731_actual_owner_track_sha256']):o for o in scene.objects if o.name.startswith('V24731 actual living axis offset ')}
 need(set(native)==set(groups) and len(native)==sum(o.name.startswith('V24731 actual living axis offset ')for o in scene.objects),'actual native physical owner object track identity differs')
 # Exact stored actual native full owner key times and values, derived from
 # the already independent same-bundled pure physical shape source.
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
    need(q.co.x==fr and q.interpolation=='LINEAR'and struct.pack('<f',float(q.co.y))==struct.pack('<f',v[j]) and err<3e-6,'actual real owner exact float32 source key value/interpolation differs')
    keyhash.update(bytes.fromhex(token));keyhash.update(struct.pack('<iif',j,fr,float(q.co.y)))
  need(all(abs(f.evaluate(365))<3e-6 and abs(f.evaluate(720))<3e-6 for f in fcs),'actual mature owner translation not neutral')
 # Same-bundled pure owner source ledger is exact and linked to every
 # actual native physical body KeyBlock byte above. No native repeat of
 # the expensive source state loop; exact actual authored channels still
 # all read back directly with their true original IDs.
 source_checks=sum(len(g['source_axis_ids'])*len(g['rows'])for g in groups.values())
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
 w=[]
 def at(rows,f):
  if f<=rows[0][0]:return tuple(rows[0][1])
  for (k,p),(j,q) in zip(rows,rows[1:]):
   if k<=f<=j:
    t=(f-k)/(j-k);return tuple(x+t*(y-x)for x,y in zip(p,q))
  return tuple(rows[-1][1])
 norm=lambda v:math.sqrt(sum(x*x for x in v))
 # Actual original source birth and whole-key interpolated live move,
 # not an unborn compressed future owner, choose largest real witness.
 candidates=[]
 for i,row in site_tokens.items():
  rr=groups[row['owner_track_sha256']]['rows'];b=sites[i]['birth']
  if b>365:continue
  z,f=max((norm(at(rr,f)),f)for f in range(max(1,b),366))
  candidates.append((z,f,i))
 need(candidates,'actual original living shoot source witness absent')
 mag,frame,candidate=max(candidates);need(mag>1e-6,'actual live original shoot source movement absent')
 token=site_tokens[candidate]['owner_track_sha256'];rows=groups[token]['rows']
 for f in (frame,365):
  scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();root=ss[candidate].evaluated_get(dg);p=native[token].evaluated_get(dg);offset=tuple(p.matrix_world.translation)
  exact=at(rows,f);expected=tuple(x+y for x,y in zip(sites[candidate]['point'],exact));err=math.dist(tuple(root.matrix_world.translation),expected)
  need(err<4e-6 and math.dist(offset,exact)<3e-6 and (f!=365 or norm(offset)<3e-6),'actual native existing shoot did not follow exact real source owner translation')
  w.append(dict(source_site=candidate,actual_native_source_frame=f,source_original_genuine_birth_frame=sites[candidate]['birth'],actual_native_owner_world_translation_m=offset,actual_source_expected_interpolated_owner_world_translation_m=exact,actual_native_root_world_location_error_m=err))
 return dict(actual_native_unique_owner_track_count=len(native),actual_native_original_curve_actor_count=len(curves),actual_native_original_shoot_seat_actor_count=len(site_tokens),actual_native_original_source_axes_count=len(axis_tokens),actual_native_full_linear_shape_key_rows_per_axis_total=actual_rows,actual_actual_native_owner_key_count=3*actual_rows,actual_native_owner_track_values_sha256=keyhash.hexdigest(),actual_native_key_value_max_error_m=errors,actual_same_bundled_independent_source_owner_axis_key_rows_pinned=source_checks,actual_independent_native_all_body_float32_keys_verified=body,actual_same_bundled_source_owner_ledger_sha256=SOURCE[slug][1],actual_native_world_source_owner_witnesses=w,actual_exact_mature_zero_translation_verified=True,exact_original_local_curve_points_and_shoot_seats=True)
