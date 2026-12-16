"""Reopen the exact optical continuation and audit the new native camera rays."""
import bpy,sys,json,numpy as np,hashlib,math
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector,Matrix,Quaternion
D=bpy.data;W=bpy.context.window
old,source,out=map(Path,sys.argv[sys.argv.index('--')+1:]);new=Path(D.filepath)
H=lambda b:hashlib.sha256(b).hexdigest()
NS='Maple | In the Same Clearing · '
Sname='Maple | Between the Lobes';Oname='Maple | Where the Wing Fell · origin';Tname='Maple | One continuous life'
R=json.loads(D.texts[NS+'Native portrait ledger'].as_string());A=json.loads(source.read_text())
assert H(old.read_bytes())==R['parent_sha256']==A['parent_sha256']
assert H(source.read_bytes())==R['source_survey_sha256']and A.get('schema')==2
assert not bpy.utils.blend_paths(absolute=False,packed=False)
assert len(D.scenes)==3
for fname in ('clearing.py','optics.py','meadow.py','first_green_utils.py'):
 assert D.texts[NS+fname].as_string().rstrip()==(Path(__file__).parent/fname).read_text().rstrip()
g0=D.collections[R['new_meadow']['collection']]
assert len(g0.objects)==2
L=R['new_meadow']['layers'];newcam=R['new_cameras']
outdata=dict(output_sha256=H(new.read_bytes()),parent_sha256=R['parent_sha256'],scenes={},locked_pose_count=0)
M=[['origin',Oname,'Whole origin portrait'],['main',Sname,'Whole maple portrait']]
def world(x):
 C=np.array(x.matrix_world)
 return C
def view(s,c,P):
 Q=np.asarray(P);G=world(c);I=np.linalg.inv(G);V=Q@I[:3,:3].T+I[:3,3]
 B=np.array([tuple(x)for x in c.data.view_frame(scene=s)])[:,:2]
 m,M=B.min(0),B.max(0);P=(V[:,:2]-m)/(M-m)
 exact=np.asarray(world_to_camera_view(s,c,Vector(Q[0])))[:2]
 assert np.max(np.abs(exact-P[0]))<1.e-5
 return P
def curve(o,key,t,n):
 fallback=getattr(o,key);action=o.animation_data.action
 return [float(q.evaluate(t))if(q:=action.fcurves.find(key,index=i))else float(fallback[i])for i in range(n)]
def lens(o,t):
 a=o.data.animation_data.action
 return float(a.fcurves.find('ortho_scale').evaluate(t))
def analytic(o,t):
 return np.array(Matrix.LocRotScale(Vector(curve(o,'location',t,3)),Quaternion(curve(o,'rotation_quaternion',t,4)),Vector((1.,1.,1.))))
def direct(m,l,q):
 z=np.linalg.inv(m);v=np.asarray(q)@z[:3,:3].T+z[:3,3]
 return v[:,:2]/np.array((l,l*844./390.))+.5
# Optics are independent of the photographed mesh. Copy the actual
# native cameras and their existing actions to a transient camera-only
# scene: the raw editable is not saved or changed. A full .frame_set()
# on either original scene can evaluate many unrelated geometry graphs.
probe=D.scenes.new('Camera data only • transient exact audit')
probe.render.resolution_x=390;probe.render.resolution_y=844;probe.render.resolution_percentage=100
W.scene=probe
h0={}
for label,name,prior_layer in M:
 s=D.scenes[name]
 c=D.objects[newcam[label]]
 prior=D.objects[A['scenes'][label]['old_camera']]
 assert c.type==prior.type=='CAMERA'and c.data.type==prior.data.type=='ORTHO'
 assert not s.view_layers[L[name]].use
 root=s.view_layers[L[name]].layer_collection
 oldroot=s.view_layers[prior_layer].layer_collection
 for a in root.children:
  if a.collection==g0:assert not a.exclude
  elif a.name.startswith('Still Under the Sky | ')and a.name.endswith('floor extension'):assert a.exclude
  else:assert a.exclude==oldroot.children[a.name].exclude
 assert all(v.layer_collection.children[g0.name].exclude for v in s.view_layers if v.name!=L[name])
 def isolated(a):
  assert a.parent is None and not len(a.constraints) and not len(a.animation_data.drivers)
  b=a.copy();b.data=a.data.copy()
  probe.collection.objects.link(b)
  assert b.animation_data.action==a.animation_data.action and b.data.animation_data.action==a.data.animation_data.action
  return b
 clone,past=isolated(c),isolated(prior)
 info={}
 for a,q in A['scenes'][label]['samples'].items():
  t=int(a);m0,m1=analytic(c,t),analytic(prior,t)
  c0,c1=lens(c,t),lens(prior,t)
  u=direct(m0,c0,q['wood']);w=direct(m0,c0,q['all']);v=direct(m1,c1,q['wood'])
  if t in (1,66,104,168,186,610,760,1801,2972,3004,3026,3098):
   # Cross-check the analytic projection against actual evaluated Blender camera rays.
   probe.frame_set(t);G=bpy.context.evaluated_depsgraph_get();o=clone.evaluated_get(G);p=past.evaluated_get(G)
   assert np.max(np.abs(u-view(probe,o,q['wood'])))<1.e-5
   assert np.max(np.abs(v-view(probe,p,q['wood'])))<1.e-5
  report=dict(new_orthographic_scale=c0,original_orthographic_scale=c1,
      original_wood_xy_bounds=v.min(0).tolist()+v.max(0).tolist(),
      new_wood_xy_bounds=u.min(0).tolist()+u.max(0).tolist(),new_canopy_xy_bounds=w.min(0).tolist()+w.max(0).tolist(),
      original_wood_height=float(np.ptp(v[:,1])),new_wood_height=float(np.ptp(u[:,1])),leaf_instance_bounds_surveyed=q['foliage_boxes'])
  # All original structural wood stays visible; tiny wings/drop farther
  # from the crown are not rigidly held inside a portrait.
  assert np.all(u>=.024)and np.all(u<=.976),(label,t,u.min(0).tolist(),u.max(0).tolist())
  if label=='main':assert np.all(w>=.023)and np.all(w<=.977),(label,t,w.min(0).tolist(),w.max(0).tolist())
  info[t]=report
  if t==(168 if label=='origin'else 1):
   h0[label]=(m0,c0,c.data.clip_start)
  if label=='main'and t>=R['mature_camera_locks_at']:
   if 'late' not in h0:h0['late']=(m0,c0)
   assert np.max(np.abs(h0['late'][0]-m0))<1.e-7 and h0['late'][1]==c0
  if t in (1,610,760,1801,2972,3004,3098):
   print('CLEARING FRAME FIT',label,t,round(report['original_wood_height'],4),round(report['new_wood_height'],4),flush=True)
 outdata['scenes'][label]=info
 D.objects.remove(clone,do_unlink=True);D.objects.remove(past,do_unlink=True)
 # Inspect every held optical frame without repeatedly evaluating the
 # expensive late tree; the native world matrix checks above are independent.
 if label=='main':
  for target in (c,c.data):
   for f in target.animation_data.action.fcurves:
    ref=f.evaluate(R['mature_camera_locks_at'])
    assert all(abs(f.evaluate(t)-ref)<1.e-7 for t in range(R['mature_camera_locks_at'],3121))
  outdata['locked_pose_count']=3121-R['mature_camera_locks_at']
assert np.max(np.abs(h0['origin'][0]-h0['main'][0]))<1.e-8 and h0['origin'][1:]==h0['main'][1:]
outdata['native_handoff_exact']=True

out.write_text(json.dumps(outdata,ensure_ascii=False,indent=2))
print('CLEARING NATIVE OPTICS CHECKED',len(outdata['scenes']['origin']),len(outdata['scenes']['main']),outdata['locked_pose_count'],flush=True)
