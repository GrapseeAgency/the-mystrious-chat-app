"""Read actual previous maple material routes, litter prototypes and leaf-motion roles."""
from pathlib import Path
from collections import Counter
import bpy,json,sys,hashlib,re,numpy as np
D=bpy.data;p=Path(D.filepath);out=Path(sys.argv[-1]);H=lambda v:hashlib.file_digest(Path(v).open('rb'),'sha256').hexdigest();base='d206151efa2dda24c0ddd7b582854d541d3d1a5ede8923d30545058c9d2fb77f'
assert H(p)==base and not out.exists()
S=D.scenes['Maple | Between the Lobes'];O=D.scenes['Maple | Where the Wing Fell · origin']
def val(v):
 if v is None or isinstance(v,(str,int,float,bool)):return v
 if hasattr(v,'name'):return v.name
 try:return list(v)
 except:return type(v).__name__
def node(n):
 return dict(name=n.name,kind=n.bl_idname,operation=getattr(n,'operation',None),attribute=getattr(n,'attribute_name',None),domain=getattr(n,'attribute_type',getattr(n,'domain',None)),inputs=[(i.name,i.identifier,
    [(l.from_node.name,l.from_socket.identifier)for l in i.links],val(getattr(i,'default_value',None)))for i in n.inputs if i.enabled],
    outputs=[(i.name,i.identifier,[(l.to_node.name,l.to_socket.identifier)for l in i.links],val(getattr(i,'default_value',None)))for i in n.outputs if i.enabled])
mats={}
for name in ('Windrows | a winter on the lawn','Windrows | faded petiole','Maple | At the Leaf Seat · Lamina at the vascular fan'):
 m=D.materials[name];g=m.node_tree
 pair=[node(n)for n in g.nodes]
 mats[name]=dict(users=m.users,nodes=pair,clock_names=[(f.data_path,f.array_index,len(f.keyframe_points))for f in g.animation_data.action.fcurves]if g.animation_data and g.animation_data.action else [])
for n,v in mats.items():
 print('MATERIAL',n,v['users'],[(m['name'],m['attribute'],m['domain'])for m in v['nodes']if m['kind']=='ShaderNodeAttribute'],flush=True)
sets={}
for n in ('07 | Inherited leaf palette · hidden in scene','21 | In the litter · nineteen folded fans'):
 c=D.collections[n];a=[]
 for o in c.objects:
  if o.type!='MESH':continue
  m=o.data
  attrs=[(p.name,p.data_type,p.domain,len(p.data))for p in m.attributes]
  basis=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',basis)
  a.append(dict(name=o.name,mesh=m.name,shape_keys=[s.name for s in m.shape_keys.key_blocks]if m.shape_keys else [],mats=[m.name for m in m.materials if m],
    attrs=attrs,modifiers=[(t.name,t.type,getattr(getattr(t,'node_group',None),'name',None))for t in o.modifiers],
    basis_range=np.stack([basis.reshape(-1,3).min(axis=0),basis.reshape(-1,3).max(axis=0)]).tolist()))
  if len(a)==1:print('EXACT PROTOTYPE',n,a[-1],flush=True)
 sets[n]=a
G={k: [node(q)for q in D.node_groups[k].nodes] for k in D.node_groups.keys()if any(x in k for x in ('weathered in plac','memory of the last leaf','Wind at the Fork','native leaf wind'))}
L=json.loads(D.texts['Maple | Staying with the Moss · Edit ledger'].as_string())
print('GROUND AND WIND GROUPS',list(G),flush=True)
C=[dict(name=o.name,scope=o.get('framing'),parent=o.parent.name if o.parent else None)for o in S.objects if o.type=='CAMERA']
for n in C:
 if re.search('ground|ember|moss|litter|root|grass|earth|floor|old leaf',n['name'],re.I):print('EXISTING GROUND OPTIC',n,flush=True)
with out.open('x')as f:json.dump(dict(parent_sha256=base,mats=mats,geometry_groups=G,templates=sets,original_ground_ledger=L,cameras=C,
   texts=[x.name for x in D.texts if re.search('wind|fall|litter|weather|optic|moss',x.name,re.I)]),f,ensure_ascii=False,indent=1)
