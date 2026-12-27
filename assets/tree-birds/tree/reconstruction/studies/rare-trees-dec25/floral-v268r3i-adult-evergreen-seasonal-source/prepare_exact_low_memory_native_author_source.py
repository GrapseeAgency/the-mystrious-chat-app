"""Distinct memory-aware full native author after N21 actual host-floor
hold. Capture actual original donor bpy objects and exact parent/action
closure before linking all 15k objects; preserve full final scene/render.
Mirror only exact constant render-hidden actions into viewport visibility.
Original scalar lifecycle predicates evaluated on actual stored FCurves,
full independent native stock/optics remain mandatory. No guard changes."""
import argparse,hashlib,json,pathlib,shutil,re
p=argparse.ArgumentParser()
for k in ('previous','previous-manifest','output','manifest'):p.add_argument('--'+k,type=pathlib.Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'author.py';s=f.read_text()
old="""# Bring the entire authored scene into the dependency graph only after all
# geometry, actions, exact parent relationships and property writes are complete.
stage("deferred_scene_ready",objects_waiting=len(pending_links),components_written=components_written)
for coll,o in pending_links:coll.objects.link(o)
scene.camera=cam
stage("all_objects_linked",objects=len(scene.objects),action_datablocks=len(bpy.data.actions))
fall_receipts=[];cylinders=root_cylinders(axes)"""
new="""# EXACT actual source release donor capture on the same authored objects,
# before linking the full scene. Each selected donor's only external native
# transform dependency is its actual parent chain. All GN inputs are local
# geometry/attributes and native scalar actions (no scene/object references).
# No cloned donor/preview scene or altered final render actor is introduced.
stage("deferred_scene_ready",objects_waiting=len(pending_links),components_written=components_written)
original_pending=len(pending_links)
destination={o.as_pointer():(coll,o) for coll,o in pending_links};assert len(destination)==original_pending
capture_ids=set();capture_actors=[];capture_chains=[]
for _,kind,sid,actor,donor,member,rows in fall_plans:
 capture_actors.append(dict(kind=kind,source_site_id=sid,actual_actor_name=actor.name))
 chain=[];ob=actor
 while ob is not None:
  ident=ob.as_pointer();assert ident in destination and not len(ob.constraints)
  assert ob.parent is None or ob.parent_type=='OBJECT'
  ad=ob.animation_data
  assert ad is None or (len(ad.drivers)==0 and len(ad.nla_tracks)==0)
  for mod in ob.modifiers:
   assert mod.type=='NODES'
   assert all(n.bl_idname not in ('GeometryNodeObjectInfo','GeometryNodeCollectionInfo','GeometryNodeInputSceneTime','GeometryNodeGroup') for n in mod.node_group.nodes)
  chain.append(ob.name);capture_ids.add(ident);ob=ob.parent
 capture_chains.append(chain)
assert len(capture_actors)==16 and 16<=len(capture_ids)<100 and len(scene.objects)==0
for ident,(coll,o) in destination.items():
 if ident in capture_ids:coll.objects.link(o)
assert len(scene.objects)==len(capture_ids)
stage("actual_release_native_dependency_closure_linked",actual_same_source_objects=len(capture_ids),actual_original_donors=len(capture_actors),full_scene_objects_deferred=original_pending-len(capture_ids))
fall_receipts=[];cylinders=root_cylinders(axes)"""
assert s.count(old)==1;s=s.replace(old,new)
old="fobj=bpy.data.objects.new(('Detached evergreen leaf ' if kind=='leaf' else 'Detached flower actual member ')+f'{sid:04d}',me);environment.objects.link(fobj)"
new="fobj=bpy.data.objects.new(('Detached evergreen leaf ' if kind=='leaf' else 'Detached flower actual member ')+f'{sid:04d}',me);pending_links.append((environment,fobj))"
assert s.count(old)==1;s=s.replace(old,new)
old="""# Essential author state checks; separate read-only reopen checks all seasonal states.
for frame in (1,180,365):
 scene.frame_set(frame);bpy.context.view_layer.update();stage("evaluated_author_state",frame=frame)
 if frame>=365:
  assert all(o.data.bevel_factor_end>.99999 for o in wood_objects if not o.hide_render),"visible distal wood has not completed"
  assert sum(1 for f in foliage_objects if f.scale.x>.9)>int(len(foliage_objects)*.95),"evergreen foliage loss"
 if frame<=180:assert all(o.hide_render for o in bud_objects),"premature visible reproductive bud at juvenile date"
 if frame==180:assert sum(1 for f in pioneer_objects if f.scale.x>.45)>20
 if frame==1:assert length_fraction(axes[0],frame)<.05 and seed.scale.x>.5 and all(o.hide_render for o in flower_objects)
# Stage source ends at flowering frame for pleasant interactive initial inspection; timeline remains at frame 1 on restart? set full bloom for collaborator.
scene.frame_set(407 if rho else 390);stage("bloom_state_ready")
assert len(scene.objects)>1800
scene.camera=cam"""
new="""# Original full author scalar predicates still checked directly on every
# actual stored native FCurve/constant; no source-clock proxy and no large
# dependency graph allocation for scalar-only questions. The independent
# full native stock must still evaluate/reopen the real complete scene.
def actual_channel(owner,path,frame,index=0):
 ad=owner.animation_data
 if ad is not None:
  assert len(ad.drivers)==0 and len(ad.nla_tracks)==0
  if ad.action is not None:
   rows=[fc for fc in ad.action.fcurves if fc.data_path==path and fc.array_index==index]
   if rows:assert len(rows)==1;return float(rows[0].evaluate(frame))
 v=owner.path_resolve(path)
 return float(v[index] if hasattr(v,'__len__') else v)
author_scalar_checks=[]
for frame in (1,180,365):
 wood_ok=True;foliage_count=0;pioneer_count=0
 if frame>=365:
  wood_ok=all(actual_channel(o.data,'bevel_factor_end',frame)>.99999 for o in wood_objects if not bool(actual_channel(o,'hide_render',frame)))
  assert wood_ok,"visible distal wood has not completed"
  foliage_count=sum(1 for f in foliage_objects if actual_channel(f,'scale',frame,0)>.9)
  assert foliage_count>int(len(foliage_objects)*.95),"evergreen foliage loss"
 if frame<=180:assert all(actual_channel(o,'hide_render',frame)>.5 for o in bud_objects),"premature visible reproductive bud at juvenile date"
 if frame==180:
  pioneer_count=sum(1 for f in pioneer_objects if actual_channel(f,'scale',frame,0)>.45);assert pioneer_count>20
 if frame==1:assert length_fraction(axes[0],frame)<.05 and actual_channel(seed,'scale',frame,0)>.5 and all(actual_channel(o,'hide_render',frame)>.5 for o in flower_objects)
 author_scalar_checks.append(dict(frame=frame,actual_native_wood_scalar_pass=wood_ok,actual_native_full_evergreen_scalar_count=foliage_count,actual_native_pioneer_scalar_count=pioneer_count))
 stage("actual_native_author_scalar_tracks_verified",frame=frame)
# Exact viewport-only acceleration for actual dormant organs. Existing
# constant render visibility FCurves are never edited; copy their exact
# key values/interpolation onto hide_viewport on the same native action.
# Static skeleton/bark visibility and all visible actor geometry remain.
mirror_actions=set();mirror_objects=0;mirrored_curves=0
for coll,o in pending_links:
 ad=o.animation_data
 if ad is None or ad.action is None:continue
 act=ad.action;fc=[x for x in act.fcurves if x.data_path=='hide_render']
 if not fc:continue
 assert len(fc)==1
 fc=fc[0]
 if not all(x.interpolation=='CONSTANT' for x in fc.keyframe_points):continue
 key=act.as_pointer()
 if key not in mirror_actions:
  assert not any(x.data_path=='hide_viewport'for x in act.fcurves)
  rows=[(float(x.co.x),bool(x.co.y>.5))for x in fc.keyframe_points]
  bulk_rows(o,'hide_viewport',rows,1,'CONSTANT')
  vfc=next(x for x in act.fcurves if x.data_path=='hide_viewport')
  assert [(float(x.co.x),float(x.co.y),x.interpolation)for x in vfc.keyframe_points]==[(float(x.co.x),float(x.co.y),x.interpolation)for x in fc.keyframe_points]
  mirror_actions.add(key);mirrored_curves+=1
 o['exact_dormant_viewport_render_visibility_mirror']=True;mirror_objects+=1
# Start the saved complete editable lifecycle at its actual seedling age.
# Set the source date while only the precise capture closure is linked;
# every original render frame, camera, actor, geometry and action is kept.
scene.frame_set(1)
assert len(scene.objects)==len(capture_ids)
for coll,o in pending_links:
 if o.as_pointer() in capture_ids:
  assert o.name in coll.objects
 else:
  assert o.name not in coll.objects
  coll.objects.link(o)
assert len(pending_links)==original_pending+len(fall_receipts)
assert len(scene.objects)==len(pending_links) and len({o.as_pointer()for _,o in pending_links})==len(pending_links)>1800
scene.camera=cam
stage("all_complete_final_objects_linked_without_full_update",objects=len(scene.objects),action_datablocks=len(bpy.data.actions),actual_viewport_mirrored_objects=mirror_objects,actual_viewport_mirrored_action_curves=mirrored_curves)"""
assert s.count(old)==1;s=s.replace(old,new)
s=s.replace('actual_metric_source_cache_sha256=metric_cache.manifest_sha256,blender_version=','actual_metric_source_cache_sha256=metric_cache.manifest_sha256,actual_author_release_dependency_subset_count=len(capture_ids),actual_release_same_original_actor_chains=capture_chains,actual_all_final_native_objects_count=len(pending_links),actual_native_scalar_author_checks=author_scalar_checks,actual_viewport_only_mirrored_objects=mirror_objects,actual_viewport_only_mirrored_actions=mirrored_curves,actual_initial_saved_lifecycle_frame=1,blender_version=',1)
s=s.replace('scope="Native scene built, structural checks only; not advertised as render, photorealism or application integration"','scope="Complete native editable source, exact actual donor dependency closure capture and stored native scalar checks. Full evaluated native reopen and optics required before acceptance."')
s=s.replace('scene["revision"]="Fresh ','scene["revision"]="Fresh '+a.revision+' exact memory-aware native author full scene preservation, continued from ',1);s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s);f.write_text(s)
for f in a.output.glob('*.py'):compile(f.read_text(),str(f),'exec')
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Distinct low-memory exact full native author source: actual release donor dependency closure, stored native scalar checks, exact viewport-only dormant action mirror and complete final dataset. Native/art pending; original guard caps unchanged.'),indent=2,sort_keys=True)+'\n')
