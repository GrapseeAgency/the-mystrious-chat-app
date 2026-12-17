"""What Spring Leaves: independently verified reconstruction from the exact Leaf Yield bodies.

The operative two-group weather/settle node recipe was retained in text from the
earlier work. The original saved Blender bytes and proofs are not distributed
by this reconstruction.
"""
import bpy, sys, json, hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import Nodes

D=bpy.data
S=bpy.context.scene
src=Path(D.filepath)
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0]
BASE='78c490aef4092113a7af781df1d9928ccc8189c5'
CHECKS={
 'Yoshino-Leaf-Yield-Studio.blend':'452358bdfe6dd1d469bed03f324bb0035ef3bac4ca731abcce646386f30e30f4',
 'Yoshino-Leaf-Yield-Profile.blend':'d5b181f8d16f6068b1941f09080ac6179c9d9f09ee843431653c3ae780f2053a'
}
TAG='spring_petal_weathering'
TARGET='Spring litter | weather after the landing'
source_names=('Yoshino • 05 • Scattered petals','Flight | Fan | falling petals')
banks=('05 • Scattered petals','Fan | falling petals','Renewal | their petal fall')
outputs=[]
def source(key):
 assert len(key.links)==1,(key,key.links)
 return key.links[0].from_socket

def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

source_sha=sha(src)
assert CHECKS[src.name]==source_sha

def work(old_name):
 old=D.node_groups[old_name]
 G=old.copy();G.name=TARGET+' | '+('fan' if old_name.startswith('Flight') else 'orchard')
 G['spring_litter_original']=old.name
 N=Nodes(G);V=G.nodes;w0=max(n.location.x for n in V)+260;h=min(n.location.y for n in V)-360
 def M(k,a,b,l,x=0,y=0):return N.math(k,a,b,l,w0+x,h+y)
 def R(a,lo,hi,v,b,l,x=0,y=0):return N.map(a,lo,hi,v,b,l,w0+x,h+y)
 phase=V['Math.001'].outputs[0];fr=V['Scene Time'].outputs['Frame']
 old_fade=V['Map Range.003'];glide=V['Map Range.001'];inst=V['Instance on Points']
 assert glide.label=='Longer glide • petals' and source(old_fade.inputs['Value'])==phase
 assert abs(glide.inputs['From Max'].default_value-.403)<1e-5
 assert abs(old_fade.inputs['From Min'].default_value-.433)<1e-5
 assert source(inst.inputs['Scale'])==V['Math.010'].outputs[0]
 before=source(inst.inputs['Points'])
 # Read the settled position of the original glide, not the in-crown source.
 assert before.node.name=='Set Position'
 Z=N.add('GeometryNodeInputPosition','Use the final original lawn position',w0,h+210).outputs[0]
 coast=N.vector('MULTIPLY',Z,(1.,1.,0.),'Read the existing ground plane',w0+200,h+212)
 radius=N.vector('LENGTH',coast,None,'Distance from the same fixed tree',w0+400,h+215)
 near=R(radius,.30,3.55,1.,0.,'Sheltered near the old trunk',600,230)
 yr=M('GREATER_THAN',fr,1567.,'Return is a different spring',0,-200)
 x=M('MULTIPLY',yr,.55,'Shift the windward dry patches next year',180,-220)
 y=M('MULTIPLY',yr,-.43,'Keeps settled positions, not the same fade map',170,-435)
 x2=N.xyz(x,y,0.,'A distinct second-spring exposure',w0+386,h-330)
 p=N.vector('ADD',coast,x2,'Only a weather exposure coordinate',w0+608,h-118)
 n=N.add('ShaderNodeTexNoise','Weathered patch and neighbouring petals',w0+790,h-130)
 N.feed(p,n.inputs['Vector']);n.inputs['Scale'].default_value=1.06;n.inputs['Detail'].default_value=1.40
 salt=V['Named Attribute.003'].outputs['Attribute']
 ecology=M('ADD',M('MULTIPLY',near,.54,'Shade pocket',825,243),
     M('ADD',M('MULTIPLY',n.outputs['Fac'],.36,'Patch variation',1010,10),
         M('MULTIPLY',salt,.10,'Natural variation at one site',1010,-160),'Spatial and small variation',1220,-5),
     'Estimated relative shelter, never a trajectory',1440,130)
 seasonal_first=M('MULTIPLY',R(fr,1410.,1424.,0.,1.,'Let first spring fall play first',0,-625),
                        R(fr,1462.,1472.,1.,0.,'Protect established summer view',0,-820),
                        'Editing window of the existing first spring',430,-650)
 seasonal_return=M('MULTIPLY',R(fr,1651.,1665.,0.,1.,'Returning spring petals after descent',420,-825),
                         R(fr,1695.,1702.,1.,0.,'Original closing pose is exact',420,-1010),
                         'Editing window of the returning spring',656,-830)
 season=M('MAXIMUM',seasonal_first,seasonal_return,'No juvenile, fall or winter change',890,-640)
 ground=M('GREATER_THAN',glide.outputs[0],.999999,'Score only the native completed landing',875,-435)
 active=M('MULTIPLY',season,ground,'Only this actual settled spring petal',1130,-445)
 elapsed=R(phase,.405,.468,0.,1.,'Gradually weather after landing',990,-377)
 variation=M('SUBTRACT',ecology,M('ADD',.45,M('MULTIPLY',yr,.058,'A different year exposed profile',1200,-280),'Native-year response midpoint',1430,-238),
             'Longer in shelter, shorter when open',1660,100)
 spread=M('ADD',.028,M('MULTIPLY',yr,.020,'Greater variation in the returning spring',1415,-610),'Subtle normalised phase shifts',1640,-460)
 change=M('MULTIPLY',variation,spread,'Later in a sheltered patch, earlier in open lawn',1880,50)
 env=M('MULTIPLY',active,elapsed,'Station and landing both have to exist',1430,-373)
 delta=M('MULTIPLY',change,env,'Warm season affects the settled tail only',2080,0)
 age=M('SUBTRACT',phase,delta,'Vary dry clearing; keep the descent exactly',2270,100)
 N.feed(age,old_fade.inputs['Value'])
 tint=M('MULTIPLY',env,
      M('ADD',.59,M('MULTIPLY',ecology,.33,'Variation in paper-like petals',1960,-455),'Soft variation by sheltered patch',2150,-420),
      'Age exists only on the already-settled original petals',2370,-420)
 beyond=N.store(before,TAG,tint,'Settle without reissuing a new petal instance',2500,-70)
 N.feed(beyond,inst.inputs['Points'])
 G.description='Same attachment, abscission, descent, final position and site selection. Varies only the aged settle tail and tint.'
 return G
Gs={name:work(name)for name in source_names}
for k in banks:
 o=D.objects[k];m=next(m for m in o.modifiers if m.type=='NODES' and m.node_group.name in source_names)
 orig=m.node_group.name;m.node_group=Gs[orig];outputs.append([k,orig,m.node_group.name])
assert next(m for m in D.objects['Nurse wood | first drifting petals'].modifiers if m.type=='NODES').node_group.name==source_names[0]
C=D.collections['E | Petal fall']
art=sorted({m for o in C.objects if o.type=='MESH' for m in o.data.materials if m and m.use_nodes},key=lambda m:m.name)
assert [m.name for m in art]==['Five petals | ivory 0','Five petals | ivory 1']
for M in art:
 T=M.node_tree;N=Nodes(T)
 a=N.add('ShaderNodeAttribute','Already-settled spring litter',-985,-880);a.attribute_type='INSTANCER';a.attribute_name=TAG
 p=N.math('MULTIPLY',a.outputs['Fac'],.68,'Preserve the original subtle venation',-750,-877)
 for j,(node,field)in enumerate((n,'Base Color' if n.type=='BSDF_PRINCIPLED'else'Color')for n in list(T.nodes)if n.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT')):
  s=node.inputs[field];prior=source(s)if s.is_linked else tuple(s.default_value)
  x=N.add('ShaderNodeMixRGB','Fresh ivory to warmer damp paper',-485,-812-j*180);x.blend_type='MULTIPLY'
  x.inputs[2].default_value=(.66,.50,.34,1.);N.feed(prior,x.inputs[1]);N.feed(p,x.inputs[0]);N.feed(x.outputs[0],s)
S.frame_set(S.frame_current,subframe=S.frame_subframe);bpy.context.view_layer.update()
rec=dict(revision='reconstruction (not earlier Blender bytes)',basis=BASE,input_sha256=source_sha,
         groups=outputs,aging_attribute=TAG,materials=[x.name for x in art],
         limits='Authored near-ground instance visibility/tint, no field-calibrated timing or collision.')
if mode=='save':
  dest,receipt=map(Path,args[1:3])
  dest.parent.mkdir(parents=True,exist_ok=True);assert not dest.exists()
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True,check_existing=False)
  rec.update(output_sha256=sha(dest),output_bytes=dest.stat().st_size,output=dest.name)
  receipt.write_text(json.dumps(rec,indent=2,ensure_ascii=False)+'\n')
  print('RECONSTRUCTED SPRING LITTER SAVED',dest.name,flush=True)
else:
  assert mode=='probe'
  print('RECONSTRUCTED SPRING LITTER IN MEMORY',flush=True)
