"""Seat the young terminal sheath at the tissue-bearing end of the growing
leader. Correct the sub-pixel cap seen head-on in the first close study."""
import bpy,sys,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Matrix,Vector,Quaternion
from mathutils.bvhtree import BVHTree
d=Path(sys.argv[sys.argv.index('--')+1]).resolve()
book=json.loads((d/'first-wood.json').read_text())
dst=d/'Magnolia-First-Wood.blend'
assert not dst.exists()
result={'method':'Retain the original wood and replace no geometry. The terminal bud sits farther down over the taper of the youngest shoot. The authored tissue diameter and timing are visual targets. The position, scale and orientation of one bud per pose return to the existing path after the soft growth front has reached the old leader tip.'}
def verts(m):
 v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v)
 return v.reshape(-1,3).astype(float)
def move(v,m):
 q=np.asarray(m)
 return v@q[:3,:3].T+q[:3,3]
def hair(s):
 code=s.name[:2]
 head=s.objects[book[code]['wood'][0]];tip=s.objects[book[code]['dormant_sheaths_and_tips'][6]['name']]
 assert not head.parent and not tip.parent
 e=np.empty(len(head.data.edges)*2,'i');head.data.edges.foreach_get('vertices',e)
 edges=e.reshape(-1,2)
 hv=head.data.shape_keys.key_blocks
 p=[[int(x)for x in f.vertices]for f in head.data.polygons]
 b=[[int(x)for x in f.vertices]for f in tip.data.polygons]
 bv=verts(tip.data)
 curves=tip.animation_data.action.fcurves
 channels={a.data_path:[]for a in curves}
 for a in curves:channels[a.data_path].append(a)
 for k,v in list(channels.items()):channels[k]=sorted(v,key=lambda a:a.array_index)
 def read(name,f):return [v.evaluate(f)for v in channels[name]]
 def update(name,f,data):
  for key,a in zip(data,channels[name]):
   kp=next(k for k in a.keyframe_points if k.co.x==f)
   assert kp.interpolation=='LINEAR';kp.co.y=key
 def section(W,height):
  idx=edges[(W[edges[:,0],2]<=height)!=(W[edges[:,1],2]<=height)]
  a=W[idx[:,0]];c=W[idx[:,1]];x=a+(c-a)*((height-a[:,2])/(c[:,2]-a[:,2]))[:,None]
  return (x.min(0)+x.max(0))*.5
 # Use absolute shape keys at even ticks and their actual linear
 # interpolation on odd ticks. Read the unmodified motion before edits.
 def frame_body(f):
  a=f-f%2
  v=np.empty(len(head.data.vertices)*3,'f')
  hv['Day %04d'%a].data.foreach_get('co',v)
  if f%2:
   w=np.empty_like(v);hv['Day %04d'%(a+2)].data.foreach_get('co',w)
   v=(v+w)*.5
  return move(v.reshape(-1,3),head.matrix_basis)
 def state(f):
  return Vector(read('location',f)),Quaternion(read('rotation_quaternion',f)),Vector(read('scale',f))
 original={f:state(f)for f in range(962,1057)}
 records=[]
 for f in range(962,1057):
  body=frame_body(f)
  support=BVHTree.FromPolygons(body,p)
  L,R,S=original[f]
  def hits(l,r,scl):
   m=Matrix.LocRotScale(l,r,scl)
   return len(support.overlap(BVHTree.FromPolygons(move(bv,m),b)))
  old=hits(L,R,S);target,rot,scale=L,R,S;touch=old
  if f<1020:
   v=max(0.,min(1.,(f-1008)/18.))
   blend=1.-v*v*(3-2*v)
   levels=[(.0034,blend),(.0038,blend),(.0042,blend),(.0046,blend),(.005,blend)]
  elif f<1056:
   v=max(0.,min(1.,(f-1020)/35.));blend=1.-v*v*(3-2*v)
   levels=[] if old and blend<.07 else [(.0001+.0018*blend,1.),(.0001+.0024*blend,1.)]
  else:levels=[]
  if f<1056 and (levels or not old):
   levels+=[(k,1.)for k in (.00045,.0011,.00175,.0023,.0032,.0045,.005)]
   for depth,mix in levels:
    base=Vector(section(body,body[:,2].max()-depth))
    target=L.lerp(base,mix)
    axis=(L-base).normalized()
    dR=(R@Vector((0,0,1))).rotation_difference(axis)
    rot=R.slerp(dR@R,mix*.9*(1. if f<1020 else blend))
    scale=S*(1+.38*blend)
    touch=hits(target,rot,scale)
    if touch:break
   if not touch and old:target,rot,scale=L,R,S;touch=old
  if f<1056:
   for path,data in [('location',target),('rotation_quaternion',rot),('scale',scale)]:
    for key,a in zip(data,channels[path]):
     kp=a.keyframe_points.insert(f,key,options={'FAST'})
     kp.interpolation='LINEAR'
  records.append(dict(frame=f,old_intersections=old,new_intersections=touch,travel_mm=(target-L).length*1000))
 for a in curves:a.update()
 print('Cap',code,len(records),'missing',[(x['frame'],x['new_intersections'])for x in records if not x['new_intersections']],flush=True)
 return records
for s in bpy.data.scenes:
 if s.name.startswith(('01','04')):
  result[s.name[:2]]=hair(s)
(d/'terminal.json').write_text(json.dumps(result,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
