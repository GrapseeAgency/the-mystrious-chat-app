"""Read native original canopy and annual material without writing Blender."""
import bpy,sys,hashlib,json,re
from collections import Counter
from pathlib import Path
D=bpy.data;S=bpy.context.scene
p=Path(D.filepath);out=Path(sys.argv[sys.argv.index('--')+1]);assert not out.exists()
with p.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='ff37f74dc2ec466a2715c740df2efbc0318c06500b976e1557366bbdaa90b461'
names=('04 • Leaf fans','06 • Whip and scaffold foliage','07 • Copper terminal flush','Fan | alternate blades','Nurse wood | alternating serrate blades','Short shoots | alternate foliage','Renewal | petioles and blades','Original autumn leaves | What Winter Keeps','Original young autumn leaves | Under the Young Wood')
frames=[1,40,48,56,64,67,152,165,171,874,884,890,896,906,1354,1422,1460,1485,1500,1505,1515,1525,1535,1542,1545,1551,1558,1567,1568,1598,1663,1702,1726,1742,1746,1756,1766,1783,1786,1792,1799,1807]
def val(x):
 if x is None or isinstance(x,(str,int,bool,float)):return x
 if hasattr(x,'name'):return x.name
 try:return list(x)
 except:return str(x)
def getter(g):
 r=[]
 for n in g.nodes:
  q=[]
  for s in n.inputs:
   if not s.enabled:continue
   q.append(dict(name=s.name,identifier=s.identifier,d=val(s.default_value)if hasattr(s,'default_value')else None,
       source=[(l.from_node.name,l.from_socket.name,l.from_socket.identifier)for l in s.links]))
  r.append(dict(name=n.name,label=n.label,id=n.bl_idname,op=getattr(n,'operation',None),interp=getattr(n,'interpolation_type',None),
       attr=getattr(n,'attribute_name',None),atype=getattr(n,'attribute_type',None),inputs=q))
 return r
def actions(g):
 a=[]
 if g.animation_data:
  ad=g.animation_data;c=ad.action
  if c:
   a=[(f.data_path,f.array_index,len(f.keyframe_points),[tuple(p.co)for p in f.keyframe_points][:500])for f in c.fcurves]
  a += [(f.data_path,f.array_index,f.driver.expression)for f in ad.drivers]
 return a
obj={};gs={}
for name in names:
 o=D.objects[name];mod=next(q for q in o.modifiers if q.type=='NODES'and q.node_group)
 g=mod.node_group;obj[name]=dict(graph=g.name,native_points=len(o.data.vertices),attrs=[(x.name,x.data_type)for x in o.data.attributes])
 if g.name not in gs:gs[g.name]=dict(nodes=getter(g),actions=actions(g))
c=D.collections['D | Serrate blades with petiole'];mat={m.name:m for o in c.objects if o.type=='MESH'for m in o.data.materials if m and m.use_nodes}
materials={k:dict(nodes=getter(m.node_tree),actions=actions(m.node_tree))for k,m in mat.items()}
rows=[]
for f in frames:
 S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 bins={k:Counter()for k in names}
 for y in dg.object_instances:
  if not y.is_instance or y.parent is None:continue
  k=y.parent.original.name
  if k not in bins or abs(y.matrix_world.to_3x3().determinant())<1e-12:continue
  z=y.matrix_world.translation.z
  h=0 if z<.076 else 1 if z<.50 else 2 if z<2. else 3 if z<4. else 4 if z<6. else 5
  bins[k][h]+=1
 direct={}
 for name,m in mat.items():
  y=m.node_tree.evaluated_get(dg)
  inputs={}
  for n in y.nodes:
   if n.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT','VALUE','MIX_RGB'):
    inputs[n.name]=[(s.name,val(s.default_value))for s in n.inputs if s.enabled and not s.is_linked and hasattr(s,'default_value')]
    if n.type=='VALUE':inputs[n.name]+=[('output',val(n.outputs[0].default_value))]
  direct[name]=inputs
 rows.append(dict(f=f,bins=bins,material_values=direct))
 print('CANOPY',f,[sum(v.values())for v in bins.values()],flush=True)
out.write_text(json.dumps(dict(source='exact published Studio',objects=obj,graphs=gs,materials=materials,frames=rows,annual_windows=json.loads(S['annual_windows']),cameras=[o.name for o in D.objects if o.type=='CAMERA']),ensure_ascii=False,indent=2)+'\n')
