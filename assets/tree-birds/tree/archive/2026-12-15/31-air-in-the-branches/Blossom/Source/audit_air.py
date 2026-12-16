"""Native readback of the shared Yoshino rig, old growth and attachments."""
import bpy,numpy as np,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
z=sys.argv.index('--');before,out,ref=map(lambda p:Path(p).resolve(),sys.argv[z+1:z+4]);after=Path(bpy.data.filepath).resolve()
R=json.loads(ref.read_text());base=R['original_sha256'];H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert base==H(before) and R['output']==after.name
Dt=[1,22,49,113,203,217,234,337,489,533,652,757,843,949,967,1072,1177,1282,1327,1362,1382,1391,1403,1448,1456,1464,1498,1514,1522,1528,1538,1553,1567,1576,1593,1623,1634,1646,1685,1702]
if '--quick' in sys.argv:Dt=[1,22,203,843,1382,1456,1522,1567,1623,1702]
NEAR=('B01','B02','B03','B04','B05','B06','B07','B08')
BANKS=('04 • Leaf fans','Fan | alternate blades')
GROW=('03 • Axillary clusters','Fan | clustered flowers','05 • Scattered petals','Renewal | petioles and blades',
      '06 • Whip and scaffold foliage','Nurse wood | alternating serrate blades',*BANKS)
ROOTS=['Collar tongue %02d'%i for i in range(6)]
DEFLECT=('B01','B03','B05','B08','Nurse wood | annual extension and release','Renewal | wood retained over winter')
def arr(v,k,n=3,dtype='f'):
 a=np.empty(len(v)*n,dtype=dtype);v.foreach_get(k,a)
 return a.reshape(-1,n)if n>1 else a
def fcurves(a):
 h=hashlib.sha256()
 for q in sorted(a.fcurves,key=lambda v:(v.data_path,v.array_index)):
  h.update(repr((q.data_path,q.array_index,q.extrapolation)).encode());h.update(arr(q.keyframe_points,'co',2).tobytes());h.update(arr(q.keyframe_points,'handle_left',2).tobytes());h.update(arr(q.keyframe_points,'handle_right',2).tobytes())
  for n in q.keyframe_points:h.update(repr((n.interpolation,n.handle_left_type,n.handle_right_type)).encode())
 return h.hexdigest()
def stored(D,S):
 vec=hashlib.sha256();sk=hashlib.sha256();n=sh=0
 for o in sorted((o for o in D.objects if o.type=='MESH'),key=lambda a:a.name):
  d=o.data;n+=len(d.vertices);vec.update(o.name.encode());vec.update(arr(d.vertices,'co').tobytes());vec.update(arr(d.loops,'vertex_index',1,'i').tobytes())
  for a in sorted(d.attributes,key=lambda a:a.name):
   vec.update(repr((a.name,a.data_type,a.domain,len(a.data))).encode())
   q={'FLOAT':('value',1,'f'),'INT':('value',1,'i'),'FLOAT_VECTOR':('vector',3,'f'),'FLOAT2':('vector',2,'f')}.get(a.data_type)
   if q:vec.update(arr(a.data,*q).tobytes())
  if d.shape_keys:
   for a in d.shape_keys.key_blocks:
    sh+=1;sk.update(repr((a.name,a.frame,a.interpolation)).encode());sk.update(arr(a.data,'co').tobytes())
 L=D.objects['Wind | prevailing breeze and crown habit'];key=L.data.shape_keys
 wheel=hashlib.sha256();wheel.update(np.asarray(L.matrix_world,'f').tobytes())
 for k in key.key_blocks:
  if k.name.startswith('Air | root-bound response '):continue
  wheel.update(k.name.encode());wheel.update(arr(k.data,'co').tobytes())
 shared={o.name:sorted((m.name,m.object.name,m.strength)for m in o.modifiers if m.type=='LATTICE' and m.object==L)for o in D.objects if any(m.type=='LATTICE' and m.object==L for m in o.modifiers)}
 expected={'1ae93fd1603b3ee485c0b40cba2cab1513f34935681a3762a873fc51ff54ad48':1570,
           '9f645dc91460e0115c00fbdaa56022a7f7dbf7264f391640c09a10cb2764a6ac':1566}[base]
 assert len(shared)==expected,(S.camera.name,len(shared),expected)
 return dict(mesh_vertices=n,mesh_shapes=sh,mesh_digest=vec.hexdigest(),shape_digest=sk.hexdigest(),orig_lattice_geometry=wheel.hexdigest(),lattice_dependents=len(shared),lattice_stack=hashlib.sha256(repr(sorted(shared.items())).encode()).hexdigest(),scene=[S.frame_start,S.frame_end,S.render.fps,S.camera.name,S.render.resolution_x,S.render.resolution_y],original_wind_action=fcurves(D.actions[R['old_action']]))
def p(o,dg):return arr(o.evaluated_get(dg).data.vertices,'co')
def bvh(o,dg):
 m=o.evaluated_get(dg).data;v=arr(m.vertices,'co');m.calc_loop_triangles();comb=arr(m.loop_triangles,'vertices',3,'i')
 return v,BVHTree.FromPolygons(v.tolist(),comb.tolist(),all_triangles=True,epsilon=1e-6)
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
def tap(m):
 g=m.node_group.copy();m.node_group=g;N=g.nodes;L=g.links.new
 out=next(v for v in N if v.bl_idname=='GeometryNodeStoreNamedAttribute' and v.inputs['Name'].default_value=='quiet_fall_litter').outputs['Geometry']
 for key,o in [('wind_debug_progress',N['Map Range.004'].outputs['Result']),('wind_debug_size',N['Math.024'].outputs[0])]:
  t=N.new('GeometryNodeStoreNamedAttribute');t.domain='POINT';t.data_type='FLOAT';t.inputs['Name'].default_value=key
  L(out,t.inputs['Geometry']);L(o,t.inputs['Value']);out=t.outputs['Geometry']
 L(out,N['Group Output'].inputs['Geometry'])
def take(new):
 D=bpy.data;S=bpy.context.scene
 assert S['revision']==('Air in the branches'if new else 'The Quiet Fall') and not D.libraries
 A=stored(D,S);rows=[];L=D.objects['Wind | prevailing breeze and crown habit'];act=L.data.shape_keys.animation_data.action
 assert act.name==(R['active_action'] if new else R['old_action'])
 if new:
  b=L.data.shape_keys.reference_key
  base_coords=arr(b.data,'co');M=np.asarray(L.matrix_world,'f');world=base_coords@M[:3,:3].T+M[:3,3]
  for row in R['native_modes'].values():
   k=L.data.shape_keys.key_blocks[row['correction_shape']];v=arr(k.data,'co');fixed=world[:,2]<=R['pin_height_m']
   assert np.array_equal(v[fixed],base_coords[fixed]) and np.abs(v[~fixed]-base_coords[~fixed]).max()>.001
   cf=act.fcurves.find('key_blocks[\"'+k.name+'\"].value');assert len(cf.keyframe_points)==1702 and cf.evaluate(1)==cf.evaluate(1702)==0.
 for name in R['protected_curves']:
  a=act.fcurves.find(name);b=D.actions[R['old_action']].fcurves.find(name)
  assert len(a.keyframe_points)==len(b.keyframe_points) and all(np.array_equal(arr(a.keyframe_points,k,2),arr(b.keyframe_points,k,2))for k in ('co','handle_left','handle_right'))
 for frame in Dt:
  S.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  P,tr=bvh(D.objects['TRUNK'],dg);branches={}
  for k in NEAR:
   q,t=bvh(D.objects[k],dg);a=np.linalg.norm(np.ptp(q,axis=0))>.005;touch=len(tr.overlap(t))if a else 0
   inside=0 if touch or not a else sum(interior(tr,u)for u in q[::max(1,len(q)//170)])
   branches[k]=(bool(a),touch,int(inside))
  x={k:p(D.objects[k],dg)for k in [*DEFLECT,*ROOTS]}
  cnt=Counter()
  for q in dg.object_instances:
   if q.is_instance and q.parent and q.parent.original.name in GROW and abs(q.matrix_world.to_3x3().determinant())>1e-12:
    cnt[q.parent.original.name]+=1
  rows.append(dict(frame=frame,branches=branches,trunk=P,x=x,grow=cnt))
  print('SAMPLE',S['revision'],frame,'organ_counts',sorted(cnt.items()),flush=True)
 for k in BANKS:
  m=next(m for m in D.objects[k].modifiers if m.type=='NODES');tap(m)
 for q in rows:
  t=q['frame'];q['field']={}
  if not 1498<=t<=1567:continue
  S.frame_set(t);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  for k in BANKS:
   m=D.objects[k].evaluated_get(dg).data
   q['field'][k]=(arr(m.attributes['wind_debug_progress'].data,'value',1),arr(m.attributes['wind_debug_size'].data,'value',1),arr(m.vertices,'co'))
 return A,rows
A,X=take(True);bpy.ops.wm.open_mainfile(filepath=str(before),load_ui=False,use_scripts=False);B,Y=take(False)
assert A==B
rows=[];loss=[]
for a,b in zip(X,Y):
 t=a['frame'];assert t==b['frame'] and a['grow']==b['grow'],(t,a['grow'],b['grow'])
 x,y=a['trunk'],b['trunk'];mm=np.linalg.norm(x-y,axis=1)*1000;root=np.maximum(x[:,2],y[:,2])<.23
 metric=dict(below_23cm=float(mm[root].max(initial=0)),above_23cm=float(mm[~root].max(initial=0)))
 for k in a['x']:
  p,q=a['x'][k],b['x'][k];assert p.shape==q.shape
  metric[k]=float(np.linalg.norm(p-q,axis=1).max(initial=0)*1000)
 touch=[]
 for k in NEAR:
  v,w=a['branches'][k],b['branches'][k];assert v[0]==w[0],(t,k,v,w)
  if (w[1] or w[2])and not(v[1]or v[2]):loss.append((t,k,v,w))
  touch.append([k,*w,*v])
 endpoints={}
 for k,(p,s,x)in a['field'].items():
  q,v,y=b['field'][k];assert np.array_equal(p,q) and np.array_equal(s,v),(t,k,'original leaf release progress/growth')
  m=(p==1.)&(s>1e-4);delta=np.linalg.norm(x[m]-y[m],axis=1)*1000
  endpoints[k]=dict(still_grounded=int(m.sum()),ground_max_mm=float(delta.max(initial=0)))
 print('DELTA',t,metric['below_23cm'],metric['above_23cm'],max(metric[k]for k in DEFLECT),endpoints,flush=True)
 rows.append(dict(frame=t,wave_displacement_mm=metric,site_contacts=touch,organ_counts=dict(a['grow']),quiet_fall_landings=endpoints))
checks=dict(root_change_mm=max(r['wave_displacement_mm']['below_23cm']for r in rows),
   rooted_shoulders_change_mm=max(r['wave_displacement_mm'][k]for r in rows for k in ROOTS),
   max_observed_upper_bole_change_mm=max(r['wave_displacement_mm']['above_23cm']for r in rows),
   max_observed_branch_change_mm=max(r['wave_displacement_mm'][k]for r in rows for k in DEFLECT),
   ground_change_mm=max(v['ground_max_mm']for r in rows for v in r['quiet_fall_landings'].values()),
   lost_original_contacts=loss)
rec=dict(input={before.name:H(before),after.name:H(after)},controls=A,rows=rows,checks=checks,scope='Matched sampled native geometry under original and weather-responsive animation. This does not infer loads, survival, or behavior of a real cultivar. Root values use trunk vertices below 23 cm. A contact is overlapping triangles or surviving interior samples from a real fork; only the eight persistent first scaffolds were checked. Arrival test holds station IDs and Quiet Fall progress/scale.')
out.write_text(json.dumps(rec,ensure_ascii=False,indent=2))
assert not loss,loss
assert checks['root_change_mm']<.2 and checks['rooted_shoulders_change_mm']<.35 and checks['ground_change_mm']<.005,checks
assert 3.<checks['max_observed_upper_bole_change_mm']<120. and 7.<checks['max_observed_branch_change_mm']<180.,checks
assert all(r['wave_displacement_mm']['above_23cm']<.002 for r in (rows[0],rows[-1])),checks
print('PASS',len(rows),checks,flush=True)
