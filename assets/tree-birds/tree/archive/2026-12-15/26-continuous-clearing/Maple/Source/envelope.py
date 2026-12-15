import bpy,numpy as n,json,sys,hashlib
from pathlib import Path
from mathutils import Vector
p=Path(bpy.data.filepath)
assert hashlib.sha256(p.read_bytes()).hexdigest()=='2ed22554dabf4c01eb6197d76d16bd06fd7d6460009a8102aa518cd44d4e438f'
S=bpy.context.scene;D=bpy.data;w=bpy.context.window
O=next(s for s in D.scenes if s.get('origin_parent_sha256'))
j={'scenery':{},'poses':{},'origin':{},'cameras':{},'names':{}}
def vec(a):return [float(k)for k in a]
def box(o):
 a=n.array([vec(o.matrix_world@Vector(v)) for v in o.bound_box])
 return [a.min(0).tolist(),a.max(0).tolist()]
S.frame_set(1)
F=S.camera
for k in S.objects:
 if k.type=='CAMERA':j['cameras'][k.name]=dict(ortho=k.data.ortho_scale,lens=k.data.lens,world=[vec(x) for x in k.matrix_world])
for o in sorted(O.objects,key=lambda x:x.name):
 if 'Scenery reference' in o.name:
  j['scenery'][o.name]=dict(box=box(o),faces=len(o.data.polygons),verts=len(o.data.vertices),modifiers=[(x.name,x.type)for x in o.modifiers],render=not o.hide_render)
for s,samples,out in [(S,[1,89,262,480,760,1018,1260,1510,1801,2060,2300,2540,2690,2824,2846,2940,2972,3004,3026,3064,3098,3120],'poses'),(O,[1,28,51,66,89,102,122,142,160,168],'origin')]:
 w.scene=s
 for t in samples:
  s.frame_set(t)
  g=bpy.context.evaluated_depsgraph_get(); counts={};buff=[];wood=[]
  for ins in g.object_instances:
   o=ins.object
   if o.type!='MESH':continue
   name=o.name
   cond=(name.startswith('Wood ') or (name.startswith('Leaf ·') and ins.is_instance) or (t>=2760 and name.startswith(('Windborne |','Calyx ','Calyx·'))) or (t>=2851 and name=='After the Rain | Sixth-year internodes') or (t>=3020 and name=='Under Silver Wood | Return across the exposed stem')) if s==S else (name.startswith('Where the Wing Fell |') and any(k in name for k in ('Inherited shaft','True leaf','Triangular first leaf','Seed leaf','One wing')))
   if not cond or o.hide_render or o.hide_viewport:continue
   P=n.array(o.bound_box)
   if len(P)!=8 or (P==-1).all(): continue
   M=n.array(ins.matrix_world)
   x=P@M[:3,:3].T+M[:3,3]
   buff.append(x)
   if name.startswith('Wood ') or 'Inherited shaft' in name:wood.append(x)
   key=name.split(' · ')[0]if name.startswith(('Leaf ·',))else name.split(' | ')[0]if ' | 'in name else name.split(' ')[0]
   counts[key]=counts.get(key,0)+1
  P=n.concatenate(buff)
  low=P.min(0); high=P.max(0)
  # Store a compact conservative set of profile constraints, not signed geometry.
  g0=n.linspace(0.,6.283185307179586,32,endpoint=False)
  direction=n.array([(n.cos(a),n.sin(a),z)for z in (-1.,-.65,-.25,0.,.25,.65,1.)for a in g0])
  supports=[]
  for cols in n.array_split(direction,8):
   supports.extend(P[(P@cols.T).argmax(0)])
  E=n.unique(n.array(supports),axis=0)
  if wood:
   W=n.concatenate(wood)
   centre=W[W[:,2].argmin(),:]
  else:centre=n.array([0.,0.,0.])
  j[out][t]=dict(lo=low.tolist(),hi=high.tolist(),n=len(buff),counts=counts,points=E.tolist(),lowest=centre.tolist())
  print('FRAME',s.name,t,len(buff),counts,n.round(low,3),n.round(high,3),flush=True)
Path(sys.argv[-1]).write_text(json.dumps(j,ensure_ascii=False,indent=1))
