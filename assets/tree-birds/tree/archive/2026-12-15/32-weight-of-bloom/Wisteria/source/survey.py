"""Survey the exact Hirari raceme and bloom hierarchy without saving."""
import bpy,hashlib,json, numpy as np
from collections import Counter,defaultdict
from pathlib import Path
D=bpy.data;s=bpy.context.scene
with open(D.filepath,'rb')as f:h=hashlib.file_digest(f,'sha256').hexdigest()
assert h=='a94a496bdeb3d2d581d29af6227dbee796468617743ba5918da25d86a6554b9b' and s.name.startswith('Hirari •')
vine=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
rows={}
cams=[(c.name,list(c.keys())) for c in s.objects if c.type=='CAMERA']
print('COLLECTIONS',[(c.name,len(c.all_objects)) for c in vine.children],flush=True)
settings=('rotation_mode','hide_render','hide_viewport','location','rotation_euler','scale','matrix_parent_inverse')
settings=('rotation_mode','hide_render','hide_viewport','location','rotation_euler','scale')
def action(o):
 if not o or not o.animation_data:return {}
 a=o.animation_data.action
 return {'name':a.name if a else None,'curves':[[f.data_path,f.array_index,len(f.keyframe_points),[float(k.co.x) for k in f.keyframe_points[:3]], [float(k.co.y)for k in f.keyframe_points[:3]]]for f in a.fcurves] if a else [],'drivers':[(f.data_path,f.array_index,f.driver.expression)for f in o.animation_data.drivers]}
def spec(o):
 return {'name':o.name,'kind':o.type,'parent':o.parent.name if o.parent else None,'custom':{k:repr(o[k])[:500]for k in o.keys()},'action':action(o),'mode':o.rotation_mode,'location':list(o.location),'parent_inverse':list(np.array(o.matrix_parent_inverse).reshape(-1)),'matrix_local':list(np.array(o.matrix_local).reshape(-1)),'constraints':[(c.name,c.type)for c in o.constraints]}
for o in vine.all_objects:
 if o.type!='MESH' or '__raceme__' not in o.name or 'Site' not in o:continue
 dom=[q for q in o.children if 'Floret' in q]
 if not dom:continue
 key=o.data.shape_keys
 rows[o.name]={'axis':spec(o),'own_mesh':o.data.name,'v':len(o.data.vertices),'mods':[(m.name,m.type)for m in o.modifiers],'shape_keys':[k.name for k in key.key_blocks] if key else None,'shape_action':action(key),'host':spec(o.parent)if o.parent else None,'floret_collection':[spec(q) for q in dom],'other_children':[q.name for q in o.children if 'Floret' not in q]}
Path('swing/tmp/survey.json').write_text(json.dumps({'parent_sha256':h,'rows':rows,'cams':cams},ensure_ascii=False,indent=1)+'\n')
print('NATIVE RACEMES',len(rows),'FLORAL',sum(len(q['floret_collection'])for q in rows.values()),flush=True)
for w in ('arm2.side2.shoot1__n6','arm0__n4','arm5.side2','shoot'):
 z=next((q for n,q in rows.items() if w in n),None)
 if not z:continue
 print('AXIS',z['axis']['name'],z['host']['name'],z['axis']['action'],z['shape_action'],z['shape_keys'],z['mods'],len(z['floret_collection']),z['other_children'],flush=True)
 for p in z['floret_collection'][:2]:print('FLOWER',p['name'],p['action'],p['custom'],flush=True)
print('CAM',[(n,p)for n,p in cams if n.startswith(('20','21','25','67','83','84'))],flush=True)
