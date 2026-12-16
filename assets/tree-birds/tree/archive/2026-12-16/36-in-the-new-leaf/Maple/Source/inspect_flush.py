import bpy, json, sys
from pathlib import Path
D=bpy.data
def dumpval(v):
    if hasattr(v,'to_list'):return v.to_list()
    if hasattr(v,'__len__') and not isinstance(v,str):return list(v)
    if hasattr(v,'name'):return v.name
    return v if isinstance(v,(bool,str,int,float))or v is None else str(type(v))
def t(a):return (a.node.name,a.name,a.identifier)
def nd(n):
    return dict(name=n.name,type=n.bl_idname,extras={k:dumpval(getattr(n,k))for k in ('operation','data_type','domain','attribute_name','attribute_type','blend_type','interpolation_type')if hasattr(n,k)},
     inputs=[(i.name,i.identifier,[t(l.from_socket)for l in i.links]if i.is_linked else dumpval(i.default_value)if hasattr(i,'default_value')else None)for i in n.inputs if i.enabled],
     outputs=[(i.name,i.identifier,[t(l.to_socket)for l in i.links])for i in n.outputs if i.enabled and i.is_linked])
s=D.scenes['Maple | Between the Lobes']
a={}
G={}
for o in s.objects:
    if o.type!='MESH':continue
    m=[x for x in o.modifiers if x.type=='NODES']
    if not m:continue
    leaf=[x for x in m if x.node_group and 'Season · 0 → 180'in x.node_group.nodes]
    if leaf:
        a[o.name]={'collection':[c.name for c in o.users_collection],'count':len(o.data.vertices),'attributes':[(a.name,a.data_type,a.domain)for a in o.data.attributes],
          'm':[(x.name,x.type,x.node_group.name if x.type=='NODES'and x.node_group else None)for x in o.modifiers]}
        for x in leaf:G[x.node_group.name]=[nd(n)for n in x.node_group.nodes]
mats={m.name:[nd(n)for n in m.node_tree.nodes]for m in D.materials if m.use_nodes and m.name.startswith(('Lamina |','Maple | At the Leaf Seat','Between the Lobes |','Acer |'))}
orig=D.scenes['Maple | Where the Wing Fell · origin']
o={x.name:{'a':[(a.name,a.data_type,a.domain)for a in x.data.attributes],'mats':[m.name for m in x.data.materials if m],'mods':[(m.name,m.type,m.node_group.name if m.type=='NODES'and m.node_group else None)for m in x.modifiers]}
   for x in orig.objects if x.type=='MESH'and ('leaf'in x.name.lower()or 'blade'in x.name.lower())}
r=dict(actors=a,graphs=G,shaders=mats,origin=o,texts=[x.name for x in D.texts if any(k in x.name.lower()for k in ('lamina','palette','first green','season','winter','flush','tissue','origin'))],cameras=[x.name for x in s.objects if x.type=='CAMERA'])
Path(sys.argv[-1]).write_text(json.dumps(r,ensure_ascii=False,indent=1))
print('AUDIT',len(a),len(G),len(mats),len(o),flush=True)
