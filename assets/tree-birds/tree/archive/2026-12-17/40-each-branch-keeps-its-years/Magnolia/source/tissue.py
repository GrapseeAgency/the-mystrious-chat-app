import bpy,sys,json,hashlib
from pathlib import Path
P=Path(sys.argv[sys.argv.index('--')+1])
with open(bpy.data.filepath,'rb')as f:h=hashlib.file_digest(f,'sha256').hexdigest()
assert h=='163c9ae17fc0fee89a84b66b22e8db44f4d61143087aad374106f763f2667b0d'
def val(v):
 if isinstance(v,(float,str,int,bool,type(None))):return v
 if isinstance(v,bpy.types.ID):return v.name
 try:return list(v)
 except:return None
d={}
for m in bpy.data.materials:
 if m.node_tree and any(k in m.name.lower() for k in ('bark','cambium','cortex','cinnamon','mature wood')):
  d[m.name]={'users':m.users,'node_type':[(n.name,n.bl_idname,getattr(n,'attribute_name',''),[(s.name,val(getattr(s,'default_value',None)))for s in n.inputs if s.enabled and not s.is_linked]) for n in m.node_tree.nodes],
  'links':[[l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name]for l in m.node_tree.links]}
P.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
