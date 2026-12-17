"""Read a real primary-leaf donor by original ID; optional isolated native macro proof only."""
import sys,hashlib,json,math
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector,Matrix
from mathutils.kdtree import KDTree
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import Nodes
from pigment import author,OUT,linked,sha,BANKS,BASE
D=bpy.data;S=bpy.context.scene
BANK='04 • Leaf fans'
ID='audit_donor_early_color_id'
PROG='audit_early_release_progress'
RAW='audit_source_pre_release_clock'
INDEX='audit_exact_original_template_index'
SEL='audit_original_is_visible'
DATES=(1503.5,1504.,1504.5,1504.75,1505.,1505.25,1505.5,1505.75,1506.)
STAGE1='ccef404e799dc7134ee9106dd862b42edae24b0adb9ba855aa26f8ef10cf169b'
def at(f):
 S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
def ar(thing,key,n=1,dt='f'):
 a=np.empty(len(thing)*n,dt);thing.foreach_get(key,a);return a
def seeded(g):
 H=g.copy(); K=Nodes(H);N=H.nodes;base=N['Group Input'].outputs['Geometry'];todos=[l.to_socket for l in base.links]
 ix=K.add('GeometryNodeInputIndex','Original actual calendar donor ID',8050,-560).outputs[0]
 g0=K.store(base,ID,ix,'Use the actual original donor from the exact existing geometry',8260,-560,typ='INT')
 for s in todos:K.feed(g0,s)
 return H,K,N
def native_census(o,m,source,frames):
 h,k,n=seeded(source);I=n['Instance on Points']
 p=linked(I.inputs['Points'])
 v=n['Map Range.004'].outputs[0]
 for key,s,ty in ((PROG,v,'FLOAT'),(RAW,n['Math.015'].outputs[0],'FLOAT'),
     (INDEX,linked(I.inputs['Instance Index']),'INT'),(SEL,linked(I.inputs['Selection']),'BOOLEAN')):
  p=k.store(p,key,s,'Native observation only: '+key,8750,-950,typ=ty)
 k.feed(p,n['Group Output'].inputs['Geometry'])
 points={}
 m.node_group=h
 try:
  for f in frames:
   at(f);dg=bpy.context.evaluated_depsgraph_get();ob=o.evaluated_get(dg);M=np.asarray(ob.matrix_world,'d');w=ob.data
   a={k:ar(w.attributes[k].data,'value',1,dt)for k,dt in ((OUT,'f'),(PROG,'f'),(RAW,'f'),(INDEX,'i'),(SEL,'?'),(ID,'i'))}
   pos=ar(w.vertices,'co',3).reshape(-1,3)
   pos=pos@M[:3,:3].T+M[:3,3]
   points[f]=(a,pos, {int(j):i for i,j in enumerate(a[ID])})
 finally:m.node_group=source
 return points
def palettes(source):
 col=source.nodes['Collection Info'].inputs['Collection'].default_value
 return sorted(col.objects,key=lambda o:o.name)
def Vmat(ob):
 m=next(m for m in ob.data.materials if m and m.get('attached_autumn_original_material',m.name).startswith('Yoshino | leaf flush '))
 name=m.get('attached_autumn_original_material',m.name)
 action=D.materials[name].node_tree.animation_data.action
 f=next(q for q in action.fcurves if q.data_path=='nodes["Value"].outputs[0].default_value')
 return name,f
def register(o,source,rows,f,indices):
 at(f);dg=bpy.context.evaluated_depsgraph_get();P=palettes(source)
 a,p,_=rows
 by={};out={}
 for q in dg.object_instances:
  if not q.is_instance or q.parent is None or q.parent.original.name!=o.name:continue
  if abs(q.matrix_world.to_3x3().determinant())<1.e-12:continue
  by.setdefault(q.object.original.name,[]).append(q.matrix_world.copy())
 for i in indices:
  name=P[int(a[INDEX][i])%len(P)].name
  M=[m for m in by.get(name,())if (m.translation-Vector(p[i])).length<3e-5]
  if len(M)==1:out[i]=M[0]
 return out
def candidate(o,m,source):
 c=native_census(o,m,source,DATES);a0,pos0,j0=c[DATES[0]]
 P=palettes(source);curves=[Vmat(x)for x in P]
 ids=set(j0)
 for a,p,j in c.values():ids &=set(j)
 scored=[]
 for id in ids:
  data=[(a,p,j[id])for a,p,j in c.values()]
  v=np.array([[a[q][i]for a,p,i in data]for q in (OUT,PROG,RAW,INDEX,SEL)])
  if not all(v[4]) or not all(v[3]==v[3][0]) or v[1][0]>1.e-7 or v[1][-1]<.035:continue
  name,f=curves[int(v[3][0])%len(P)]
  y=np.array([f.evaluate(t0)for t0 in DATES]);t=np.clip((y-.07)/.985,0,1)
  native=y+(np.power(t,1.+v[0]*2.42)-t)*.985
  jump=float(np.max(np.diff(native)));room=math.hypot(*pos0[j0[id],:2])
  if jump>.15 and 2.3<pos0[j0[id],2]<8.2:
   scored.append((jump+.009*room,jump,id,name,native,v))
 scored.sort(key=lambda v:v[0],reverse=True)
 assert scored
 for _,j,id,mat,phase,v in scored[:150]:
  Ms={}
  for f,(a,p,ix) in c.items():
   i=ix[id];q=register(o,source,(a,p,ix),f,[i])
   if not q:break
   Ms[f]=q[i]
  if len(Ms)==len(DATES):break
 else:raise ValueError('no affected real donor has uniquely resolved native instance transforms')
 proto=P[int(v[3][0])%len(P)];verts=np.array([v0.co for v0 in proto.data.vertices])
 blade=verts[verts[:,2]>.014];assert len(blade)>=8
 # Establish one fixed world framing direction and distance; its center follows the measured actual leaf.
 M=np.asarray(Ms[DATES[0]],dtype='d');xyz=blade@M[:3,:3].T+M[:3,3]
 center=np.mean(xyz,axis=0); A=xyz-center
 _,_,F=np.linalg.svd(A,full_matrices=False)
 normal=Vector(F[-1]);normal.normalize()
 old=S.camera.matrix_world.translation-Vector(center)
 if normal.dot(old)<0:normal=-normal
 cam_direction=(normal*.90+old.normalized()*.10).normalized()
 span=max(float(np.ptp(A@e))for e in F[:2]); dist=max(.075,min(.95,span*2.75))
 rows=[]
 for j0,f in enumerate(DATES):
  M=np.asarray(Ms[f],'d');x=blade@M[:3,:3].T+M[:3,3];ct=Vector(np.mean(x,axis=0))
  rows.append(dict(frame=f,original_donor_world_matrix=[list(a)for a in Ms[f]],original_camera_track=[list(ct+cam_direction*dist),list((-cam_direction).to_track_quat('-Z','Y'))],
   previous_candidate_native_p=float(v[1,j0]),actual_original_raw_release_clock=float(v[2,j0]),
   previous_candidate_old_phase_clock_with_new_delay=float(phase[j0]),previous_candidate_actual_weight=float(v[0,j0])))
 return dict(bank=o.name,original_source_id=id,original_prototype=proto.name,original_style=mat,
             largest_previous_candidate_release_window_quarter_frame_jump=j,exact_previous_candidate_sha256=STAGE1,
             genuine_original_native_masks_and_template_index=True,frames=rows,diagnostic_dist_m=dist)
def render(donor,folder,mode):
 s=Path(D.filepath);B=sha(s)
 if mode=='current':assert B==STAGE1
 elif mode=='ease':assert BASE[s.name]==B;author()
 elif mode=='final':assert s.name.startswith('Yoshino-Before-the-Leaves-Let-Go-')
 else:raise ValueError(mode)
 o=D.objects[BANK];m=next(m for m in o.modifiers if m.type=='NODES'and m.node_group);old=m.node_group
 rows=donor['frames'];frames=[r['frame']for r in rows];pts=native_census(o,m,old,frames)
 variant=palettes(old);id=donor['original_source_id'];Dsrc=[]
 for x in rows:
  f=x['frame'];a,p,ix=pts[f];i=ix[id];r=register(o,old,(a,p,ix),f,[i]);assert i in r
  mat=np.asarray(r[i]);assert np.array_equal(mat,np.asarray(x['original_donor_world_matrix']))
  proto=variant[int(a[INDEX][i])%len(variant)];name,V=Vmat(proto);assert proto.name==donor['original_prototype'] and name==donor['original_style']
  v=V.evaluate(f);t=float(np.clip((v-.07)/.985,0,1));w=float(a[OUT][i]);val=v+(t**(1.+2.42*w)-t)*.985
  Dsrc.append(dict(frame=f,original_pose_matrix_exact=True,native_untouched_glide=float(a[PROG][i]),
    true_original_raw_release_clock=float(a[RAW][i]),native_original_material_phase=v,actual_color_phase_with_delay=val,actual_bound_delay_strength=w))
 if mode in ('ease','final'):
  a=np.array([x['actual_color_phase_with_delay']for x in Dsrc]);step=np.diff(a)
  assert np.min(step)>=-5e-6 and np.max(abs(step))<.13,step
  assert all(r['actual_bound_delay_strength']==0. for r in Dsrc if r['native_untouched_glide']>1e-8)
 # Temporarily gate only the reviewed existing instance. It is still the original template and shade.
 G,K,N=seeded(old);I=N['Instance on Points'];old_sel=linked(I.inputs['Selection']);obj_id=K.attr(ID,'Review only this one real native leaf station',8500,-550,typ='INT')
 z=K.add('FunctionNodeCompare','Do not substitute a stand-in leaf mesh',8700,-550);z.data_type='INT';z.operation='EQUAL'
 act=[p for p in z.inputs if p.enabled];assert len(act)>=2
 K.feed(obj_id,act[0]);act[1].default_value=id
 both=K.add('FunctionNodeBooleanMath','Keep the original visibility as well',8910,-550);both.operation='AND';K.feed(old_sel,both.inputs[0]);K.feed(z.outputs['Result'],both.inputs[1]);K.feed(both.outputs[0],I.inputs['Selection'])
 m.node_group=G
 for name in BANKS:
  if name!=o.name:D.objects[name].hide_render=True
 # Keep existing world/lighting, remove known other moving loose banks from this diagnostic crop.
 for name in ('Original autumn leaves | What Winter Keeps','Original young autumn leaves | Under the Young Wood'):
  D.objects[name].hide_render=True
 lens=D.cameras.new('Native registered leaf | proof only');lens.lens=50.;lens.clip_start=max(.002,donor['diagnostic_dist_m']*.42);lens.clip_end=60.
 camera=D.objects.new('Native registered leaf | proof only',lens);S.collection.objects.link(camera);camera.rotation_mode='QUATERNION';S.camera=camera
 S.render.engine='CYCLES';S.cycles.use_denoising=True;S.cycles.max_bounces=2;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=0
 S.render.threads_mode='FIXED';S.render.threads=2;S.render.use_persistent_data=True
 S.render.resolution_x=340;S.render.resolution_y=300;S.render.resolution_percentage=100;S.render.use_stamp=False;S.cycles.samples=7
 S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
 folder.mkdir(exist_ok=False)
 j0=int(np.argmax(np.diff([x['previous_candidate_old_phase_clock_with_new_delay'] for x in rows])))
 start=max(0,min(len(rows)-6,j0-2))
 selected=range(start,start+6)
 for i in selected:
  x,v=rows[i],Dsrc[i]
  f=x['frame'];at(f);S.camera=camera;camera.location,camera.rotation_quaternion=x['original_camera_track'];bpy.context.view_layer.update()
  file=folder/f'leaf-{f:07.2f}.png';S.render.filepath=str(file.resolve())
  assert 'FINISHED' in bpy.ops.render.render(write_still=True)
  v.update(png=file.name,sha256=sha(file),exact_matched_camera=[list(q)for q in camera.matrix_world]);print('EXACT NATIVE DONOR',mode,donor['original_source_id'],f,v['actual_color_phase_with_delay'],flush=True)
 (folder/'Macro.json').write_text(json.dumps(dict(mode=mode,input_body_sha256=B,native_original_donor=donor['original_source_id'],frames=Dsrc),indent=2)+'\n')
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:];p=Path(a[1])
 if a[0]=='find':
  assert sha(Path(D.filepath))==STAGE1
  o=D.objects[BANK];m=next(m for m in o.modifiers if m.type=='NODES'and m.node_group)
  assert not p.exists()
  q=candidate(o,m,m.node_group);p.write_text(json.dumps(q,indent=2,ensure_ascii=False)+'\n')
  print('MATCHED ORIGINAL DONOR',q['original_source_id'],q['original_prototype'],q['largest_previous_candidate_release_window_quarter_frame_jump'],flush=True)
 else:render(json.loads(p.read_text()),Path(a[2]),a[0])
