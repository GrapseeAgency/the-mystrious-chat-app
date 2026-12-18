import bpy,sys,json,hashlib,collections,re
from pathlib import Path
P=Path(sys.argv[-1]); H='650f209fdd3ebd73130647545c008f5fb8559c7f6b7895856ce880e32d6cee3f'
with open(bpy.data.filepath,'rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()==H
pat=re.compile('bud|bract|perule|scales|stipul',re.I)
def info(g):
 return {'nodes':[(n.name,n.bl_idname,getattr(n,'operation',''),getattr(getattr(n,'node_tree',None),'name',''),[(x.identifier,str(getattr(x,'default_value',None)))for x in n.inputs if not x.is_linked and x.enabled])for n in g.nodes],
 'links':[(l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in g.links]}    
C=[o for o in bpy.data.objects if pat.search(o.name) and o.type=='MESH']
out={'objects':{o.name:dict(verts=len(o.data.vertices),polys=len(o.data.polygons),mat=[p.name if p else '' for p in o.data.materials],shapes=[q.name for q in o.data.shape_keys.key_blocks]if o.data.shape_keys else [],size=list(o.dimensions),collections=[c.name for c in o.users_collection],mods=[(m.name,m.type,m.node_group.name if m.type=='NODES' and m.node_group else None)for m in o.modifiers],attrs=[(a.name,a.domain,a.data_type)for a in o.data.attributes])for o in C},
 'groups':{g.name:info(g)for g in bpy.data.node_groups if g.bl_idname=='GeometryNodeTree' and pat.search(g.name)},
 'scenes':{}}
for t,F in [('01',[1054,1144,1222,1272,1326,2222,2249,2300,3770,3790,9564,9595,9614,9624,9633,9640,9674,9820,9933]),('04',[1054,1144,1222,1272,1326,2222,2249,2300,3770,3790,9564,9595,9614,9624,9633,9640,9674,9820,9933])]:
 s=next(q for q in bpy.data.scenes if q.name.startswith(t));bpy.context.window.scene=s;rows=[]
 for f in F:
  s.frame_set(f); dep=bpy.context.evaluated_depsgraph_get();ctr=collections.Counter();sig={}
  for i in dep.object_instances:
   if not i.is_instance or not(pat.search(i.parent.name)or pat.search(i.object.name)):continue
   k=(i.parent.name,i.object.name);p=i.matrix_world.translation;scale=i.matrix_world.to_scale()
   if max(scale)<.0001:continue
   ctr[k]+=1
   if k not in sig:sig[k]=[list(p),list(scale),list(i.persistent_id[:3])]
  rows.append([f,[(list(k),v,sig[k])for k,v in ctr.items()]])
  print(t,f,sum(ctr.values()),list(ctr.items())[:3],flush=True)
 out['scenes'][t]=rows
(P/'scout.json').write_text(json.dumps(out,indent=1,ensure_ascii=False))
