"""Exact native Kihada dry attached leaf audit, no saved model changes."""
import bpy,hashlib,json,numpy as np,math
from pathlib import Path
from collections import Counter,defaultdict
D=bpy.data;S=bpy.context.scene
PARENT='b398e3be430971c104c5e55cbea096f66394eeacae4acd81150c0d76491e67ca'
FIELD='Mizue · blade'
with open(D.filepath,'rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==PARENT
P=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
def action(o):
 a=o.animation_data
 return a.action if a and a.action else None
def fc(o,k,i=0,original=False):
 a=D.actions[o['Ochiba exact stored original action']] if original and 'Ochiba exact stored original action'in o else action(o)
 return a.fcurves.find(k,index=i)if a else None
def q(o,k,i=0):
 z=fc(o,k,i,True);return [[float(k.co.x),float(k.co.y),k.interpolation]for k in z.keyframe_points]if z else []
def phase(n):
 if 75<n<158:return 'young'
 if 542<n<628:return 'trained'
 if 850<n<986:return 'mature'
 return 'other'
def clock(o):
 loc=[q(o,'location',j)for j in range(3)]
 col=[q(o,'color',j)for j in range(3)]
 scale=q(o,'scale');h=q(o,'hide_render');props={k:o[k]for k in o.keys()if isinstance(o[k],(str,int,float,bool))}
 if not all(loc)or not h or not scale:return None
 g=fc(o,'hide_render');S={}
 for a,b,_ in h:
  kind=phase(a)
  if b<.5 or kind=='other' or g.evaluate(a-.08)>.5:continue
  pre=[k[0] for k in loc[2] if a-90<k[0]<=a]
  S[kind]=dict(last_old_hide=a,points=pre)
 return dict(loc=loc,color=col,scale=scale,hide=h,windows=S,props=props,
   support=o.parent.name if o.parent else None, modifiers=[[m.name,m.type]for m in o.modifiers])
X={};fields=[];mod=Counter();shape=Counter()
for o in sorted(P.all_objects,key=lambda l:l.name):
 if 'Leaflets'not in o or o.type!='MESH':continue
 a=clock(o)
 if a:
  a['data']=o.data.name;a['n']=len(o.data.vertices);k=o.data.shape_keys
  a['shapes']=[x.name for x in k.key_blocks]if k else[]
  a['attribute']=FIELD in o.data.attributes
  a['material']=[m.name for m in o.data.materials]
  a['slots']=[int(o.data.polygons[0].material_index),len(o.data.materials)]
  a['kinds']=list(a['windows'])
  X[o.name]=a
  if k:
   for x in k.key_blocks:shape[x.name]+=1
  mod.update([m.name for m in o.modifiers])
  if not a['attribute'] or len(fields)>7 or (fields and len(fields)<5 and 'Ibuki attachment intervals'in o):continue
  d=o.data.attributes[FIELD].data
  v=np.empty(len(d)*3,'f');d.foreach_get('vector',v);v=v.reshape(-1,3)
  mesh=np.empty(len(d)*3,'f');o.data.vertices.foreach_get('co',mesh);mesh=mesh.reshape(-1,3)
  l=int(o['Leaflets']);off=len(d)-61*l
  fields.append(dict(name=o.name,extremes=[v.min(0).tolist(),v.max(0).tolist()],n=int(l),offset=off,field=v.tolist(),raw_coords=mesh.tolist()))
o=dict(sha=PARENT,source=[S.frame_start,S.frame_end],clocks=X,counts=dict(shapes=shape,mod=mod),tissue_fields=fields)
Path('tmp/leaf-timing-survey.json').write_text(json.dumps(o,ensure_ascii=False,separators=(',',':'))+'\n')
print('Kihada mechanical survey',len(X),len(fields),shape,mod,flush=True)
