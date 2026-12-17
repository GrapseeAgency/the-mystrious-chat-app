"""Read the actual mature wing attachment ledgers, owners, optics, and existing clocks."""
from pathlib import Path
import bpy,hashlib,json,sys
D=bpy.data;P=Path(D.filepath);out=Path(sys.argv[-1]);B='8543e4de4adbb2b559628827b6fc8df01462bcbbcb1c9945f9cf4a6e4c9704c3'
assert hashlib.file_digest(P.open('rb'),'sha256').hexdigest()==B and not out.exists()
S=D.scenes['Maple | Between the Lobes'];r=json.loads(D.texts['Keys | bloom and release ledger'].as_string())
def val(q):
 if q is None or isinstance(q,(str,bool,int,float)):return q
 if hasattr(q,'name'):return q.name
 try:return [val(x)for x in q]
 except:return type(q).__name__
def action(a):
 if not a:return []
 return [dict(path=q.data_path,index=q.array_index,keys=[(float(k.co.x),float(k.co.y),k.interpolation)for k in q.keyframe_points])for q in a.fcurves]
def obj(o):
 m=o.data
 return dict(name=o.name,type=o.type,props={x:val(o[x])for x in o.keys()},parent=o.parent.name if o.parent else None,collection=[x.name for x in o.users_collection],
   base_location=list(o.location),base_scale=list(o.scale),active_hide_render=o.hide_render,act=action(o.animation_data.action if o.animation_data else None),mods=[(x.name,x.type)for x in o.modifiers],
   lens=m.lens if o.type=='CAMERA'else None,mat=[(r.link,r.material.name if r.material else None)for r in o.material_slots]if o.type=='MESH'else [],
   attrs=[(x.name,x.domain,x.data_type)for x in m.attributes]if o.type=='MESH'else [],
   shape_action=action(m.shape_keys.animation_data.action if m.shape_keys and m.shape_keys.animation_data else None)if o.type=='MESH'else [])
target={'Acer | raised wing rib','Acer | translucent wing','Acer | nutlet turns umber'}
O=[obj(o)for o in S.objects if o.type=='MESH'and target.intersection(r.material.name for r in o.material_slots if r.material)]
C=[obj(o)for o in S.objects if o.type=='CAMERA'and(o.get('site')is not None or o.name.startswith(('Q ·','P ·','F ·','Maple | In the Same Clearing · MC')))]
def active_l(c,k):
 yes=k and not c.exclude and not c.collection.hide_render
 out={c.collection.name:yes}
 for q in c.children:out.update(active_l(q,yes))
 return out
L={l.name:active_l(l.layer_collection,True)for l in S.view_layers}
M={}
for n in sorted(target):
 m=D.materials[n];g=m.node_tree
 d=action(g.animation_data.action if g.animation_data else None)
 h=[dict(name=q.name,kind=q.bl_idname,attr_name=getattr(q,'attribute_name',None),obj_domain=getattr(q,'attribute_type',None),
        ins=[(i.name,[(l.from_node.name,l.from_socket.identifier)for l in i.links],val(getattr(i,'default_value',None)))for i in q.inputs if i.enabled],
        outs=[(o.identifier,[(l.to_node.name,l.to_socket.identifier)for l in o.links],val(getattr(o,'default_value',None)))for o in q.outputs])for q in g.nodes]
 M[n]=dict(users=m.users,nodes=h,keys=d)
print('TRUE WING OWNERS',len(O),flush=True)
for q in O[:4]:print('WING',q['name'],q['parent'],q['props'],q['attrs'],[(a['path'],a['index'],len(a['keys']))for a in q['act']],flush=True)
for q in C:print('ORIGINAL WING LENS',q['name'],q['parent'],q['props'],flush=True)
for k,v in L.items():print('WING LAYER',k,{x:y for x,y in v.items()if 'bloom and flight' in x},flush=True)
for q in (0,7):
 a=r['sites'][q];print('WING SITE',q,a,flush=True)
with out.open('x')as f:json.dump(dict(parent_sha256=B,ledger=r,actual_primitive_owners=O,existing_lenses=C,original_layers=L,material_routes=M,
 scene_markers=[(q.name,q.frame)for q in S.timeline_markers if 2400<q.frame<2800]),f,ensure_ascii=False,indent=1)
