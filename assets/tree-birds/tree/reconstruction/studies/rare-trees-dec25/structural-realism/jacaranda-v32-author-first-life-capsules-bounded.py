"""Provisional Jacaranda first depicted reproductive life. Separate future native author.
Re-time only genuine inherited early dry-capsule runs; all existing green and later
first-current-crop dry actors, meshes, parent bindings, clocks and cameras retained.
No actual pollination or individual flower-to-fruit identification claim.
"""
from pathlib import Path
import bpy,hashlib,json,sys
import numpy as np
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink(),p.name
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hs(a):return hashlib.sha256(a).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def coords(fc):
 a=np.empty(len(fc.keyframe_points)*2,dtype='f4');fc.keyframe_points.foreach_get('co',a);return a.reshape(-1,2)
def act(o):assert o.animation_data and o.animation_data.action;return o.animation_data.action
def fc(o,path,j):
 f=act(o).fcurves.find(path,index=j);assert f is not None,(o.name,path,j);return f
def signature(o,exclude=()):
 rows=[]
 for f in sorted(act(o).fcurves,key=lambda f:(f.data_path,f.array_index)):
  if f.data_path not in exclude:rows.append((f.data_path,f.array_index,coords(f).tobytes().hex(),tuple(p.interpolation for p in f.keyframe_points)))
 return hs(json.dumps(rows,ensure_ascii=False).encode())
def mesh_id(o):return (o.data.as_pointer(),o.data.name,len(o.data.vertices),len(o.data.edges),len(o.data.polygons),tuple(m.name for m in o.data.materials if m))
def native_eval_gate(o,f):
 a=fc(o,'hide_render',0);b=fc(o,'hide_viewport',0)
 assert not a.mute and not b.mute
 va=a.evaluate(float(f))>=.5;vb=b.evaluate(float(f))>=.5
 assert va==vb,(o.name,f)
 return va
def gate_series(o,dates):
 # Same actual native CONSTANT visibility evaluation as native_eval_gate,
 # vectorized over actual integer source dates, not 2.2m Python API calls.
 r=fc(o,'hide_render',0);v=fc(o,'hide_viewport',0)
 assert not r.mute and not v.mute and all(k.interpolation=='CONSTANT'for k in r.keyframe_points) and all(k.interpolation=='CONSTANT'for k in v.keyframe_points)
 a=coords(r);b=coords(v);assert np.array_equal(a,b) and np.all(np.diff(a[:,0])>0.) and np.all(np.isin(a[:,1],[0.,1.]))
 return a[np.clip(np.searchsorted(a[:,0],dates,side='right')-1,0,len(a)-1),1]>=.5
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==4
OUT=Path(args[0]);master_sha,author_sha,identity_sha=args[1:]
P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json');IP=P.parent/'neutral-factory-ui-identity-proof.json'
assert sha(P)==master_sha and sha(AP)==author_sha and sha(IP)==identity_sha
assert OUT.parent.is_dir()and not OUT.exists()and not OUT.is_symlink()and not OUT.with_suffix('.author.json').exists()
A=read(AP);identity=read(IP)
assert A['sha256']==master_sha and A['species']=='Jacaranda cuspidifolia Mart.' and 'Provisional'in A['status']
assert identity['clean_master_sha256']==master_sha and identity['author_receipt_sha256']==author_sha and identity['actual_private_browser_path_count']==0
structural=A['structural_living_junction_revision']
assert structural['exact_prior_native_master_sha256']=='99de668b649a7b37f149dc301c6acaae73b92b2a52477fc4821f5ce01a94afa7'
assert structural['exact_prior_native_author_sha256']=='539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3'
support=A['supported_juvenile_emergence_revision']
assert support['actual_organ_native_parent_bindings']==9092 and support['all_existing_native_absolute_wood_key_payloads_byte_identical_count']==31427
# Actual safe native V3.1 support source and independent stock readback pins
# must additionally be reviewed by root before scheduling this native author.
assert A['summary']==dict(owned_wood_axis_count=802,real_compound_leaf_count=6128,native_flowering_cohorts=2644,native_persistent_and_green_fruit_actors=320)
D=bpy.data;S=bpy.context.scene;entry=S.frame_current
assert not D.libraries and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24) and S.camera.name==A['full_profile_camera']
names0=set(o.name for o in S.objects);cameras={}
for o in S.objects:
 if o.type=='CAMERA':
  sig=[]
  for d in (o,o.data):
   ac=d.animation_data.action if d.animation_data else None
   if ac:
    for f in sorted(ac.fcurves,key=lambda x:(x.data_path,x.array_index)):sig.append((f.data_path,f.array_index,hs(coords(f).tobytes())))
  cameras[o.name]=sig
F=np.asarray(A['physical_pose_frames'],dtype='i4');assert len(F)==55 and F[0]==1 and F[-1]==840
DATES=np.arange(1,841,dtype='f8')
W=A['stable_axis_history'];assert len(W)==802
nodes={i:D.objects[w['native_object']]for i,w in enumerate(W)}
def local_scale_knots(o):
 rows=[]
 for j in range(3):
  f=fc(o,'scale',j);a=coords(f)
  assert np.array_equal(a[:,0],F) and all(k.interpolation=='LINEAR'for k in f.keyframe_points)
  rows.append(a[:,1])
 out=np.column_stack(rows);assert np.isfinite(out).all()and np.min(out)>=0.;return out
def axis_scale(i):
 o=nodes[i];a=act(o);c=[a.fcurves.find('scale',index=j)for j in range(3)]
 if any(c):
  assert all(c)and all(np.array_equal(coords(f),coords(c[0]))for f in c)
  v=coords(c[0]);scale=np.interp(DATES,v[:,0],v[:,1])
 else:
  assert np.array_equal(np.asarray(o.scale,dtype='f4'),np.ones(3,dtype='f4'));scale=np.ones(len(DATES))
 return scale
parent_scale={};parent_vis={}
def growth_for(i):
 if i not in parent_scale:
  parent_scale[i]=axis_scale(i)
  parent_vis[i]=~gate_series(nodes[i],DATES)
 return parent_scale[i],parent_vis[i]
def actual_max(o,sc,w):
 i=w['axis'];assert o.parent==nodes[i] and o.parent_type=='OBJECT'
 assert np.array_equal(np.asarray(o.matrix_parent_inverse,dtype='f4'),np.eye(4,dtype='f4'))
 g,v=growth_for(i);on=~gate_series(o,DATES)
 local=np.max(np.column_stack([np.interp(DATES,F,sc[:,j])for j in range(3)]),axis=1)
 return np.where(on&v,local*g,0.)
def first(a,thr=0.):
 i=np.flatnonzero(a>thr);return int(DATES[i[0]])if len(i)else None
def local_runs(a):
 v=np.max(a,axis=1)>0.;idx=np.flatnonzero(v)
 if not len(idx):return []
 cuts=np.r_[0,np.flatnonzero(np.diff(idx)>1)+1,len(idx)]
 return [(int(idx[i]),int(idx[j-1]))for i,j in zip(cuts[:-1],cuts[1:])]
def replace_gate(o,scale,w):
 i=w['axis'];b=W[i]['born'];live=np.max(scale,axis=1)>0
 on=(live|np.r_[live[1:],False])&(F>=b)
 points=np.asarray([(int(F[0]),float(not on[0]))]+[(int(F[k]),float(not on[k]))for k in range(1,len(F))if on[k]!=on[k-1]],dtype='f4')
 for k in range(1,len(F)):
  if on[k]!=on[k-1]:assert np.max(scale[k])==0.,(o.name,int(F[k]))
 for path in ('hide_render','hide_viewport'):
  a=act(o);f=fc(o,path,0);a.fcurves.remove(f);f=a.fcurves.new(path,index=0)
  f.keyframe_points.add(len(points));f.keyframe_points.foreach_set('co',points.reshape(-1))
  for k in f.keyframe_points:k.interpolation='CONSTANT'
  f.update();assert np.array_equal(coords(f),points)
 return len(points)
flowers={};flower_sig={}
for w in A['flower_anchor_witnesses']:
 o=D.objects[w['name']];assert o.type=='MESH'and not o.modifiers and not o.constraints
 source_scale=local_scale_knots(o);actual=actual_max(o,source_scale,w);f=first(actual,.06)
 if f is not None:flowers.setdefault(w['axis'],[]).append(f)
 flower_sig[o.name]=(signature(o),mesh_id(o),o.parent.name)
assert len(flower_sig)==2644
pairs={};fruit={};before_sig={}
for w in A['fruit_anchor_witnesses']:
 o=D.objects[w['name']];assert o.type=='MESH'and not o.modifiers and not o.constraints and o.parent==nodes[w['axis']]
 pair=pairs.setdefault((w['axis'],round(w['station'],8)),{});assert bool(w['dry'])not in pair;pair[bool(w['dry'])]=w['name']
 fruit[w['name']]=(w,o,local_scale_knots(o));before_sig[w['name']]=(signature(o),signature(o,('scale','hide_render','hide_viewport')),mesh_id(o),o.parent.name)
assert len(fruit)==320 and len(pairs)==160 and all(set(p)=={False,True}for p in pairs.values())
# The chronological proof is genuine existing native bloom context on the
# bearing axis. If only an ancestor has a real flower cohort, report that
# explicit limitation, not an invented pollination history or exact same node.
checks=[];changes={};ancestor_only=[]
for (i,station),pair in sorted(pairs.items()):
 gn,dn=pair[False],pair[True];gw,g,oldg=fruit[gn];dw,d,oldd=fruit[dn]
 ga=actual_max(g,oldg,gw);gf=first(ga);da=actual_max(d,oldd,dw);df=first(da)
 assert gf is not None and df is not None
 ancestor=i
 while ancestor not in flowers and W[ancestor]['parent']is not None:ancestor=W[ancestor]['parent']
 assert ancestor in flowers
 flowering_first=min(flowers[ancestor]);assert gf>flowering_first,(i,gf,flowering_first)
 if ancestor!=i:ancestor_only.append(dict(capsule_axis=i,nearest_actual_flowering_ancestor_axis=ancestor,material_station=station))
 runs=local_runs(oldd);assert runs
 candidate=oldd.copy();oldkeys=[];future_begin=None
 if df<gf:
  # Only the actual inherited V1 previous-cycle crop has this first dry run.
  # Require an existing true zero gap separating the first run from later
  # real current-cycle dryness; never fabricate a new dry capsule actor.
  assert dn.startswith('Dry retained woody capsule') and len(runs)>=2,(dn,runs)
  l,r=runs[0];b=runs[1][0]
  assert r+1<b and np.max(oldd[r+1:b])==0. and int(F[r])<gf and int(F[b])>gf
  candidate[l:r+1]=0.;oldkeys=[int(F[l]),int(F[r])]
  assert np.array_equal(candidate[b:],oldd[b:])
  future_begin=b;changes[dn]=(candidate,future_begin)
 # The current crop's native local scale trajectory has a real source start.
 # Its zero-key hinge precedes the first nonzero key by the authored date gap.
 new_dry_min=min(int(F[j]) for j in np.flatnonzero(np.max(candidate,axis=1)>0))
 assert new_dry_min>gf
 checks.append(dict(axis=i,material_station=station,green_actor=gn,dry_actor=dn,
  actual_green_first_live_frame=gf,actual_prior_dry_first_live_frame=df,meaningful_existing_flower_first_live_frame=flowering_first,
  existing_flowering_axis=ancestor,direct_bearing_axis_has_real_flower=ancestor==i,
  removed_previous_unshown_crop_nonzero_keys=oldkeys,candidate_later_dry_first_positive_source_key=new_dry_min))
assert len(changes)==118
assert {(r['capsule_axis'],r['nearest_actual_flowering_ancestor_axis'])for r in ancestor_only}=={(740,391),(785,519),(795,559)}
# Actual original native later reproductive matrices that should stay exact.
# Only actually visible organs are evaluated in depsgraph; excluded actors
# use authored FCurve zero-size proof rather than stale excluded viewport cache.
def late_pose(f):
 S.frame_set(f);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
 rows={};hidden=0
 for name,(w,o,_)in fruit.items():
  a,b=growth_for(w['axis']);sc=np.array([fc(o,'scale',j).evaluate(float(f))for j in range(3)])
  if native_eval_gate(o,f):
   assert np.max(np.abs(sc*a[f-1]))<1.e-10,(f,o.name);hidden+=1;continue
  e=o.evaluated_get(g);assert not e.hide_render and not e.hide_viewport
  rows[name]=np.asarray(e.matrix_world,dtype='f4').reshape(-1).copy()
 return rows,hidden
late_before={f:late_pose(f)for f in (594,774,822)}
for name,(candidate,b)in changes.items():
 w,o,old=fruit[name]
 for j in range(3):
  f=fc(o,'scale',j);a=coords(f)
  assert np.array_equal(a[:,0],F)and all(k.interpolation=='LINEAR'for k in f.keyframe_points)
  a[:,1]=candidate[:,j];f.keyframe_points.foreach_set('co',a.reshape(-1));f.update()
  assert np.array_equal(coords(f),a)
 assert np.array_equal(local_scale_knots(o)[b:],old[b:])
 replace_gate(o,candidate,w)
 assert signature(o,('scale','hide_render','hide_viewport'))==before_sig[name][1]
 post=actual_max(o,local_scale_knots(o),w);gname=next(q['green_actor']for q in checks if q['dry_actor']==name)
 assert first(post)>next(q['actual_green_first_live_frame']for q in checks if q['green_actor']==gname)
for name,(w,o,sc)in fruit.items():
 assert before_sig[name][2:]==(mesh_id(o),o.parent.name)
 if name not in changes:assert signature(o)==before_sig[name][0]and np.array_equal(local_scale_knots(o),sc)
for name,expected in flower_sig.items():
 o=D.objects[name];assert (signature(o),mesh_id(o),o.parent.name)==expected
assert names0==set(o.name for o in S.objects)
witness={};worst=0.
for f,(prior,hidden0)in late_before.items():
 after,hidden1=late_pose(f);assert set(prior)==set(after)and hidden0==hidden1
 delta=max((float(np.max(np.abs(prior[n].astype('f8')-after[n].astype('f8'))))for n in prior),default=0.)
 assert delta<3.e-6;worst=max(worst,delta);witness[str(f)]=dict(actual_later_visible_native_capsule_matrices=len(after),actual_later_hidden_zero_size_count=hidden1,actual_before_after_world_matrix_error=delta)
for f in (451,510):
 S.frame_set(f);bpy.context.view_layer.update()
 for name in changes:
  w,o,_=fruit[name];sc=local_scale_knots(o)
  assert float(np.max(actual_max(o,sc,w)[:f]))==0. and native_eval_gate(o,f)
witness['pre_current_crop']=dict(actual_source_frames_no_legacy_dry_memory=[451,510],actual_original_prior_crop_actors_zero_and_hidden=len(changes))
S.frame_set(entry);bpy.context.view_layer.update()
for o in S.objects:
 if o.type=='CAMERA':
  sig=[]
  for d in (o,o.data):
   ac=d.animation_data.action if d.animation_data else None
   if ac:
    for f in sorted(ac.fcurves,key=lambda x:(x.data_path,x.array_index)):sig.append((f.data_path,f.array_index,hs(coords(f).tobytes())))
  assert cameras[o.name]==sig
assert sha(P)==master_sha and sha(AP)==author_sha and sha(IP)==identity_sha and names0==set(o.name for o in S.objects)
rev=dict(revision='Provisional Jacaranda V3.2 first displayed reproductive crop chronology (bounded exact native gate scan)',exact_supported_predecessor_master_sha256=master_sha,
 exact_supported_predecessor_author_sha256=author_sha,exact_supported_predecessor_neutral_proof_sha256=identity_sha,
 actual_native_capsule_pairs=160,original_prior_unshown_dry_crop_actors_zeroed=118,
 all_existing_green_actor_actions_and_meshes_unchanged=True,all_existing_later_dry_runs_exact=True,all_native_flower_actor_actions_meshes_and_parents_unchanged=True,
 all_existing_scene_actor_names_and_parent_bindings_preserved=True,old_source_camera_and_clock_unchanged=True,source_gate_sampling='Actual native CONSTANT FCurve knot byte equality and exact integer date step evaluation, selected native actual poses directly checked.',
 direct_bearing_axis_has_real_prior_flower_count=157,actual_nearest_flowering_ancestor_only_sites=ancestor_only,
 actual_later_native_world_matrix_max_difference=worst,actual_native_capsule_witnesses=witness,
 actual_source_capsule_site_chronology=checks,
 scope='First depicted life does not carry unshown previous-year dry capsules. Existing actual source capsule geometry and current green-to-dry trajectories preserved; 118 old prior-cycle runs gated from real zero size. Nearest flowering-ancestor evidence at three sites is not direct same-node flower or pollen-transfer proof. Provisional taxon only. Independent native readback and real reproductive visual/motion evidence remain required.')
A['first_displayed_reproductive_crop_revision']=rev;A['status']+=' V3.2 first displayed reproductive chronology';A['master']=OUT.name
D.texts.new('First displayed current crop native chronology').write(json.dumps(rev,ensure_ascii=False,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True,relative_remap=False)
A['sha256']=sha(OUT);A['nbytes']=OUT.stat().st_size
with OUT.with_suffix('.author.json').open('x')as f:f.write(json.dumps(A,ensure_ascii=False,indent=2)+'\n')
print('EXACT NATIVE PROVISIONAL JAC FIRST LIFE CROP AUTHOR',A['sha256'],A['nbytes'],json.dumps(rev,ensure_ascii=False),flush=True)
