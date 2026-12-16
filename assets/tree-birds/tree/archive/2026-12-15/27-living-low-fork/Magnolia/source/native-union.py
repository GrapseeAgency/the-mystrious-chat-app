"""Inspect the exact low-fork union modifier and stock bark meshes."""
import bpy,numpy as np,sys,json,hashlib
from pathlib import Path
D=Path(sys.argv[sys.argv.index('--')+1]);D.mkdir(exist_ok=True,parents=True)
src='96042095f7d9685d19d7ef55b5e44ddec526a638c0296aee92f39d95c13266a2'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==src
def dump(value):
 if isinstance(value,bpy.types.ID):return value.name
 if isinstance(value,(bool,int,float,str)):return value
 if value is None:return None
 try:return list(value)
 except TypeError:return str(value)
def A(x,k='co',n=3,dt='f'):
 r=np.empty((len(x),n),dtype=dt);x.foreach_get(k,r.ravel());return r
def world(o,dg):
 e=o.evaluated_get(dg);P=A(e.data.vertices);M=np.asarray(e.matrix_world)
 return P@M[:3,:3].T+M[:3,3],e.data
all_rows={}
for sc in bpy.data.scenes:
 if not sc.name.startswith(('01','04')):continue
 bpy.context.window.scene=sc
 axes={o['V67 ID']:o for o in sc.objects if o.get('V67 ID')}
 requested=('trunk','trunk-lateSkirtLeft')
 if not all(k in axes for k in requested):
  print(sc.name,'near keys',[x for x in axes if 'Skirt'in x][:30],flush=True);continue
 box=[]
 for id in requested:
  o=axes[id];m=o.data
  out=dict(id=id,name=o.name,material=[x.name for x in m.materials],attributes=[(a.name,a.data_type,a.domain)for a in m.attributes],
            properties={k:dump(o[k])for k in o.keys()},modifiers=[])
  for v in o.modifiers:
   row=dict(name=v.name,type=v.type,show_viewport=v.show_viewport,show_render=v.show_render)
   if v.type=='SUBSURF':row.update(levels=v.levels,render_levels=v.render_levels,boundary=v.boundary_smooth)
   if v.type=='NODES':
    n=v.node_group
    row.update(group_name=n.name,defaults={k:dump(v[k])for k in v.keys()},nodes=[],links=[])
    for z in n.nodes:
     row['nodes'].append(dict(id=z.bl_idname,name=z.name,label=z.label,
     operation=getattr(z,'operation',None),data_type=getattr(z,'data_type',None),
     inputs=[(a.name,a.identifier,dump(getattr(a,'default_value',None)))for a in z.inputs if not a.is_linked and a.enabled]))
    row['links']=[[(l.from_node.name,l.from_socket.name,l.from_socket.identifier),(l.to_node.name,l.to_socket.name,l.to_socket.identifier)]for l in n.links]
   out['modifiers'].append(row)
  box.append(out)
  print(sc.name,id,o.name,list((v['name'],v['type'],v.get('group_name'),v.get('defaults'))for v in out['modifiers']),flush=True)
 controls={}
 for f in (2600,2786,3151,4246,6436,9617,9904):
  sc.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
  row={}
  for id in requested:
   o=axes[id];x,m=world(o,g)
   print(sc.name[:2],id,f,len(x),o.evaluated_get(g).hide_render,flush=True)
   row[id]=[len(x),x[:,2].min().item(),x[:,2].max().item(),o.evaluated_get(g).hide_render]
   # original keyed rings before the inherited subdivision; for these dates
   # approximate contemporaneous cage and fully evaluated isolated surface.
   active=next((a for a in o.modifiers if a.type=='SUBSURF'),None)
   if active:
    old=active.show_viewport;active.show_viewport=False
    bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
    raw,rm=world(o,d)
    active.show_viewport=old;bpy.context.view_layer.update()
   else:raw=x;rm=m
   if f in (3151,6436,9904):
    np.savez_compressed(D/(sc.name[:2]+'-'+id+'-'+str(f)+'.npz'),eval=x,raw=raw)
  controls[f]=row
 all_rows[sc.name[:2]]=dict(items=box,frames=controls)
(D/'native-fork-modifiers.json').write_text(json.dumps(dict(source=src,results=all_rows),ensure_ascii=False,indent=2)+'\n')
