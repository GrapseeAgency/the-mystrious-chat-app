"""Reversible native root-flare retie, with the original cages untouched.
blender -b Cork-Lines.blend --disable-autoexec -t 3 --python-exit-code 7 -P flare.py -- NEW.blend SourceLedger.json
"""
import bpy,numpy as np,math,sys,hashlib,json
from pathlib import Path
D=bpy.data;S=bpy.context.scene;src=Path(D.filepath).resolve()
out,receipt=[Path(v).resolve()for v in sys.argv[sys.argv.index('--')+1:]]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
phone='-Profile' in src.stem;he=digest(src)
assert he==('1321fe991f9d44ded4760fb358ddb98baee1cf27c8a269d99e9e10dcc58446bb'if phone else '060c434bdef60e8256958695790fba829eb94ef2af6c24fcc01b2e2a9b8b54a5')
assert src!=out and not out.exists() and out.suffix=='.blend' and not out.is_relative_to(src.parent)
assert S['revision']=='Cork Lines'
T=D.objects['TRUNK'];R=[D.objects[f'Collar tongue {i:02d}']for i in range(6)]
assert len(T.data.vertices)==374 and all(len(o.data.vertices)==64 for o in R)
prefix='yd_flare_'
def rand(v):return np.full(v,0.)
def assign(m,attr,kind,val):
 slot=m.attributes.new(prefix+attr,kind,'POINT')
 slot.data.foreach_set('value' if kind in ('FLOAT','INT')else 'vector',np.asarray(val,dtype='i'if kind=='INT'else 'f').ravel())
def co(vs):
 p=np.empty(len(vs)*3,'f');vs.foreach_get('co',p);return p.reshape(-1,3).astype('d')
# All index labels identify original vertices and can be audited without Blender.
ref=co(T.data.shape_keys.key_blocks[-1].data)
x=ref[:11,:2];ring1=ref[11:22,:2];center=ring1.mean(0)
rim=ref[330:374,:2]
theta=lambda u:np.mod(np.arctan2(u[:,1],u[:,0]),math.tau)
th=theta(x-center);tw=theta(rim-center)
seq=np.argsort(th);ph=th[seq]
xs=np.r_[ph[-1]-math.tau,ph,ph[0]+math.tau]
vx=np.r_[seq[-1],seq,seq[0]]
j=np.searchsorted(xs,tw,side='right');assert np.all(j>0)and np.all(j<len(xs))
A=np.zeros(374,dtype='i');B=A.copy();v=np.zeros(374);w=v.copy();lift=v.copy()
A[:11]=B[:11]=np.arange(11)
w[:11]=.94
lift[:11]=.027
lift[11:22]=.032
lift[22:33]=.021
for start,gain,dz in [(330,.79,.023),(286,.45,.012),(242,.13,.004)]:
 s=slice(start,start+44);A[s]=vx[j-1];B[s]=vx[j]
 v[s]=(tw-xs[j-1])/(xs[j]-xs[j-1]);w[s]=gain;lift[s]=dz
for k,kind,V in [('slot_a','INT',A),('slot_b','INT',B),('span','FLOAT',v),('cuff','FLOAT',w),('lift','FLOAT',lift)]:assign(T.data,k,kind,V)
# The original tree already held an explicit graft joint at 0.11 m.
# Its almost-hard two ring creases became a dark, lathe-like groove under
# close lighting. Keep both original edge records on the editable cage.
# On the evaluated surface, ease them to an irregular low shoulder, with
# relative depth and position still tied to that exact original union.
crease=T.data.attributes['crease_edge']; changes=np.zeros(len(T.data.edges),'f'); count=0
for e in T.data.edges:
 i,k=tuple(e.vertices)
 if i//11==k//11 and i<22 and k<22 and crease.data[e.index].value>.90:
  changes[e.index]=.527+.183*math.sin(2.91*i+.81*(i//11))**2
  count+=1
assert count==22,count
T.data.attributes.new(prefix+'edge_relax','FLOAT','EDGE').data.foreach_set('value',changes)
# Nodes read the deformed original cage, never re-time the old absolute clock.
class Graph:
 def __init__(self,name,position_role):
  g=self.G=D.node_groups.new(name,'GeometryNodeTree');self.N=g.nodes;self.L=g.links
  g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
  g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
  self.seq=0;self.i=self.node('NodeGroupInput','Original growing cage').outputs[0]
  self.o=self.node('NodeGroupOutput',position_role).inputs[0]
  self.p=self.node('GeometryNodeInputPosition','Current original cage position').outputs[0]
 def node(self,t,label):
  n=self.N.new(t);n.label=label;n.width=206;n.location=(237*(self.seq//8),-180*(self.seq%8));self.seq+=1;return n
 def set(self,i,v):
  if isinstance(v,bpy.types.NodeSocket):self.L.new(v,i)
  else:i.default_value=v
 def get(self,name,kind='FLOAT'):
  n=self.node('GeometryNodeInputNamedAttribute',name);n.data_type=kind;n.inputs['Name'].default_value=prefix+name
  return n.outputs['Attribute']
 def calc(self,op,a,b,label):
  q=self.node('ShaderNodeMath',label);q.operation=op;self.set(q.inputs[0],a);self.set(q.inputs[1],b);return q.outputs[0]
 def vec(self,op,a,b,label):
  q=self.node('ShaderNodeVectorMath',label);q.operation=op;self.set(q.inputs[0],a)
  self.set(q.inputs['Scale']if op=='SCALE'else q.inputs[1],b);return q.outputs['Value']if op=='DOT_PRODUCT'else q.outputs['Vector']
 def sample(self,i,f):
  q=self.node('GeometryNodeSampleIndex','Read own collar ring')
  q.data_type='FLOAT_VECTOR';q.domain='POINT';self.set(q.inputs['Index'],i);self.set(q.inputs['Value'],f);self.set(q.inputs['Geometry'],self.i)
  return q.outputs[0]
 def fit(self,t,lo,hi,label):
  q=self.node('ShaderNodeMapRange',label);q.clamp=True;q.interpolation_type='SMOOTHERSTEP'
  self.set(q.inputs['Value'],t);q.inputs['From Min'].default_value=lo;q.inputs['From Max'].default_value=hi
  return q.outputs[0]
 def end(self,shape):
  q=self.node('GeometryNodeSetPosition','Keep the raw cage and shape-key data')
  self.set(q.inputs['Geometry'],self.i);self.set(q.inputs['Offset'],shape);self.set(self.o,q.outputs['Geometry'])
N=Graph('Rootflare | true root shoulder profile','Continuous base')
flat=(1.,1.,0.)
aa,bb,ww,curve,zz=[N.get(k,kind)for k,kind in [('slot_a','INT'),('slot_b','INT'),('span','FLOAT'),('cuff','FLOAT'),('lift','FLOAT')]]
def shift(i):
 j=N.calc('ADD',i,11,'The same numbered vertex on next stem ring')
 return N.vec('MULTIPLY',N.vec('SUBTRACT',N.sample(j,N.p),N.sample(i,N.p),'Remove the inward band'),flat,'Only the radial shift')
pa,pb=shift(aa),shift(bb)
change=N.vec('ADD',pa,N.vec('SCALE',N.vec('SUBTRACT',pb,pa,'Angular span'),ww,'Across this arc'),'Follow nearest two bole rings')
spread=N.vec('SCALE',change,curve,'Fade the buttress slope down into roots')
r0=N.sample(1,N.p);r1=N.sample(7,N.p)
Dxy=N.vec('MULTIPLY',N.vec('SUBTRACT',r0,r1,'Current local trunk span'),flat,'Horizontal span')
dia=N.vec('DOT_PRODUCT',Dxy,Dxy,'Squared trunk span')
mature=N.fit(dia,.00031,.085,'A graft is small; broaden only once that trunk is established')
height=N.calc('MULTIPLY',zz,mature,'Cross the former horizontal edge gradually')
shifted=N.vec('SCALE',(0.,0.,1.),height,'Real vertical change in the collar slope')
funded=N.fit(N.node('GeometryNodeInputSceneTime','The graft already owns its young roots').outputs['Frame'],204.,337.,'Keep the earliest measured junctions intact')
N.end(N.vec('SCALE',N.vec('ADD',spread,shifted,'Blend radial and vertical parts into the same trunk'),funded,'After the collar roots are established'))
# Store only in the modifier’s output. Switching it off restores the
# same untouched control cage and the original crease values exactly.
before=N.o.links[0].from_socket
original=N.node('GeometryNodeInputNamedAttribute','Original graft crease')
original.data_type='FLOAT';original.inputs['Name'].default_value='crease_edge'
n=N.node('GeometryNodeStoreNamedAttribute','Keep the graft but make the transition gradual')
n.domain='EDGE';n.data_type='FLOAT';n.inputs['Name'].default_value='crease_edge'
N.set(n.inputs['Geometry'],before)
N.set(n.inputs['Value'],N.calc('SUBTRACT',original.outputs['Attribute'],N.calc('MULTIPLY',N.get('edge_relax'),funded,'Do not relax juvenile graft'),'Ease old hard bands only'))
N.set(N.o,n.outputs[0])
mod=T.modifiers.new('Rootflare | broad continuous collar','NODES');mod.node_group=N.G;T.modifiers.move(len(T.modifiers)-1,0)
def rim_meta(o):
 # Strongest at the previously round middle ring; no influence at tip.
 v=co(o.data.shape_keys.key_blocks[-1].data).reshape(8,8,3)
 ed=v.mean(1)
 outward=ed[6,:2]-ed[1,:2];outward=outward/np.linalg.norm(outward)
 a=(v-ed[:,None,:]).reshape(-1,3)
 crest=np.clip((a[:,2]/.074)+.49,0,1)
 weights=np.repeat([0.,.56,.96,.78,.26,.0,.0,.0],8)
 lateral=np.array([-outward[1],outward[0]])
 side=np.abs(a[:,:2]@lateral)
 slide=weights*(.57+.43*crest)*.056
 raised=np.repeat([0.,.31,.77,1.,.19,.0,.0,.0],8)*crest*.063
 bulge=weights*.23*np.minimum(1.,side/.045)
 offset=np.c_[-slide[:,None]*outward,raised]
 offset[:,:2]-=bulge[:,None]*(a[:,:2]@lateral)[:,None]*lateral
 mass=np.repeat(np.asarray([.74,.96,1.,1.,.82,.5,.32,.12]),8)
 # Rays under the soil and the three outer root sections are locked.
 offset[-24:]=0.
 p=(offset*mass[:,None])
 assign(o.data,'tongue_delta','FLOAT_VECTOR',p)
 burial=np.repeat([0.,0.,0.,0.,.37,.785,1.,1.],8)
 assign(o.data,'root_guide','FLOAT',burial)
 return dict(id=o.name,eligible=32,moved=int(np.any(p!=0,axis=1).sum()),maximum_design_delta_mm=round(float(np.linalg.norm(p,axis=1).max()*1000),4),
   outward=outward.tolist(),mature_terminal_vertices_fixed=24,young_tip_method='Vertical approach to soil only',original_curve='Foundation / Collar growth')
J=Graph('Rootflare | seat the six original shoulders','Keep all original rooting ends')
p0,p7=J.sample(48,J.p),J.sample(56,J.p)
ext=J.vec('SUBTRACT',p0,p7,'Actual growth length of this root')
sq=J.vec('DOT_PRODUCT',ext,ext,'Root reference span')
c=J.fit(sq,.0003,.013,'Soft offset increases as its root actually develops')
a=J.fit(J.node('GeometryNodeInputSceneTime','Native childhood').outputs['Frame'],204.,337.,'Retain all early contacts on the graft')
spent=J.calc('MULTIPLY',c,a,'The original shoulder already has its own rate of growth')
socket=J.node('ShaderNodeSeparateXYZ','Elevation of the actual outer root ring')
J.set(socket.inputs[0],J.sample(56,J.p))
p0=socket.outputs['Z']
need=J.calc('ADD',p0,.011,'Reach below the existing grade')
need=J.calc('MAXIMUM',need,0.,'Do not modify already buried ends')
ready=J.fit(J.node('GeometryNodeInputSceneTime','The original roots reach the soil as they emerge').outputs['Frame'],127.,210.,'Smoothly seat the early root ends under the grass')
dip=J.calc('MULTIPLY',J.calc('MULTIPLY',need,ready,'Developing roots settle beneath the surface'),J.get('root_guide'),'Only the distal four rings')
below=J.vec('SCALE',(0.,0.,-1.),dip,'No horizontal move; keep the real rooting radius')
J.end(J.vec('ADD',J.vec('SCALE',J.get('tongue_delta','FLOAT_VECTOR'),spent,'Draw the rounded shoulders into their own collar'),below,'Grounded root progression'))
roots=[rim_meta(o)for o in R]
for o in R:
 mod=o.modifiers.new('Rootflare | lower shoulder','NODES');mod.node_group=J.G;o.modifiers.move(len(o.modifiers)-1,0)
assert digest(src)==he
S['flare_base']='a07ab638ae0033548570f8ad7b4151ed712b773f'
S['revision']='Rootflare'
S['flare_about']='Same Yoshino; reversible pre-subdivision corrections only on the graft rings, basal flares and six root shoulders. The parent shapes, ground and seasonal organs stay intact.'
D.texts.new('Rootflare | where the root meets the bark').write(S['flare_about'])
record=dict(source=src.name,source_sha256=he,output=out.name,base=S['flare_base'],
    target='TRUNK',shoulders=roots,attached_to_main=264,original_creases_softened=count,tissue_chart='Original cork chart still carried by mesh',
    touched_stem_vertices=int(((w!=0)|(lift!=0)).sum()),nondestructive=True,juvenile_preservation_frames=[1,127],activation_window=[204,337],early_root_soil_plane_m=0.,early_tip_transition=[127,210],
    mode='SampleIndex moves original geometry before existing subdivision and bark, no change to the saved cage positions or growth controller.')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)
receipt.write_text(json.dumps(record,indent=2))
print('ROOTFLARE saved',out.name,len(roots),'roots',flush=True)
