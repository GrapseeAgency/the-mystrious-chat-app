"""Record the signed birth and fit of original first palmate leaves, no edit."""
import bpy,json,sys,hashlib
from pathlib import Path
D=bpy.data;W=bpy.context.window;s=D.scenes['Maple | Where the Wing Fell · origin'];W.scene=s;W.view_layer=s.view_layers['Above the soil']
P=Path(sys.argv[-1])
def vals(q):
    return float(q) if isinstance(q,float)else q if isinstance(q,(int,str,bool))else list(q)if hasattr(q,'__iter__')else str(type(q))
def fcurves(o):
    A=o.animation_data.action if o.animation_data else None
    return [dict(path=f.data_path,index=f.array_index,keys=[(float(k.co.x),float(k.co.y))for k in f.keyframe_points])for f in A.fcurves]if A else []
O=sorted([o for o in s.objects if o.name.startswith('Where the Wing Fell | True leaf ')],key=lambda o:o.name)
assert len(O)==10
rows={}
for o in O:
    row=dict(name=o.name,properties={k:vals(o[k])for k in o.keys()},curves=fcurves(o),mats=[m.name for m in o.data.materials],attrs=[(a.name,a.data_type,a.domain)for a in o.data.attributes])
    m=next((m for m in o.data.materials if 'Lamina | two surfaces' in m.name),None)
    assert m and m.use_nodes
    g=m.node_tree
    row['mat']=dict(name=m.name,action=fcurves(g),age=dict(type=g.nodes['fg_after_break'].attribute_type,key=g.nodes['fg_after_break'].attribute_name,
        targets=[(t.to_node.name,t.to_socket.identifier)for t in g.nodes['fg_after_break'].outputs['Fac'].links]))
    rows[o.name]=row
for f in (84,91,100,106,110,116,118,122,132,139,146,152,154,158,163,167):
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();current=[]
    for o in O:
        x=o.evaluated_get(dg)
        if x.hide_render:continue
        u=x.matrix_world
        current.append(dict(obj=o.name,size=list(x.scale),world=[list(v)for v in u],look=list(u.translation+u.col[1].xyz*.42),norm=list(u.col[2].xyz.normalized())))
    for r in current:rows[r['obj']].setdefault('frames',{})[str(f)]=r
a=[o for o in s.objects if o.type=='CAMERA']
cams=[dict(name=o.name,lens=o.data.lens,scale=o.data.ortho_scale,world=[list(x)for x in o.matrix_world])for o in a]
P.write_text(json.dumps(dict(rows=list(rows.values()),cameras=cams,texts=[t.name for t in D.texts if 'Where the Wing Fell' in t.name]),ensure_ascii=False,indent=2))
print('ORIGIN SIGNED',len(O),flush=True)
