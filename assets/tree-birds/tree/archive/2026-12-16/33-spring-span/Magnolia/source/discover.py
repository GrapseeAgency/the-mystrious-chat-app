"""Read native live-canopy emitters and original socket clocks. Never save."""
import hashlib,sys,json
from pathlib import Path
import bpy,numpy as np
B=Path(bpy.data.filepath)
def sha(p):
 with open(p,'rb')as i:return hashlib.file_digest(i,'sha256').hexdigest()
SHA='e71d66d4eb59a1758d12a4bd0e72c74dbe5db109d71d4b6ef5aefbba478a7d5d'
assert sha(B)==SHA
out=Path(sys.argv[sys.argv.index('--')+1:][0]);out.mkdir(parents=True,exist_ok=True)
def socket(q):
 if q.is_linked:
  return [(x.from_node.name,x.from_socket.name,x.from_socket.identifier)for x in q.links]
 try:
  a=q.default_value
 except AttributeError:return None
 if isinstance(a,bpy.types.ID):return a.name
 return a if isinstance(a,(int,float,bool,str,type(None)))else list(a)
def arr(a,y,w=3,dtype='f'):
 q=np.empty(len(a)*w,dtype);a.foreach_get(y,q);return q.reshape(-1,w)
emit={}
for s in bpy.data.scenes:
 if not s.name.startswith(('01','04')):continue
 bpy.context.window.scene=s
 tag=s.name[:2];ns={}
 for o in s.objects:
  if o.type!='MESH':continue
  md=next((m for m in o.modifiers if m.type=='NODES' and m.node_group and any('Rooted to the branch'==n.name for n in m.node_group.nodes)),None)
  if not md:continue
  G=md.node_group
  cs=[dict(name=n.name,type=n.bl_idname,label=n.label,i={q.identifier:socket(q)for q in n.inputs if q.enabled},p=dict((k,getattr(n,k))for k in ('operation','domain','data_type','input_type','transform_space')if hasattr(n,k)))for n in G.nodes]
  attrs=[dict(name=n.name,type=n.data_type,domain=n.domain)for n in o.data.attributes]
  d=dict(name=o.name,mesh=o.data.name,group=G.name,group_users=G.users,vertices=len(o.data.vertices),attrs=attrs,nodes=cs)
  ns[o.name]=d
  print(tag,o.name,len(o.data.vertices),G.name,G.users,list(a['name']for a in attrs),flush=True)
 ls={}
 for f in (1251,1267,1278,1285,1304,1326,1496,3516,6400,6420,9299,9315,9356,9460,9503,9602,9630,9721,9826,9904):
  s.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  count={k:0 for k in ns}
  for it in dg.object_instances:
   if it.is_instance and it.parent.name in ns and it.object.name.startswith('Blade '):count[it.parent.name]+=1
  ls[f]=count
  print(tag,f,count,flush=True)
 emit[tag]=dict(sc=s.name,emitters=ns,counts=ls)
(out/'stock-native.json').write_text(json.dumps(dict(master=SHA,plantings=emit),indent=2,ensure_ascii=False)+'\n')
