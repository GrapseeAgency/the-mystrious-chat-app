"""Future root-only bounded native common-clock action batch component.
Exactly original dense V263 100-knot biological same-age map, original
actual native interpolation verification and no untracked time driver.
Each called batch must be explicitly pinned from actual post-organ clean
source semantic ledger. No partially retimed scene optical/production
claim, no old source write, no worker native launch."""
import math,hashlib,struct,collections,json
from array import array
from fast_exact_fcurve_clock_v264 import old_age,new_frame,key_rows_fast,evaluator,CLOCK
from exact_fcurve_reparameterization import need
from native_same_age_curve_adapter import key_data,ensure_action_only_time,FIXED
ENUM={'CONSTANT':0,'LINEAR':1,'BEZIER':2}
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def native_semantic(rows):
 h=hashlib.sha256()
 for path,i,kk in sorted(rows,key=lambda a:(a[0],a[1])):
  p=path.encode('utf8');h.update(struct.pack('<I',len(p)));h.update(p);h.update(struct.pack('<iI',i,len(kk)))
  for k in kk:h.update(struct.pack('<6fB',*k['co'],*k['left'],*k['right'],ENUM[k['interpolation']]))
 return h.hexdigest()
def native_action_rows(action):
 need(hasattr(action,'fcurves')and len(action.fcurves)>0 and(not hasattr(action,'slots')or len(action.slots)<=1),'actual previous exact legacy native action sources unavailable')
 result=[];keyset=set()
 for fc in sorted(action.fcurves,key=lambda f:(f.data_path,f.array_index)):
  k=(fc.data_path,fc.array_index);need(k not in keyset and not fc.modifiers and not fc.sampled_points and fc.extrapolation=='CONSTANT' and len(fc.keyframe_points)>0,'actual original native source unsupported channel modifier/sampled/extrapolation');keyset.add(k);z=key_data(fc);need(all(r['interpolation']in ENUM for r in z),'actual native source unsupported interpolation');result.append((fc.data_path,fc.array_index,z))
 return result
def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]
def apply_actual_exact_dense_clock_batch(bpy,stage,batch,baseline):
 """Modify only explicitly named, not-yet-retimed actual action IDs.
 baseline is exact current post-organ original source semantic manifest,
 never a prediction or old pre-organ source. Caller validates previous
 completed scopes + raw byte custody and records disjoint coverage."""
 names=batch['original_action_names'];allnames=sorted(baseline);need(names and len(names)==len(set(names))and all(n in baseline for n in names)and len(bpy.data.actions)==len(allnames)and sorted(x.name for x in bpy.data.actions)==allnames and digest(names)==batch['original_action_names_sha256'],'exact actual current original source native action batch/complete identities differ')
 pre=ensure_action_only_time(bpy);stage('actual_distinct_dense_common_clock_batch_original_actions_validated',scope=batch['batch'],actions=len(names))
 totals=collections.Counter();proof=[];oldmax=0.;newmax=0.
 for i,name in enumerate(names):
  action=bpy.data.actions[name];source=native_action_rows(action);oldid=native_semantic(source);exp=baseline[name];need(oldid==exp['actual_source_semantic_sha256']and len(source)==exp['curves']and sum(len(k)for _,__,k in source)==exp['original_keys'],'actual unretimed original batch actor source path/coordinate ledger changed '+name);atot=collections.Counter()
  for path,idx,src in source:
   fc=next(f for f in action.fcurves if f.data_path==path and f.array_index==idx);atot['curves']+=1;atot['old_keys']+=len(src)
   if len(src)==1 or src[0]['co'][0]>=365 or all(r['co'][1]==src[0]['co'][1]and(r['interpolation']!='BEZIER'or r['left'][1]==src[0]['co'][1]==r['right'][1])for r in src):
    atot['unchanged_curves']+=1;atot['new_keys']+=len(src);continue
   old,new,target=key_rows_fast(src);oe=evaluator(old,src);ne=evaluator(new,target);atot['changed_curves']+=1;atot['new_keys']+=len(target);need(len(target)>=len(src)and all(f32(a['co'][0])<f32(b['co'][0])for a,b in zip(target,target[1:])),'actual original source key anchors/unique time float32 support differ')
   discrete=all(r['interpolation']=='CONSTANT'for r in src);witness=set(FIXED)
   if discrete:
    for r in src:
     t=new_frame(r['co'][0]);witness.update(x for x in (math.floor(t)-1,math.floor(t),math.ceil(t),math.ceil(t)+1)if 1<=x<=720)
   checks=[]
   for t in sorted(witness):
    o=old_age(t);o32=f32(o);v=fc.evaluate(o);m0=oe(o);m32=oe(o32);err=abs(v-m32);oldmax=max(oldmax,err);need(err==0 if discrete else err<=max(7e-6,2e-6*abs(v)),'actual previous native evaluator differs exact original same-age curve');need(abs(m0-ne(t))<=max(1e-10,1e-10*abs(m0)),'original exact same physical age pure dense clock differs');checks.append((t,v))
   kp=fc.keyframe_points;need(hasattr(kp,'clear')and hasattr(kp,'add'),'actual source native editable key collection API missing');kp.clear();kp.add(len(target));kp.foreach_set('co',array('f',(v for r in target for v in r['co'])))
   # Same exact original V263 action mutation; do not substitute a
   # different interpolation type or sparse native source timeline.
   for k,r in zip(kp,target):
    k.interpolation=r['interpolation'];k.handle_left_type='FREE';k.handle_right_type='FREE';k.handle_left=r['left'];k.handle_right=r['right']
   fc.update()
   for t,v in checks:
    e=abs(fc.evaluate(t)-v);newmax=max(newmax,e);need(e==0 if discrete else e<=max(2e-5,3e-6*abs(v)),'actual new native batch same physical age source changed beyond prior exact tolerances');atot['native_same_age_witnesses']+=1
    if discrete:atot['native_exact_discrete_witnesses']+=1
   rev=key_data(fc);need(len(rev)==len(target)and all(z['interpolation']==r['interpolation']and tuple(z['co'])==tuple(f32(x)for x in r['co']) for z,r in zip(rev,target)),'actual stored new native action original exact key coordinate/chronology differs')
   # Bezier handles themselves are physical interpolation geometry; other
   # linear/constant handle tangents cannot change evaluation.
   for j,(z,r)in enumerate(zip(rev,target)):
    if j+1<len(rev) and r['interpolation']=='BEZIER':need(tuple(z['right'])==tuple(f32(x)for x in r['right'])and tuple(rev[j+1]['left'])==tuple(f32(x)for x in target[j+1]['left']),'actual native original exact Bezier geometry changed')
  new=native_action_rows(action);newid=native_semantic(new);need(atot['new_keys']==exp['expected_dense_source_key_count'] and sum(len(k)for _,__,k in new)==atot['new_keys'] and len(new)==atot['curves']==exp['curves'],'actual generated dense native source keycount differs exact original post-organ source calculation')
  if not atot['changed_curves']:need(newid==oldid,'actual untouched native source semantic action changed')
  proof.append(dict(action=name,actual_old_native_semantic_sha256=oldid,actual_new_native_semantic_sha256=newid,**dict(atot)));totals.update(atot)
  if (i+1)%25==0:stage('actual_distinct_exact_dense_native_action_batch_progress',batch=batch['batch'],actions=i+1,actual_curves=totals['curves'],actual_new_keys=totals['new_keys'])
 need(len(proof)==len(names)and all(old_age(f)==f for f in range(365,721)),'actual source full requested distinct batch identity or original adult clock differs')
 return dict(**pre,actual_native_disjoint_scope_only=True,actual_dense_source_clock_knot_count=len(CLOCK),actual_native_batch=batch['batch'],actual_native_batch_source_actions=names,actual_native_batch_source_action_roster_sha256=batch['original_action_names_sha256'],actual_native_batch_action_semantic_receipts=proof,actual_native_batch_measured_counts=dict(totals),actual_native_batch_old_to_exact_math_max_error=oldmax,actual_native_batch_new_to_old_same_age_max_error=newmax,actual_source_f365_plus_exact=True,actual_partial_scene_not_globally_synchronized=True)
