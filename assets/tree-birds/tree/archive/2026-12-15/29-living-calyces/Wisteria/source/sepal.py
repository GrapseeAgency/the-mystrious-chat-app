"""Give the existing native calyx a curved skin from its own animated rings.
No old pedicel, petal, root, wood, calendar or shape-key coordinate is changed.
"""
import bpy,math,json,hashlib,os
from pathlib import Path
D=bpy.data;s=bpy.context.scene
PARENT='9c094f5ba6e1f9d8b442a5d1abc7cd92dd98f13dcd68d16141dd253aebad098d'
source=Path(D.filepath);target=Path(os.environ['TARGET'])
with source.open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()==PARENT
assert s.name.startswith('Fusa •') and not target.exists()
trial=os.environ.get('SEPALS_PILOT')=='1'
TAG='Uke · live sepal skin'
W='Uke · old radial angle'
L='Uke · contour layer'
R='Uke · calyx position'
old_material=D.materials['09 · Bracts']
tree=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
shared=D.collections.new('08  /  Uke · calyx development surface')
s.collection.children.link(shared);shared.hide_viewport=True;shared.hide_render=True
LEVELS=9;SECTORS=20
pts=[];quads=[]
for i in range(LEVELS):
 for j in range(SECTORS):
  th=math.tau*j/SECTORS
  pts.append(((.0009+.00012*i)*math.cos(th),(.0009+.00012*i)*math.sin(th),.0006*i))
for i in range(LEVELS-1):
 for j in range(SECTORS):
  k=(j+1)%SECTORS
  quads.append((i*SECTORS+j,i*SECTORS+k,(i+1)*SECTORS+k,(i+1)*SECTORS+j))
mesh=D.meshes.new('Uke · 5 teeth over a 20-sector living cup')
mesh.from_pydata(pts,[],quads)
mesh.attributes.new(W,'FLOAT','POINT').data.foreach_set('value',[j/SECTORS for _ in range(LEVELS)for j in range(SECTORS)])
mesh.attributes.new(L,'FLOAT','POINT').data.foreach_set('value',[float(i)for i in range(LEVELS)for _ in range(SECTORS)])
construct=D.objects.new(mesh.name,mesh);shared.objects.link(construct)
def one(kind):
 g=D.node_groups.new('Uke · the old sepal cup becomes curved [%s]'%kind,'GeometryNodeTree')
 g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 n=g.nodes;l=g.links.new
 def node(ty,label=''):
  ob=n.new(ty);i=len(n)-1;ob.location=(-1700+i//12*185,740-i%12*140)
  if label:ob.label=label
  return ob
 def val(dst,v):
  if isinstance(v,(str,int,float,list,tuple,bool)):dst.default_value=v
  else:l(v,dst)
 def f(op,a,b=0,c=0):
  q=node('ShaderNodeMath');q.operation=op
  for dst,v in zip(q.inputs,(a,b,c)): val(dst,v)
  return q.outputs[0]
 def va(op,a,b=None,k=None):
  q=node('ShaderNodeVectorMath');q.operation=op;val(q.inputs[0],a)
  if b is not None:val(q.inputs[1],b)
  if k is not None:val(q.inputs['Scale'],k)
  return q.outputs['Value' if op in ('LENGTH','DOT_PRODUCT','DISTANCE') else 'Vector']
 def fld(name):
  q=node('GeometryNodeInputNamedAttribute');q.data_type='FLOAT';q.inputs['Name'].default_value=name
  return q.outputs['Attribute']
 def choose(cond,yes,no,kind='VECTOR'):
  q=node('GeometryNodeSwitch');q.input_type=kind
  for k,v in [('Switch',cond),('True',yes),('False',no)]:val(q.inputs[k],v)
  return q.outputs[0]
 def add(a,b):return va('ADD',a,b)
 def sub(a,b):return va('SUBTRACT',a,b)
 def sc(a,t):return va('SCALE',a,k=t)
 def norm(a):return va('NORMALIZE',a)
 def length(a):return va('LENGTH',a)
 def dot(a,b):return va('DOT_PRODUCT',a,b)
 def cross(a,b):return va('CROSS_PRODUCT',a,b)
 def lerp(a,b,t):return add(a,sc(sub(b,a),t))
 def mean(q):
  value=q[0]
  for v in q[1:]:value=add(value,v)
  return sc(value,1./len(q))
 def project(v,t):return sub(v,sc(t,dot(v,t)))
 pos=node('GeometryNodeInputPosition').outputs[0]
 geom=node('NodeGroupInput','The same original evaluated flower').outputs['Geometry']
 def sample(i):
  q=node('GeometryNodeSampleIndex');q.domain='POINT';q.data_type='FLOAT_VECTOR';q.clamp=False
  val(q.inputs['Geometry'],geom);val(q.inputs['Value'],pos);val(q.inputs['Index'],i)
  return q.outputs['Value']
 offset={0:0,1:34,2:66}[kind]    # After Fusa, skin points precede the same native flower body.
 def point(i):return sample(i+offset if isinstance(i,int) else f('ADD',i,offset))
 first={0:8,1:32,2:64}[kind]
 stride={0:1,1:2,2:2}[kind]
 seat=[sample(first+stride*j)for j in range(4)]
 B=mean(seat);cent=[]
 for i in (12,17,22):cent.append(mean([point(i+j)for j in range(5)]))
 C0,C1,C2=cent
 T=norm(sub(C2,C0))
 U0=project(sub(point(12),C0),T);U1=project(sub(point(13),C0),T)
 up=f('SIGN',dot(cross(U0,U1),T))
 around=fld(W);lev=fld(L)
 sel=f('MULTIPLY',around,5.)
 sector=f('FLOOR',sel);phase=f('FRACT',sel)
 next_sector=f('MODULO',f('ADD',sector,1.),5.)
 tooth=point(f('ADD',152,sector))
 def rounded(i,C):
  A=sub(point(f('ADD',i,sector)),C);B0=sub(point(f('ADD',i,next_sector)),C)
  rad=f('ADD',length(A),f('MULTIPLY',phase,f('SUBTRACT',length(B0),length(A))))
  return sc(norm(lerp(A,B0,phase)),rad)
 R0,R1,R2=(rounded(j,C)for j,C in zip((12,17,22),cent))
 # The first edge is a copy of the actual native four-point foot, not a
 # circular estimate. Align it to the living cup's outline without twisting.
 scores=[dot(norm(project(sub(p,B),T)),norm(U0))for p in seat]
 j0,j1=0,scores[0]
 for jo,v in enumerate(scores[1:],1):
  swap=f('GREATER_THAN',v,j1);j0=choose(swap,jo,j0,'FLOAT');j1=f('MAXIMUM',j1,v)
 ssign=f('SIGN',dot(cross(sub(seat[0],B),sub(seat[1],B)),T))
 direction=f('MULTIPLY',up,ssign)
 raw=f('MULTIPLY',around,4.);base=f('FLOOR',raw);part=f('FRACT',raw)
 j=f('MODULO',f('ADD',8.,f('ADD',j0,f('MULTIPLY',direction,base))),4.)
 k=f('MODULO',f('ADD',8.,f('ADD',j,direction)),4.)
 def foot(v):return sample(f('ADD',first,f('MULTIPLY',stride,v)))
 root=lerp(foot(j),foot(k),part)
 # The old faceted cup had its underside behind the terminal stem
 # ring. Grow out of the actual rim instead of folding back over the
 # already fitted pedicel and producing an artificial neck flange.
 baseflared=add(lerp(B,C1,.20),sc(R0,.57))
 basal=add(lerp(B,C1,.47),sc(R0,.88))
 lower=add(lerp(B,C1,.74),sc(lerp(R0,R1,.56),.78))
 belly=add(C1,sc(R1,.80))
 rim=add(C2,sc(R2,.92))
 # Teeth taper towards old living guide positions. The lip is rolled
 # over and back toward the fixed petals instead of casting a flat pentagon.
 triangle=f('SUBTRACT',1.,f('ABSOLUTE',f('SUBTRACT',f('MULTIPLY',phase,2.),1.)))
 peaked=f('MULTIPLY',triangle,f('ADD',.85,f('MULTIPLY',triangle,.15)))
 peak=lerp(add(rim,sc(T,.00017)),tooth,f('MULTIPLY',peaked,.72))
 fold=add(lerp(peak,C2,.13),sc(T,-.00016))
 inner=add(lerp(peak,C2,.33),sc(sub(C1,C2),.22))
 position=inner
 for i,q in reversed(list(enumerate([root,baseflared,basal,lower,belly,rim,peak,fold]))):
  position=choose(f('LESS_THAN',lev,i+.5),q,position)
 obj=node('GeometryNodeObjectInfo','Lightweight shared cup with a five-toothed rim')
 obj.transform_space='ORIGINAL';obj.inputs['Object'].default_value=construct
 obj.inputs['As Instance'].default_value=False
 skin=node('GeometryNodeSetPosition','Shape follows all original calyx motion')
 val(skin.inputs['Geometry'],obj.outputs['Geometry']);val(skin.inputs['Position'],position)
 smooth=node('GeometryNodeSetShadeSmooth','Smooth living tissue, not flat bevels')
 smooth.domain='FACE';smooth.inputs['Shade Smooth'].default_value=True;val(smooth.inputs['Geometry'],skin.outputs['Geometry'])
 role=node('GeometryNodeStoreNamedAttribute','Native calyx contour layer')
 role.data_type='FLOAT';role.domain='POINT';val(role.inputs['Geometry'],smooth.outputs['Geometry'])
 role.inputs['Name'].default_value=R;val(role.inputs['Value'],f('ADD',10.,lev))
 face=node('GeometryNodeFlipFaces')
 val(face.inputs.get('Mesh') or face.inputs[0],role.outputs['Geometry'])
 val(face.inputs['Selection'],f('LESS_THAN',up,0.))
 mat=node('GeometryNodeSetMaterial','The old calyx tissue material remains')
 mat.inputs['Material'].default_value=old_material
 val(mat.inputs['Geometry'],face.outputs.get('Mesh') or face.outputs[0])
 mask=node('GeometryNodeMaterialSelection','Replace only the inherited calyx skin')
 mask.inputs['Material'].default_value=old_material
 separate=node('GeometryNodeSeparateGeometry','Hold all old pedicel and petal faces, in place')
 separate.domain='FACE';val(separate.inputs['Geometry'],geom);val(separate.inputs['Selection'],mask.outputs['Selection'])
 join=node('GeometryNodeJoinGeometry');val(join.inputs['Geometry'],separate.outputs['Inverted']);val(join.inputs['Geometry'],mat.outputs['Geometry'])
 end=node('NodeGroupOutput');val(end.inputs['Geometry'],join.outputs['Geometry'])
 return g

groups={k:one(k)for k in (0,1,2)}
count={0:0,1:0,2:0};names=[]
for o in sorted(tree.all_objects,key=lambda q:q.name):
 if o.type!='MESH' or 'Floret' not in o or len(o.data.vertices)!=157 or not o.parent:continue
 if trial and o.get('Site','') not in ('arm2.side2.shoot1/n6','arm2.side1.shoot0/n7'):continue
 if not o.modifiers:kind=0
 elif len(o.modifiers)==1 and o.modifiers[0].name.startswith('Fusa · bending the original flower stalk'):
  kind=int(o['Fusa · amount of refinement'])
 else:continue
 old=o.data
 assert len(old.polygons)==107 and old.materials[1]==old_material
 Q=[q for q in old.polygons if q.material_index==1]
 assert len(Q)==17 and {i for f in Q for i in f.vertices}==set(range(12,27))|set(range(152,157))
 item=o.modifiers.new(TAG,'NODES');item.node_group=groups[kind]
 count[kind]+=1;names.append([o.name,kind,o.get('Site',''),o.get('Floret',-1),o.parent.name])
assert sum(count.values())>20
if not trial:assert sum(count.values())==4340 and count[1]+count[2]==2200
s.name='Uke • Japanese wisteria'
# Existing scene strips still refer to the same live botanical object graph.
review=next(q for q in D.scenes if q.name.startswith('Hibiki |'))
assert all(q.scene==s for q in review.sequence_editor.sequences)
review['Hibiki · native source']=s.name
s['Uke · exact parent SHA256']=PARENT;s['Uke · curved calyces']=sum(count.values())
s.render.filepath='//renders/Uke-'
D.texts.new('00 · Uke | The small living cup').write('Original Fusa vine. The stem and petal cages, keys, attachment points and seasonal calendar are retained.\nThe existing five sepals share a rounded skin seated on the exact pedicel rim. The old flowering motion drives it. Disable the Uke modifier to reveal its original coarse surface.\n')
if not trial:D.texts.new('Uke · source').write(Path(__file__).read_text())
Path('authored-sepals.json').write_text(json.dumps(dict(parent_sha256=PARENT,count=count,objects=names),ensure_ascii=False,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
print('UKE SAVED',target.stat().st_size,count,flush=True)
