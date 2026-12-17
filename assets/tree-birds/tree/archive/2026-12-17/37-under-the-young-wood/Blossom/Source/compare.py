"""Reopen exact parent and edited Blender bodies; verify all unchanged work and real ground continuity."""
import bpy,sys,math,json,hashlib,struct
from pathlib import Path
from collections import defaultdict
import numpy as np
from mathutils.kdtree import KDTree
D=bpy.data;S=bpy.context.scene
sys.path.insert(0,str(Path(__file__).resolve().parent))
from donors import WINDOWS,TAKE,sha
LABEL='Under the Young Wood | original flight to the lawn'
FLOOR='Original young autumn leaves | Under the Young Wood'
H=hashlib.sha256
args=sys.argv[sys.argv.index('--')+1:]
source,report,out,batch=Path(args[0]),Path(args[1]),Path(args[2]),args[3]
rec=json.loads(report.read_text());target=Path(D.filepath);assert sha(target)==rec['output_sha256'] and sha(source)==rec['published_input']
R=rec['records'];BANKS={r['bank']for r in R}
def tag(h,u):
 if not isinstance(u,bytes):u=repr(u).encode()
 h.update(struct.pack('<I',len(u)));h.update(u)
def G(h,*vv):
 for x in vv:tag(h,x)
def arr(items,k,d=1,dt='f'):
 a=np.empty(len(items)*d,dtype=dt);items.foreach_get(k,a);return a.tobytes()
def motion(d,h):
 if not(d.animation_data and d.animation_data.action):return
 g=d.animation_data.action;G(h,g.name)
 for f in sorted(g.fcurves,key=lambda p:(p.data_path,p.array_index)):
  G(h,f.data_path,f.array_index,arr(f.keyframe_points,'co',2),arr(f.keyframe_points,'handle_left',2),arr(f.keyframe_points,'handle_right',2))
def data(src_names):
 raw,key,cam,existing_hidden=H(),H(),H(),H()
 deleted=set(src_names)-set(D.objects.keys());assert not deleted,deleted
 count=0;keys=0
 for n in sorted(src_names):
  o=D.objects[n];G(raw,o.name,o.type,o.parent.name if o.parent else '',sorted(a.name for a in o.users_collection))
  if o.type=='CAMERA':
   z=o.data;G(cam,o.name,z.type,[z.lens,z.sensor_width,z.sensor_height,z.shift_x,z.shift_y,z.dof.use_dof,z.dof.focus_distance,z.dof.aperture_fstop],
              np.asarray(o.matrix_basis,'f').tobytes());motion(o,cam);motion(z,cam)
  if o.type!='MESH':continue
  z=o.data;count+=len(z.vertices)
  G(raw,z.name,arr(z.vertices,'co',3),arr(z.loops,'vertex_index',1,'i'),arr(z.polygons,'material_index',1,'i'),[m.name if m else None for m in z.materials])
  for a in sorted(z.attributes,key=lambda d:d.name):
   if a.name=='under_young_wood_annual_bits':assert n in BANKS;continue
   t={'FLOAT':('value',1,'f'),'FLOAT_VECTOR':('vector',3,'f'),'INT':('value',1,'i'),'FLOAT2':('vector',2,'f')}.get(a.data_type)
   G(raw,a.name,a.domain,a.data_type,len(a.data),arr(a.data,*t)if t else b'')
  for m in o.modifiers:
   G(raw,m.name,m.type,m.show_render,m.show_viewport)
   if m.type=='NODES' and m.node_group:
    b=m.node_group
    if b.name.startswith(LABEL):
     assert n in BANKS
     G(raw,b['under_young_wood_parent'])
    else:G(raw,b.name)
   if m.type=='LATTICE':G(raw,m.object.name,m.strength)
  if z.shape_keys:
   k=z.shape_keys;motion(k,key)
   for p in k.key_blocks:keys+=1;G(key,p.name,p.frame,p.interpolation,arr(p.data,'co',3))
 G(cam,S.camera.name,[(m.frame,m.name,m.camera.name if m.camera else '')for m in S.timeline_markers],
   S.render.resolution_x,S.render.resolution_y,S.frame_start,S.frame_end,S.render.fps)
 for o in ['Wind | prevailing breeze and crown habit','Original autumn leaves | What Winter Keeps','05 • Scattered petals','Fan | falling petals','Renewal | their petal fall']:
  p=D.objects[o]
  if p.data.shape_keys:motion(p.data.shape_keys,existing_hidden)
  for m in p.modifiers:
   if m.type=='NODES' and m.node_group:
    G(existing_hidden,m.node_group.name)
    motion(m.node_group,existing_hidden)
 return dict(cage=raw.hexdigest(),keys=key.hexdigest(),cameras=cam.hexdigest(),existing_motion=existing_hidden.hexdigest(),cage_vertices=count,key_blocks=keys)

def mats(q):return np.asarray(q.matrix_world.copy(),'f').tobytes()
def snap(f):
 S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get();keep=[];banks=[];rest=[];wood=H()
 for n in ('TRUNK','Scion | extending apical tip','Yoshino | first leader integration','B01','B03','B05','B08','Nurse wood | annual extension and release','Renewal | wood retained over winter'):
  p=D.objects[n].evaluated_get(dg)
  G(wood,n,arr(p.data.vertices,'co',3),mats(p))
 for p in dg.object_instances:
  if not p.is_instance or not p.parent:continue
  bank=p.parent.original.name;leaf=p.object.original.name
  M=p.matrix_world.copy()
  if abs(M.to_3x3().determinant())<=1e-12:continue
  blob=np.asarray(M,'f').tobytes()
  if bank==FLOOR:
   o=M.translation;rest.append((leaf,tuple(o),blob))
  elif bank in BANKS:
   banks.append((bank,leaf,blob))
  else:keep.append((bank,leaf,blob))
 G(wood,tuple(f for f in sorted(keep)))
 return dict(wood=wood.hexdigest(),banks=sorted(banks),rest=rest)

groups={'small':list(range(4)),'scaffold':list(range(4,9)),'orchard':list(range(9,13))}
dates0=[]
if batch=='mature':
 dates0=[1,22,40,49,57.5,1382,1403,1447,1456,1522,1567,1623,1688,1702]
else:
 for y in groups[batch]:
  f=WINDOWS[y]+TAKE
  dates0+= [f-0.5,f,f+14,f+34]
dates=sorted(set(dates0))
names=set(D.objects.keys())
original_names={n for n in names if n!=FLOOR and not n.startswith('Young wood paper ')}
A=data(original_names)
current={f:snap(f)for f in dates}
bpy.ops.wm.open_mainfile(filepath=str(source.resolve()),load_ui=False,use_scripts=False)
D=bpy.data;S=bpy.context.scene
assert set(D.objects.keys())==original_names
C=data(original_names);assert C==A,(C,A)
old={f:snap(f)for f in dates}
def M(b):return np.frombuffer(b,'f').reshape(4,4)
def matches(f,spawn,old,current):
 # Untouched visible originals must remain byte exact. A removed original must already be on the ground.
 before=set(old['banks']);after=set(current['banks']);assert after<=before,(f,'introduced or displaced an original')
 missing=before-after
 for bank,n,v in missing:
  assert .008<float(M(v)[2,3])<.060,(f,bank,n,float(M(v)[2,3]))
 if not spawn:
  assert not missing and not current['rest'],(f,len(missing),len(current['rest']))
  return dict(frame=f,inherited_instances_matched=len(before),carried=0,removed_ground=0)
 if spawn=='handoff':
  chosen=[r for r in R if r['frame']==f]
  assert len(missing)==len(chosen)==len(current['rest']),(f,len(missing),len(chosen),len(current['rest']))
  rest=defaultdict(list)
  for n,p,v in current['rest']:rest[n].append((p,M(v)))
  buf=[]
  for r in chosen:
   k=f"Young wood paper {r['clone_index']:03d}";a=np.array(r['native_matrix'],'f');p=np.array(r['origin'],'f')
   err=min(np.max(np.abs(v-a))for _,v in rest[k])
   assert err<=2.5e-5,(f,r['bank'],r['id'],err)
   ov=min(np.max(np.abs(M(v)-a))for bank,name,v in missing if bank==r['bank'] and name==r['template'])
   assert ov<=2.5e-5,(f,r['bank'],r['id'],ov)
   buf.append(float(err))
  return dict(frame=f,inherited_instances_matched=len(after),carried=len(current['rest']),removed_ground=len(missing),
      largest_handoff_matrix_element_delta=max(buf),matched_exact_original_ids=len(chosen))
 # After handover, each new visible blade must be at its exact originally registered ground origin.
 chosen=[r for r in R if r['frame']<f<r['wear_to']]
 def smooth(t,a,b):
  x=min(1.,max(0.,(t-a)/(b-a)))
  return x*x*x*(x*(6*x-15)+10)
 by=defaultdict(list)
 for r in chosen:
  X,Y,Z=r['origin']
  seat=r['support_settle_m']*smooth(f,r['frame'],r['supported_until_frame'])
  wear=r['low_point_from_origin_m']*smooth(f,r['wear_from'],r['wear_to'])
  by[f"Young wood paper {r['clone_index']:03d}"].append((X,Y,Z+seat+wear))
 assert len(current['rest'])>0,(f,'floor unexpectedly empty')
 for n,p,v in current['rest']:
  err=min(math.dist(p,q)for q in by[n]);assert err<2.0e-5,(f,n,p,err)
 return dict(frame=f,inherited_instances_matched=len(after),carried=len(current['rest']),removed_ground=len(missing))
cases=[]
for f in dates:
 p=old[f];t=current[f];assert p['wood']==t['wood'],(f,'surroundings/wood changed')
 assert not p['rest']
 if batch=='mature':kind=False
 else:
  q=min(range(13),key=lambda y:abs(f-(WINDOWS[y]+TAKE)))
  Q=WINDOWS[q]+TAKE
  kind='handoff'if Q==f else 'later'if f>Q else False
 cases.append(matches(f,kind,p,t))
 print('YOUNG SEASONS MATCH',batch,f,cases[-1]['carried'],flush=True)
out.write_text(json.dumps(dict(source_sha256=sha(source),target_sha256=sha(target),batch=batch,
          exact_original_data=A,samples=cases,scope='Registered exact hand-over matrices, original XY retained, and bounded vertical easing toward the original turf, not a grass collision simulation or field measurement.'),indent=2,ensure_ascii=False)+'\n')
print('UNDER YOUNG WOOD PASS',batch,len(cases),flush=True)
