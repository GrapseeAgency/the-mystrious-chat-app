"""Independent before/after native audit of connected root shoulders and the same seasonal organ fields."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,sys,math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
new=Path(bpy.data.filepath).resolve();old,out=map(lambda x:Path(x).resolve(),sys.argv[sys.argv.index('--')+1:])
assert len({new,old,out})==3
H=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
hashes={p.name:H(p)for p in [old,new]}
phone='-Profile'in old.name
assert hashes[old.name]==('1321fe991f9d44ded4760fb358ddb98baee1cf27c8a269d99e9e10dcc58446bb'if phone else '060c434bdef60e8256958695790fba829eb94ef2af6c24fcc01b2e2a9b8b54a5')
base='a07ab638ae0033548570f8ad7b4151ed712b773f'
roots=[f'Collar tongue {i:02d}' for i in range(6)]
unchanged=['B01','B01.3','Bole | living branch collars','B04','Fan 10 | B08','Nurse wood | annual extension and release','Short shoots | nursery forks','Renewal | wood retained over winter','Nurse wood | alternating serrate blades','04 • Leaf fans','03 • Axillary clusters','Fan | clustered flowers','Fan | alternate blades','06 • Whip and scaffold foliage']
timeline=[1,22,49,81,127,173,203,234,337,442,489,510,547,652,757,862,967,1072,1177,1282,1327,1382,1456,1522,1567,1623,1702]
heights=(.052,.064,.075,.085,.097,.112,.132,.152,.175,.20,.24,.30,.45)
def ar(v,key,k=3,t='f'):
 a=np.empty(len(v)*k,t);v.foreach_get(key,a);return a.reshape(-1,k)
def pts(m):return ar(m.vertices,'co')
def tree_bvh(m,p):
 m.calc_loop_triangles();poly=ar(m.loop_triangles,'vertices',3,'i')
 return BVHTree.FromPolygons(p.tolist(),poly.tolist(),all_triangles=True,epsilon=.00001),poly
def native(after):
 D=bpy.data;S=bpy.context.scene
 if after:
  assert S['flare_base']==base
  assert all(D.objects[x].modifiers[0].node_group.name.startswith('Rootflare')for x in ['TRUNK']+roots)
 else:assert S['revision']=='Cork Lines'
 assert not D.libraries
 archive=sorted((o for o in D.objects if o.type=='MESH'),key=lambda o:o.name)
 K=hashlib.sha256();C=hashlib.sha256();R=hashlib.sha256();attr_count=0;vert=0;keys=0
 for o in archive:
  m=o.data;v=pts(m);vert+=len(v);C.update(o.name.encode());C.update(v.tobytes());C.update(ar(m.loops,'vertex_index',1,'i').tobytes())
  for at in sorted(m.attributes,key=lambda a:a.name):
   if at.name.startswith('yd_flare_'):continue
   R.update(repr((at.name,at.data_type,at.domain,len(at.data))).encode());attr_count+=1
   k={'FLOAT_VECTOR':('vector',3,'f'),'FLOAT2':('vector',2,'f'),'FLOAT':('value',1,'f'),'INT':('value',1,'i')}.get(at.data_type)
   if k:R.update(ar(at.data,*k).tobytes())
  if m.shape_keys:
   for a in m.shape_keys.key_blocks:
    keys+=1;K.update(repr((a.name,a.frame,a.interpolation)).encode());K.update(ar(a.data,'co').tobytes())
 summary=dict(meshes=len(archive),vertices=vert,keyframes=keys,attrs=attr_count,mesh=C.hexdigest(),shape=K.hexdigest(),fields=R.hexdigest(),layout=[S.camera.name,S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage])
 records=[];raw=[]
 for f in timeline:
  S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  g=hashlib.sha256();count=0;parts={};ctrl={}
  for n in unchanged:
   o=D.objects[n].evaluated_get(dg);m=o.data;p=pts(m)
   k=hashlib.sha256()
   v=ar(m.loops,'vertex_index',1,'i')
   M=np.array(o.matrix_world,'f')
   k.update(p.tobytes());k.update(v.tobytes());k.update(M.tobytes())
   g.update(k.digest());count+=len(p)
   parts[n]=dict(sha256=k.hexdigest(),count=len(p),topology=hashlib.sha256(v.tobytes()).hexdigest(),matrix_sha=hashlib.sha256(M.tobytes()).hexdigest())
   ctrl[n]=p.copy()
  T=D.objects['TRUNK'].evaluated_get(dg).data;p=pts(T)
  trk,poly=tree_bvh(T,p)
  contact=[]
  for name in roots:
   m=D.objects[name].evaluated_get(dg).data;q=pts(m)
   branch,bpol=tree_bvh(m,q)
   pairs=trk.overlap(branch)
   # Tail vertex support farthest along its own horizontal axis.
   c=np.asarray(D.objects[name].data.shape_keys.key_blocks[-1].data[-1].co)
   direct=np.asarray(c[:2]);direct/=np.linalg.norm(direct)
   reach=float((q[:,:2]@direct).max());tip=q[np.argmax(q[:,:2]@direct)]
   contact.append(dict(shoulder=name,triangle_pairs=len(pairs),reach_mm=round(reach*1000,4),tip_m=tip.tolist(),
      radius_below_0mm=float((q[:,2]<0).sum()),vertices=len(q)))
  hist=[]
  ea=ar(T.edges,'vertices',2,'i')
  aa,bb=p[ea].transpose(1,0,2)
  for z in heights:
   cut=(aa[:,2]-z)*(bb[:,2]-z)<0
   aa0,bb0=aa[cut],bb[cut]
   assert len(aa0)>5,(f,z)
   xs=aa0+(bb0-aa0)*((z-aa0[:,2])/(bb0[:,2]-aa0[:,2]))[:,None]
   theta=np.arange(96)*math.tau/96
   unit=np.stack((np.cos(theta),np.sin(theta)),axis=1)
   along=xs[:,:2]@unit.T
   # Orthogonal cross-section span: half the projected diameter does not
   # assume a circular section or force the old centre into a new mesh.
   values=np.ptp(along,axis=0)*500.
   hist.append(values.tolist())
  r=np.asarray(hist)
  diff=np.diff(r,axis=0)
  pinch=np.maximum(0,diff[1:7,:]).sum(0) # Inward girdle, then expanding toward crown.
  record=dict(frame=f,rest_control_Digest=g.hexdigest(),unchanged_positions=count,
      native_contacts=contact,trunk_vertices=len(p),height_sample_m=heights,
      radial_median_mm=np.round(np.median(r,axis=1),5).tolist(),lower_neck_increase_mm=np.round(pinch,5).tolist(),
      contact_denominator=len(contact),field_controls=parts)
  print('ROOTS',f,round(float(np.median(pinch)),3),[x['triangle_pairs'] for x in contact],flush=True)
  records.append(record);raw.append((p,ctrl))
 return summary,records,raw
S1,X,A=native(True)
bpy.ops.wm.open_mainfile(filepath=str(old),load_ui=False,use_scripts=False)
S0,Y,B=native(False)
assert S1==S0
rows=[]
for x,y,a,b in zip(X,Y,A,B):
 p,ctrl=a;q,prev=b
 assert p.shape==q.shape and all(x[v]==y[v]for v in ('frame','unchanged_positions','trunk_vertices','height_sample_m')),(x['frame'],p.shape,q.shape)
 field=[]
 for key,l in x['field_controls'].items():
  k=y['field_controls'][key]
  assert l['count']==k['count'] and l['topology']==k['topology'] and l['matrix_sha']==k['matrix_sha'],(x['frame'],key,l,k)
  if l['sha256']!=k['sha256']:
   mm=float(np.linalg.norm(ctrl[key]-prev[key],axis=1).max(initial=0.)*1000)
   field.append((key,mm))
   print('FIELD_DELTA',x['frame'],key,mm,flush=True)
   assert key=='Bole | living branch collars', (x['frame'],key,mm)

 move=np.linalg.norm(p-q,axis=-1); active=move>1e-7
 fixed=np.maximum(p[:,2],q[:,2])>1.25
 print('HIGH',x['frame'],float(move[fixed].max(initial=0.)*1000),flush=True)
 assert float(move[fixed].max(initial=0.))<.00045,(x['frame'],float(move[fixed].max(initial=0.)*1000))
 tips=[np.linalg.norm(np.array(u['tip_m'])-v['tip_m'])*1000 for u,v in zip(x['native_contacts'],y['native_contacts'])]
 lateral=[np.linalg.norm(np.array(u['tip_m'][:2])-v['tip_m'][:2])*1000 for u,v in zip(x['native_contacts'],y['native_contacts'])]
 old_touch=[r['shoulder']for r in y['native_contacts']if r['triangle_pairs']]
 new_touch=[r['shoulder']for r in x['native_contacts']if r['triangle_pairs']]
 rows.append(dict(frame=x['frame'],before=y,after=x,largest_tip_shift_mm=round(max(tips),6),max_horizontal_tip_shift_mm=round(max(lateral),6),followed_wood_fields=field,
      prior_contacts=old_touch,new_contacts=new_touch,new_losses=sorted(set(old_touch)-set(new_touch)),
      max_trunk_delta_mm=float(move.max()*1000),above_1p25m_max_mm=float(move[fixed].max(initial=0.)*1000),affected_trunk_vertices=int(active.sum()),
      highest_affected_m=float(np.maximum(p[:,2],q[:,2])[active].max(initial=0.))))
j={v['frame']:v for v in rows}
print('TIPMAX',max(x['largest_tip_shift_mm'] for x in rows),flush=True)
print('LATERAL',max(x['max_horizontal_tip_shift_mm'] for x in rows),flush=True)
for t in (337,442,547,652,862,1567):
 rr=j[t]
 pri=[x['tip_m'][2] for x in rr['before']['native_contacts']]
 cur=[x['tip_m'][2] for x in rr['after']['native_contacts']]
 print('GROUND',t,max(pri)*1000,max(cur)*1000,flush=True)
print('LOSSES',[(x['frame'],x['new_losses'])for x in rows if x['new_losses']],flush=True)
print('SEAM',[(t,float(np.median(j[t]['before']['lower_neck_increase_mm'])),float(np.median(j[t]['after']['lower_neck_increase_mm'])))for t in (547,1327,1567,1702)],flush=True)
out.write_text(json.dumps(dict(hashes=hashes,summary=S1,studied_organs=unchanged,frames=rows,
 scope='Half-span measurements of plane intersections through evaluated wood on six successive radial transitions from 6.4 to 15.2 cm. Positive radial change moving upward through this band is the necking score. Triangle overlap measures grip of the six inherited tongues to the manifold trunk, not a physical solver. Living wound collars follow the local repair; their maximum measured movement is recorded separately. All other sampled organ geometry and all original mesh/cage controls preserved.'),indent=2,ensure_ascii=False))
print('PASS',len(rows),'same-tree poses, exact source geometry and seasonal field identities',flush=True)
