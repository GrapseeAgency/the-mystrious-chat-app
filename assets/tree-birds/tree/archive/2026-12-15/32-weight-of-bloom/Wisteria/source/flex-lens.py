"""A transient fixed observation angle, selected from the original native flowers."""
import bpy,json,sys,os,numpy as np, math
from pathlib import Path
from mathutils import Vector
D=bpy.data;s=bpy.context.scene
assert s.name.startswith('Hirari •')
P=json.loads(Path(os.environ['PLAN']).read_text())
case=P['proof']
a=D.objects[case['axis']]
keys=sorted((D.objects[n]for n in P['chosen'][a.name]['flowers']),key=lambda q:q['Floret'])
keep={a,*keys}
for q in list(keep):
 o=q.parent
 while o:keep.add(o);o=o.parent
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
center=[];radii=[];Z=[]
from math import ceil
for f in case['frames']:
 s.frame_set(f);g=bpy.context.evaluated_depsgraph_get();A=a.evaluated_get(g)
 M=A.matrix_world
 arr=[p.co.copy() for p in A.data.vertices]
 assert len(arr)==65
 term=[M@(sum(arr[i:i+5],Vector())/5.)for i in range(0,65,5)]
 center.extend(term[3:]);radii.append((term[3]-term[-1]).length)
 for k in keys:
  e=k.evaluated_get(g)
  if not e.hide_render and .32<=k['Floret']/(len(keys)-1)<=.9:
   center.append(e.matrix_world.translation)
 Z.append(M.to_quaternion()@Vector((0,1,0)))
vec=sum(Z,Vector()).normalized()
if vec.dot(Vector((-.35,-1,.2)))<0:vec=-vec
vec=(vec+Vector((0,0,.09))).normalized()
rot=(-vec).to_track_quat('-Z','Y')
C=np.asarray([rot.inverted()@k for k in center])
mid=(C.min(0)+C.max(0))*.5
centre=rot@Vector(mid)
zoom=max(np.ptp(C[:,1])+.12,(np.ptp(C[:,0])+.15)*1.18,.26)
dist=.86;eye=centre+vec*dist
path=dict(case=case,lens=dict(position=tuple(eye),quaternion=tuple(rot),ortho_vertical=zoom),width=622,height=740,
          scope='The same static optical cut in the two Blender native editables. Not the original app profile.')
Path(os.environ['LENS']).write_text(json.dumps(path,ensure_ascii=False,indent=2)+'\n')
print('FIXED AXIS OPTICS',a.name,case['frames'],zoom,flush=True)
