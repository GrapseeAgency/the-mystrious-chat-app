"""Native source only, exact physical retained lower leaves first, then
disjoint other original and newly established genuine leaf pairs. This
transcription retains every actual V2633 per-pair endpoint/visibility/
unique-action/metric hold gate. A smaller stage can never claim all 319.
No old source writes or worker launch."""
import hashlib,json
LOW=('V24 attached juvenile leaf ','V24 fallen juvenile leaf ','abscission_frame')
APICAL=('V242 attached actual leader leaf ','V242 fallen actual leader leaf ','v242_abscission_frame')
BRANCH=('V245 attached true branch flush leaf ','V245 fallen true branch flush leaf ','v245_abscission_frame')
def need(q,m):
 if not q:raise RuntimeError(m)
def curve(o,p,k):
 a=o.animation_data.action;need(a is not None,'actual original leaf action missing');f=[x for x in a.fcurves if x.data_path==p and x.array_index==k];need(len(f)==1,'actual native physical leaf source channel missing');return f[0]
def metric(x,y):return abs(x-y)<2e-6
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def scoped_role_owners(scene,scope,new_names=()):
 roles={'135-existing-low':((LOW,135),),'164-other-original':((APICAL,100),(BRANCH,64)),'20-new-fixed':((APICAL,20),),'319-all-final':((LOW,135),(APICAL,120),(BRANCH,64))}
 need(scope in roles,'exact standalone physical leaf scope required');new=set(new_names);need((scope=='20-new-fixed' and len(new)==20)or(scope!='20-new-fixed' and not new),'explicit exact new genuine source leaf identities required only for new20')
 owners=[]
 for (a,b,key),count in roles[scope]:
  oo=sorted((o for o in scene.objects if o.name.startswith(a)and(scope!='20-new-fixed' or o.name in new)),key=lambda o:o.name);need(len(oo)==count,'actual exact physical leaf roster count differs '+a)
  if scope=='20-new-fixed':need(set(o.name for o in oo)==new,'actual new exact source leaf identities differ')
  for o in oo:
   p=scene.objects.get(b+o.name[len(a):]);need(p is not None and p.data==o.data and o.parent is not None and p.parent is None and o.get(key)==p.get(key),'actual source same-metric pair ownership or original clock differs');owners.append((o,p,a,key))
 need(len(owners)==sum(c for _,c in roles[scope]),'actual physical source pair roster count differs')
 return owners
def apply_metric_hold(scene,scope,stage,*,new_names=(),verify_only=False):
 rows=[];acts=set()
 for o,p,role,key in scoped_role_owners(scene,scope,new_names):
  drop=int(o[key]);need(3<=drop<=720,'actual old physical leaf detach age invalid');an=o.animation_data.action.name;bn=p.animation_data.action.name;need(an not in acts and bn not in acts and an!=bn,'actual true pair source scale action unexpectedly shared');acts.update((an,bn));oa=curve(o,'hide_render',0);ob=curve(p,'hide_render',0);vis=lambda t:[oa.evaluate(t),ob.evaluate(t)];need(vis(drop-.5)==[0.,1.]and vis(drop)==[1.,0.],'actual physical leaf original visibility handoff differs');before=[];after=[]
  for k in range(3):
   a=curve(o,'scale',k);b=curve(p,'scale',k);a0=[x for x in a.keyframe_points if metric(x.co[0],drop-1)];a1=[x for x in a.keyframe_points if metric(x.co[0],drop)];b0=[x for x in b.keyframe_points if metric(x.co[0],drop-1)];b1=[x for x in b.keyframe_points if metric(x.co[0],drop)]
   need(len(a0)==len(a1)==len(b0)==len(b1)==1 and metric(a0[0].co[1],1.)and metric(a1[0].co[1],1e-5)and metric(b0[0].co[1],1e-5)and metric(b1[0].co[1],1.),'actual original source old and detached scale endpoints differ')
   old=(a.evaluate(drop-.5),b.evaluate(drop-.5));already=metric(old[0],1.)and metric(old[1],1e-5);need(already if verify_only else (.45<old[0]<.55 and .45<old[1]<.55 or already),'actual true source handoff physical scale interpolation differs')
   before.append(old)
   if not verify_only:
    a0[0].interpolation='CONSTANT';b0[0].interpolation='CONSTANT';a.update();b.update()
   else:need(a0[0].interpolation==b0[0].interpolation=='CONSTANT','actual saved same metric native key held step missing')
   checks=[]
   for t in(drop-1,drop-.75,drop-.5,drop-.25,drop-.015):
    av,bv=a.evaluate(t),b.evaluate(t);need(metric(av,1.)and metric(bv,1e-5)and vis(t)==[0.,1.],'actual native visible source leaf contracts before exact detach');checks.append((t,av,bv))
   need(metric(a.evaluate(drop),1e-5)and metric(b.evaluate(drop),1.)and vis(drop)==[1.,0.],'actual exact same physical leaf original event/geometry changed');after.append(checks)
  rows.append(dict(role=role.rstrip(),attached_actor=o.name,fallen_actor=p.name,same_leaf_mesh=o.data.name,actual_old_biological_detachment_age=drop,actual_old_mid_transition=before,actual_noninteger_same_metric_witnesses=after,original_visibility_event_unchanged=True))
  if len(rows)%40==0:stage('actual_smaller_scoped_native_whole_metric_leaf_handoff',scope=scope,actual_leaf_pairs=len(rows))
 need(rows and len(set(x['attached_actor']for x in rows))==len(rows),'actual unique scoped leaf roster differs')
 stable=[{k:v for k,v in r.items()if k!='actual_old_mid_transition'}for r in rows]
 return dict(scope=scope,actual_native_genuine_same_metric_pair_count=len(rows),actual_native_scope_only_not_full319=scope!='319-all-final',actual_pair_name_roster_sha256=digest(sorted((r['attached_actor'],r['fallen_actor'])for r in rows)),actual_stable_physical_source_witness_sha256=digest(stable),actual_native_same_metric_visible_size_min=min(x[1]for r in rows for q in r['actual_noninteger_same_metric_witnesses']for x in q),actual_source_all_pair_visibility_endpoints_exact=True,actual_no_contraction_before_original_clock_event=True,actual_original_native_unique_target_scale_actions=sorted(acts),actual_evidence=rows)
