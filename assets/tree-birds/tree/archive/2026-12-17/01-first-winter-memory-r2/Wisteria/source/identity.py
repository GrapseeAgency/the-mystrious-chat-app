"""Independent readback of the same IDs, shape positions and curves before and after.
The inherited bud comparison uses their locations and visibility tracks, not their
surfaces. New materials do not enter this geometry/animation identity test."""
import bpy,numpy as np,json,hashlib,math
from pathlib import Path
from collections import Counter,defaultdict
D=bpy.data;S=bpy.context.scene;tag=S.name.split()[0].lower()
assert tag in ('nodo','hibiki','fushi','musubi','fusa','uke','sawa','hirari','yuragi','nokori')
plant=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
hidden=next(c for c in D.collections if c.name.startswith('90  /'))
table={};count=Counter();h={}
def data(items,property,n):
    out=np.empty(n*len(items),'f')
    items.foreach_get(property,out);return out.tobytes()
def put(group,value):
    seen=h.setdefault(group,hashlib.sha256())
    if isinstance(value,bytes):seen.update(value)
    else:seen.update(str(value).encode('utf8'))
    seen.update(b'\0')
def curves(group,o,keys=False):
    if not o.animation_data or not o.animation_data.action:return
    a=o.animation_data.action
    if isinstance(o,bpy.types.Object) and 'Nokori · exact stored original action'in o:
        a=D.actions[o['Nokori · exact stored original action']]
    for c in sorted(a.fcurves,key=lambda k:(k.data_path,k.array_index)):
        if keys and c.data_path not in ('location','hide_render','hide_viewport'):continue
        put(group,c.data_path);put(group,c.array_index);seq=c.keyframe_points
        put(group,data(seq,'co',2));put(group,data(seq,'handle_left',2));put(group,data(seq,'handle_right',2))
        put(group,','.join(pt.interpolation for pt in seq))
        count[group+' curves']+=1;count[group+' keys']+=len(seq)
def mesh(group,m):
    put(group,m.name);put(group,data(m.vertices,'co',3))
    count[group+' basis vertices']+=len(m.vertices)
    loops=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',loops);put(group,loops.tobytes())
    B=m.shape_keys
    if not B:return
    for k in B.key_blocks:
        if tag in ('yuragi','nokori') and k.name=='Yuragi | delayed flex below the collar':continue
        put(group,k.name);put(group,data(k.data,'co',3))
        count[group+' shapes']+=1
    curves(group,B)
for o in sorted(plant.all_objects,key=lambda k:k.name):
    put('identities',o.name);put('identities',o.parent.name if o.parent else '')
    count['garden objects']+=1
    if o.get('Mizue • leaf',None) or o.name.startswith('Axillary bud • '):
        put('nodes',o.name);curves('nodes',o,True);count['nodes']+=1
        continue
    if o.type!='MESH':continue
    k=o.users_collection[0].name[:2]
    label='flowers' if k in ('04','05','11','21') else ('leaves' if 'Leaflets' in o else 'structure')
    put(label,o.name);curves(label,o);mesh(label,o.data)
    count[label]+=1
    static=[]
    for path in ('location','scale','rotation_euler','rotation_quaternion','rotation_axis_angle'):
        if path.startswith('rotation_') and path!={'QUATERNION':'rotation_quaternion','AXIS_ANGLE':'rotation_axis_angle'}.get(o.rotation_mode,'rotation_euler'):continue
        if not o.animation_data or not o.animation_data.action or not o.animation_data.action.fcurves.find(path):
            static.append((path,[round(v,6)for v in getattr(o,path)]))
    put(label,static)
for o in sorted(hidden.all_objects,key=lambda k:k.name):
    put('archive',o.name);count['archive']+=1
    if o.type=='MESH':mesh('archive',o.data)
assert hidden.hide_render and count['archive']==3103 and count['nodes']==101
result={'master_sha256':hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),'counts':dict(count),'hashes':{k:v.hexdigest() for k,v in h.items()},
 'scope':'Names and parent identities; active meshes except 101 previously changed bud surfaces, stored shape coordinates and mesh loop vertex indices, transform curves on mesh objects and morph curves (control points, handles and interpolation). For the 101 nodes, donor names and location and visibility curves only. Also checks names, mesh vertices, shape curves and loop indices in the hidden original 3,103-object collection. The original pod cages remain; new seed objects and template fields are measured separately. The added Yuragi field is excluded so this compares original rigs. Not a universal byte comparison of all datablocks, properties, constraints, colours, shading or optical output.'}
Path(tag+'-identity.json').write_text(json.dumps(result,indent=2));print(tag,result['counts'],flush=True)
