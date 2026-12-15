"""Independent native readback; no authoring. Output path must not overwrite an input.
blender -b NEW.blend --disable-autoexec -t 3 --python-exit-code 7 -P readback.py -- BASE.blend readback.json
"""
import bpy,json,sys,hashlib,numpy as np,math,random
from pathlib import Path
here=Path(bpy.data.filepath).resolve()
old,out=[Path(k).resolve()for k in sys.argv[sys.argv.index('--')+1:]]
assert len({here,old,out})==3 and here.suffix=='.blend' and old.suffix=='.blend'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
h={v.name:sha(v)for v in (here,old)}
S=bpy.context.scene
tag='Yoshino | cork lines'
A='yd_cork_chart';B='yd_cork_tissue'
is_phone=S.camera.name.startswith('Profile')
assert S['cork_parent']=='2d0cbd197951336533741adda5da3aac40e7c339'
assert h[old.name]==('575d32140035439dc560ed9cae8810f6f611b1ab10c1aadebe3768583fc42b25'if is_phone else '0c28777b77ce7cc123edaa40ef6eb5c75c00479914f81e9699af3e9b482097c4')
M=['TRUNK','B01','B04','B07','B07.4.3.S2','Collar tongue 00','Collar tongue 03',
   'Nurse wood | annual extension and release','Short shoots | nursery forks','Renewal | wood retained over winter',
   'Nurse wood | alternating serrate blades','04 • Leaf fans','03 • Axillary clusters','Fan | clustered flowers',
   'Fan 10 | B08','Bole | living branch collars','Fan | alternate blades','B01.1','06 • Whip and scaffold foliage']
poses=[1,22,81,127,173,203,234,337,489,510,547,736,862,1072,1177,1282,1327,1382,1397,1456,1498,1522,1545,1567,1623,1646,1702]
def array(v,attr,k=3,t='f'):
 a=np.empty(len(v)*k,t);v.foreach_get(attr,a);return a
def take():
 D=bpy.data;S=bpy.context.scene
 o=sorted((o for o in D.objects if o.type=='MESH'),key=lambda o:o.name)
 ag=set(v.name for v in o if any(x in v.data.attributes for x in (A,B)))
 if tag in D.node_groups:
  assert ag==set(v.name for v in list(D.collections['01 Woody organs'].objects)+list(D.collections['08 | Root collar'].objects))
  dates=D.node_groups[tag].animation_data.action
  for m in ('Stem | scars of the first shoots','Cherry warm gray bark','Fine reddish cherry branchlet','Yoshino established gray-brown bark and restrained horizontal l'):
   for n in [n for n in D.materials[m].node_tree.nodes if n.type=='BSDF_PRINCIPLED']:
    assert all(n.inputs[q].is_linked and n.inputs[q].links[0].from_node.node_tree.name==tag for q in ('Base Color','Normal','Roughness'))
  assert dates.fcurves and all(k.interpolation=='LINEAR' for f in dates.fcurves for k in f.keyframe_points)
 else:assert not ag
 assert not D.libraries and S.render.engine=='CYCLES'
 objhash=hashlib.sha256();keyhash=hashlib.sha256();atthash=hashlib.sha256();atcnt=0;nk=0;nx=0
 # Blender data exactly as authored, across the entire scene.
 for o0 in o:
  m=o0.data
  # Do not compare the new attributes; preserve every previous point, ring and shape.
  q=json.dumps([o0.name,[list(r)for r in o0.matrix_world],len(m.vertices),len(m.edges),len(m.polygons),[(a.name,a.type) for a in o0.modifiers]])
  objhash.update(q.encode());objhash.update(array(m.vertices,'co').tobytes())
  objhash.update(array(m.edges,'vertices',2,'i').tobytes());objhash.update(array(m.loops,'vertex_index',1,'i').tobytes())
  nx+=len(m.vertices)
  for att in sorted(m.attributes,key=lambda x:x.name):
   if att.name in (A,B): continue
   atthash.update(json.dumps([att.name,att.data_type,att.domain,len(att.data)]).encode())
   kind={'FLOAT_VECTOR':('vector',3,'f'),'FLOAT2':('vector',2,'f'),'FLOAT':('value',1,'f'),'INT':('value',1,'i')}
   if att.data_type in kind:atthash.update(array(att.data,*kind[att.data_type]).tobytes())
   atcnt+=1
  if not m.shape_keys:continue
  for k in m.shape_keys.key_blocks:
   nk+=1;keyhash.update(json.dumps([k.name,k.frame,k.interpolation,len(k.data)]).encode());keyhash.update(array(k.data,'co').tobytes())
 print('OFFLINE',len(o),nx,nk,atcnt,flush=True)
 passes=[]; fixed={}
 for t in poses:
  S.frame_set(t);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  geom=hashlib.sha256();frame_ages=[];n=0
  for name in M:
   ob=D.objects.get(name)
   assert ob,name
   E=ob.evaluated_get(dg);m=E.data
   p=array(m.vertices,'co');geom.update(p.tobytes());n+=len(m.vertices)
   geom.update(np.asarray(E.matrix_world,dtype='f').tobytes())
   geom.update(array(m.loops,'vertex_index',1,'i').tobytes())
   if name in ag:
    for att in (A,B):
     assert att in m.attributes
     coords=array(m.attributes[att].data,'vector').reshape(-1,3)
     assert len(coords)==len(m.vertices) and np.isfinite(coords).all()
     ticket=hashlib.sha256(coords.tobytes()).hexdigest()
     k=(name,att)
     if k not in fixed:fixed[k]=ticket
     assert ticket==fixed[k],(t,name,att)
     if att==B:frame_ages.append(dict(axis=name,max_reference_radius_mm=float(coords[:,1].max()*1000),earliest_season=float(coords[:,0].min()),latest_season=float(coords[:,0].max())))
  counts={}
  for ins in dg.object_instances:
   if ins.is_instance and ins.parent:
    n0=ins.parent.original.name
    if n0 in M and abs(ins.matrix_world.to_3x3().determinant())>1e-12:
     counts[n0]=counts.get(n0,0)+1
  tx=S.camera.evaluated_get(dg)
  print('POSE',int(t),n,flush=True)
  passes.append(dict(frame=t,vertices=n,digest=geom.hexdigest(),active_field_instances=counts,camera=[list(row)for row in tx.matrix_world],tissue=frame_ages))
 return dict(objects=len(o),mesh_vertices=nx,shape_keys=nk,original_attrs=atcnt,mesh_sha256=objhash.hexdigest(),shape_sha256=keyhash.hexdigest(),attr_sha256=atthash.hexdigest(),
     tags=len(ag),steady_charts={name+' / '+att:h for (name,att),h in fixed.items()},layout=[S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage,S.camera.name],frames=passes)
after=take()
bpy.ops.wm.open_mainfile(filepath=str(old),load_ui=False,use_scripts=False)
before=take()
for i in ('objects','mesh_vertices','shape_keys','original_attrs','mesh_sha256','shape_sha256','attr_sha256','layout'):assert before[i]==after[i],i
assert before['tags']==0 and after['tags']==1509
assert [r['frame']for r in after['frames']]==poses
for a,b in zip(after['frames'],before['frames']):
 assert all(a[x]==b[x]for x in a if x!='tissue'),a['frame']
 if a['tissue']:
  assert all(d['latest_season']>=d['earliest_season'] for d in a['tissue'])
ret=dict(input=h,pose_range=[poses[0],poses[-1]],preservation=after,rows=len(after['frames']),scope='All original mesh controls, shape positions and supported attribute values matched exactly. Exact evaluated vertex and transform samples for 19 camera-independent organ fields plus selected leaf and flower instance counts and the native starting camera. Cork chart values at tracked wood control positions were identical across all 27 dates.')
out.write_text(json.dumps(ret,indent=2,ensure_ascii=False))
print('PASS',ret['rows'],'native poses across one unchanged tree',after['mesh_vertices'],after['shape_keys'],flush=True)
