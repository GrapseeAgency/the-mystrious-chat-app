"""Awase — the whole same Wisteria can unfold leaflet-by-leaflet after training.

Adds one editable, remove-to-disable modifier to only the inherited adult pinnae.
All timing is sampled from their own published birth and folding channels.
The already detailed cutting and juvenile pinnae are unchanged.
"""
import bpy,numpy as np,math,hashlib,json,os,re
from pathlib import Path
from collections import Counter
D=bpy.data;s=bpy.context.scene
PARENT='2a9f0d26be36554b730f44b9b0866e9eed573cf38da9250880cf1e16697d1d48'
COMMIT='2e15fa0829b5780c6c5b1332a5451a6c7e909bb5'
MOD='Awase · pinnae release across the rachis'
ATTR='Awase · compressed unfolding vector'
LABELS=('Training','First adult spring','Next adult spring')
with open(D.filepath,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==PARENT
assert s.name.startswith('Nokori R2 •') and [s.frame_start,s.frame_end]==[1,1092]
def get(x,k):
 a=x.animation_data
 return a.action.fcurves.find(k)if a and a.action else None
def arr(x):
 a=np.empty((len(x),3),'f'); x.foreach_get('co',a.ravel());return a
def val(x):
 return x.outputs[0] if isinstance(x,bpy.types.Node) else x
N=D.node_groups.new(MOD,'GeometryNodeTree'); N.is_modifier=True
N.description='A light transient unfolding wave across each old pinna. No scale, age, topology, hinge or season is replaced.'
N.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
N.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
sock=[]
for lbl in LABELS:
 for n,default in [(' onset',5000.),(' length',40.)]:
  q=N.interface.new_socket(name=lbl+n,in_out='INPUT',socket_type='NodeSocketFloat');q.default_value=default;q.min_value=1;q.max_value=10000
  q.description='Estimated from this exact leaf’s existing reveal and partial fold; does not retime the original animation.'
  sock.append(q.identifier)
i=N.nodes.new('NodeGroupInput');o=N.nodes.new('NodeGroupOutput')
i.location=(-1120,60);o.location=(1320,85)
def bind(x,y):
 x=val(x)
 if isinstance(x,bpy.types.NodeSocket):N.links.new(x,y)
 else:y.default_value=x
def m(name,op,x,y=0.,loc=None):
 n=N.nodes.new('ShaderNodeMath');n.operation=op;n.label=name;bind(x,n.inputs[0]);bind(y,n.inputs[1])
 if loc:n.location=loc
 return n.outputs[0]
T=N.nodes.new('GeometryNodeInputSceneTime');T.location=(-1120,-380)
a=N.nodes.new('GeometryNodeInputNamedAttribute');a.data_type='FLOAT_COLOR';a.inputs['Name'].default_value=ATTR;a.location=(-1200,400)
sep=N.nodes.new('FunctionNodeSeparateColor'); sep.mode='RGB';sep.location=(-930,400);bind(a.outputs['Attribute'],sep.inputs[0])
t=m('Position on this compound leaf','SUBTRACT',sep.outputs['Alpha'],.22,(-703,300))
t=m('Rachis to terminal blade','DIVIDE',t,.70,(-530,300))
protect=m('Never shift any attachment or rachis','GREATER_THAN',sep.outputs['Alpha'],.10,(430,380))
# Same early-first direction as the master young fold. Small lateral and
# developmental variation lives in the measured authored gates of each leaf.
rank=m('Basal blades start first; distal blades hold a little','SUBTRACT',.58,t,(-340,300))
def env(idx):
 y=-160-idx*330
 a=m('Time since this exact leaf began unfolding','SUBTRACT',T.outputs['Frame'],i.outputs[1+idx*2],(-930,y))
 u=m('Normalized emergence','DIVIDE',a,i.outputs[2+idx*2],(-740,y))
 u=m('Begin without a jump','MAXIMUM',u,0.,(-550,y))
 u=m('Return to the exact older leaf','MINIMUM',u,1.,(-370,y))
 v=m('Both endpoints are flat','SUBTRACT',1.,u,(-200,y-100))
 bell=m('Rounded release pulse','MULTIPLY',u,v,(-20,y))
 return m('Smooth native motion, no step switch','MULTIPLY',bell,bell,(160,y))
g=[env(n)for n in range(3)]
h=m('Only the existing flushes','ADD',m('Join training and adult spring','ADD',g[0],g[1],(363,-350)),g[2],(560,-350))
# Envelope peak=1/16; peak nominal coefficient is .34 times signed rank.
h=m('Restrained phase offset','MULTIPLY',h,5.44,(749,-350))
h=m('Local leaflet response','MULTIPLY',h,rank,(919,-230))
f=N.nodes.new('ShaderNodeCombineXYZ');f.location=(200,600)
for j,v in enumerate(('Red','Green','Blue')):
 a0=m('Decode local delta component','SUBTRACT',sep.outputs[v],.5,(-694,790-j*150))
 a0=m('Decode signed displacement in metres','MULTIPLY',a0,.42,(-450,790-j*150));bind(a0,f.inputs[j])
w=N.nodes.new('ShaderNodeVectorMath');w.operation='SCALE';w.location=(1080,540);bind(f.outputs[0],w.inputs['Vector']);bind(h,w.inputs['Scale'])
n=N.nodes.new('GeometryNodeSetPosition');n.location=(1125,135);bind(i.outputs['Geometry'],n.inputs['Geometry'])
alive=m('Zero phase = exact input geometry','ABSOLUTE',h,loc=(925,240))
move=m('At an active growth moment','GREATER_THAN',alive,.000001,(1088,330))
bind(m('Local leaflet blade only','MULTIPLY',move,protect,(1125,630)),n.inputs['Selection']);bind(w.outputs['Vector'],n.inputs['Offset']);bind(n.outputs['Geometry'],o.inputs['Geometry'])
def state(o):
 a=get(o,'scale')
 g=get(o,'hide_render')
 k=o.data.shape_keys
 b=get(k,'key_blocks["Folded primordium"].value')
 if not a or not g or not b:return {}
 out={}
 for p in g.keyframe_points:
  t=float(p.co.x)
  if p.co.y>.5 or not (255<=t<=1055):continue
  if not 0<=a.evaluate(t)<=.06 or b.evaluate(t)<.74:continue
  if t<530:i=0
  elif 605<t<740:i=1
  elif 980<t:i=2
  else:continue
  # Length depends on that actor’s existing relaxation age (first reaches .28).
  cross=next((d for d in np.arange(.5,86.,.5) if b.evaluate(t+float(d))<=.28),None)
  if cross is None or cross<=4.:continue
  q=int.from_bytes(hashlib.sha256((o.name+' '+str(i)).encode()).digest()[:2],'little')/65535.
  begin=t+(.7+1.6*q if i==0 else 1.+2.7*q)
  length=max(7.5,float(cross)*(.79+.09*q))
  assert i not in out
  out[i]=(begin,length,t,round(float(cross),3))
 return out
A={};C=Counter();meshes=set();stats=[]
for b in sorted(s.objects,key=lambda o:o.name):
 if 'Leaflets' not in b or b.type!='MESH' or 'Ibuki attachment intervals'in b or 'Nokori · real first autumn donor'in b:continue
 X=b.data;K=X.shape_keys
 if not K or 'Mizue • opening pairs'in K.key_blocks:continue
 g=state(b)
 if not g:continue
 Nleaf=int(b['Leaflets']);start=len(X.vertices)-61*Nleaf
 assert start in (60,65,70),(b.name,X.name,X.users)
 made=X.name in meshes
 meshes.add(X.name)
 F=arr(K.key_blocks['Full form'].data);P=arr(K.key_blocks['Folded primordium'].data)
 V=F-P
 colors=np.zeros((len(F),4),'f');colors[:,:3]=.5
 assert (ATTR in X.color_attributes)==made
 Rf,Rp=F[:start],P[:start]
 for i0 in range(Nleaf):
  ids=slice(start+61*i0,start+61*(i0+1));f,p=F[ids],P[ids]
  near=np.linalg.norm(f[:,None,:]-Rf[None,:,:],axis=2).min(1)
  nearP=np.linalg.norm(p[:,None,:]-Rp[None,:,:],axis=2).min(1)
  central=np.argsort(near)[:4]
  # Avoid dragging a petiolule. Connect only the lamina's measured native
  # fold direction, relative to the original near-rachis hinge.
  d=(f-p)-np.median((f-p)[central],axis=0)
  span=max(.024,float(np.quantile(near,.85)))
  dist=np.minimum(near,nearP)
  z=np.clip((dist-max(.0075,span*.18))/max(.015,span*.64),0.,1.)
  z=z*z*(3.-2.*z)
  delta=(d*z[:,None])
  weights=delta/.42
  assert np.max(np.abs(weights))<.47,(b.name,i0,float(np.max(np.abs(weights))))
  colors[ids,:3]=.5+weights
  rank=i0//2 /max(1,Nleaf//2)
  if i0<Nleaf-1:rank=np.clip(rank+(-.023 if i0%2==0 else .03),0,1)
  colors[ids,3]=np.where(z>.00005,.22+.70*rank,0.)
 if not made:
  c=X.color_attributes.new(name=ATTR,type='BYTE_COLOR',domain='POINT')
  c.data.foreach_set('color',colors.ravel())
 count=int((colors[:,3]>0).sum())
 assert 0<count<len(colors) and not np.any(colors[:start,3])
 mx=float(np.max(np.linalg.norm((colors[:,:3]-.5)*.42,axis=1)))
 assert .003<mx<.133,(b.name,mx)
 stats.append(mx)
 c=X.color_attributes[ATTR]; b.modifiers.new(MOD,'NODES');mod=b.modifiers[MOD];mod.node_group=N
 b.modifiers.move(len(b.modifiers)-1,0)
 for j in range(3):
  for d in range(2):mod[sock[2*j+d]]=float(g[j][d]if j in g else (5000.,40.)[d])
 for j in g:C[LABELS[j]]+=1
 A[b.name]=dict(support=b.parent.name if b.parent else None,mesh=X.name,leaflet_count=Nleaf,vertices=len(F),rachis_vertices=start,affected_vertices=count,
                maximum_local_unit_delta_mm=round(mx*1000,4),windows={LABELS[i]:[round(z,6)for z in q]for i,q in g.items()})
print('AWASE NATIVE',len(A),dict(C),'max vector mm',max(stats)*1000.,flush=True)
assert len(A)==716 and [C[x]for x in LABELS]==[635,701,710]
statefile=os.getenv('AUTHOR','tmp/awase-author.json')
Path(statefile).write_text(json.dumps(dict(parent_commit=COMMIT,parent_sha256=PARENT,modifier=MOD,attribute=ATTR,actors=len(A),counts=dict(C),sockets=sock,scope='Only release of inherited adult pinnae in active growth windows. No new flowers, years, scale keys, fall routes, support, seasonal clocks, or scenes.',edits=A),ensure_ascii=False,indent=2)+'\n')
s.name='Awase • Japanese wisteria'
s['Awase native basis']=COMMIT
s['Awase note']='The existing young shoots retain their separate Mizue opening. Later blades now begin to open in uneven pinna pairs along their original central leaf vein, at the same existing leaf seat.'
q=D.texts.new('Awase | The gesture returns')
q.write('AWASE\n\nAn additive continuation of exact Nokori R2 '+COMMIT+'. Original vine, rails, soil, cameras, motion, ground litter and review scene remain. The existing later foliage wakes in loose pairs without moving its attachment. The colour attribute stores compact per-vertex fold offset and stem-to-tip order. The visual timing is authored, not measured liana growth.\n')
bpy.context.preferences.filepaths.save_version=0
if os.getenv('NOSAVE')!='1':
 target=Path(os.environ['TARGET']).resolve(); assert not target.exists()and str(target)!=D.filepath
 bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
