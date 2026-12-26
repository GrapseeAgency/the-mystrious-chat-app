"""Actual original physical leaf pair handoff correction for new juvenile
retiming: original attached source scale had (drop-1,1),(drop,1e-5)
LINEAR, while hide-render steps at drop and fallen scale becomes1.
Original integer-frame proof passed but a noninteger old biological age
can visibly contract the attached real leaf before the full-size fallen
counterpart. Hold *same metric geometry* exactly until the same source
visibility event, and keep hidden fallen scale tiny until that event.
All other keys, old/new exact world transfer positions/rotation, source
leaf sizes, abscission dates, old geometry and ground remain unchanged.
Native root-only source; no worker launch.
"""
import collections,math,json,hashlib

def need(x,m):
 if not x:raise RuntimeError(m)
def curve(owner,path,k):
 a=owner.animation_data.action;need(a is not None,'actual inserted native leaf source action missing');q=[f for f in a.fcurves if f.data_path==path and f.array_index==k];need(len(q)==1,'actual original leaf pair required exact curve missing');return q[0]
def metric(f,v,e=2e-6):return abs(f-v)<e

def hold_metric_leaf_handoff(scene,stage):
 roles=(('V24 attached juvenile leaf ','V24 fallen juvenile leaf ','abscission_frame',135),('V242 attached actual leader leaf ','V242 fallen actual leader leaf ','v242_abscission_frame',120),('V245 attached true branch flush leaf ','V245 fallen true branch flush leaf ','v245_abscission_frame',64));rows=[];acts=set()
 for a,b,key,count in roles:
  owners=sorted((o for o in scene.objects if o.name.startswith(a)),key=lambda x:x.name);need(len(owners)==count,'actual exact genuine attached leaf pair roster changed '+a)
  for o in owners:
   p=scene.objects.get(b+o.name[len(a):]);need(p is not None and p.data==o.data and o.parent is not None and p.parent is None and o.get(key)==p.get(key),'actual original same metric leaf detached counterpart/source clock differs');drop=int(o[key]);need(drop>=3 and drop<=720,'actual old physical leaf detach clock invalid');an=o.animation_data.action.name;bn=p.animation_data.action.name;need(an not in acts and bn not in acts and an!=bn,'actual unique true leaf scale action unexpectedly shared');acts.update((an,bn));oa=curve(o,'hide_render',0);ob=curve(p,'hide_render',0);need([oa.evaluate(drop-.5),oa.evaluate(drop),ob.evaluate(drop-.5),ob.evaluate(drop)]==[0.,1.,1.,0.],'actual true leaf source visibility handoff differs')
   before=[];after=[]
   for k in range(3):
    fc=curve(o,'scale',k);gc=curve(p,'scale',k);a0=[q for q in fc.keyframe_points if metric(q.co[0],drop-1)];a1=[q for q in fc.keyframe_points if metric(q.co[0],drop)];b0=[q for q in gc.keyframe_points if metric(q.co[0],drop-1)];b1=[q for q in gc.keyframe_points if metric(q.co[0],drop)];need(len(a0)==len(a1)==len(b0)==len(b1)==1 and metric(a0[0].co[1],1.)and metric(a1[0].co[1],1e-5)and metric(b0[0].co[1],1e-5)and metric(b1[0].co[1],1.),'actual real source old and detached scale endpoints differ');old=(fc.evaluate(drop-.5),gc.evaluate(drop-.5));need(.45<old[0]<.55 and .45<old[1]<.55 or metric(old[0],1.)and metric(old[1],1e-5),'actual old pre-handoff size curve not expected linear or already exact held')
    before.append(old);a0[0].interpolation='CONSTANT';b0[0].interpolation='CONSTANT';fc.update();gc.update();checks=[]
    for t in(drop-1,drop-.75,drop-.5,drop-.25,drop-.015):
     av=fc.evaluate(t);bv=gc.evaluate(t);need(metric(av,1.)and metric(bv,1e-5),'actual still-contracted source visible leaf before handoff');checks.append((t,av,bv))
    need(metric(fc.evaluate(drop),1e-5)and metric(gc.evaluate(drop),1.)and [oa.evaluate(drop-.5),oa.evaluate(drop),ob.evaluate(drop-.5),ob.evaluate(drop)]==[0.,1.,1.,0.],'actual same physical leaf visibility or endpoint changed');after.append(checks)
   rows.append(dict(source_role=a.rstrip(),actual_attached_actor=o.name,actual_detached_actor=p.name,actual_same_leaf_mesh=o.data.name,actual_matching_original_detachment_age=drop,actual_old_mid_transition_attached_and_fallen_scale_values=before,actual_new_metric_held_before_world_handoff_scale_witnesses=after,actual_same_source_leaf_visibility_event_unchanged=True))
   if len(rows)%60==0:stage('actual_paired_leaf_abscission_retains_true_metric_body',leaf_pairs=len(rows))
 need(len(rows)==319,'actual all original+new true leaf pair handoff count differs');return dict(actual_true_paired_leaf_no_contraction_count=len(rows),actual_genuine_old_original_leaf_pairs=299,actual_genuine_new_fixed_leaf_pairs=20,actual_exact_unchanged_visibility_world_handoff_clock=True,actual_true_same_metric_size_before_detachment=True,actual_source_each_pair_native_evaluation_proof_sha256=hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(',',':')).encode()).hexdigest(),actual_old_mid_transition_visible_scale_min=min(x[0]for r in rows for x in r['actual_old_mid_transition_attached_and_fallen_scale_values']),actual_new_metric_before_detachment_min=min(x[1]for r in rows for q in r['actual_new_metric_held_before_world_handoff_scale_witnesses']for x in q))
