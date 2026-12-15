"""Compare the exact source mesh shapes and live branch attachment of Living Forks."""
import bpy,numpy as np,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a=Path(bpy.data.filepath).resolve();b,c,output=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:])
w=json.loads(c.read_text());target=[r['id']for r in w['members']]
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(b)==w['sha256'] and a.name==w['output'] and b.name==w['source']
assert w['base']=='7c5eff79817848ebec3f6b01451dea31e7901f28'
poses=[1,22,127,203,337,442,489,510,547,652,757,862,967,1072,1177,1282,1327,1382,1397,1456,1522,1567,1623,1646,1702]
excluded=target[:]
outer=['TRUNK','B01.3','B01.A2','Nurse wood | annual extension and release','Short shoots | nursery forks',
    'Fan 10 | B08','Fan 03 | B05','Renewal | wood retained over winter','Bole | living branch collars',
    'Nurse wood | alternating serrate blades','06 • Whip and scaffold foliage','04 • Leaf fans','03 • Axillary clusters',
    'Fan | alternate blades','Fan | clustered flowers']
outer +=[f'Collar tongue {j:02d}' for j in range(6)]
def arr(v,attr,k=3,dtype='f'):
 p=np.empty(len(v)*k,dtype=dtype);v.foreach_get(attr,p);return p.reshape(-1,k)
def xyz(m):return arr(m.vertices,'co')
def bvh(m):
 p=xyz(m);m.calc_loop_triangles();q=arr(m.loop_triangles,'vertices',3,'i')
 return BVHTree.FromPolygons(p.tolist(),q.tolist(),all_triangles=True,epsilon=1.e-6),p
def interior(tree,p):
 vote=0
 for d0 in ((1.,.042,.08),(.073,1.,.041),(.012,.065,-1.)):
  d=Vector(d0).normalized();o=Vector(p);count=0
  for i in range(32):
   q,N,j,dist=tree.ray_cast(o,d,12.)
   if q is None:break
   count+=1;o=q+d*3e-6
  vote+=count%2
 return vote>=2
def digest_controls():
 S=bpy.context.scene;D=bpy.data
 sha=[hashlib.sha256()for _ in range(3)]
 ms=sorted((o for o in D.objects if o.type=='MESH' and not o.name.startswith('Union Study |')),key=lambda o:o.name)
 guides=sorted(o.name for o in D.objects if o.type=='MESH' and o.name.startswith('Union Study |'))
 if guides:
  assert guides==sorted(w.get('guide_helpers',[])) and len(guides)==len(target)
  for n in guides:assert len(D.objects[n].data.vertices)==3 and len(D.objects[n].data.polygons)==0
 shapes=verts=0
 for o in ms:
  m=o.data;p=xyz(m);verts+=len(p);sha[0].update(o.name.encode());sha[0].update(p.tobytes());sha[0].update(arr(m.loops,'vertex_index',1,'i').tobytes())
  for v in sorted(m.attributes,key=lambda q:q.name):
   if v.name.startswith('yd_union_'):continue
   bank={'FLOAT':('value',1,'f'),'INT':('value',1,'i'),'FLOAT_VECTOR':('vector',3,'f'),'FLOAT2':('vector',2,'f')}.get(v.data_type)
   sha[2].update(repr((v.name,v.data_type,v.domain,len(v.data))).encode())
   if bank:sha[2].update(arr(v.data,*bank).tobytes())
  if not m.shape_keys:continue
  for v in m.shape_keys.key_blocks:
   shapes+=1;sha[1].update(repr((v.name,v.frame,v.interpolation)).encode());sha[1].update(arr(v.data,'co').tobytes())
 return dict(objects=len(ms),positions=verts,shape_controls=shapes,digests=[i.hexdigest()for i in sha],
    timeline=[S.frame_start,S.frame_end,S.render.fps],camera=[S.camera.name,S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage])
def opening(model):
 D=bpy.data;S=bpy.context.scene
 if model=='new':
  assert S['union_base']==w['base'] and S['union_count']==len(target)
  for n in target:assert D.objects[n].modifiers[0].node_group.name.startswith('Living Forks')
 else:assert S['revision']=='Rootflare'
 assert not D.libraries
 archive=digest_controls()
 P=[]
 for t in poses:
  S.frame_set(t);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  if model=='new':
   for k in target:
    helper=D.objects['Union Study | '+k];orig=D.objects[k]
    h=helper.data.shape_keys;q=orig.data.shape_keys
    assert h.animation_data.action==q.animation_data.action
    assert abs(h.eval_time-q.eval_time)<.00001
    v=xyz(helper.evaluated_get(dg).data)
    assert v.shape==(3,3) and np.isfinite(v).all()
  trunk,stem=bvh(D.objects['TRUNK'].evaluated_get(dg).data)
  fields={}
  for k in outer:
   obj=D.objects[k].evaluated_get(dg);m=obj.data
   p=xyz(m);v=arr(m.loops,'vertex_index',1,'i');h=hashlib.sha256(p.tobytes()+v.tobytes()+np.array(obj.matrix_world,'f').tobytes())
   fields[k]=(h.hexdigest(),p)
  branches={}
  for k in target:
   obj=D.objects[k].evaluated_get(dg);m=obj.data
   R,p=bvh(m)
   intersects=trunk.overlap(R)
   spread=np.linalg.norm(np.ptp(p,axis=0))
   active=spread>.005
   enc=0
   if active and not intersects:
    enc=sum(interior(trunk,q)for q in p[::max(1,len(p)//180)])
   branches[k]=dict(vertices=len(p),contacts=len(intersects),interior_probes=enc,surface_connected=bool(intersects) or bool(enc),
       bounds=np.ptp(p,axis=0).tolist(),active=bool(active),position=p,loops=hashlib.sha256(arr(m.loops,'vertex_index',1,'i').tobytes()).hexdigest())
  count={}
  for ins in dg.object_instances:
   if ins.is_instance and ins.parent:
    name=ins.parent.original.name
    if name in outer and abs(ins.matrix_world.to_3x3().determinant())>1e-12:
     count[name]=count.get(name,0)+1
  P.append(dict(frame=t,branches=branches,fields=fields,counts=count))
  print('SEATS',model,t,[(k,v['contacts'],v['interior_probes'])for k,v in branches.items()],flush=True)
 return archive,P
N,C=opening('new')
bpy.ops.wm.open_mainfile(filepath=str(b),load_ui=False,use_scripts=False)
Q,B=opening('prior')
assert N==Q
rep=[]
for x,y in zip(C,B):
 assert x['frame']==y['frame'] and x['counts']==y['counts']
 diffs=[]
 for n in outer:
  p,q=x['fields'][n],y['fields'][n]
  if p[0]==q[0]:continue
  assert p[1].shape==q[1].shape
  dev=float(np.linalg.norm(p[1]-q[1],axis=1).max(initial=0)*1000)
  assert n in ('TRUNK','Bole | living branch collars'),(x['frame'],n,dev)
  if n=='TRUNK':
   mv=np.linalg.norm(p[1]-q[1],axis=1)*1000
   below=np.maximum(p[1][:,2],q[1][:,2])<.82
   assert float(mv[below].max(initial=0.))<.001,(x['frame'],dev,float(mv[below].max(initial=0.)))
   assert dev<62.
   print('HOST',x['frame'],round(dev,6),int(np.count_nonzero(mv>.0003)),flush=True)
  diffs.append((n,dev))
 rows=[]
 for k in target:
  p=x['branches'][k];q=y['branches'][k]
  ini=p.pop('position');prior=q.pop('position')
  assert p['loops']==q['loops'] and len(ini)==len(prior)
  mm=np.linalg.norm(ini-prior,axis=1)*1000
  occupied=p['active']
  content=dict(id=k,contacts_before=q['contacts'],contacts_after=p['contacts'],
      contained_before=q['interior_probes'],contained_after=p['interior_probes'],
      before_connected=q['surface_connected'],after_connected=p['surface_connected'],
      before_active=q['active'],after_active=occupied,vertices=len(ini),
      affected=int(np.count_nonzero(mm>.0003)),max_seat_motion_mm=round(float(mm.max()),7))
  rows.append(content)
 rep.append(dict(frame=x['frame'],sites=rows,shared_organ_counts=x['counts'],followed_collars=diffs))
loss=[(r['frame'],v['id'])for r in rep for v in r['sites']if v['before_connected'] and not v['after_connected']]
fades=[(r['frame'],v['id'])for r in rep if r['frame']>=1072 for v in r['sites']if not v['after_connected']]
best={t:[(v['id'],v['contacts_before'],v['contacts_after'],v['max_seat_motion_mm'])for v in next(r['sites']for r in rep if r['frame']==t)]for t in (547,862,1327,1567,1702)}
print('LOSSES',loss,'MATURE UNCONNECTED',fades,flush=True)
print('MEASURES',best,flush=True)
d=dict(inputs={a.name:H(a),b.name:H(b)},controls=N,rows=rep,branches=target,
  lost_original_contact=loss,mature_without_contact=fades,
  scope='BVH native triangle overlap, with contained sampled points used for a fully buried branch. The earlier evaluated trunk base below 0.82 m matches within 0.001 mm; the original root meshes and controls are exact. Crown controls and unaffected branches and organs are compared at all 25 poses. The localized parent wood rise and any automatically following old wound collars are measured separately. Solid contact is not a biological force or flexing simulation.')
output.write_text(json.dumps(d,indent=2,ensure_ascii=False))
print('PASS',len(rep),'poses and invariant prior control meshes',flush=True)
