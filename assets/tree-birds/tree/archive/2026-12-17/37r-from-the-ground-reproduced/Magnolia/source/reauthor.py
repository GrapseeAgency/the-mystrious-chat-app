"""Faithfully restage the documented root-collar modifier on exact Draw of Air.
Newly authored bytes, not recovery of the absent earlier From the Ground master.
"""
from pathlib import Path
from mathutils import Vector
import bpy, numpy as np, hashlib, json, math, sys
PARENT='d388fdc892ac5a4b4788e15e1e4d30160eaa7dce89cb6b3ff984edfc2593deb1'
COMMIT='f878a232865593a67aa744dbf82f6266a18b05f6'
ABSENT_OLD='37c3d36846eb938bc030f1283e6044c56673aa1ccdb80629a8f5d73b246d2aee'
TITLE='Magnolia • From the Ground (faithful reproduction)'
STRENGTH=.82
def head(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def arr(m):
 p=np.empty(len(m.vertices)*3,'<f4')
 m.vertices.foreach_get('co',p)
 return p.reshape(-1,3)
def world(o,g):
 q=o.evaluated_get(g);M=np.asarray(q.matrix_world)
 return arr(q.data)@M[:3,:3].T+M[:3,3]
def measured_inputs():
 state=[(s,s.frame_current,s.frame_subframe)for s in bpy.data.scenes];home=bpy.context.window.scene
 print('Reconstructing exact stock coordinate stations.',flush=True)
 Q=[]
 for tag in ('01','04'):
  s=next(x for x in bpy.data.scenes if x.name.startswith(tag));bpy.context.window.scene=s
  s.frame_set(9904);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
  o=next(v for v in s.objects if v.get('V67 ID')=='trunk')
  v=world(o,g);grade=0. if tag=='01'else -.044
  b=v[(v[:,2]>grade-.018)&(v[:,2]<grade+.072)]
  if len(b)<3:b=v[np.argsort(v[:,2])[:40]]
  ctr=np.median(b,axis=0);ctr[2]=grade
  R=float(np.median(np.linalg.norm(b[:,:2]-ctr[:2],axis=1)))
  check=[.3253748959872538,.4063533628018536][tag=='04']
  assert abs(check-R)<5.e-7,(tag,R,check)
  inv=o.evaluated_get(g).matrix_world.inverted()
  raw={}
  for idx in ('02','03','04'):
   r=next(x for x in s.objects if x.name.endswith('Root flare '+idx) and x.type=='MESH')
   x=world(r,g);d=np.linalg.norm(x[:,:2]-ctr[:2],axis=1);w=x[d.argmax()]
   angle=math.atan2(w[1]-ctr[1],w[0]-ctr[0])
   raw[idx]=dict(name=r.name,actual_world_tip=w.tolist(),source_heading=angle)
  def aim(angle,nudge):
   v=inv.to_3x3()@Vector((math.cos(angle),math.sin(angle),0.))
   return math.atan2(v.y,v.x)+nudge
  zlim=.49 if tag=='01'else .52
  spec=dict(planting=tag,scene=s.name,target=o.name, original_trunk_radius_m=R, world_ctr=list(map(float,ctr)),
   full_station_radius=R*.96,mature_base_xy=list(inv@Vector(ctr))[:2],true_native_roots=raw,
   z_end=zlim,protected_height_m=zlim,zero_before_native_frame=2390,
   shoulders=[dict(label='Shared shoulder over original front roots 02 and 03',
       angle_RAD=aim((raw['02']['source_heading']+raw['03']['source_heading'])*.5,-.065), angular_cutoff=.63,max_gain_m=.093*STRENGTH),
      dict(label='Smaller shoulder at original root 04',
       angle_RAD=aim(raw['04']['source_heading'],-.185),angular_cutoff=.75,max_gain_m=.061*STRENGTH)])
  Q.append(spec)
 for s,f,t in state:s.frame_set(f,subframe=t)
 bpy.context.window.scene=home;bpy.context.view_layer.update()
 return Q
class Patch:
 def __init__(self,spec):
  self.spec=spec
  self.G=bpy.data.node_groups.new('From the Ground • '+spec['planting']+' • live root shoulder','GeometryNodeTree')
  self.G.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
  self.G.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
  self.N=self.G.nodes;self.L=self.G.links;self.i=0
 def node(self,t,name,stage):
  x=self.N.new(t);x.name=name;x.label=name;x.location=(stage*244,-185*(self.i%12));self.i+=1;return x
 def link(self,v,p):
  if isinstance(v,(float,int,tuple,list)):p.default_value=v
  else:self.L.new(v,p)
 def m(self,op,n,a,b,stage):
  x=self.node('ShaderNodeMath',n,stage);x.operation=op;self.link(a,x.inputs[0]);self.link(b,x.inputs[1]);return x.outputs[0]
 def vec(self,op,n,a,b,stage):
  v=self.node('ShaderNodeVectorMath',n,stage);v.operation=op;self.link(a,v.inputs[0])
  if op in ('DOT_PRODUCT','ADD','SUBTRACT'):self.link(b,v.inputs[1])
  elif op=='SCALE':self.link(b,v.inputs['Scale'])
  return v.outputs['Value' if op in ('DOT_PRODUCT','LENGTH')else 'Vector']
 def ease(self,n,x,a,b,c,d,stage):
  z=self.node('ShaderNodeMapRange',n,stage);z.data_type='FLOAT';z.interpolation_type='SMOOTHERSTEP';z.clamp=True
  for y,iv in zip(('Value','From Min','From Max','To Min','To Max'),(x,a,b,c,d)):self.link(iv,z.inputs[y])
  return z.outputs['Result']
 def tune(self):
  s=self.spec;G=self.node('NodeGroupInput','The same live trunk after existing motion',-5)
  O=self.node('NodeGroupOutput','Keep all points and inherited finish',8)
  v=self.node('GeometryNodeInputPosition','Existing bark location',-5).outputs[0]
  F=self.node('GeometryNodeInputSceneTime','Original calendar frame',-5).outputs['Frame']
  p=self.node('ShaderNodeSeparateXYZ','Ground-oriented coordinates',-4);self.link(v,p.inputs[0])
  live=self.ease('The planted collar thickens gradually after its earliest years',F,2390,8920,0.,1.,-3)
  k=self.node('ShaderNodeCombineXYZ','Plane of the existing root collar',-2)
  for z,off in zip(('X','Y'),s['mature_base_xy']):
   a=self.m('MULTIPLY',z+' existing centre drift',live,off,-3)
   self.link(self.m('SUBTRACT',z+' around original collar',p.outputs[z],a,-2),k.inputs[z])
  u=k.outputs[0]
  R=self.vec('LENGTH','Size of the live collar',u,None,-1)
  a=self.vec('NORMALIZE','Radial direction around planted trunk',u,None,-1)
  grow=self.ease('No adult buttress on the small stalk',R,.024,s['full_station_radius'],0.,1.,1)
  buried=self.ease('No change to the buried foundation',p.outputs['Z'],-.14,-.024,0.,1.,-1)
  high=self.ease('Blend back into the original wood above the roots',p.outputs['Z'],.042,s['z_end'],1.,0.,0)
  z=self.m('MULTIPLY','Grounded taper',buried,high,2)
  shoulders=[]
  for arm in s['shoulders']:
   h=arm['angle_RAD'];D=(math.cos(h),math.sin(h),0.)
   t=self.vec('DOT_PRODUCT',arm['label']+' direction',a,D,0)
   shoulders.append(self.ease(arm['label']+' falls away across the bark',t,arm['angular_cutoff'],.998,0.,arm['max_gain_m'],2))
  M=shoulders[0]
  for y in shoulders[1:]:M=self.m('MAXIMUM','Overlap has one shoulder, not added swelling',M,y,3)
  M=self.m('MULTIPLY','Exact zero above and below the old collar',M,z,4)
  M=self.m('MULTIPLY','Age-matched radius',M,grow,5)
  M=self.m('MULTIPLY','New shoulder follows the same original years',M,live,6)
  u=self.vec('SCALE','Small outward-only local change',a,M,6)
  S=self.node('GeometryNodeSetPosition','Blend the old trunk into its original structural roots',7)
  self.link(G.outputs['Geometry'],S.inputs['Geometry']);self.link(u,S.inputs['Offset'])
  self.link(S.outputs[0],O.inputs['Geometry'])
  return self.G

p=Path(sys.argv[sys.argv.index('--')+1])
assert head(bpy.data.filepath)==PARENT
assert not p.exists()
assert p.name=='Magnolia-From-the-Ground-Reproduced.blend'
F=measured_inputs()
for spec in F:
 s=bpy.data.scenes[spec['scene']]; o=s.objects[spec['target']]
 assert not o.modifiers.get('From the Ground • lower trunk into its roots')
 g=Patch(spec).tune()
 m=o.modifiers.new('From the Ground • lower trunk into its roots','NODES');m.node_group=g
 o['From the Ground parent SHA']=PARENT;s['From the Ground pinned parent']=COMMIT
info=bpy.data.texts.new('Magnolia | From the Ground reproduction')
info.write('The documented local root-collar modifier is reproduced on the exact Draw of Air source. This is a newly authored file, not a recovered original From the Ground master. Reuses the original lower trunk and root flares. Local horizontal shaping alone. Existing roots, ground, litter, cameras, stem and annual organs are preserved. Not a physical root model.')
bpy.context.view_layer.update();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p.resolve()),compress=True)
a=dict(title=TITLE,new_master_SHA256=head(p),new_master_bytes=p.stat().st_size,
 exact_published_parent_sha256=PARENT,exact_published_parent_commit=COMMIT,
 unavailable_unpublished_old_master_sha256=ABSENT_OLD,old_master_recovered=False,recipe_strength=STRENGTH,scopes=F,
 method='Reconstructed documented Geometry Nodes authoring and re-measured original exact authored root stations. New native save; not a recovered original.')
assert p.stat().st_size<104857600
(p.parent/'authoring.json').write_text(json.dumps(a,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
print(a['new_master_SHA256'],p.stat().st_size,flush=True)
