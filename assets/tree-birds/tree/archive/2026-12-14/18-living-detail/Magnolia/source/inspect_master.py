"""Inspect native input donors, position carriers and node routes. No writes to the project."""
import bpy,numpy as np,json,sys,hashlib
from pathlib import Path
D=Path(sys.argv[sys.argv.index('--')+1])
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='1aac5d46ebd414b8762145b3e58e8f1998d450fa6f89b6e91810f4c481e6a5ae'
s,bank,p=(next(sc for sc in bpy.data.scenes if sc.name.startswith(q)) for q in ('01','03','04'))
def arr(a,field='co'):
 q=np.empty(len(a)*3,'f');a.foreach_get(field,q);return q.reshape(-1,3)
def read(a):
 if a.data_type=='FLOAT_VECTOR':return arr(a.data,'vector')
 if a.data_type not in ('FLOAT','INT','BOOLEAN'):return None
 r=np.empty(len(a.data),{'FLOAT':'f','INT':'i','BOOLEAN':'?'}[a.data_type]);a.data.foreach_get('value',r);return r
def graph(g):
 return {node.name:dict(type=node.bl_idname,op=str(getattr(node,'operation','')),inputs={str(k)+' '+i.name:([l.from_node.name+'.'+l.from_socket.name for l in i.links]if i.links else str(getattr(i,'default_value','')))for k,i in enumerate(node.inputs)if i.enabled and not i.is_unavailable})for node in g.nodes}
data={};pts={}
for sc in (s,p):
 tag=sc.name[:2];data[tag]={}
 for name in ['Nursery flush','Feather shoots','Circlet • stipule rings and leaf scars','trunk','trunk-0']:
  ob=next((o for o in sc.objects if (o.get('V67 ID')==name if name.startswith('trunk') else o.name.endswith(name))),None)
  if ob is None:continue
  row=dict(name=ob.name,count=len(ob.data.vertices),matrix=[list(r)for r in ob.matrix_world],mat=[m.name for m in ob.data.materials if m],attributes={a.name:(a.data_type,len(a.data))for a in ob.data.attributes},mods=[(m.name,m.type,getattr(getattr(m,'node_group',None),'name',None))for m in ob.modifiers])
  data[tag][name]=row
  if name=='Nursery flush':
   idx=np.flatnonzero(read(ob.data.attributes['born'])<2.0)
   row['sites']={'i':idx.tolist()}
   for a in ob.data.attributes:
    if a.name.startswith('.')or len(a.data)!=len(ob.data.vertices):continue
    v=read(a)
    if v is not None:row['sites'][a.name]=v[idx].tolist()
  if name in ['Nursery flush','Feather shoots','trunk-0']and tag=='01':
    for m in ob.modifiers:
     if m.type=='NODES':pts[m.node_group.name]=graph(m.node_group)
 if tag=='01':
    data['cameras']={o.name:[round(x,4)for x in o.location]for o in sc.objects if o.type=='CAMERA'}
data['sculpts']={}
for o in bank.objects:
 if not o.name.startswith(('Stipule ','Blade ')):continue
 m=o.data
 mods=[(a.type,a.name)for a in o.modifiers];materials=[b.name for b in m.materials]
 row=dict(xyz=arr(m.vertices).tolist(),faces=[list(p.vertices)for p in m.polygons],material=[p.material_index for p in m.polygons],mods=mods,materials=materials)
 if m.shape_keys:
  row['keys']={q.name:arr(q.data).tolist()for q in m.shape_keys.key_blocks}
 if not o.name.startswith('Blade '):
  del row['faces'];del row['material'];del row['xyz']
 data['sculpts'][o.name]=row
for m in bpy.data.materials:
 if m.use_nodes and any(w in m.name for w in ['Blade 04','Copper','Nerve','Stalk','Bark','petiole','Leaf','Twig','vein']):pts[m.name]=graph(m.node_tree)
(D/'inspection.json').write_text(json.dumps(data,ensure_ascii=False))
(D/'routes.json').write_text(json.dumps(pts,ensure_ascii=False))
print('Inspected',len(data['sculpts']),len(pts))

