"""One exact existing alternate leaf: attach, abscise at petiole root, and flutter."""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector as V,Quaternion
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).parent))
from continuous_contact_guard import Track,certify
out=Path(sys.argv[sys.argv.index('--')+1]); S=bpy.context.scene
G=bpy.data.collections['01 Woody organs']; L=bpy.data.collections['04 Alternate blades']; F=bpy.data.collections['03 Single flowers']
assert not F.objects
objects={o.name:o for o in (*G.objects,*L.objects)}
def raw(o):
 m=o.data;m.calc_loop_triangles()
 return ([o.matrix_world@p.co for p in m.vertices],
         [tuple(q.vertices) for q in m.loop_triangles])
def bbox(v):
 return [min(q[k] for q in v) for k in range(3)]+[max(q[k] for q in v) for k in range(3)]
def bounds(n):return bbox([objects[n].matrix_world@V(c) for c in objects[n].bound_box])
def clash(a,b,e=2e-6):return all(a[k]<=b[k+3]+e and b[k]<=a[k+3]+e for k in range(3))
def bv(v,t):return BVHTree.FromPolygons(v,t,all_triangles=True)
def facehit(a,b):return bool(bv([V(v) for v in a],[(0,1,2)]).overlap(bv([V(v) for v in b],[(0,1,2)])))
def emit(g):return [Track(tuple(tuple(p[k]) for k in f),tuple(tuple(q[k]) for k in f)) for p,q,faces in g for f in faces]
keys=[i/10 for i in range(11)]
hold=[.057,.194,.381,.578,.861]
allb={k:bounds(k) for k in objects}
candidates=[]
for o in L.objects:
 if 'persistent_id' not in o or 'woody_branch_id' not in o or '.YC' not in o.name:continue
 n=o.name; p=n+'.petiole'
 if p not in objects:continue
 v,f=raw(o); c=sum(v,V())/len(v); uv=world_to_camera_view(S,S.camera,c)
 if .52<uv.y<.77 and (.18<uv.x<.31 or .71<uv.x<.85):
  candidates.append((uv.x,uv.y,n))
candidates.sort(key=lambda r:(-abs(.50-r[0]),r[1],r[2]))
rejected=[]
for ux,uy,n in candidates[:50]:
 sid=n+'.petiole'; own=objects[n]['woody_branch_id']
 LP,LT=raw(objects[n]); PP,PT=raw(objects[sid]); assert len(PP)==15
 A=sum(PP[:5],V())/5
 U=(S.camera.matrix_world.to_3x3()@V((1,0,0))).normalized()*(1 if ux>.5 else -1)
 U.z=0;U.normalize(); H=U.cross(V((0,0,1))).normalized()
 def state(t):
  dur=1.04;sec=t*dur; term=1.47; accel=4.8
  z=-term*(sec-(1-math.exp(-accel*sec))/accel)
  v=U*(.61*sec**1.44)+V((0,0,z))+(U*.21+H*.81)*(.086*math.sin(sec*8.)*sec)
  Q=Quaternion(H,.46*math.sin(sec*8.)*sec)@Quaternion(U,sec*1.53+.22*math.sin(sec*11.))
  return [A+v+Q@(p-A) for p in LP],[A+v+Q@(p-A) for p in PP]
 baked=[state(t) for t in keys]
 region=bbox([q for a,b in baked for q in a+b])
 close={k:raw(objects[k]) for k,b in allb.items() if k not in (n,sid) and clash(b,region)}
 assert own in close
 C={k:(p,f,bv(p,f)) for k,(p,f) in close.items()}
 ok=True
 for k,t in enumerate(keys):
  for j,faces in enumerate((LT,PT)):
   B=bv(baked[k][j],faces); bounds=bbox(baked[k][j])
   for x,(p,f,T) in C.items():
    if not clash(bounds,allb[x]):continue
    hits=B.overlap(T)
    # Wood connection initially shared solely by first sleeve ring topology.
    if j==1 and x==own and t<=.1 and all(min(faces[a])<5 for a,b in hits):continue
    if hits:ok=False;break
   if not ok:break
  if not ok:break
 if not ok:rejected.append([n,'authored pose overlap']);continue
 total=0; broad=0;bad=None
 for k in range(10):
  for j,faces in enumerate((LT,PT)):
   prev,nxt=baked[k][j],baked[k+1][j]
   data=emit([(prev,nxt,faces)])
   region=bbox(prev+nxt)
   for x,(p,f,T) in C.items():
    if not clash(region,allb[x]):continue
    st=emit([(p,p,f)])
    for i,a in enumerate(data):
     # Only the previously declared root ring can touch the old owner during
     # release; distal stem and lamina still have full independent checks.
     if j==1 and x==own and k==0 and min(faces[i])<5:continue
     for r,b in enumerate(st):
      if not clash(a.bounds(0,1),b.bounds(0,1)):broad+=1;continue
      total+=1;c=certify(a,b,facehit,max_depth=14,max_nodes=768)
      if not c['clear']:bad=[k,j,x,i,r,c];break
     if bad:break
    if bad:break
   if bad:break
  if bad:break
 if bad:rejected.append([n,'swept candidate rejected',bad]);continue
 for j,keyname in enumerate((n,sid)):
  o=objects[keyname];inv=o.matrix_world.inverted();basis=o.shape_key_add(name='Attached leaf before real release',from_mix=False)
  for k in range(1,11):
   block=o.shape_key_add(name=f'Autumn abscission {k:02d}',from_mix=False)
   for v,p in zip(block.data,baked[k][j]):v.co=inv@p
   for m in range(11):
    block.value=float(k==m);block.keyframe_insert(data_path='value',frame=1+10*m)
  for f in o.data.shape_keys.animation_data.action.fcurves:
   for kp in f.keyframe_points:kp.interpolation='LINEAR'
   # End values remain fixed; no extrapolation back onto the branch.
 actual=[]
 for t in hold:
  fr=1+100*t;i=math.floor(fr);S.frame_set(i,subframe=fr-i);g=bpy.context.evaluated_depsgraph_get()
  k=min(int(t*10),9);u=t*10-k;err=0.
  for j,keyname in enumerate((n,sid)):
   obj=objects[keyname].evaluated_get(g);m=obj.to_mesh()
   err=max(err,max((obj.matrix_world@v.co-a.lerp(b,u)).length for v,a,b in zip(m.vertices,baked[k][j],baked[k+1][j])))
   obj.to_mesh_clear()
  assert err<1e-6,err
  actual.append(err)
 S.frame_set(1)
 bpy.ops.wm.save_as_mainfile(filepath=str(out.with_suffix('.blend')),compress=True)
 out.with_suffix('.json').write_text(json.dumps({'accepted':True,'leaf':n,'original_owner':own,'narrow_tests':total,'broadphase_separations':broad,'actual_blender_subframe_errors_m':actual,'checked_holdouts':hold,'owner_join_exception':'proximal sleeve geometry only on initial release interval','source_body_passive_model':'Own real petiole root initially anchored, damped fall with separate flicker/flutter, stage duration 1.04 synthetic seconds, key mesh positions and piecewise linear trajectory explicitly defined','scope':'One leaf and petiole at release among fixed actual neighbors; no whole-tree wind, ground landing, or locale calibration.'},indent=2));sys.exit(0)
out.with_suffix('.json').write_text(json.dumps({'accepted':False,'rejected':rejected,'scope':'No verified autumn release accepted'},indent=2))
