"""Future root-only actual native derivative reparameterization of all
existing source actions (same original mesh, rig, state and key values at
same biological age). Pure math in exact_fcurve_reparameterization.py.
No own native launch, no modification of previous master on disk. Verify
all actual old native FCurve modes and no drivers/time-dependent nodes
outside action; reject unsupported scope rather than guess or loosen.
"""
import math,json,hashlib,collections,struct
from array import array
from juvenile_establishment_clock import old_age,new_frame,CLOCK
from exact_fcurve_reparameterization import key_rows,segment_value_at,need
FIXED=(1.,20.5,36.,58.25,85.,110.5,140.,180.,205.,220.5,263.,300.,335.,365.,407.,533.,720.)

def key_data(fc):
 return [dict(co=tuple(p.co),left=tuple(p.handle_left),right=tuple(p.handle_right),interpolation=p.interpolation)for p in fc.keyframe_points]
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def ensure_action_only_time(bpy):
 # Existing native scene source is intended to be fully editable FCurves,
 # no external handler or hidden runtime temporal lookup. Reject actual
 # unsupported animations/scene-time inputs rather than approximate.
 pools=(bpy.data.objects,bpy.data.meshes,bpy.data.shape_keys,bpy.data.materials,bpy.data.node_groups,bpy.data.worlds,bpy.data.cameras,bpy.data.lights,bpy.data.scenes)
 known=set();driver=0;tracks=0;scene_nodes=0
 for collection in pools:
  for obj in collection:
   entries=[obj];g=getattr(obj,'node_tree',None)
   if g is not None:entries.append(g)
   for x in entries:
    if x.as_pointer()in known:continue
    known.add(x.as_pointer());a=getattr(x,'animation_data',None)
    if a is not None:
     need(not a.drivers and not a.nla_tracks,'actual previous native driver/NLA time source detected; direct action-only clock not safe')
     if a.action is not None:tracks+=1
    nodes=getattr(x,'nodes',None)
    if nodes is not None:
     for q in nodes:
      need(q.bl_idname not in ('GeometryNodeInputSceneTime','ShaderNodeValueTime'),'actual external scene-time node detected; direct action clock incomplete')
      scene_nodes+=int(q.bl_idname in ('GeometryNodeInputSceneTime','ShaderNodeValueTime'))
 return dict(actual_action_time_owners=tracks,actual_no_unmapped_drivers_nla_or_scene_time_sources=True)

def apply_same_age_action_clock(bpy,stage):
 pre=ensure_action_only_time(bpy);totals=collections.Counter();oldhash=hashlib.sha256();newhash=hashlib.sha256();proof_max=0.;new_max=0.;exact_discrete_count=0;oldcc=0
 for anum,action in enumerate(sorted(bpy.data.actions,key=lambda x:x.name)):
  # Original authored source uses exact native action fcurves. If a
  # newer layered native action cannot expose all real curves, hold.
  need(hasattr(action,'fcurves')and len(action.fcurves)>0 and (not hasattr(action,'slots') or len(action.slots)<=1),'actual original native action data not accessible through exact original source API')
  for fc in sorted(action.fcurves,key=lambda f:(f.data_path,f.array_index)):
   need(not fc.modifiers and not fc.sampled_points and fc.extrapolation=='CONSTANT' and len(fc.keyframe_points)>0,'actual old action unsupported modifier, sampled data, extrapolation or empty source')
   src=key_data(fc);totals['curves']+=1;totals['old_keys']+=len(src);oldhash.update(digest([action.name,fc.data_path,fc.array_index,src]).encode());need(all(x['interpolation']in ('LINEAR','CONSTANT','BEZIER')for x in src),'old actual native nonexact interpolation unsupported')
   if len(src)==1 or src[0]['co'][0]>=365 or all(x['co'][1]==src[0]['co'][1]and (x['interpolation']!='BEZIER'or x['left'][1]==src[0]['co'][1]==x['right'][1])for x in src):
    totals['unchanged_curves']+=1;totals['new_keys']+=len(src);newhash.update(digest([action.name,fc.data_path,fc.array_index,src]).encode());continue
   old,new,target=key_rows(src);totals['changed_curves']+=1;totals['new_keys']+=len(target);need(len(target)>=len(src),'actual previous action source key anchors disappeared')
   discr=all(x['interpolation']=='CONSTANT'for x in src);witness=set(FIXED)
   if discr:
    # all visibly changing true integer film dates around each mapped
    # event. Attached and shed actor changes map to same exact event time.
    for k in src:
     f=new_frame(k['co'][0]);witness.update(x for x in (math.floor(f)-1,math.floor(f),math.ceil(f),math.ceil(f)+1)if 1<=x<=720)
   # Actual native previous evaluator, not just the mathematical curve.
   # Relative tolerance accommodates actual Blender float32 evaluation.
   checks=[]
   for t in sorted(witness):
    o=old_age(t);o32=struct.unpack('<f',struct.pack('<f',o))[0];v=fc.evaluate(o);math0=segment_value_at(old,src,o);old_math32=segment_value_at(old,src,o32)
    err=abs(v-old_math32);proof_max=max(proof_max,err);need((err<=max(7e-6,2e-6*abs(v)))if not discr else err==0,'actual old native FCurve disagrees with exact source interpolation')
    math1=segment_value_at(new,target,t);need(abs(math0-math1)<=max(1e-10,1e-10*abs(math0)),'pure exact same physical old developmental action composition differs');checks.append((t,v))
   need(hasattr(fc.keyframe_points,'clear')and hasattr(fc.keyframe_points,'add'),'native actual editable keyframe collection API unavailable')
   fc.keyframe_points.clear();fc.keyframe_points.add(len(target));fc.keyframe_points.foreach_set('co',array('f',(v for q in target for v in q['co'])))
   for kp,q in zip(fc.keyframe_points,target):
    kp.interpolation=q['interpolation'];kp.handle_left_type='FREE';kp.handle_right_type='FREE';kp.handle_left=q['left'];kp.handle_right=q['right']
   fc.update()
   for f,oldval in checks:
    v=fc.evaluate(f);err=abs(v-oldval);new_max=max(new_max,err)
    if discr:need(err==0,'actual native integer mapped visibility/old handoff changed source state');exact_discrete_count+=1
    else:need(err<=max(2e-5,3e-6*abs(oldval)),'actual new native FCurve changed physical same-age old source pose beyond binary32 tolerance')
    oldcc+=1
   rev=key_data(fc);need(len(rev)==len(target),'actual retimed new native keyframe roster differs');newhash.update(digest([action.name,fc.data_path,fc.array_index,rev]).encode())
  if anum%75==0:stage('actual_same_age_native_action_clock',actions=anum+1,curves=totals['curves'],new_keys=totals['new_keys'])
 return dict(**pre,actual_source_all_action_counts=dict(totals),actual_old_source_all_native_key_geometry_sha256=oldhash.hexdigest(),actual_new_source_all_native_key_geometry_sha256=newhash.hexdigest(),actual_same_age_native_source_evaluation_witnesses=oldcc,actual_exact_native_changed_discrete_visibility_witnesses=exact_discrete_count,actual_native_old_to_exact_math_max_error=proof_max,actual_new_native_to_old_same_age_max_error=new_max,actual_source_f365_plus_same_age_clock_exact=all(old_age(f)==f for f in range(365,721)),actual_same_old_native_source_action_data_editable=True)
