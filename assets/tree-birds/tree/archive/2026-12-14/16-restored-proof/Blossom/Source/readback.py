"""Reopen Winter Wood and its exact studio parent. No writes to the .blends."""
import bpy, hashlib, json, sys
import numpy as np
from pathlib import Path
D=bpy.data;S=bpy.context.scene
old,dest=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);project=Path(D.filepath)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert dest.suffix=='.json' and sha(old)==S['previous_hash']=='27a61105d71e2bead3035d611fe31ab5720b758c534f477b4db22efd50048d2d'
assert not D.libraries and S.frame_start==1 and S.frame_end==1702
def xyz(v):
 a=np.empty(len(v)*3,'f');v.foreach_get('co',a);return a.reshape(-1,3).astype('d')
def keep():
 objs=[o for o in bpy.context.scene.objects if any(m.type=='LATTICE' and m.object and m.object.name=='Wind | prevailing breeze and crown habit' for m in o.modifiers)]
 h=hashlib.sha256();pts=0;actions=0
 for o in sorted(objs,key=lambda o:o.name):
  ks=o.data.shape_keys
  if not ks:continue
  h.update(o.name.encode())
  for k in ks.key_blocks:
   h.update(k.name.encode());h.update(xyz(k.data).tobytes());pts+=len(k.data)
  if ks.animation_data and ks.animation_data.action:
   for fc in ks.animation_data.action.fcurves:
    a=np.empty(2*len(fc.keyframe_points),'f');fc.keyframe_points.foreach_get('co',a);h.update(a.tobytes());actions+=len(a)//2
 return dict(objects=len(objs),points=pts,key_times=actions,digest=h.hexdigest())
r=dict(main=S['main_base'],native=project.name,sha256=sha(project),parent=old.name,parent_sha256=sha(old),timeline=[S.frame_start,S.frame_end,S.render.fps],continuity=keep())
forms=[]
for ob in sorted(D.collections['J | Dormant scales and first folds'].objects,key=lambda o:o.name):
 m=ob.data;ks=m.shape_keys
 assert len(m.vertices)==6036 and len(m.polygons)==5994 and len(ks.key_blocks)==5
 assert set(v.value for v in m.attributes['sheath'].data)==set(range(13))
 tracks=[];contacts=0
 for k in ks.key_blocks:
  p=xyz(k.data);assert np.isfinite(p).all()
  # The twelve basal courses must enter the basal cushion. All 24
  # heel samples on each layer fit inside a conservative inner ellipsoid.
  heel=p[:5760].reshape(12,480,3)[:,:24]
  dist=np.sum((heel[:,:,:2]/.000635)**2,axis=2)+((heel[:,:,2]-.000373)/.000639)**2
  assert dist.max()<1.
  contacts+=12;tracks.append(dict(state=k.name,inner_ellipsoid_max=round(float(dist.max()),5),apex_mm=round(float(p[:,2].max()*1000),4),diameter_mm=round(float(np.ptp(p[:,:2],axis=0).max()*1000),4)))
 forms.append(dict(name=ob.name,vertices=len(m.vertices),faces=len(m.polygons),embedded_checks=contacts,phase=ob['phase_days'],controls=tracks))
r['bud_forms']=forms
w=D.objects['Renewal | wood retained over winter'];rows=json.loads(w['ring_table']);r['skin']=json.loads(w['winter_skin'])
assert len(rows)==754
seats=[D.objects['Renewal | resting tips '+str(j)] for j in [1,2]]
def data(o,k):return np.array([v.value for v in o.data.attributes[k].data])
supports=[np.array([a[0]//6 for a in rows])[data(o,'shoot_id')]+data(o,'node_id') for o in seats]
r['checkpoint_sha256']=S['restored_checkpoint_sha']
end_nodes=np.array([row[0]//6+row[1]-1 for row in rows if row[2]>=0]);assert len(end_nodes)==282
r['mapping']=[dict(name=o.name,sites=len(o.data.vertices),families=np.bincount(data(o,'scale_family')).tolist(),start_frame_range=[float(min(data(o,'budbreak'))),float(max(data(o,'budbreak')))])for o in seats]
probes=[1,489,1327,1382,1391,1403,1456,1522,1567,1590,1607,1623,1627,1629,1632,1634,1636,1640,1645,1654,1660,1683,1702]
rowsout=[];landmark={}
for frame in probes:
 S.frame_set(frame);g=bpy.context.evaluated_depsgraph_get()
 matrix=xyz(w.evaluated_get(g).data.vertices).reshape(-1,6,3);center=matrix.mean(1)
 a=np.linalg.norm(np.diff(center[:14],axis=0),axis=1)*1000
 radii=np.linalg.norm(matrix-center[:,None],axis=2).mean(1)*1000
 if frame in [1456,1567,1627,1636,1645,1702]:landmark[frame]=(center.copy(),radii.copy())
 count=[0,0];flowers=leaves=petals=0;origins=[[],[]];high=0.;young=[];distance=0.
 for obj in g.object_instances:
  if not obj.is_instance:continue
  name=obj.object.name
  if obj.parent and obj.parent.name==w.name:young.append(obj.matrix_world.translation[:])
  if name.startswith('Cluster'):flowers+=int(name.split('|')[1].split()[0])
  elif name.startswith('Blade'):leaves+=1
  elif name.startswith('Loose'):petals+=1
  elif name.startswith('Scale ') and name[6:8].isdigit():
   y=int(name[6:8])//4;count[y]+=1;origins[y].append(obj.matrix_world.translation[:])
 for loc,idx in zip(origins,supports):
  if not loc:continue
  ref=center[idx]
  for start in range(0,len(loc),64):
   q=np.array(loc[start:start+64])
   d=np.linalg.norm(q[:,None,:]-ref[None,:,:],axis=2)
   high=max(high,float(d.min(1).max()*1000))
 assert high<.1,(frame,high)
 if young:
  ref=matrix[end_nodes,0]
  dx=np.linalg.norm(np.array(young)[:,None,:]-ref[None,:,:],axis=2)
  distance=float(dx.min(1).max()*1000)
  assert distance<.025,(frame,distance)
 cur=dict(growing_tips=len(young),tip_origin_error_mm=distance,frame=frame,first_mm=round(float(a[:7].sum()),3),next_mm=round(float(a[7:].sum()),3),neck_mm=round(float(radii[7]*2),4),buds=count,leaves=leaves,flowers=flowers,petals=petals,nearest_bud_socket_mm=round(high,6))
 rowsout.append(cur);print('STAGE',cur,flush=True)
r['timeline_samples']=rowsout
bpy.ops.wm.open_mainfile(filepath=str(old),load_ui=False,use_scripts=False)
assert r['continuity']==keep()
prior=bpy.data.objects['Renewal | wood retained over winter'];stats=[]
for frame,(center,radii) in landmark.items():
 bpy.context.scene.frame_set(frame);g=bpy.context.evaluated_depsgraph_get()
 m=xyz(prior.evaluated_get(g).data.vertices).reshape(-1,6,3);before=m.mean(1)
 delta=float(1000*np.linalg.norm(before-center,axis=1).max())
 rad=np.linalg.norm(m-before[:,None,:],axis=2).mean(1)*1000
 stats.append(dict(frame=frame,rings=len(m),old_neck_mm=float(2*rad[7]),new_neck_mm=float(2*radii[7]),largest_pith_change_mm=delta))
 assert delta<.1,stats[-1]
r['sections']=stats
r['scope']='Crown counts include all visible instanced forms in the dependency graph, not all pixels. The new cambial layer surrounds the original cage; pith and nearest carrier checks use actual deformed six-point sections. A nearest match tests contact, not collision-free growth.'
assert sha(old)==r['parent_sha256'] and sha(project)==r['sha256']
dest.write_text(json.dumps(r,indent=2))
print('PASSED',len(rowsout),stats[1],flush=True)

