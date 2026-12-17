"""Native exact motion/camera and original donor point pigment checks."""
import sys,hashlib,json,struct
from pathlib import Path
import bpy
import numpy as np
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from pigment import GROUP,BASE,OUT,EXPOSURE,BANKS,linked,sha,author
from geometry import Nodes
from exact_static import raw
D=bpy.data;S=bpy.context.scene
DATES={'scaffold':[1,8,22,34,40,47.5,48,48.5,56,64,67,91,120,146,155,165,171,233,547,727,836,873,882,889.5,890,890.5,896,906,1012,1282,1327],
       'orchard':[1327,1342,1354,1390,1422,1456,1475,1485,1495,1500,1504.5,1505,1505.5,1515,1518,1524.5,1525,1525.5,1535,1542,1545,1551,1558,1567],
       'return':[1568,1575,1598,1634,1663,1702,1726,1740,1745.5,1746,1746.5,1756,1765.5,1766,1766.5,1776,1783,1786,1792,1799,1807]}
TRACE={'scaffold':{22,40,47.5,48,48.5,56,64,67,882,889.5,890,890.5,896,906},
       'orchard':{1422,1475,1495,1504.5,1505,1505.5,1518,1524.5,1525,1525.5,1542,1551,1567},
       'return':{1598,1663,1726,1745.5,1746,1746.5,1756,1765.5,1766,1766.5,1783,1799,1807}}
PILOT={22,40,48,56,67,890,1354,1422,1475,1495,1505,1515,1525,1542,1551,1567,1663,1726,1746,1766,1783,1807}
def sr(f):
 S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
def add(h,b):
 if not isinstance(b,bytes):b=repr(b).encode()
 h.update(struct.pack('<I',len(b)));h.update(b)
def snapshot(f):
 sr(f);Dg=bpy.context.evaluated_depsgraph_get()
 keep=[];cnt={}
 for q in Dg.object_instances:
  if not q.is_instance or q.parent is None:continue
  a=q.parent.original.name;b=q.object.original.name;m=np.asarray(q.matrix_world,'f')
  if abs(float(np.linalg.det(m[:3,:3])))<=1e-12:continue
  keep.append((a,b,tuple(q.persistent_id),m.tobytes()));cnt[a]=cnt.get(a,0)+1
 h=hashlib.sha256()
 for n,o,p,t in sorted(keep):add(h,n);add(h,o);add(h,p);add(h,t)
 return dict(visible_banks=cnt,all_visible_instances_identical_signature=h.hexdigest())
def construction():
 for n in BANKS:
  o=D.objects[n];m=next(m for m in o.modifiers if m.type=='NODES'and m.node_group)
  G=m.node_group;prior=D.node_groups[G['attached_autumn_original_group']]
  assert prior.use_fake_user and G.name.startswith(GROUP)
  for node,inputs in (('Instance on Points',['Selection','Instance','Instance Index','Rotation','Scale']),
       ('Map Range.004',['Value','From Min','From Max','To Min','To Max'])):
   for label in inputs:
    old=prior.nodes[node].inputs[label];new=G.nodes[node].inputs[label]
    assert [(r.from_node.name,r.from_socket.identifier)for r in old.links]==[(r.from_node.name,r.from_socket.identifier)for r in new.links]
    if not old.is_linked and hasattr(old,'default_value'):assert old.default_value==new.default_value
  assert linked(G.nodes['Instance on Points'].inputs['Points']).node.inputs['Name'].default_value==OUT
 for m in D.materials:
  if 'attached_autumn_original_material' not in m:continue
  prior=D.materials[m['attached_autumn_original_material']];assert prior.use_fake_user
  assert m.node_tree.animation_data.action==prior.node_tree.animation_data.action
  if m.get('attached_autumn_palette_samples_per_face',0):
   ramps=[n for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeValToRGB' and 'palette' in n.label]
   assert len(ramps)==4 and all(len(n.color_ramp.elements)==25 for n in ramps)
  a=m.node_tree.nodes['Math.029'];shift=linked(a.inputs[1]).node
  assert any(n.bl_idname=='ShaderNodeAttribute' and n.attribute_name==OUT for n in m.node_tree.nodes)
  assert linked(shift.inputs[1]).node.label=='No shade change on a previous litter leaf or nonselected organ'
  assert linked(shift.inputs[0])==m.node_tree.nodes['Value'].outputs[0]
  assert len(linked(prior.node_tree.nodes['Math.029'].inputs[1]).links)>=1
 return True
def age_snap(frames,visible):
 groups={};mods=[]
 for n in BANKS:
  o=D.objects[n];m=next(m for m in o.modifiers if m.type=='NODES'and m.node_group)
  old=m.node_group
  if old not in groups:
   g=old.copy();K=Nodes(g);N=g.nodes
   base=N['Group Input'].outputs['Geometry'];sinks=[x.to_socket for x in base.links]
   ix=K.add('GeometryNodeInputIndex','Read original native input station index',7200,-900).outputs[0]
   v=K.store(base,'audit_leaf_date_original_id',ix,'Bind this actual source station on consecutive dates',7450,-900,typ='INT')
   for s in sinks:K.feed(v,s)
   I=N['Instance on Points'];q=linked(I.inputs['Points'])
   act=N['Map Range.004'].outputs[0];role=linked(I.inputs['Selection'])
   q=K.store(q,'audit_original_release_time',act,'Original actual flight progress',7230,-1120)
   q=K.store(q,'audit_original_visibility',role,'Original instance visibility gate',7460,-1120,typ='BOOLEAN')
   K.feed(q,N['Group Output'].inputs['Geometry']);groups[old]=g
  mods.append((o,m,old,groups[old]))
 def ar(x,name,t,v):
  a=np.empty(len(x.data),t);x.data.foreach_get(v,a);return a
 read={}
 try:
  for o,m,b,g in mods:m.node_group=g
  for f in frames:
   sr(f);dg=bpy.context.evaluated_depsgraph_get()
   r={};read[f]={}
   for o,m,b,g in mods:
    obj=o.evaluated_get(dg);w=obj.data
    if not len(w.vertices):continue
    required=(OUT,EXPOSURE,'audit_original_visibility','audit_original_release_time','audit_leaf_date_original_id')
    if not all(n in w.attributes for n in required):
     # Before it exists, the scene hides a future shoot bank and Blender returns its original unevaluated mesh.
     assert visible[f]['visible_banks'].get(o.name,0)==0,(f,o.name,list(w.attributes.keys()))
     continue
    a=ar(w.attributes[OUT],OUT,'f','value')
    k=ar(w.attributes[EXPOSURE],EXPOSURE,'f','value')
    p=ar(w.attributes['audit_original_release_time'],'p','f','value')
    yes=ar(w.attributes['audit_original_visibility'],'v','?', 'value')
    i=ar(w.attributes['audit_leaf_date_original_id'],'i','i','value')
    live=np.flatnonzero(yes);assert len(live)==len(set(i[live]))
    if not len(live):continue
    held=live[p[live]>1.0e-8];assert not len(held) or np.max(abs(a[held]))<=1e-7,(f,o.name)
    V=D.materials['Yoshino | leaf flush 00'].node_tree.evaluated_get(dg).nodes['Value'].outputs[0].default_value
    t=float(np.clip((V-.07)/.985,0.,1.))
    signed=(np.power(t,1.+2.42*a.astype('d'))-t)*.985
    active=live[np.abs(signed[live])>1e-6];cup=live[p[live]<1e-8];minor=active[signed[active]>=-.04];lag=active[signed[active]<=-.08]
    assert np.min(a[live])>=-1e-7 and np.max(a[live])<=1.00001 and np.max(signed[live])<=1e-10, (f,o.name,float(np.min(a[live])),float(np.max(a[live])),float(np.max(signed[live])),V)
    r[o.name]=dict(registered_original_visible_sites=len(live),registered_on_original_shoot=len(cup),
      barely_delayed=len(minor),strong_local_delay=len(lag),point_color_update=len(active),
      original_base_Pigment_style00=V,derived_phase_offset_quantiles=np.quantile(signed[live],[0,.1,.5,.9,1]).tolist(),
      protected_free_flight_and_terminal_points=len(held),
      original_post_flight_largest_absolute_delta=float(np.max(abs(a[held])))if len(held)else 0.)
    read[f][o.name]={int(i[x]):(float(V+signed[x]),float(p[x])) for x in active}
   read[f]['summary']=r
   print('ACTUAL ATTACHED PHASE',f, sum(z['point_color_update']for z in r.values()),sum(z['barely_delayed']for z in r.values()),sum(z['strong_local_delay']for z in r.values()),flush=True)
 finally:
  for o,m,b,g in mods:m.node_group=b
 return read
def measures(data,group):
 triples={'scaffold':[(47.5,48,48.5),(889.5,890,890.5)],
          'orchard':[(1504.5,1505,1505.5),(1524.5,1525,1525.5)],
          'return':[(1745.5,1746,1746.5),(1765.5,1766,1766.5)]}.get(group,[])
 results=[]
 for a,b,c in triples:
  ds=[data[f]for f in (a,b,c)];groups=set(ds[0])&set(ds[1])&set(ds[2]);t={}
  for k in sorted(groups-{'summary'}):
   x=set(ds[0][k])&set(ds[1][k])&set(ds[2][k])
   v=np.array([[d[k][i]for i in sorted(x)]for d in ds])
   if not len(x):continue
   q=np.diff(v[:,:,0],axis=0)
   progress=np.diff(v[:,:,1],axis=0)
   # A previously authored release can make the new colour catch up much faster than while attached.
   # Test these as distinct native states; record its actual larger change rather than masking it.
   on_shoot=(v[:-1,:,1]<=1e-8)&(v[1:,:,1]<=1e-8)
   still=q[on_shoot];crossing=q[~on_shoot]
   ma=lambda v:float(np.max(abs(v))) if len(v)else 0.
   t[k]=dict(original_station_tracks=len(x),largest_pigment_change_per_half_frame=ma(q),
    p95_pigment_change_per_half_frame=float(np.quantile(abs(q),.95)),still_attached_half_steps=len(still),
    largest_attached_pigment_change_per_half_frame=ma(still),actual_early_release_half_steps=len(crossing),
    largest_original_release_catch_up_per_half_frame=ma(crossing),minimum_original_release_progress_increment=float(np.min(progress)),
    minimum_change_per_half_frame=float(np.min(q)))
   assert ma(still)<.12,(a,k,'a still-attached original blade changed too abruptly',ma(still))
   assert np.min(progress)>=-2e-6,(a,k,'the original release time reversed',float(np.min(progress)))
   assert float(np.min(q))>=-2e-5,(a,k,'color stage regressed through an autumn half-step',float(np.min(q)))
  assert t,(a,'no followed original leaf stations')
  results.append(dict(frames=[a,b,c],banks=t))
 return results
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:];mode=args[0];current=Path(D.filepath);src=sha(current)
 if mode=='pilot':
  b=author();assert src==b['previous_sha256'];construction();a=age_snap(sorted(PILOT),{f:snapshot(f)for f in sorted(PILOT)})
  x=dict(previous_exact_body_sha=src,pilot_in_memory=True,rows=[dict(frame=f,bank_output=a[f]['summary'])for f in sorted(a)])
  p=Path(args[1])
 else:
  old,p,build=map(Path,args[1:4]);g=args[4];h=json.loads(build.read_text());assert h['sha256']==src and h['previous_sha256']==sha(old)
  static=raw();construction()
  now={f:snapshot(f)for f in DATES[g]}
  a=age_snap(sorted(TRACE[g]),now);temporal=measures(a,g)
  bpy.ops.wm.open_mainfile(filepath=str(old.resolve()),load_ui=False,use_scripts=False);D=bpy.data;S=bpy.context.scene
  assert static==raw(),'original physical source or camera or shader keys differ'
  rows=[]
  for f in DATES[g]:
   s=snapshot(f);assert s==now[f],(f,'exact same instances, casts or physical transforms changed')
   sr0=a.get(f,{}).get('summary',None);rows.append(dict(frame=f,physical_before_after_equal=s,original_stations_sample=sr0))
   print('NATIVE ASSETS EXACT',g,f,sum(s['visible_banks'].values()),flush=True)
  x=dict(body_sha256=src,previous_sha256=h['previous_sha256'],chapter=g,preserved_exact_original_physical_sources_and_optics=static,rows=rows,
         registered_temporal_fields=temporal)
 assert not p.exists()
 p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n');print('ATTACHED PHASE AUDIT',mode,len(x['rows']),flush=True)
