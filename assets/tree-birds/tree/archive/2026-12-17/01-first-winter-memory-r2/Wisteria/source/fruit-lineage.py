"""Read the separate fruit/seed/old-stalk objects and animation, not just their count."""
import bpy,hashlib,json
import numpy as np
from pathlib import Path
from collections import Counter
s=bpy.context.scene;D=bpy.data
assert s.name.startswith(('Nokori R2 •','Sawa •','Uke •','Fusa •','Musubi •','Fushi •','Nodo •'))
dig=hashlib.sha256()
def put(x):
    dig.update(x if isinstance(x,bytes)else repr(x).encode('utf-8'))
    dig.update(b'\0')
def get(a,field,n,typ='f'):
    buf=np.empty(len(a)*n,dtype=typ)
    a.foreach_get(field,buf);put(buf.tobytes())
def action(ob):
    if ob is None or ob.animation_data is None or not ob.animation_data.action:
        put(0);return
    a=ob.animation_data.action
    for f in sorted(a.fcurves,key=lambda r:(r.data_path,r.array_index)):
        put((f.data_path,f.array_index))
        for k in ('co','handle_left','handle_right'):get(f.keyframe_points,k,2)
        put(tuple(p.interpolation for p in f.keyframe_points))
r=Counter()
kinds=[('Grain · floral axis','live pods'),('Grain · mother','seed kernels'),('Grain · husk','spent husks'),('Nodo · fruit','fruit stalk marks')]
for o in sorted(s.objects,key=lambda a:a.name):
    q=next((v for k,v in kinds if k in o),None)
    if q is None:continue
    put((q,o.name,o.type,o.parent.name if o.parent else None,o.data.name))
    put((tuple(o.matrix_parent_inverse[i][j]for i in range(4)for j in range(4)),o.rotation_mode,o.hide_render,o.hide_viewport))
    for v in ('location','rotation_euler','rotation_quaternion','scale'):put(tuple(getattr(o,v)))
    for c in o.constraints:put((c.name,c.type,c.target.name if hasattr(c,'target') and c.target else None,c.influence))
    for m in o.modifiers:
        fields=[]
        for k,v in sorted(m.items()):
            if isinstance(v,bpy.types.ID):val=v.name
            elif hasattr(v,'to_list'):val=v.to_list()
            elif isinstance(v,(str,int,float,bool)):val=v
            else:val=str(type(v))
            fields.append((k,val))
        put((m.name,m.type,m.show_viewport,m.show_render,tuple(fields)))
    action(o);m=o.data
    get(m.vertices,'co',3);get(m.loops,'vertex_index',1,'i');get(m.polygons,'material_index',1,'i')
    put(tuple(a.name if a else None for a in m.materials))
    if m.shape_keys:
        action(m.shape_keys)
        for k in m.shape_keys.key_blocks:put(k.name);get(k.data,'co',3)
    r[q]+=1
assert r=={'live pods':68,'seed kernels':204,'spent husks':68,'fruit stalk marks':68}
with open(D.filepath,'rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
q=dict(master_sha256=sha,digest=dig.hexdigest(),count=dict(r),evaluation_frame=s.frame_current,
       scope='Fruit/seed/rest old mark objects, their stored basis and shape positions, original animation curves, parent pivots and constraint switches, named materials and editable modifier inputs. Not a surface collision or runtime check.')
name=s.name.split()[0].lower()+'-fruit-lineage.json'
Path(name).write_text(json.dumps(q,indent=2)+'\n')
print('FRUIT LINEAGE',q,flush=True)
