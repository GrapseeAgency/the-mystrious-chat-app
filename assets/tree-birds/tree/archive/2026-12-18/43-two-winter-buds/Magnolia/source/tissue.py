import bpy,collections,sys,json,hashlib,math,numpy as np
from pathlib import Path
P=Path(sys.argv[-1])
with open(bpy.data.filepath,'rb')as f: assert hashlib.file_digest(f,'sha256').hexdigest()=='650f209fdd3ebd73130647545c008f5fb8559c7f6b7895856ce880e32d6cee3f'
C=bpy.data.collections['Bud casings • V67']
S={}
for o in C.objects:
 M=o.data
 d={}
 for k,m in enumerate(M.materials):
  ids=set(); E={}
  for p in M.polygons:
   if p.material_index!=k:continue
   for j in p.vertices:ids.add(j); E.setdefault(j,set()).update(p.vertices)
  X=np.asarray([M.vertices[j].co[:]for j in ids])
  R=set(ids); T=[]
  while R:
   v=R.pop(); pile=[v]; seen=[v]
   while pile:
    for i in E[pile.pop()]&R: R.remove(i);pile.append(i);seen.append(i)
   T.append(seen)
  V=[]
  for ii in T:
   v=[M.vertices[i].co[:]for i in ii]
   V.append([ii,v] if len(ii)<30 else [len(ii),np.round(np.min(v,axis=0),7).tolist(),np.round(np.max(v,axis=0),7).tolist()])
  d[m.name]=dict(vertices=len(ids),components=dict(collections.Counter(map(len,T))),sample=V[:5],min=X.min(axis=0).tolist(),max=X.max(axis=0).tolist(),parting_animation=[tuple(r.co) for f in M.shape_keys.animation_data.action.fcurves for r in f.keyframe_points][0:60]if M.shape_keys.animation_data and M.shape_keys.animation_data.action else None)
 S[o.name]=d
S['groups']={}
for o in bpy.data.objects:
 for m in o.modifiers:
  if m.type!='NODES' or not m.node_group:continue
  g=m.node_group
  if not any(n.type=='COLLECTION_INFO' and n.inputs['Collection'].default_value==C for n in g.nodes): continue
  A=g.animation_data
  S['groups'][o.name]=dict(group=g.name,keyed=[f.data_path for f in A.action.fcurves]if A and A.action else [], attrs=[a.name for a in o.data.attributes],values={n.name:[(i.identifier,list(i.default_value) if i.type in {'VECTOR','RGBA'} else i.default_value)for i in n.inputs if not i.is_linked and i.enabled and i.type in {'VALUE','VECTOR','BOOLEAN'}]for n in g.nodes if n.bl_idname.startswith('Shader')}, station_nodes=[(l.from_node.name,l.to_node.name,l.to_socket.identifier)for l in g.links if any('Vegetative' in n.name or 'Flower bud' in n.name or 'Leaf bud' in n.name for n in (l.from_node,l.to_node))])
(P/'tissue.json').write_text(json.dumps(S,ensure_ascii=False,indent=1))
