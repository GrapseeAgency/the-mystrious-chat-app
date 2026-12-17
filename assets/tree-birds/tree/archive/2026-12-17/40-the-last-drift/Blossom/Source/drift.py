"""The Last Drift: a larger, coherent settling arc on actual original petals, with exact endpoints."""
import bpy,sys,json,hashlib,math,runpy
from pathlib import Path
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import Nodes
D=bpy.data;S=bpy.context.scene
TITLE='Yoshino · The Last Drift'
LABEL='The Last Drift | '
COMMIT='fadde8e7721ccdb5539ad62667614dfafbe3fe0c'
BASE={'Yoshino-The-Shape-of-a-New-Leaf-Studio.blend':'3ef740ad53ceee0513da9a30d4a7287bcd74a6ae56a6c91112a37e1c489d7af1',
      'Yoshino-The-Shape-of-a-New-Leaf-Profile.blend':'de553fa778980115d570a797da22e46bcb000cb7768f921b6b097a3ebac507f5'}
BANKS={'05 • Scattered petals':19824,'Fan | falling petals':4486,'Nurse wood | first drifting petals':49,'Renewal | their petal fall':187}
TRAVEL=('Math.012','Math.015','Math.023','Math.028','Math.032','Math.033','Math.035','Vector Math.004')
ATT='yoshino_original_petal_seat_drift'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def linked(s):
 assert len(s.links)==1
 return s.links[0].from_socket
def patch(old,role):
 g=old.copy();g.name=LABEL+role;old.use_fake_user=True
 g['native_drift_previous_group']=old.name
 g.description='The original released petals settle earlier into the lawn with a correlated breeze; exact lift-off and landed endpoints and the original release/visibility/aging gates remain.'
 N=g.nodes;K=Nodes(g)
 orig=N['Map Range.001']
 assert orig.label=='Longer glide • petals' and orig.clamp
 p=orig.outputs[0]
 assert linked(orig.inputs['Value'])==N['Math.001'].outputs[0]
 prior_sinks=[x.to_socket for x in p.links]
 old_links=[(x.node.name,x.identifier)for x in prior_sinks]
 if hasattr(orig,'interpolation_type'):is_smooth=orig.interpolation_type
 else:is_smooth=None
 offset=N['Set Position']
 assert 'drift'in offset.label.lower()
 original_offset=linked(offset.inputs['Offset'])
 assert original_offset.node.name=='Vector Math.005'
 current=linked(offset.inputs['Geometry'])
 # Capture the true old attachment coordinates in the input (not a re-targeted or already falling point).
 place=K.add('GeometryNodeInputPosition','Native unaltered release position',-4300,-1500).outputs[0]
 source=K.store(current,ATT,place,'Remember same native release coordinates through the original drift',-4000,-1500,typ='FLOAT_VECTOR')
 assert source.node.inputs['Value'].type=='VECTOR'
 K.feed(source,offset.inputs['Geometry'])
 x0=K.attr(ATT,'Same attached branch coordinates',-3760,-1580,typ='FLOAT_VECTOR')
 sep=K.add('ShaderNodeSeparateXYZ','Height above the old nursery floor',-3550,-1580)
 K.feed(x0,sep.inputs[0]);x,y,z=(sep.outputs[k]for k in 'XYZ')
 def M(sym,a,b,title,at):
  return K.math(sym,a,b,title,-3350+220*(at//6),-1500-220*(at%6))
 def R(val,a,b,c,d,title,at):
  return K.map(val,a,b,c,d,title,-3350+220*(at//6),-1500-220*(at%6))
 rawalt=R(z,.35,6.25,1.,0.,'Lower sprays reach the lawn a little earlier',0)
 seed0=N['Named Attribute.003'].outputs['Attribute']
 seed1=M('MAXIMUM',0.,seed0,'Existing individual petal salt',1)
 seed=M('MINIMUM',1.,seed1,'Bounded individual petal salt',2)
 # All old source progress is smooth at lift-off. An earlier quadratic settling phase
 # keeps exact p=0 and p=1 endpoints, and reaches the retained lawn seat with zero slope.
 height=M('SUBTRACT',1.,rawalt,'Upper original sprays drift fractionally longer',7)
 inherent=M('MULTIPLY',height,.059,'Original height influences residence',8)
 variation=M('MULTIPLY',seed,.018,'Individual variation within the same spray',9)
 cutoff=M('ADD',.865,M('ADD',inherent,variation,'Neighbouring origin positions and petals',10),
    'Prepared landing threshold in original progress 0.865-0.942',11)
 u=M('DIVIDE',p,cutoff,'Reach the original seat earlier along the existing path',12)
 r=M('SUBTRACT',1.,u,'Air remaining to the same lawn',13)
 r=M('MAXIMUM',0.,r,'No movement after the new contact',14)
 r=M('MULTIPLY',r,r,'Zero landing velocity along the inherited arc',15)
 shift=M('SUBTRACT',1.,r,'Settle on the retained final point, not a visibility fade',16)
 tag=1.
 if 'Named Attribute.008' in N and N['Named Attribute.008'].inputs['Name'].default_value=='flight_socket':
  tag=M('LESS_THAN',N['Named Attribute.008'].outputs['Attribute'],.5,'Never change the three named full-detail release seats',30)
 mod=M('MULTIPLY',M('SUBTRACT',shift,p,'The protected named flights keep the exact preceding progress',31),tag,'Unchanged tag fallback',32)
 shape=M('ADD',p,mod,'Retain the exact prior release, previous direction and final lawn endpoint',33)
 # The extra horizontal wave only applies while the NEW continuous path is truly airborne.
 q=M('SUBTRACT',1.,shape,'No offset once the authored petal lands',34)
 q=M('MULTIPLY',shape,q,'Both path endpoints are unshifted',35)
 e=M('MULTIPLY',q,q,'Zero horizontal offset and slope at both native endpoints',36)
 e=M('MULTIPLY',16.,e,'Continuous flight-only gust envelope',37)
 e=M('MULTIPLY',e,tag,'Do not offset tagged native detail flights',38)
 allowed=set(TRAVEL)
 assert set(TRAVEL)<=set(a for a,b in old_links)
 ignored=[(a,b)for a,b in old_links if a not in allowed]
 assert all(N[a].label=='Score only the native completed landing'for a,b in ignored),ignored
 for sink in prior_sinks:
  if sink.node.name in allowed:K.feed(shape,sink)
 # Adjacent origin stations share a gentle small-scale wind wave, not 14,000 independent jumps.
 # This additional drift is horizontal only and goes to exact zero at departure/landing.
 clock=N['Scene Time'].outputs['Frame']
 X=M('MULTIPLY',x,.49,'Coherent variation beside the same branch',17)
 Y=M('MULTIPLY',y,-.32,'Neighboring supports receive the same gust',18)
 Z=M('MULTIPLY',z,.185,'Air wave has a height component',19)
 T=M('MULTIPLY',clock,.138,'Same native scene clock, never a new animation clock',20)
 co=M('ADD',M('ADD',X,Y,'Phase across tree',21),M('ADD',Z,T,'Phase through the existing breeze',22),'Shared air phase for nearby flowers',23)
 sx=M('SINE',co,0.,'Gentle windward arc',24);sy=M('COSINE',co,0.,'Secondary air drift',25)
 sx=M('MULTIPLY',sx,.225,'At most 22.5 cm in X',26)
 sy=M('MULTIPLY',sy,.135,'At most 13.5 cm in Y',27)
 sx=M('MULTIPLY',sx,e,'No extra shift unless in flight',28)
 sy=M('MULTIPLY',sy,e,'Same final dusting of lawn positions',29)
 gust=K.xyz(sx,sy,0.,'Horizontal-only coherent departure to landing',-1750,-1700)
 K.feed(K.vector('ADD',original_offset,gust,'The original flight plus a modest coherent cross-breeze',-1500,-1700),offset.inputs['Offset'])
 return g,dict(role=role,original_progress=orig.name,retimed_motion_socket_links=[list(x)for x in old_links if x[0]in allowed],
   protected_original_age_links=[list(x)for x in ignored],old_interpolation=is_smooth,maximum_single_axis_addition_m=[.225,.135,0.],
   old_emission_and_ground_scale_geometry_and_visibility_untouched=True)
def author(dest=None):
 f=Path(D.filepath);original=sha(f);assert BASE[f.name]==original
 frame,sub,camera=S.frame_current,S.frame_subframe,S.camera
 out=[];groups={}
 for n,v in BANKS.items():
  o=D.objects[n];assert len(o.data.vertices)==v
  m=next(m for m in o.modifiers if m.type=='NODES'and m.node_group)
  g=m.node_group
  kind={'Spring litter | weather after the landing | orchard':'orchard',
        'Spring litter | weather after the landing | fan':'lateral fans',
        'Yoshino • 05 • Scattered petals':'young nursery'}[g.name]
  if kind not in groups:groups[kind]=patch(g,kind)
  m.node_group,r=groups[kind]
  out.append(dict(bank=n,old_nodes=g.name,output_nodes=m.node_group.name,old_seats=v,recipe=r))
 S.frame_set(frame,subframe=sub);S.camera=camera;bpy.context.view_layer.update()
 x=dict(title=TITLE,base_commit=COMMIT,original_source=f.name,input_sha256=original,continuation=out,
    bounds=dict(vertical_curve="u=1-max(0,1-p/c)^2, c in [0.865,0.942]; earlier native lawn contact at zero tangent speed; old smooth lift-off and exact original start and final position",
       horizontal_arc_m=[.225,.135],angular_phase_only_original_tumble=True),
    scope='Native art-direction for the existing petal flights; no new airborne sources, gravity calibration, rain, or collision simulation.')
 if dest:
  assert not dest.exists()
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True,check_existing=False)
  x.update(output_file=dest.name,output_bytes=dest.stat().st_size,output_sha256=sha(dest))
 return x
if __name__=='__main__':
 a=sys.argv[sys.argv.index('--')+1:]
 if a[0]=='pilot':
  q=author();Path(a[1]).write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
  print('LAST DRIFT NATIVE PILOT',sum(r['old_seats']for r in q['continuation']),flush=True)
 elif a[0]=='save':
  r=author(Path(a[1]));p=Path(a[2]);assert not p.exists()
  p.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
  print('LAST DRIFT SAVED',a[1],flush=True)
 else:raise ValueError(a[0])
