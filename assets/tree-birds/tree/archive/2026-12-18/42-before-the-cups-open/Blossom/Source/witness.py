"""Register one actual flower corymb by native donor ID and make temporary matched close views."""
import bpy,json,sys,math,hashlib
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import Nodes
from aperture import author,BASE,sha
D=bpy.data;S=bpy.context.scene
BANK='03 • Axillary clusters'
ID='native_opening_witness_original_id'
IDX='native_opening_witness_original_prototype'
YES='native_opening_witness_previous_selection'
FRAMES=(1351.,1356.,1364.,1374.)
def at(f):
 S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
def ar(x,k,n=1,dt='f'):
 a=np.empty(len(x)*n,dt);x.foreach_get(k,a)
 return a.reshape(-1,n)if n>1 else a
def seeded(old):
 G=old.copy();K=Nodes(G);N=G.nodes;raw=N['Group Input'].outputs['Geometry'];prior=[x.to_socket for x in raw.links]
 ix=K.add('GeometryNodeInputIndex','Original corymb bank storage ID',7200,-730).outputs[0]
 q=K.store(raw,ID,ix,'Use the actual native source bank station before any filter',7400,-730,typ='INT')
 for s in prior:K.feed(q,s)
 return G,K,N
def pds(o,m,g):
 G,K,N=seeded(g);I=N['Instance on Points']
 q=I.inputs['Points'].links[0].from_socket
 for n,a,t in ((IDX,I.inputs['Instance Index'],'INT'),(YES,I.inputs['Selection'],'BOOLEAN')):
  q=K.store(q,n,a.links[0].from_socket,'Read native instance selection only',7800,-900,typ=t)
 K.feed(q,N['Group Output'].inputs['Geometry'])
 m.node_group=G;x={}
 try:
  for f in FRAMES:
   at(f);dg=bpy.context.evaluated_depsgraph_get();O=o.evaluated_get(dg);M=np.asarray(O.matrix_world,'d');a=O.data
   pos=ar(a.vertices,'co',3).astype('d')@M[:3,:3].T+M[:3,3]
   old_id=ar(a.attributes[ID].data,'value',1,'i')
   idx=ar(a.attributes[IDX].data,'value',1,'i');mask=ar(a.attributes[YES].data,'value',1,'?')
   x[f]=(pos,old_id,idx,mask)
 finally:m.node_group=g
 return x
def protos(g):
 return sorted(g.nodes['Collection Info'].inputs['Collection'].default_value.objects,key=lambda o:o.name)
def banks(g,raw):
 P=protos(g);meta={}
 for f,(pos,ii,idx,mask)in raw.items():
  at(f);dg=bpy.context.evaluated_depsgraph_get();vectors=[];pool={}
  for q in dg.object_instances:
   if not q.is_instance or q.parent is None or q.parent.original.name!=BANK:continue
   M=q.matrix_world.copy()
   if abs(M.to_3x3().determinant())<1e-10:continue
   name=q.object.original.name
   if name.startswith('Cluster '):pool.setdefault(name,[]).append(M)
  grids={}
  for n,v in pool.items():
   t=KDTree(len(v))
   for j,M in enumerate(v):t.insert(M.translation,j)
   t.balance();grids[n]=t
  for j in np.flatnonzero(mask):
   name=P[int(idx[j])%len(P)].name
   if name not in pool:continue
   r=grids[name].find_range(pos[j],2e-5)
   if len(r)!=1:continue
   mat=pool[name][r[0][1]]
   if mat.to_scale().length<.32:continue
   if take_id is not None and int(ii[j])!=take_id:continue
   vectors.append((int(ii[j]),name,mat))
  meta[f]={i:(n,M)for i,n,M in vectors}
 return meta
def find():
 global take_id
 take_id=None
 o=D.objects[BANK];m=next(n for n in o.modifiers if n.type=='NODES'and n.node_group);g=m.node_group
 r=banks(g,pds(o,m,g));ids=set.intersection(*(set(a)for a in r.values()));assert ids
 at(1356.)
 C=D.objects['Yoshino | one corymb'];guess=C.matrix_world.translation-(C.matrix_world.to_quaternion()@Vector((0.,0.,1.)))*1.1
 def score(i):
  base=r[1356.][i][1];size=float(base.to_scale().length);box=base.translation
  return (box-guess).length+.30*abs(size-.9)+(0 if all(r[f][i][0]==r[1356.][i][0]for f in FRAMES)else 10.)
 valid=[i for i in ids if all(r[f][i][0]==r[1356.][i][0]for f in FRAMES) and r[1356.][i][1].translation.z>2.0]
 assert valid
 i=min(valid,key=score);proto=r[1356.][i][0];B=D.objects[proto];co=ar(B.data.vertices,'co',3);m0=np.asarray(r[1356.][i][1],'d')
 x=co@m0[:3,:3].T+m0[:3,3];target=Vector(np.mean(x,axis=0))
 n=Vector((-.6,-.77,.25)).normalized();dist=max(.19,min(.45,float(np.max(np.ptp(x,axis=0)))*4.00));rot=(-n).to_track_quat('-Z','Y')
 rows=[]
 for f in FRAMES:
  M=r[f][i][1];m1=np.asarray(M,'d');ct=Vector(np.mean(co@m1[:3,:3].T+m1[:3,3],axis=0))
  rows.append(dict(frame=f,world_instance=[list(a)for a in M],original_scale=float(M.to_scale().length),
    review_camera=[list(ct+n*dist),list(rot)]))
 return dict(native_original_donor_id=i,exact_original_bank=BANK,existing_template=proto,
  unchanged_original_donor_transforms=rows,review_only_witness_lens=[68.,dist],keep_existing_wood_and_matching_keyed_original_corymb=True)
def capture(w,dst,mode):
 global take_id
 take_id=w['native_original_donor_id']
 h=Path(D.filepath);sig=sha(h)
 if mode=='trial':assert BASE[h.name]==sig;author()
 if mode=='before':assert BASE[h.name]==sig
 o=D.objects[BANK];m=next(n for n in o.modifiers if n.type=='NODES'and n.node_group);g=m.node_group
 q=banks(g,pds(o,m,g))
 for x in w['unchanged_original_donor_transforms']:
  f=x['frame'];named,mat=q[f][take_id]
  assert named==w['existing_template']and x['world_instance']==[list(a)for a in mat],(f,named)
 G,K,N=seeded(g);I=N['Instance on Points'];sel=I.inputs['Selection'].links[0].from_socket
 idx=K.attr(ID,'Use the same actual donor only for this witness crop',8250,-920,typ='INT')
 n=K.add('FunctionNodeCompare','Match the actual original native donor ID',8470,-920);n.data_type='INT';n.operation='EQUAL'
 ins=[v for v in n.inputs if v.enabled];K.feed(idx,ins[0]);ins[1].default_value=take_id
 both=K.add('FunctionNodeBooleanMath','Keep original flower visibility',8690,-920);both.operation='AND'
 K.feed(sel,both.inputs[0]);K.feed(n.outputs['Result'],both.inputs[1]);K.feed(both.outputs[0],I.inputs['Selection'])
 m.node_group=G
 for n in ('Fan | clustered flowers','Renewal | flowers on last year’s wood','Nurse wood | first axillary flowers','Short shoots | axillary flowers','02 • Imbricate buds','Fan | dormant buds','Nurse wood | first buds','Renewal | basal flower buds'):
  D.objects[n].hide_render=True
 L=D.cameras.new('Native corymb witness only');L.lens=w['review_only_witness_lens'][0]
 L.clip_start=.034;L.clip_end=75.
 camera=D.objects.new('Native corymb witness only',L);S.collection.objects.link(camera);camera.rotation_mode='QUATERNION';S.camera=camera
 S.render.engine='CYCLES';S.cycles.use_denoising=True;S.cycles.max_bounces=2;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=0
 S.render.threads_mode='FIXED';S.render.threads=2;S.render.use_persistent_data=False
 S.render.use_simplify=True;S.render.simplify_subdivision_render=0
 S.render.resolution_x=412;S.render.resolution_y=365;S.render.resolution_percentage=100;S.render.use_stamp=False;S.cycles.samples=8
 S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
 dst.mkdir(exist_ok=False);rows=[]
 for x in w['unchanged_original_donor_transforms']:
  f=x['frame'];at(f);S.camera=camera;camera.location,camera.rotation_quaternion=x['review_camera'];bpy.context.view_layer.update()
  file=dst/f'corymb-{f:07.2f}.png';S.render.filepath=str(file.resolve())
  assert 'FINISHED' in bpy.ops.render.render(write_still=True)
  rows.append(dict(native_donor=take_id,frame=f,image=file.name,sha256=sha(file),camera=[list(a)for a in camera.matrix_world]))
  print('ORIGINAL ATTACHED CORYMB',mode,take_id,f,flush=True)
 (dst/'Witness.json').write_text(json.dumps(dict(mode=mode,input_sha256=sig,original_witness=w,frames=rows),indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:];target=Path(args[1]);mode=args[0]
 if mode=='find':
  assert BASE[Path(D.filepath).name]==sha(Path(D.filepath)) and not target.exists()
  q=find();target.write_text(json.dumps(q,indent=2,ensure_ascii=False)+'\n');print('FOUND EXISTING NATIVE CORYMB',q['native_original_donor_id'],q['existing_template'],flush=True)
 else:capture(json.loads(target.read_text()),Path(args[2]),mode)
