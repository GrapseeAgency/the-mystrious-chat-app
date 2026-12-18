"""Build the two bud morphologies additively without saving. Existing flowering donors remain exact."""
from pathlib import Path
import bpy,sys,json,hashlib,math
from mathutils import Vector
P=Path(sys.argv[-1]); BASE='650f209fdd3ebd73130647545c008f5fb8559c7f6b7895856ce880e32d6cee3f'
with open(bpy.data.filepath,'rb')as f: assert hashlib.file_digest(f,'sha256').hexdigest()==BASE
COL=bpy.data.collections['Bud casings • V67']
S=sorted(COL.objects,key=lambda o:o.name)
assert [o.name[:6]for o in S]==[f'Bud {j:02}'for j in range(6)]
DUAL=bpy.data.collections.new('Two winter buds • original flowering and fine leaf casings')
Z={}
def sm(v):
 x=max(0.,min(1.,v));return x*x*(3.-2.*x)
for n,o in enumerate(S):
 DUAL.objects.link(o)
 a=o.copy()
 a.data=o.data.copy()
 a.name=f'Vegetative {n:02} • close winter hairs'
 a.data.name=f'Leaf bud {n:02} • folded, short down'
 DUAL.objects.link(a)
 old=o.data;mesh=a.data
 assert len(mesh.vertices)==3021 and mesh.shape_keys!=old.shape_keys
 assert not a.animation_data or a.animation_data.action==o.animation_data.action
 assert mesh.shape_keys.animation_data.action==old.shape_keys.animation_data.action
 assert len(mesh.shape_keys.key_blocks)==2
 ids=set(); hair=[]
 for face in old.polygons:
  m=old.materials[face.material_index].name
  if m.startswith('Perule •'):
   j=tuple(face.vertices)
   assert len(j)==3 and not ids.intersection(j)
   ids.update(j);hair.append(j)
 shells={v for p in old.polygons if p.material_index==0 for v in p.vertices}
 bearings={v for p in old.polygons if p.material_index==1 for v in p.vertices}
 assert len(hair)==981 and len(bearings)==18 and not ids&bearings and not ids&shells
 ratios=[];counts=[]
 for old_key,new_key in zip(old.shape_keys.key_blocks,mesh.shape_keys.key_blocks):
  V=[v.co.copy()for v in old_key.data]
  center=sum((V[j] for j in sorted(bearings) if V[j].z>.006),Vector())/sum(V[j].z>.006 for j in bearings)
  cap=max(V[j].z for j in shells)
  def taper(x):
   u=sm((x.z-.012)/max(.005,cap-.012))
   y=x.copy()
   # No displacement for native casing heels, woody collar, or original casing hinge.
   y.x=center.x+(x.x-center.x)*(1-.27*u)
   y.y=center.y+(x.y-center.y)*(1-.18*u)
   return y
  for j in shells:new_key.data[j].co=taper(V[j])
  for j in hair:
   # The two vertices of the shortest side are the implanted base of each
   # inherited little tapered triangle. Choose it once from the closed key.
   r=old.shape_keys.reference_key.data
   i,b,t=min(((j[0],j[1],j[2]),(j[1],j[2],j[0]),(j[2],j[0],j[1])),key=lambda p:(r[p[0]].co-r[p[1]].co).length_squared)
   c=(V[i]+V[b])*.5
   d=(taper(V[i])+taper(V[b]))*.5
   new_key.data[i].co=taper(V[i]);new_key.data[b].co=taper(V[b])
   ratio=.25+.17*((i*251+83)%499)/498.
   new_key.data[t].co=d+(taper(V[t])-d)*ratio
   if (V[t]-c).length>1.e-7:ratios.append((new_key.data[t].co-d).length/(V[t]-c).length)
  assert all((new_key.data[j].co-V[j]).length==0 for j in bearings)
  assert all((new_key.data[j].co-V[j]).length==0 for j in shells if V[j].z<=.012)
  counts.append(sum((new_key.data[j].co-V[j]).length>1.e-8 for j in shells))
 # Unposed cage must agree with the alternate reference key; both existing keys remain editable.
 for i in range(len(mesh.vertices)):mesh.vertices[i].co=mesh.shape_keys.reference_key.data[i].co
 mesh.update()
 Z[o.name]=dict(new=a.name,parting_keys=[x.name for x in mesh.shape_keys.key_blocks],
  preserved_ring_vertices=len(bearings),modified_capsule_vertices=counts,
  original_individual_real_hairs=len(hair),hair_length_ratio_range=[min(ratios),max(ratios)],
  unchanged_parting_action=mesh.shape_keys.animation_data.action.name)
rigs={}
for name in (('Bud • winter casing','Field / Spur casings','Field / Young tips','P / Bud • winter casing','Profile / Spur casings','Profile / Young tips')):
 o=bpy.data.objects[name]
 m=next(m for m in o.modifiers if m.type=='NODES'and m.node_group and any(n.type=='COLLECTION_INFO'and n.inputs['Collection'].default_value==COL for n in m.node_group.nodes))
 old=m.node_group; g=old.copy()
 g.name=old.name+' • Two Winter Buds'
 m.node_group=g
 assert g.animation_data.action==old.animation_data.action
 N,L=g.nodes,g.links
 donor=next(n for n in N if n.type=='COLLECTION_INFO'and n.inputs['Collection'].default_value==COL)
 donor.inputs['Collection'].default_value=DUAL
 target=N['Rooted to the branch'].inputs['Instance Index'];assert len(target.links)==1
 predecessor=target.links[0].from_socket
 ancestry=N['Vegetative station'].outputs[0]
 # On young emitters retain all intermediate flowering transitions as the original. Condense only an
 # unambiguously leaf-only crown position or an existing exact winter vegetative-rest classification.
 def math1(name,op,x,y):
  q=N.new('ShaderNodeMath');q.name=q.label=name;q.operation=op
  q.location=(N['Rooted to the branch'].location.x-550,len(rigs)*20-740)
  for p,v in zip(q.inputs,(x,y)):
   if isinstance(v,bpy.types.NodeSocket):L.new(v,p)
   else:p.default_value=v
  return q.outputs[0]
 if N.get('Leaf bud'):
  unequivocal=math1('A strictly leaf-only young seat','GREATER_THAN',N['Leaf bud'].outputs[0],.9999)
  ancestry=math1('Inherited vegetative role','MAXIMUM',unequivocal,ancestry)
 T=N.new('GeometryNodeInputSceneTime');T.name=T.label='Keep archived survey buds as they were'
 active=math1('After archived survey winters','GREATER_THAN',T.outputs['Frame'],1144.5)
 active=math1('Only confirmed leaf stations','MULTIPLY',ancestry,active)
 v=math1('Partner follicle index','MULTIPLY',active,6.)
 s=math1('Same variant at the unchanged site','ADD',predecessor,v)
 L.new(s,target)
 rigs[name]=dict(old=old.name,new=g.name,instancer="unchanged",short_coat_role='Existing vegetative station'+(' or unambiguously leaf-only'if N.get('Leaf bud')else ''))
(P/'pilot-geometry.json').write_text(json.dumps(dict(source=BASE,donors=Z,rigs=rigs),indent=2,ensure_ascii=False)+'\n')
