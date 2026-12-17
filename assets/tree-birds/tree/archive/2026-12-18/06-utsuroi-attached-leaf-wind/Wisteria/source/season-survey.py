"""Read-only exact Kihada leaf, bloom and quiet phase inventory."""
from pathlib import Path
import bpy,json,hashlib,collections
D=bpy.data;S=bpy.context.scene
sha='b398e3be430971c104c5e55cbea096f66394eeacae4acd81150c0d76491e67ca'
with open(D.filepath,'rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha
def val(x):
 if x is None or isinstance(x,(str,bool,int,float)):return x
 try:return list(x)
 except (TypeError,ValueError):return str(x)
def act(o):
 a=o.animation_data
 return a.action if a else None
def curves(o,label):
 x=act(o)
 return {x.data_path+':'+str(x.array_index):[[k.co.x,k.co.y,k.interpolation]for k in x.keyframe_points]for x in x.fcurves if x.data_path in label}if x else {}
def diagram(m):
 t=m.node_tree
 return dict(name=m.name, users=m.users,properties={k:val(m[k])for k in m.keys()},
 nodes=[dict(name=n.name,type=n.bl_idname,label=n.label,attrs=[getattr(n,k)for k in ['attribute_name','attribute_type']if hasattr(n,k)],
 ramp=[[v.position,list(v.color)]for v in n.color_ramp.elements]if hasattr(n,'color_ramp')else None,
 default_inputs={s.name:val(s.default_value)for s in n.inputs if hasattr(s,'default_value')and not s.is_linked})for n in t.nodes],
 links=[[l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name]for l in t.links],
 tracks=curves(t,set(x.data_path for x in act(t).fcurves))if act(t)else {})
p=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
leaf=[o for o in p.all_objects if 'Leaflets'in o and o.type=='MESH']
def meta(o):
 d=o.data;return dict(cage=d.name,v=len(d.vertices),p=len(d.polygons),mats=[x.name for x in d.materials],sites=[p for p in o.keys()],attr=[(a.name,a.domain,a.data_type,len(a.data))for a in d.attributes],
 animation=curves(o,{'color','scale','hide_render'}),mods=[(m.name,m.type)for m in o.modifiers],group=o.parent.name if o.parent else None)
mats=collections.Counter(m.name for o in leaf for m in o.data.materials)
circles={c.name:[o.name for o in c.objects]for c in p.children if any(n in c.name for n in ['Racemes','Aoba','Fallen corollas','Pods'])}
keys={}
for k,names in circles.items():
 keys[k]=[meta(D.objects[n]) for n in names[:4] if D.objects[n].type=='MESH']
candidate={x.name:meta(x)for x in leaf if x.name.startswith(('Leaf ·','Unfurling pinna •','Pinna •'))}
mats2={m.name for c in circles.values()for n in c[:3]for m in (D.objects[n].data.materials if D.objects[n].type=='MESH'else [])if m}
out=dict(parent=sha,leafs=len(leaf),leaf_mats=mats,leaves=candidate,circles=circles,sample_organs=keys,materials={n:diagram(D.materials[n])for n in sorted(set(mats)|mats2) if D.materials[n].use_nodes})
Path('tmp/season-survey.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n')
print('Exact Kihada inventory',len(leaf),mats,'bloom domains',[(k,len(v))for k,v in circles.items()],flush=True)
