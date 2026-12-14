"""Read the saved studio, and then the previous exact studio in the same process.
A temporary in-memory copy exposes each live point before instancing, even if
the original instancer has culled it. Neither scene is ever saved.
-- <previous.blend> <Proof/Readback.json>
"""
import bpy, numpy as np, hashlib, math, sys, json
from pathlib import Path
old,out=map(lambda x:Path(x).resolve(),sys.argv[sys.argv.index('--')+1:])
new=Path(bpy.data.filepath).resolve()
assert old!=new and out.suffix=='.json'
D=bpy.data
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(old)=='572c12b00d0a7be4b3b674aa2de702605cdf340ed20ce19ea16f342f6e535815'
def vecs(a,key='co'):
 f=np.empty(len(a)*3,'f');a.foreach_get(key,f);return f.reshape(-1,3).astype('d')
def data(x,name):
 a=x.attributes[name]
 if a.data_type=='FLOAT_VECTOR':return vecs(a.data,'vector')
 v=np.empty(len(a.data),'f' if a.data_type=='FLOAT' else 'i');a.data.foreach_get('value',v);return v
def keep():
 count=0;xyz=0;keys=0;h=hashlib.sha256()
 for o in sorted(bpy.context.scene.objects,key=lambda o:o.name):
  if not any(m.type=='LATTICE' and m.object and m.object.name=='Wind | prevailing breeze and crown habit' for m in o.modifiers):continue
  ks=o.data.shape_keys;count+=1
  if not ks:continue
  h.update(o.name.encode())
  for k in ks.key_blocks:
   xyz+=len(k.data);h.update(k.name.encode());h.update(vecs(k.data).tobytes())
  if ks.animation_data and ks.animation_data.action:
   for fc in ks.animation_data.action.fcurves:
    a=np.empty(2*len(fc.keyframe_points),'f');fc.keyframe_points.foreach_get('co',a);keys+=len(a)//2;h.update(a.tobytes())
 return dict(objects=count,positions=xyz,key_times=keys,sha256=h.hexdigest())

def probe(src):
 # Expose what the active Instance-on-Points actually sees (before flattening).
 ob=src.copy();bpy.context.scene.collection.objects.link(ob);ob.hide_render=True
 md=ob.modifiers['Annual rhythm'];g=md.node_group.copy();md.node_group=g
 n=g.nodes;inst=n['Instance on Points'];root=next(q for q in n if q.type=='GROUP_OUTPUT'and q.is_active_output)
 shape=inst.inputs['Points'].links[0].from_socket
 for name,kind,src in [('motion','FLOAT',n['Map Range.004'].outputs[0]),
                       ('active','BOOLEAN',inst.inputs['Selection'].links[0].from_socket),
                       ('local_size','FLOAT_VECTOR',inst.inputs['Scale'].links[0].from_socket)]:
  a=n.new('GeometryNodeStoreNamedAttribute');a.data_type=kind;a.domain='POINT';a.inputs['Name'].default_value=name
  g.links.new(shape,a.inputs['Geometry']);g.links.new(src,a.inputs['Value']);shape=a.outputs['Geometry']
 g.links.new(shape,root.inputs[0]);bpy.context.view_layer.update()
 return ob

def at(f):
 s=bpy.context.scene;frame=math.floor(f);s.frame_set(frame,subframe=f-frame)
 return bpy.context.evaluated_depsgraph_get()
def snapshot(D):
 y=D.objects['Renewal | petioles and blades'];w=D.objects['Renewal | wood retained over winter']
 axes=np.asarray(json.loads(w['ring_table']))
 slots=(axes[data(y.data,'shoot_id'),0]//6).astype('i')+data(y.data,'node_id')
 return y,w,slots
def sample(g,probe_object,wood):
 m=probe_object.evaluated_get(g).data
 p=vecs(m.vertices);s=data(m,'local_size')[:,1];t=data(m,'motion')
 active=np.empty(len(p),'?');m.attributes['active'].data.foreach_get('value',active)
 assert len(p)==6347 and np.isfinite(p).all()
 tree=wood.evaluated_get(g).data
 rings=vecs(tree.vertices).reshape(-1,6,3).mean(1)
 return dict(point=p,scale=s,phase=t,shown=active,stem=rings),tree
def view(x,q):
 i=int(q);return dict(shown=bool(x['shown'][i]),position=[round(float(v),8)for v in x['point'][i]],scale=round(float(x['scale'][i]),7),travel=round(float(x['phase'][i]),7))

scene=bpy.context.scene
assert not D.libraries and scene['previous_hash']==sha(old)
report=dict(studio=new.name,parent=old.name,studio_sha256=sha(new),parent_sha256=sha(old),revision=scene['main_base'],timeline=[scene.frame_start,scene.frame_end,scene.render.fps],retained=keep())
y,w,slots=snapshot(D)
focus=2;summer=data(y.data,'size_m')
all_old=np.flatnonzero(data(y.data,'last_frame')==619.)
assert len(all_old)==1957
salt=data(y.data,'salt');micro=data(y.data,'microclimate')
annual=y.modifiers['Annual rhythm'].node_group
kind=annual.nodes['Map Range.004'].interpolation_type
m=annual.nodes['Map Range.004']
assert m.clamp
curve=next(c for c in annual.animation_data.action.fcurves if c.data_path=='nodes["Value"].outputs[0].default_value')
assert all(abs(curve.evaluate(t)-(t-1327)/240)<1.e-5 for t in (1450,1499,1528,1555))
def mfloat(ix):
 return np.float32(annual.nodes['Math.'+str(ix).zfill(3)].inputs[1].default_value)
lo=np.float32(m.inputs[1].default_value)
axis_age=next(c for c in annual.animation_data.action.fcurves if c.data_path=='nodes["Value.001"].outputs[0].default_value')
opening=annual.nodes['Map Range']
assert opening.interpolation_type=='SMOOTHSTEP' and opening.inputs[1].default_value==0.
open_span=float(opening.inputs[2].default_value)
begins=data(y.data,'first_frame').astype('d')
f0=1327+240*(float(lo)-micro.astype('d')-(salt.astype('d')-mfloat(13))*mfloat(14))
hi=(salt*mfloat(53))%np.float32(1.)
f1=f0+240*((mfloat(57)+mfloat(56)*(hi**mfloat(55)))-lo)
late=int(all_old[np.argmax(f1[all_old])])
stats=dict(variation=float(mfloat(53)),first_release=float(f0[all_old].min()),last_release=float(f0[all_old].max()),last_landing=float(f1[late]),focus_release=float(f0[focus]),focus_placement=float(f1[focus]),closure_old=1547.,hidden_old=1561.,release_after_old_fade=int((f0[all_old]>1547).sum()),land_after_old_fade=int((f1[all_old]>1547).sum()),land_after_old_hide=int((f1[all_old]>1561).sum()),last_slot=late,flight_ease=kind)
report['schedule']=stats
report['summer_visibility']=json.loads(scene.get('summer_visibility','{}'))
print('SCHEDULE',stats,flush=True)
def ease(t):
 if kind=='LINEAR':return t
 if kind=='SMOOTHSTEP':return t*t*(3-2*t)
 if kind=='SMOOTHERSTEP':return t*t*t*(t*(6*t-15)+10)
 raise ValueError(kind)
def event(u):
 a=0.;b=1.
 for _ in range(45):
  q=.5*(a+b)
  if ease(q)<u:a=q
  else:b=q
 return round(float(f0[focus]+(f1[focus]-f0[focus])*.5*(a+b)),5)
detachment=[event(u) for u in (.00002,.0004,.0008,.00118,.00172,.0046,.0097,.041)]
report['pivot_frames']=detachment
i=data(w.data,'petiole_station')
take=np.flatnonzero(i>=0);assert len(take)==24*1957
follow=data(w.data,'from_leaf');far=follow>=0;assert far.sum()==len(take)
follow_error=0.
ids,j=np.unique(i[take],return_index=True);read=take[j]
assert np.array_equal(ids,all_old)
copy=probe(y)
tests=sorted(set([1382,1403,1456,1495,1508,1518,1524,1528,*detachment,1529,1533,1540,1542,1545,1549,1553,1557,1561,1564,1566,1567,1623,1702]))
matched={};rows=[];comparisons=[];entrance=0.;phase_err=0.;rim_err=0.;size_err=0.;tracked_contact=0
compare_at=[1456,1518,1528,1533,1542,1549,1553,1557,1561,1564,1566,1567,1702]
for f in tests:
 g=at(f);x,wm=sample(g,copy,w)
 if f in compare_at:matched[f]=x
 assert np.array_equal(data(wm,'petiole_station'),i)
 t=x['phase'];tissue=data(wm,'bare_socket');mark=data(wm,'petiole_mark')
 received=data(wm,'next_mark');follow_error=max(follow_error,float(abs(received[far]-mark[follow[far]]).max()),float(abs(received[~far]).max()))
 assert follow_error<1.e-5
 err=np.abs(data(wm,'blade_travel')[take]-t[i[take]])
 phase_err=max(phase_err,float(err.max()))
 assert phase_err<.0002,(f,phase_err)
 assert not np.any(tissue[i<0]>1.e-5)
 marks=tissue[read];live=t[ids]
 if f<=1555:
  ramp=np.clip((live-.00016)/(.00112-.00016),0.,1.)
  target=ramp*ramp*(3.-ramp*2.) if f>1460 else ramp*0.
  rim_err=max(rim_err,float(np.abs(marks-target).max()))
  assert rim_err<.002,(f,rim_err)
 elif f>=1560:assert min(marks)>.99,(f,min(marks))
 ref=x['stem'][slots[focus]]
 dists=np.linalg.norm(x['point']-x['stem'][slots],axis=1)*1000.
 attached=(live<1.e-8)&x['shown'][ids]
 if f>=1456 and f<1567 and attached.any():
  entrance=max(entrance,float(dists[ids[attached]].max()))
  tracked_contact+=int(attached.sum())
 if 1456<=f<=1566:
  still_live=ids[live<.999]
  if len(still_live):
   assert np.all(x['shown'][still_live])
   # At 1456 exactly one of the 1957 is finishing its seven-frame
   # extension. Check its real eased scale instead of treating it as
   # mature a fraction of a frame too early.
   u=np.clip((axis_age.evaluate(float(f))-begins[still_live])/open_span,0.,1.)
   expected=summer[still_live]*u*u*(3.-2.*u)
   if f==1456:
    report['finishing_summer_extension']=int((u<1.).sum())
    report['summer_offset_from_mature']=float(abs(summer[still_live]-expected).max())
   err=np.abs(x['scale'][still_live]-expected)
   size_err=max(size_err,float(err.max()))
   assert size_err<.0005,(f,size_err)
 centre=x['stem'][:14];length=np.linalg.norm(np.diff(centre,axis=0),axis=1)
 target=int(np.where(ids==focus)[0][0])
 now=view(x,focus)
 now.update(gap_mm=round(float(dists[focus]),6),exposed=round(float(marks[target]),7),scar_strength=round(float(mark[read[target]]),7))
 row=dict(frame=f,exposed=int((marks>.99).sum()),resting=int((live>.99999).sum())if f<=1567 else None,active_leaves=int(x['shown'][ids].sum()),main_branch_mm=round(float(length[:7].sum())*1000.,4),next_branch_mm=round(float(length[7:].sum())*1000.,4),focus=now,late=view(x,late))
 if 1456<=f<=1567:
  import bpy_extras.object_utils
  from mathutils import Vector
  tracked=bpy.data.objects['Yoshino | a petiole parts'].evaluated_get(g)
  projected=bpy_extras.object_utils.world_to_camera_view(scene,tracked,Vector(ref))
  row['node_ndc']=list(projected)
  assert .0<projected[0]<1. and .0<projected[1]<1. and projected[2]>.0
 if f in (1382,1403,1456,1528,1533,1542,1567,1623,1702):
  count=dict(leaves=0,flowers=0,petals=0);actual=[]
  for inst in g.object_instances:
   if not inst.is_instance:continue
   name=inst.object.name
   if name.startswith('Blade '):
    count['leaves']+=1
    if inst.parent and inst.parent.name==y.name and name.startswith('Blade 10 |'):
     actual.append(np.array(inst.matrix_world.translation))
   if name.startswith('Cluster'):count['flowers']+=int(name.split('|')[1].split()[0])
   if name.startswith('Loose'):count['petals']+=1
  if now['shown']:
   dist=min(np.linalg.norm(point-x['point'][focus])for point in actual)
   now['closest_matching_leaf_mm']=round(float(dist)*1000.,7)
   assert dist<.000002
  row.update(count)
 rows.append(row)
 print('FRAME',f,row['exposed'],now['gap_mm'],now['exposed'],row['active_leaves'],flush=True)
report.update(stages=rows,worst_mark_transfer_error=follow_error,phase_tests=len(ids)*len(tests),worst_phase_error=phase_err,worst_exposure_error=rim_err,stalk_tests=tracked_contact,worst_attached_mm=entrance,worst_attached_or_flying_scale_error=size_err)
assert entrance<.035 and tracked_contact>8000,(entrance,tracked_contact)
bpy.ops.wm.open_mainfile(filepath=str(old),load_ui=False,use_scripts=False)
assert report['retained']==keep()
y,w,slots=snapshot(bpy.data)
copy=probe(y)
for f,x in matched.items():
 g=at(f);basis,wm=sample(g,copy,w)
 wood_delta=float(np.linalg.norm(x['stem']-basis['stem'],axis=1).max())*1000.
 assert wood_delta<.001
 old_t=basis['phase'];assert float(abs(old_t-x['phase']).max())<.0001
 normal=(old_t<=0.)|(old_t>=.009)
 unchanged=float(np.linalg.norm(x['point'][normal]-basis['point'][normal],axis=1).max())*1000.
 assert unchanged<.002
 comparisons.append(dict(frame=f,old_active=int(basis['shown'][all_old].sum()),new_active=int(x['shown'][all_old].sum()),pith_mm=wood_delta,retained_positions=int(normal.sum()),max_delta_outside_release_mm=unchanged,old_last=view(basis,late),new_last=view(x,late)))
 print('MATCH',f,comparisons[-1]['old_active'],comparisons[-1]['new_active'],flush=True)
report['against_winter_wood']=comparisons
assert sha(new)==report['studio_sha256'] and sha(old)==report['parent_sha256']
report['scope']='Studio reopening. A temporary copy reads pre-instancing transforms and scale from the live native graph. The original emitted leaf is also sampled at marked dates. Distances are attachment-to-pith, not collision clearance or real-world timings. The scar calendar covers the 1,957 first-season leaves on renewal shoots, not every earlier leaf in the orchard.'
out.write_text(json.dumps(report,indent=2))
print('PASS studio',phase_err,rim_err,entrance,tracked_contact)
