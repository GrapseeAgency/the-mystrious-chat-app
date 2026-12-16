"""Forkline • re-fair the old branch shoulder and its matching trunk lip."""
import bpy, sys, json, hashlib, numpy as np
from pathlib import Path
OUT=Path(sys.argv[sys.argv.index('--')+1]);OUT.mkdir(exist_ok=True,parents=True)
SRC='96042095f7d9685d19d7ef55b5e44ddec526a638c0296aee92f39d95c13266a2'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(bpy.data.filepath)==SRC
ID='trunk-lateSkirtLeft'
BRANCH={
 'Lower apron':{'Value':.775},
 'Smooth shoulder':{'From Max':2.435},
 'Crown line':{'Value_001':.505},
 'Cambial roll':{'From Max':.477},
 'Swelling':{'Value':.196},
 'Lip':{'Value':.047},
 'A soft trough':{'From Min':.028,'From Max':.328},
 'Yield with the grain':{'To Min':.085,'To Max':.157}
}
TRUNK={
 'load below':{'To Min':.775,'To Max':1.396},
 'union with parent':{'From Max':1.252},
 'local allowance':{'Value_001':.174},
}
def change(n,sets,prefix=''):
 d=[]
 for key,p in sets.items():
  node=n.nodes[prefix+key]
  for attr,new in p.items():
   x=next(i for i in node.inputs if i.identifier==attr)
   assert not x.is_linked,(node.name,attr)
   d.append(dict(node=node.name,socket=attr,before=float(x.default_value),after=new))
   x.default_value=new
 return d
def grain_follow(g):
 n=g.nodes;L=g.links
 def node(t,label,pos):
  a=n.new(t);a.name=a.label=label;a.location=pos;return a
 def link(value,socket):
  if isinstance(value,bpy.types.NodeSocket):L.new(value,socket)
  else:socket.default_value=value
 def v(op,label,a,b,pos):
  x=node('ShaderNodeVectorMath',label,pos);x.operation=op;link(a,x.inputs[0])
  if b is not None:link(b,x.inputs['Scale']if op=='SCALE'else x.inputs[1])
  return x.outputs['Value']if op in ('DOT_PRODUCT','LENGTH')else x.outputs[0]
 def m(op,label,a,b,pos):
  x=node('ShaderNodeMath',label,pos);x.operation=op;link(a,x.inputs[0]);link(b,x.inputs[1]);return x.outputs[0]
 p=n['Old position'].outputs['Position']
 P=n['Parent stem'].outputs['Geometry'];W=n['Branch surface'].outputs['Normal']
 Y=node('GeometryNodeSampleNearestSurface','Original parent guide: local bark normal',(248,-895));Y.data_type='FLOAT_VECTOR'
 link(P,Y.inputs['Mesh']);link(W,Y.inputs['Value']);link(p,Y.inputs['Sample Position'])
 G=Y.outputs['Value']
 F=node('ShaderNodeMapRange','Close to the existing seat',(540,-1160))
 F.clamp=True;F.interpolation_type='SMOOTHERSTEP';F.inputs['From Min'].default_value=.015;F.inputs['From Max'].default_value=.716
 F.inputs['To Min'].default_value=.54;F.inputs['To Max'].default_value=0.
 link(n['Taper'].outputs[0],F.inputs['Value'])
 # Do not fold the parent-facing skin back over itself on the hidden side.
 align=v('DOT_PRODUCT','Same-facing bark surfaces',G,W,(560,-945))
 gate=m('MAXIMUM','No flip under the union',align,0.,(746,-917))
 weight=m('MULTIPLY','Follow the actual bark ridge beside the seat',gate,F.outputs['Result'],(947,-1041))
 one=m('SUBTRACT','Keep the older branch grain',1.,weight,(1125,-1200))
 move=v('ADD','Continuous direction between bark surfaces',v('SCALE','Original branch direction',W,one,(1285,-1250)),
      v('SCALE','Local direction of the parent',G,weight,(1310,-890)),(1495,-1060))
 direction=v('NORMALIZE','Same magnitude of soft shoulder push',move,None,(1695,-1041))
 b=n['Cork thickness'];L.new(direction,b.inputs[0])
 # Carry a limited guide-normal field into the existing bark bump only on
 # the near-contact region. This is shading, not a claim of a welded mesh.
 heel=n['The heel'].outputs['Attribute']
 A=node('ShaderNodeMapRange','Ignore back-curl on the underside',(750,-1370))
 A.clamp=True;A.interpolation_type='SMOOTHSTEP'
 A.inputs['From Min'].default_value=-.22;A.inputs['From Max'].default_value=.85
 link(align,A.inputs['Value'])
 shade=m('MULTIPLY','Soften light at the seat, not on the limb',F.outputs['Result'],
    m('MULTIPLY','Seat mask toward the actual parent',A.outputs['Result'],heel,(1050,-1400)),(1250,-1480))
 normal=node('GeometryNodeStoreNamedAttribute','Guide direction for the silver bark',(2110,-1000))
 normal.data_type='FLOAT_VECTOR';normal.domain='POINT';normal.inputs['Name'].default_value='Forkline guide normal'
 L.new(G,normal.inputs['Value'])
 strength=node('GeometryNodeStoreNamedAttribute','Light mixing near the old fork only',(2350,-989))
 strength.data_type='FLOAT';strength.domain='POINT';strength.inputs['Name'].default_value='Forkline light mixture'
 L.new(shade,strength.inputs['Value'])
 L.new(n['Living union'].outputs['Geometry'],normal.inputs['Geometry'])
 L.new(normal.outputs['Geometry'],strength.inputs['Geometry'])
 L.new(strength.outputs['Geometry'],n['New shoulder'].inputs[0])

def real_width(o,g,parent,r0):
 # The first raw 16-point ring remains the exact original ring. The weight
 # follows subdivision and native wind; a statistic reads the actual living
 # seat rather than applying a 25-year collar to the first small twig.
 marker='Forkline native heel ring'
 ww=np.zeros(len(o.data.vertices),'f');ww[:16]=1.
 o.data.attributes.new(marker,'FLOAT','POINT').data.foreach_set('value',ww)
 n=g.nodes;L=g.links
 def mk(tree,t,label,xy):
  x=tree.nodes.new(t);x.label=x.name=label;x.location=xy;return x
 def connect(tree,v,s):
  if isinstance(v,bpy.types.NodeSocket):tree.links.new(v,s)
  else:s.default_value=v
 def F(tree,k,label,a,b,P):
  x=mk(tree,'ShaderNodeMath',label,P);x.operation=k
  connect(tree,a,x.inputs[0]);connect(tree,b,x.inputs[1]);return x.outputs[0]
 baseline=n['Bough after wind'].outputs['Geometry']
 Z=n['Old position'].outputs['Position']
 H=mk(g,'GeometryNodeInputNamedAttribute','Original root-ring weight',(-450,-1550))
 H.data_type='FLOAT';H.inputs['Name'].default_value=marker
 use=F(g,'GREATER_THAN','Only the actual existing heel',H.outputs['Attribute'],.82,(-225,-1590))
 def stat(tree,tp,label,geom,value,mask,P):
  x=mk(tree,'GeometryNodeAttributeStatistic',label,P)
  x.data_type=tp;x.domain='POINT'
  connect(tree,geom,x.inputs['Geometry']);connect(tree,value,x.inputs['Attribute'])
  if mask is not None:connect(tree,mask,x.inputs['Selection'])
  return x.outputs['Mean']
 A=stat(g,'FLOAT_VECTOR','Center of the live old heel',baseline,Z,use,(0,-1530))
 d=mk(g,'ShaderNodeVectorMath','Radius in the existing living pose',(270,-1560));d.operation='DISTANCE'
 L.new(Z,d.inputs[0]);L.new(A,d.inputs[1])
 width=stat(g,'FLOAT','Live heel radius, not mature design radius',baseline,d.outputs['Value'],use,(520,-1520))
 cap=F(g,'MULTIPLY','Collar scales to the actual wood in this season',width,.31,(820,-1640))
 safe=F(g,'MAXIMUM','Finite soft limit at dormant twig',cap,.0000001,(1045,-1640))
 stem=n['Bark turns in'].outputs[0]
 k=F(g,'DIVIDE','Pressure relative to present wood',stem,safe,(1230,-1650))
 power=F(g,'POWER','Gentle saturation rather than a hard cutoff',k,4.,(1430,-1670))
 plus=F(g,'ADD','Smooth onset and taper',power,1.,(1600,-1690))
 curve=F(g,'POWER','No new corner where reserve begins',plus,.25,(1830,-1650))
 normal=F(g,'DIVIDE','Current wood limits the existing rise',stem,curve,(2025,-1650))
 L.new(normal,n['Union rise'].inputs['Value'])
 z=mk(g,'GeometryNodeStoreNamedAttribute','Expose the measured live fork gauge',(1535,-2000))
 z.data_type='FLOAT';z.domain='POINT';z.inputs['Name'].default_value='Forkline live heel'
 L.new(n['Parent gap'].outputs['Geometry'],z.inputs['Geometry']);L.new(width,z.inputs['Value'])
 L.new(z.outputs['Geometry'],n['Living union'].inputs['Geometry'])
 # The old matching trunk already reads this branch. The stronger shoulder
 # grows progressively with its measured radius, not the fixed final radius.
 base=parent.nodes[ID+' / after pressure'].outputs['Geometry']
 q=mk(parent,'GeometryNodeInputNamedAttribute','Branch’s actual live heel',(1060,-3800))
 q.data_type='FLOAT';q.inputs['Name'].default_value='Forkline live heel'
 measured=stat(parent,'FLOAT','Track the same growing branch',base,q.outputs['Attribute'],None,(1260,-3800))
 u=mk(parent,'ShaderNodeMapRange','Widen only as this branch fills',(1490,-3820))
 u.clamp=True;u.interpolation_type='SMOOTHERSTEP'
 u.inputs['From Min'].default_value=.008;u.inputs['From Max'].default_value=max(.03,r0*.85)
 parent.links.new(measured,u.inputs['Value'])
 for nm,sock,old,new in [('load below','To Max',1.33,1.396),('union with parent','From Max',1.046,1.252),('local allowance','Value_001',.157,.174)]:
  b=F(parent,'MULTIPLY','Seasonal fork difference • '+nm,u.outputs['Result'],new-old,(1720,-3830))
  c=F(parent,'ADD','Inherited support plus mature reserve • '+nm,b,old,(1940,-3830))
  parent.links.new(c,next(k for k in parent.nodes[ID+' / '+nm].inputs if k.identifier==sock))
def fair_parent_only(g):
 N=g.nodes;L=g.links
 x=N[ID+' / stem contribution'].outputs[0]
 links=[a.to_socket for a in x.links]
 blur=N.new('GeometryNodeBlurAttribute');blur.data_type='FLOAT'
 blur.label=blur.name='Ease only this limb’s shoulder into the trunk';blur.location=(3320,13)
 blur.inputs['Iterations'].default_value=3;blur.inputs['Weight'].default_value=.83
 L.new(x,blur.inputs['Value'])
 def f(op,name,a,b,xy):
  n=N.new('ShaderNodeMath');n.operation=op;n.name=n.label=name;n.location=xy
  for j,v in enumerate((a,b)):
   if isinstance(v,bpy.types.NodeSocket):L.new(v,n.inputs[j])
   else:n.inputs[j].default_value=v
  return n.outputs[0]
 a=f('MULTIPLY','Retain most of the real shoulder',x,.62,(3490,17))
 b=f('MULTIPLY','Gentle support falloff',blur.outputs['Value'],.38,(3490,-178))
 q=f('ADD','Original heel with a softer falloff',a,b,(3650,13))
 for dst in links:L.new(q,dst)
def bark_shade():
 stock=bpy.data.materials['Silver Skin • living bark'];stock.use_fake_user=True
 fresh=stock.copy();fresh.name='Silver Skin • grain turns into this fork'
 T=fresh.node_tree;L=T.links
 def n(kind,label,where):
  x=T.nodes.new(kind);x.name=x.label=label;x.location=where;return x
 a=n('ShaderNodeAttribute','Guide in the original branch space',(-390,-700));a.attribute_name='Forkline guide normal'
 w=n('ShaderNodeAttribute','Blend only near the standing wood',(-390,-935));w.attribute_name='Forkline light mixture'
 x=n('ShaderNodeVectorTransform','Guide in render space',(-170,-675));x.vector_type='NORMAL';x.convert_from='OBJECT';x.convert_to='WORLD'
 L.new(a.outputs['Vector'],x.inputs['Vector'])
 source=n('ShaderNodeNewGeometry','Original bark shading normal',(-175,-882))
 mix=n('ShaderNodeMixRGB','Feather light along the existing shoulder',(36,-658))
 L.new(w.outputs['Fac'],mix.inputs[0]);L.new(source.outputs['Normal'],mix.inputs[1]);L.new(x.outputs['Vector'],mix.inputs[2])
 N=n('ShaderNodeVectorMath','Renormalize the joined light direction',(275,-672));N.operation='NORMALIZE';L.new(mix.outputs[0],N.inputs[0])
 bump=T.nodes['Thin skin only • no displacement'];assert not bump.inputs['Normal'].is_linked
 L.new(N.outputs[0],bump.inputs['Normal'])
 return fresh
V=bark_shade()
def saved_group(obj,modifier,newname):
 m=obj.modifiers[modifier];stock=m.node_group;stock.use_fake_user=True
 clone=stock.copy();clone.name=newname;m.node_group=clone
 return stock,clone
res=[]
for s in bpy.data.scenes:
 if not s.name.startswith(('01','04')):continue
 tag=s.name[:2]
 branch=next(o for o in s.objects if o.get('V67 ID')==ID)
 trunk=next(o for o in s.objects if o.get('V67 ID')=='trunk')
 G0,B=saved_group(branch,'Union • contact with trunk','Forkline '+tag+' • shoulder along the original fork')
 P0,P=saved_group(trunk,'Axil • bearing the weight','Forkline '+tag+' • wider support from existing trunk')
 a=change(B,BRANCH);b=change(P,TRUNK,prefix=ID+' / ')
 grain_follow(B)
 real_width(branch,B,P,float(G0.nodes['First ring radius'].outputs[0].default_value))
 fair_parent_only(P)
 assert branch.data.materials[0].name=='Silver Skin • living bark'
 branch.data.materials[0]=V
 # The upper shoot, trunk clock, references and stock materials keep the same coordinates.
 s['Edition']='Forkline • Budwood continued'
 s['Forkline provenance']='GrapseeAgency/the-mystrious-chat-app @ 4c3d1886f118de1e451346cc5fddfa7affdfe2dd'
 s['Forkline input SHA256']=SRC
 r=dict(pose=tag,branch=branch.name,trunk=trunk.name,first_original_branch_year=int(branch['first sampled age']),
        unchanged_dimensions=dict(branch_ring_nodes=len(branch.data.vertices),trunk_ring_nodes=len(trunk.data.vertices),
                                  stored_branch_radius_m=float(G0.nodes['First ring radius'].outputs[0].default_value)),
        original_child_group=G0.name,original_parent_group=P0.name,child_group=B.name,parent_group=P.name,
        child_changes=a,parent_changes=b,live_child_curve="Smooth radius cap remeasured from the original first ring",parent_response="Broader only as the actual branch fills")
 res.append(r)
 print(r,flush=True)
txt=bpy.data.texts.new('Forkline • same low branch')
txt.write('The previous Budwood anatomy, axial growth, planting poses, crop timing and bark material remain in their native scene. Only the old left-skirt branch contact group and the same branch contribution to its parent shoulder were adjusted. A broader, gentler comb of curvature from the guide stem into the child rounds the old lip; unrelated contributions are untouched. Original node groups and Silver Skin material remain present for instant reversal.')
bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('01'))
bpy.context.preferences.filepaths.save_version=0
dest=OUT/'Magnolia-Forkline.blend';assert not dest.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
s=dict(input_SHA256=SRC,master_SHA256=sha(dest),records=res,
 scope='Stock guide stem and live support references retained. Skin fairing changes a small part of the existing branch and its true parent; no new replacement geometry, raw mesh edits, or age/season changes.')
(OUT/'forkline-authoring.json').write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n')
print('Saved',dest.name,dest.stat().st_size,s['master_SHA256'],flush=True)
