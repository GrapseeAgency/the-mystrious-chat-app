"""Read the actual old pedicels before deciding which bends to refine."""
from collections import Counter
from pathlib import Path
import bpy,hashlib,json,numpy as np
D=bpy.data;s=bpy.context.scene
assert s.name.startswith('Musubi •')
def pos(x):
 z=np.empty(len(x)*3,dtype='f');x.foreach_get('co',z)
 return z.reshape(-1,3).astype('d')
def data(x):
 q=x[:12].reshape(3,4,3);cent=q.mean(1);T=np.diff(cent,axis=0);seg=np.linalg.norm(T,axis=1)
 rad=np.linalg.norm(q-cent[:,None,:],axis=2).mean(1)
 return dict(segments_mm=list(seg*1e3),radius_mm=list(rad*1e3),turn_deg=float(np.degrees(np.arccos(np.clip(T[0]@T[1]/max(seg[0]*seg[1],1.e-12),-1,1)))),
     centers=cent.tolist(),before_calyx_centre_mm=float(np.linalg.norm(x[12:17].mean(0)-cent[-1])*1e3))
chosen={};classified=Counter();mesh0=Counter()
plant=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
for o in plant.all_objects:
 if o.type!='MESH' or 'Floret' not in o or not o.parent:continue
 m=o.data
 classified['objects']+=1
 if len(m.vertices)!=157 or len(m.polygons)!=107 or not m.shape_keys:
    classified['another cage']+=1;continue
 if len(o.modifiers)>0:
    classified['another modifier']+=1;continue
 rows=list(m.polygons[:8]); 
 if any(p.material_index!=0 or len(p.vertices)!=4 for p in rows)or {i for p in rows for i in p.vertices}!=set(range(12)):
    classified['different early topology']+=1;continue
 mesh0[m.name]+=1
 k=m.shape_keys
 form=data(pos(m.vertices))
 poses=[dict(pos=data(pos(q.data)),name=q.name)for q in k.key_blocks]
 c=o.animation_data.action.fcurves.find('hide_render') if o.animation_data and o.animation_data.action else None
 chosen[o.name]={'mesh':m.name,'site':o.get('Site'),'index':o.get('Floret'),'pair':o.get('Kasumi pair'),'island':o.get('Island'),
  'root':o.parent.name,'keys':poses,'form':form,'edge_clock':[(float(p.co.x),float(p.co.y))for p in c.keyframe_points]if c else []}
with open(D.filepath,'rb')as r:sha=hashlib.file_digest(r,'sha256').hexdigest()
result={'master_sha256':sha,'layout':dict(classified),'compatible_objects':len(chosen),'compatible_meshes':len(mesh0),'pedicels':chosen}
assert sha=='bbcf1b26f9d49a11f4a0aeac9ba9fb5b95ae613bf4a44c7b26ae806c8f3be0c6'
Path('pedicel-inventory.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
a=np.array([q['form']['turn_deg']for q in chosen.values()])
print('INVENTORY',classified,len(chosen),len(mesh0),dict(zip((0,.1,.5,.9,1),np.quantile(a,[0,.1,.5,.9,1]).tolist())),flush=True)
for t in (25,35,42,50,60):
 print('TURNS',t,len(a[a>=t]),flush=True)
for name,v in chosen.items():
 if v['site']=='arm2.side2.shoot1/n6':print('HERO',name,v['form'],flush=True)
