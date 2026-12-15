import bpy
from collections import Counter
D=bpy.data;s=bpy.context.scene
plant=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
for c in plant.children:
 print('GROUP',c.name,len(c.all_objects),Counter(o.type for o in c.all_objects))
 count=Counter(v.name for o in c.all_objects if o.type=='MESH'for v in o.data.materials if v)
 for ma,n in count.most_common(4):print('MATERIAL',ma,n)
case=['A · stem','A · root0','Training lateral','Twining','Aerial runner • 10','A · arm5.side2__n4__raceme__9','A · arm5.side2__n4__leaf__9','A · arm0__n5__leaf__9','Leaf • young lateral 01.03','Unfurling pinna • 13.02']
for tag in case:
 o=next((o for o in plant.all_objects if o.name.startswith(tag)),None);print('OBJECT',tag,o.name if o else '-')
 if not o:continue
 m=o.data;print('DATA',len(m.vertices),len(m.polygons),list(o.keys()),list(m.attributes.keys()))
 print('STORED',[k.name for k in m.shape_keys.key_blocks][:10]if m.shape_keys else None,'MODIFIERS',[(v.name,v.type,v.show_render,v.show_viewport)for v in o.modifiers])
 print('MESH',m.name,[(v.name if v else None)for v in m.materials],Counter((len(f.vertices),f.material_index)for f in m.polygons))
 for tag in list(o.keys()):
  v=o[tag]
  if isinstance(v,(float,int,str)):print('PROP',tag,v)
for m in D.materials:
 if m.use_nodes and (m.name.startswith(('06 ','06B ','Kioku ','Fuyume ')) or 'bark' in m.name.lower()):
  print('NODES',m.name,[(n.type,n.label or n.name)for n in m.node_tree.nodes if n.type in ('ATTRIBUTE','BSDF_PRINCIPLED','BUMP','TEX_COORD','OUTPUT_MATERIAL','VALTORGB')])
print('CAMS',[(o.name,o.data.type)for o in D.objects if o.type=='CAMERA'])
