"""Uneven autumn: locally timed native pigmentation on the same attached original blade."""
import sys,json,hashlib
from pathlib import Path
import bpy
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import Nodes
D=bpy.data;S=bpy.context.scene
TITLE='Yoshino · Before the Leaves Let Go'
PARENT='9651710f2bfd3d97660fbe8a6a27b410e61a8e65'
BASE={'Yoshino-The-Last-Drift-Studio.blend':'ff37f74dc2ec466a2715c740df2efbc0318c06500b976e1557366bbdaa90b461',
      'Yoshino-The-Last-Drift-Profile.blend':'dcab3b4f3f66b6d282909e354f9fc2036f8bb23d8bfa37497c6cc8df70c14715'}
BANKS={'04 • Leaf fans':35521,'06 • Whip and scaffold foliage':1398,'07 • Copper terminal flush':5,
 'Fan | alternate blades':8972,'Nurse wood | alternating serrate blades':841,'Short shoots | alternate foliage':751,'Renewal | petioles and blades':6347}
GROUP='Before the Leaves Let Go | '
OUT='yoshino_attached_autumn_clock_shift'
EXPOSURE='yoshino_original_leaf_exposure'
C='D | Serrate blades with petiole'
def sha(path):
 with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def linked(s):
 assert len(s.links)==1,(s.name,len(s.links));return s.links[0].from_socket
def patched_group(old):
 g=old.copy();g.name=GROUP+old.name.removeprefix('The Shape of a New Leaf | ')
 old.use_fake_user=True;g['attached_autumn_original_group']=old.name
 g.description='Original blade, fixed attachment and original abscission. Attached patches turn at different rates, while each prior flying/settled leaf keeps its inherited shade and material progression.'
 K=Nodes(g);N=g.nodes
 inst=N['Instance on Points'];flow0=linked(inst.inputs['Points']);g0=N['Group Input'].outputs['Geometry'];before=[x.to_socket for x in g0.links]
 assert before and N['Map Range.004'].label=='Variable flight • leaves'
 clock=N['Value'].outputs[0];oldp=N['Map Range.004'].outputs['Result'];approach=N['Math.015'].outputs[0]
 assert linked(N['Map Range.004'].inputs['Value'])==N['Math.015'].outputs[0]
 def M(op,a,b,label,i):
  return K.math(op,a,b,label,5700+220*(i//5),-950-240*(i%5))
 def R(a,l,h,x,y,label,i):
  return K.map(a,l,h,x,y,label,5700+220*(i//5),-950-240*(i%5))
 p=K.add('GeometryNodeInputPosition','The original leaf seat before any wind or release',5230,-1120).outputs[0]
 side=K.vector('DOT_PRODUCT',p,(.57,-.73,.20),'Exposure varies across the same irregular crown',5420,-1120)
 broad=R(side,-1.55,3.0,0.,1.,'Broad exposure across the original branch positions',0)
 noise=K.add('ShaderNodeTexNoise','Neighbouring leaves in the same crown pockets',5420,-1430)
 K.feed(p,noise.inputs['Vector']);noise.inputs['Scale'].default_value=.71
 noise.inputs['Detail'].default_value=1.20;noise.inputs['Roughness'].default_value=.58
 cup=R(noise.outputs['Fac'],.24,.77,0.,1.,'Clustered transition, not a random orange speck on each leaf',1)
 salt=N['Named Attribute.003'].outputs['Attribute']
 edge=R(salt,.02,.98,0.,1.,'A little difference between neighboring blades',2)
 value=M('ADD',M('MULTIPLY',broad,.48,'Broad canopy exposure',5),
  M('ADD',M('MULTIPLY',cup,.43,'Branch-sized pockets',3),M('MULTIPLY',edge,.09,'Natural tip-to-tip difference',4),
   'Mostly a shared local transition',6),'Combined exposure of original native seat',7)
 raw=R(value,.19,.82,1.,.02,'Sheltered leaves retain green fractionally longer',8)
 a=K.store(g0,EXPOSURE,raw,'Save the old seat exposure before any motion',6300,-1570)
 for s in before:K.feed(a,s)
 # The old per-leaf release clock continues unaltered. The signed before/after gain is
 # already gone before the native .810 abscission threshold.
 read=K.attr(EXPOSURE,'Attached autumn seed at this same petiole',6580,-1930)
 start=R(clock,.52,.60,0.,1.,'Prepared before the painted autumn phase; no spring or summer shift',10)
 end=R(clock,.92,.97,1.,0.,'Retire the same field as the old crown sheds',11)
 hold=R(approach,.708,.807,1.,0.,'Come into the previous gold while the leaf still has the same attachment',12)
 mix=M('MULTIPLY',start,end,'Only the existing autumn handover',14)
 mix=M('MULTIPLY',mix,hold,'Settled leaf and old flight never receive the attached tone',15)
 c=M('MULTIPLY',mix,read,'Retardation strength within the inherited pigment graph',16)
 c=M('MAXIMUM',0.,c,'Never allow a floating-point underflow to advance pigment',17)
 c=M('MINIMUM',1.,c,'Keep native transition strength within its explicit bound',18)
 phase=K.store(flow0,OUT,c,'Send only the pigment-delay strength to the original leaf instance',6850,-1560)
 K.feed(phase,inst.inputs['Points'])
 return g
def patched_material(old):
 m=old.copy();m.name=GROUP+old.name.removeprefix('Yoshino | ')
 m['attached_autumn_original_material']=old.name;old.use_fake_user=True
 G=m.node_tree;K=Nodes(G);N=G.nodes
 add=N['Math.029'];base=N['Value'].outputs[0]
 assert add.label=='Loss of green advances' and linked(add.inputs[1])==base
 n=K.add('ShaderNodeAttribute','Shelter on this same originally attached leaf',-2050,-1470)
 n.attribute_name=OUT;n.attribute_type='INSTANCER'
 a=n.outputs['Fac']
 exponent=K.math('MULTIPLY',a,2.42,'Shelter delays, never advances, the native pigment change',-1820,-1470)
 exponent=K.math('ADD',1.,exponent,'Retardation is a monotone power of the original autumn progress',-1600,-1470)
 t=K.map(base,.07,1.055,0.,1.,'Only through the known original color change',-1820,-1740,curve='LINEAR')
 held=K.math('POWER',t,exponent,'A protected branch keeps its living colors a little longer',-1380,-1470)
 delta=K.math('SUBTRACT',held,t,'Exactly zero at original green and original fully turned color',-1160,-1470)
 delta=K.math('MULTIPLY',delta,.985,'Return to the same inherited original pigment scale',-940,-1470)
 gate=K.math('GREATER_THAN',a,1e-8,'Missing attribute leaves the original shader exactly as it was',-1160,-1740)
 delta=K.math('MULTIPLY',delta,gate,'No shade change on a previous litter leaf or nonselected organ',-720,-1470)
 shift=K.math('ADD',base,delta,'Keep all original climate, vein, pigment and dry color controls',-500,-1470)
 K.feed(shift,add.inputs[1])
 # The old live blade uses two independent authored upper/lower RGB key curves. In the
 # first trial, delaying only its procedural pigment value still let both base palettes
 # turn together across the tree. Preserve the original keys, and carry the exact same
 # old palette progression along the delayed phase, not an invented color overlay.
 A=old.node_tree.animation_data.action
 Fs={(f.data_path,f.array_index):f for f in A.fcurves}
 V=Fs[('nodes["Value"].outputs[0].default_value',0)]
 assert V.evaluate(1460)<.07<1.055<V.evaluate(1550),(old.name,V.evaluate(1460),V.evaluate(1550))
 times=[]
 for i in range(25):
  phase=i/24; y=.07+.985*phase
  lo,hi=1460.,1550.
  for _ in range(28):
   mid=(lo+hi)*.5
   if V.evaluate(mid)<y:lo=mid
   else:hi=mid
  assert abs(V.evaluate((lo+hi)*.5)-y)<2e-5
  times.append((phase,(lo+hi)*.5))
 for j,lab in enumerate(('RGB','RGB.001')):
  previous=N[lab].outputs[0]
  sinks=[q.to_socket for q in previous.links];assert len(sinks)==1
  path=f'nodes["{lab}"].outputs[0].default_value'
  C0=[Fs[(path,k)]for k in range(4)]
  curve=[(x,tuple(z.evaluate(f)for z in C0))for x,f in times]
  assert all(abs(y[3]-1.)<1e-5 and min(y[:3])>=0. for x,y in curve)
  y=-2370-j*520
  def ramp(field,label,x):
   B=K.add('ShaderNodeValToRGB',label,x,y)
   B.color_ramp.interpolation='LINEAR'
   B.color_ramp.elements[0].color=curve[0][1];B.color_ramp.elements[1].color=curve[-1][1]
   for p0,v in curve[1:-1]:B.color_ramp.elements.new(p0).color=v
   K.feed(field,B.inputs['Fac'])
   return B.outputs['Color']
  x0=ramp(t,'Original old palette stage on this leaf surface',-1700)
  x1=ramp(held,'The same old palette sampled at its delayed local stage',-1370)
  diff=K.vector('SUBTRACT',x1,x0,'Difference between two points on the same old pigment curve',-1030,y)
  diff=K.vector('SCALE',diff,gate,'Exact zero when the old moving or lit leaf is untouched',-820,y)
  tone=K.vector('ADD',previous,diff,'Retain the physically keyed old color and its local delay',-590,y)
  tone=K.vector('MAXIMUM',tone,(0.,0.,0.),'Bound undershoot without changing the keyed original midsummer clipping',-370,y)
  for q in sinks:K.feed(tone,q)
 m['attached_autumn_palette_samples_per_face']=25
 return m
def author(dst=None):
 p=Path(D.filepath);digest=sha(p);assert BASE[p.name]==digest
 frame,sub,camera=S.frame_current,S.frame_subframe,S.camera
 groups={};mods=[]
 for name,count in BANKS.items():
  o=D.objects[name];assert len(o.data.vertices)==count
  M=next(m for m in o.modifiers if m.type=='NODES'and m.node_group)
  old=M.node_group
  if old.name not in groups:groups[old.name]=patched_group(old)
  M.node_group=groups[old.name]
  mods.append(dict(bank=name,source_count=count,original_group=old.name,editable_successor_group=M.node_group.name))
 m={};slots=[];c=D.collections[C];assert len(c.objects)==22 and not len(c.children)
 for o in sorted(c.objects,key=lambda o:o.name):
  assert o.type=='MESH'
  for i,old in enumerate(o.data.materials):
   if old is None or not old.name.startswith('Yoshino | leaf flush '):continue
   if old.name not in m:m[old.name]=patched_material(old)
   o.data.materials[i]=m[old.name];slots.append([o.name,i,old.name,m[old.name].name])
 assert set(m)=={f'Yoshino | leaf flush {n:02d}'for n in range(10)}
 S.frame_set(frame,subframe=sub);S.camera=camera;bpy.context.view_layer.update()
 rec=dict(title=TITLE,previous_commit=PARENT,previous_body=p.name,previous_sha256=digest,banks=mods,original_template_material_slots=slots,
    exposure_coefficients=dict(canopy_side=.48,local_pocket=.43,individual=.09,native_shelter_weight_range=[.02,1.]),
    existing_season_envelope=[.52,.60,.92,.97],pigment_phase_bounds=[.07,1.055],maximum_delay_exponent=3.42,inherited_palette_samples_per_face_per_original_material=25,old_local_release_threshold=.810,exact_pigment_convergence_before_release=.807,original_leaf_approach_interval=[.708,.807],
    preserved='Original stem, blade, scales, motion, release, settled litter, spring scenes, color keys, camera positions and material textures. Shelter delays (never advances) the original color with a monotone power curve and both inherited key palettes, and smoothly passes through the previous value by release.')
 if dst:
  assert not dst.exists()
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(dst.resolve()),compress=True,check_existing=False)
  rec.update(output=dst.name,bytes=dst.stat().st_size,sha256=sha(dst))
 return rec
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:];assert a[0] in ('save','trial')
 d=Path(a[1])if a[0]=='save'else None
 r=author(d)
 if d:
  p=Path(a[2]);assert not p.exists();p.write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
 print('ATTACHED AUTUMN',a[0],len(r['banks']),sum(x['source_count']for x in r['banks']),flush=True)
