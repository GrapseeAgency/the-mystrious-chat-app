"""Read original live floret geometry without writing a Blender scene."""
import bpy,json,hashlib
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
D=bpy.data;s=bpy.context.scene
PARENT='9c094f5ba6e1f9d8b442a5d1abc7cd92dd98f13dcd68d16141dd253aebad098d'
with Path(D.filepath).open('rb')as f: assert hashlib.file_digest(f,'sha256').hexdigest()==PARENT
assert s.name.startswith('Fusa •')
tree=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
o=[p for p in tree.all_objects if p.type=='MESH' and 'Floret' in p and p.parent]
c=Counter((len(p.data.vertices),len(p.data.polygons),len(p.data.shape_keys.key_blocks) if p.data.shape_keys else 0,tuple(q.name for q in p.modifiers))for p in o)
for k,v in c.most_common(20):print(k,v,flush=True)
picks=[p for p in o if p.get('Site','')=='arm2.side2.shoot1/n6' and p.get('Floret',-1) in (0,5,16,17,21)][:16]
out={}
for p in picks:
 a=p.data; print(p.name,p.get('Floret'),p.get('Site'),p.parent.name,tuple(t.name for t in a.materials),p.scale[:],flush=True)
 q={'object':p.name,'parent':p.parent.name,'materials':[m.name for m in a.materials],
 'base_verts_mm':[(t.co*1000)[:]for t in a.vertices],'poly':[[t.material_index,*list(t.vertices)]for t in a.polygons],
 'keys':{b.name:[(x.co*1000)[:]for x in b.data]for b in a.shape_keys.key_blocks},'frames':{}}
 for f in (646,668,696,726,1040,1068):
  s.frame_set(f); de=bpy.context.evaluated_depsgraph_get();qq=p.evaluated_get(de)
  q['frames'][f]={'hidden':bool(p.hide_render),'scale':qq.scale[:], 'world':list(map(list,qq.matrix_world)),
   'vertex_mm':[(t.co*1000)[:]for t in qq.data.vertices],'polygons':[[t.material_index,*list(t.vertices)]for t in qq.data.polygons]}
 out[p.name]=q
Path('inventory.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
print('Inventory',len(o),len(picks),len(out))
