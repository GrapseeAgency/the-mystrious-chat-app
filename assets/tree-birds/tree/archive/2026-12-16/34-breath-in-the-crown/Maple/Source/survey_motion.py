import bpy,sys,json,hashlib
from pathlib import Path
import numpy as np
D=bpy.data;F=Path(D.filepath)
assert hashlib.sha256(F.read_bytes()).hexdigest()=='81a62227d461f258da8fa24b2ef9b841c7944e4bc23a4ba8f18cee4d5fb362dd'
Q=Path(sys.argv[-1]);S=D.scenes['Maple | Between the Lobes']
def fld(s):
 p=getattr(s,'default_value',None)
 if hasattr(p,'name'):return p.name
 if isinstance(p,(int,float,bool,str,type(None))):return p
 try:return list(p)
 except TypeError:return str(p)
def graph(k):
 g=D.node_groups[k]
 return {x.name:dict(type=x.bl_idname,operation=getattr(x,'operation',None),notes=getattr(x,'label',''),inputs={w.identifier:[w.name,fld(w),[(i.from_node.name,i.from_socket.identifier)for i in w.links]]for w in x.inputs if w.enabled},
     outputs={w.identifier:[w.name,[(i.to_node.name,i.to_socket.identifier)for i in w.links]]for w in x.outputs if w.enabled})for x in g.nodes}
def capture(m,key):
 if key=='co':n=3;attr=m.vertices;fld='co'
 else:
  a=m.attributes[key];n=3 if a.data_type in ('FLOAT_VECTOR',)else 1;fld='vector'if n==3 else'value';attr=a.data
 x=np.empty(n*len(attr),'f');attr.foreach_get(fld,x);return x.reshape(-1,3)if n==3 else x
P={};actors={}
for k in ('Maple | A Quieter Fall · Retimed leaf flight 01','Maple | A Quieter Fall · Retimed leaf flight 02','Acer | keep dormant buds only on live axes','Shadow | run of small northern wind'):
 if k in D.node_groups:P[k]=graph(k)
for o in S.objects:
 if o.type!='MESH':continue
 roles=[(m.name,m.node_group.name)for m in o.modifiers if m.type=='NODES'and m.node_group]
 z=[m for m in roles if m[1] in P]
 if not z:continue
 m=o.data
 attrs=[a for a in m.attributes if a.domain=='POINT'and a.data_type in ('FLOAT','FLOAT_VECTOR')and a.name!='position']
 plot={i.name:capture(m,i.name) for i in attrs};plot['co']=capture(m,'co')
 lab=f'cohort-{len(actors)+1:02d}.npz';np.savez_compressed(Q.parent/lab,**plot)
 actors[o.name]=dict(file=lab,rows=len(m.vertices),attrs=sorted(plot),modifiers=roles)
O=D.scenes['Maple | Where the Wing Fell · origin'];M={}
for o in O.objects:
 if o.type!='MESH' or not any(k in o.name.lower()for k in ('leaf','cortex','shoot')):continue
 for g in o.modifiers:
  if g.type!='NODES' or not g.node_group:continue
  k=g.node_group.name
  if 'breeze'in k.lower() or 'clearing'in k.lower()or 'rooted'in k.lower():M[k]=graph(k)
fcur=[]
for o in S.objects:
 if o.type!='EMPTY':continue
 if not any(k in o.name.lower()for k in ('wind','sway','breeze')):continue
 d=o.animation_data
 if d and d.action:
  fcur.append((o.name,[(k.data_path,k.array_index,[(list(p.co),p.interpolation) for p in k.keyframe_points[:100]])for k in d.action.fcurves]))
Q.write_text(json.dumps(dict(actors=actors,live=P,origin_wind=M,empty_wind=fcur),indent=2,ensure_ascii=False))
print('MOTION SURVEY',len(actors),len(P),len(M),len(fcur),flush=True)
