"""Magnolia • Bearing Wood. An additive, calendar-aware radial reserve
on existing thin terminal flower-bearing axes. Does not replace a mesh."""
import bpy,numpy as np,sys,json,hashlib,math
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
out,register=(Path(q).resolve()for q in args[:2])
ledger_only='--ledger-only' in args[2:]
out.mkdir(exist_ok=True,parents=True)
OLD='6bee3f551cb7571cb361d754d0aafa58e9bc808371ec8717d41220f5dbe077fe'
def digest(name):
 h=hashlib.sha256()
 with open(name,'rb')as f:
  while chunk:=f.read(1024*1024):h.update(chunk)
 return h.hexdigest()
assert digest(bpy.data.filepath)==OLD
dest=out/'Magnolia-Bearing-Wood.blend'
assert dest.exists()==ledger_only
trees=json.loads(register.read_text())
N_RING='Bearing Wood • original ring'
N_TARGET='Bearing Wood • support radius'
N_START='Bearing Wood • bloom follows wood'
N_UNSIGNED='Bearing Wood • terminal location'
N_COUNT='Bearing Wood • circle sample count'
def put(value,slot,L):
 if isinstance(value,bpy.types.NodeSocket):L.new(value,slot)
 else:slot.default_value=value
def group():
 g=bpy.data.node_groups.new('Bearing Wood • radial strength, exact axis','GeometryNodeTree')
 g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 clock=g.interface.new_socket(name='Native year',in_out='INPUT',socket_type='NodeSocketFloat')
 g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 n=g.nodes;L=g.links
 def N(id,label,x,y):
  q=n.new(id);q.name=q.label=label;q.location=(x,y);return q
 def named(label,tp,name,x,y):
  n=N('GeometryNodeInputNamedAttribute',label,x,y);n.data_type=tp;n.inputs['Name'].default_value=name;return n.outputs['Attribute']
 def vm(op,label,a,b,x,y):
  n=N('ShaderNodeVectorMath',label,x,y);n.operation=op;put(a,n.inputs[0],L);put(b,n.inputs['Scale' if op=='SCALE'else 'Vector']if op=='SCALE'else n.inputs[1],L);return n.outputs[0]
 def sm(op,label,a,b,x,y):
  n=N('ShaderNodeMath',label,x,y);n.operation=op;put(a,n.inputs[0],L);put(b,n.inputs[1],L);return n.outputs[0]
 def total(t,label,value,id,x,y):
  n=N('GeometryNodeAccumulateField',label,x,y);n.data_type=t;n.domain='POINT'
  put(value,n.inputs['Value'],L);put(id,n.inputs['Group ID'],L);return n.outputs['Total']
 inp=N('NodeGroupInput','Stock shape and existing calendar',-1210,420)
 ring=named('Ring register','INT',N_RING,-1210,170)
 target=named('Supported terminal thickness by ring','FLOAT',N_TARGET,-1210,-340)
 count=named('Original actual ring resolution','FLOAT',N_COUNT,-1210,-1120)
 reciprocal=sm('DIVIDE','Actual ring reciprocal',1.,count,-1000,-1080)
 born=named('Year this original twig bears its flowers','FLOAT',N_START,-1210,-645)
 pos=N('GeometryNodeInputPosition','Evaluated position after original wind',-1200,-50).outputs['Position']
 sums=total('FLOAT_VECTOR','Six points from the same old wood ring',pos,ring,-985,230)
 centre=vm('SCALE','Preserve the center of the actual ring',sums,reciprocal,-780,220)
 radial=vm('SUBTRACT','Move outward only from that centre',pos,centre,-545,208)
 ln=N('ShaderNodeVectorMath','Original evaluated skin radius',-356,-31);ln.operation='LENGTH';put(radial,ln.inputs[0],L)
 rad_sum=total('FLOAT','Radii of the paired existing ring',ln.outputs['Value'],ring,-151,-33)
 mean=sm('MULTIPLY','Mean native radius',rad_sum,reciprocal,57,-41)
 good=sm('MAXIMUM','A collapsed tip does not divide by zero',mean,.00035,250,-47)
 rat=sm('DIVIDE','Requested radius over the present wood',target,good,451,-46)
 delta=sm('SUBTRACT','Radial reserve above the native radius',rat,1.,651,-51)
 cap=sm('MINIMUM','Keep within a small radial intervention',sm('MAXIMUM','Never thin a twig',delta,0.,844,-70),2.4,1035,-70)
 age=sm('SUBTRACT','Formation precedes the first bloom',inp.outputs['Native year'],born,-239,-775)
 m=N('ShaderNodeMapRange','Formation hardens over a growing season',-12,-752)
 m.clamp=True;m.interpolation_type='SMOOTHERSTEP'
 put(age,m.inputs['Value'],L);m.inputs['From Min'].default_value=-1.45;m.inputs['From Max'].default_value=.08
 gain=sm('MULTIPLY','Same terminal wood through bud, flower and winter',cap,m.outputs['Result'],1224,-56)
 offset=vm('SCALE','Radial change without moving the centreline',radial,gain,1420,236)
 s=N('GeometryNodeSetPosition','Thickness only • original form and clock',1620,277)
 unsigned=named('Distance along established shoot','FLOAT',N_UNSIGNED,952,-507)
 mature=sm('GREATER_THAN','Color comes only once the reserve forms',gain,.000001,1230,-361)
 pigment=sm('MULTIPLY','Gate color with actual radial response',unsigned,mature,1452,-302)
 flag=N('GeometryNodeStoreNamedAttribute','Carry the gated distal bias into bark',1840,280)
 flag.domain='POINT';flag.data_type='FLOAT';flag.inputs['Name'].default_value=N_UNSIGNED
 o=N('NodeGroupOutput','Native bearing wood',2070,282)
 L.new(inp.outputs['Geometry'],s.inputs['Geometry']);L.new(offset,s.inputs['Offset'])
 L.new(s.outputs['Geometry'],flag.inputs['Geometry']);L.new(pigment,flag.inputs['Value'])
 L.new(flag.outputs['Geometry'],o.inputs['Geometry'])
 return g,clock.identifier
def bark_material():
 mat0=bpy.data.materials['Silver Skin • living bark']
 mat0.use_fake_user=True
 mat=mat0.copy();mat.name='Silver Skin • warm bearing tips'
 T=mat.node_tree;L=T.links;N=T.nodes
 bs=next(n for n in N if n.bl_idname=='ShaderNodeBsdfPrincipled')
 col=bs.inputs['Base Color'].links[0].from_socket
 tint=N.new('ShaderNodeMixRGB');tint.name=tint.label='Gray-brown transition near the flower'
 tint.blend_type='MULTIPLY';tint.inputs[2].default_value=(1.085,.821,.699,1.)
 x,y=bs.location;bs.location.x=x+215;tint.location=(x,y+405)
 v=N.new('ShaderNodeAttribute');v.name=v.label='Continuous position along the original shoot';v.attribute_name=N_UNSIGNED;v.location=(x-670,y+630)
 m=N.new('ShaderNodeMapRange');m.name=m.label='Subtle distal periderm';m.location=(x-442,y+627)
 m.clamp=True;m.interpolation_type='SMOOTHSTEP';m.inputs['From Min'].default_value=.48;m.inputs['From Max'].default_value=.98
 m.inputs['To Max'].default_value=.5
 L.new(v.outputs['Fac'],m.inputs['Value']);L.new(m.outputs['Result'],tint.inputs[0]);L.new(col,tint.inputs[1]);L.new(tint.outputs[0],bs.inputs['Base Color'])
 return mat
def write(m,n,t,v):
 d=m.attributes.new(n,t,'POINT').data;d.foreach_set('value',np.ascontiguousarray(v).ravel())
def select(r):
 return (r['tip_error_mm']<=3.0 and r['day_first_flower']<25. and r['segment_lengths_mm'][-1]>=70. and
         r['radii_mm'][-1]<1.9 and r['last_length_over_radius']>=66.)
def cage(o):
 d=o.data.shape_keys.key_blocks[-1].data
 X=np.empty((len(d),3),'f');d.foreach_get('co',X.ravel())
 return X.astype(float)
def parent_gauge(o,parent):
 ring=(28,16,11,8,6)[int(parent['branch order'])]
 X=cage(parent)
 Q=X.reshape(-1,ring,3);C=Q.mean(1)
 H=cage(o)[:6].mean(0)
 A=C[:-1];B=C[1:];d=B-A
 u=(np.sum((H-A)*d,axis=1)/np.maximum(np.sum(d*d,axis=1),1e-9)).clip(0.,1.)
 fit=A+u[:,None]*d
 dist=np.linalg.norm(H-fit,axis=1);j=int(dist.argmin())
 width=np.linalg.norm(Q-C[:,None,:],axis=2).mean(1)
 return float(width[j]*(1.-u[j])+width[j+1]*u[j]),float(dist[j]),j,float(u[j]),width
def radius_request(r,parent_radius):
 # Taper monotonically from the insertion to the existing bud, not a
 # swollen club on a thin stalk. Limit the insertion to the actual
 # parent girth in this original specimen. Numeric millimetres are
 # modeled dimensions, not growth data or species diagnostic limits.
 clip=min(1.18,max(.78,r['flower_size']))
 a=np.clip((r['segment_lengths_mm'][-1]-45.)/145.,0.,1.)
 home=.00247+.00058*a+.00031*(clip-.8)/.38
 base=min(home*1.22,parent_radius*.88)
 tip=min(home*.93,base*.79)
 target=base+(tip-base)*(np.arange(9)/8.)**.86
 assert np.all(np.diff(target)<0.)
 return target.tolist()
cloth,year_key=group();mat=bark_material()
records=[]
def install(o,vals,when,color):
 mesh=o.data; n=(28,16,11,8,6)[int(o['branch order'])];N=len(vals)
 assert len(mesh.vertices)==N*n and len(mesh.materials)==1 and mesh.materials[0].name=='Silver Skin • living bark',(o.name,len(mesh.vertices),N,n)
 write(mesh,N_RING,'INT',np.repeat(np.arange(N,dtype=np.int32),n))
 write(mesh,N_TARGET,'FLOAT',np.repeat(np.asarray(vals,dtype='f'),n))
 write(mesh,N_START,'FLOAT',np.repeat(np.float32(when),N*n))
 write(mesh,N_UNSIGNED,'FLOAT',np.repeat(np.linspace(0.,1.,N,dtype='f'),n))
 write(mesh,N_COUNT,'FLOAT',np.repeat(np.float32(n),N*n))
 if color:mesh.materials[0]=mat
 mod=o.modifiers.new('Bearing Wood • same axis, stronger support','NODES');mod.node_group=cloth
 mod[year_key]=25.
 drv=mod.driver_add('["'+year_key+'"]').driver;drv.type='SCRIPTED'
 drv.expression='(2.+(frame-1.)/10.) if frame<231 else (25. if frame<962 else ((frame-962.)/183. if frame<1145 else 2.+(frame-1145.)/365.))'
 return n
for sid,row in trees.items():
 sc=next(s for s in bpy.data.scenes if s.name.startswith(sid))
 R=[r for r in row['all']if select(r)]
 assert 0<len(R)<490,len(R)
 selected=[]
 axes={o['V67 ID']:o for o in sc.objects if o.get('V67 ID')}
 for r in R:
  o=sc.objects[r['name']]
  parent=axes[r['ancestor']]
  parent_radius,root_gap,j,u,W=parent_gauge(o,parent)
  vals=radius_request(r,parent_radius)
  focus=sid=='01' and r['id']=='trunk-1-late1-3-2'
  if focus:
   # This known flower was resting on two thin members. Model a small
   # tapered-in, locally rounded seat on its actual supporting fork,
   # rather than making the child's attachment fatter than its parent.
   print('Original focused fork',parent.name,'ring',j,'fraction',u,'mean radius',1000*parent_radius,'gap',1000*root_gap,'parent radii',W*1000,flush=True)
   desired_tip=max(.00207,1.62*r['radii_mm'][-1]/1000.)
   # Reserve follows real local wood and cannot overwhelm an almost
   # collapsed cross-section.
   lower=min(.00370,min(W[j:j+2])*3.30)
   target_base=min(desired_tip/.79,lower*.87)
   target_tip=min(desired_tip,target_base*.79)
   assert target_tip>1.24*r['radii_mm'][-1]/1000.,(1000*parent_radius,W*1000,target_tip)
   if parent_radius<target_base/.88:
    seat_floor=target_base/.87
    g=np.maximum(abs(np.arange(len(W))-(j+.5))-.5,0.)
    weight=np.exp(-.5*(g/1.13)**2)
    amended=W+np.maximum(0.,seat_floor-W)*weight
    nn=install(parent,amended.tolist(),r['day_first_flower'],False)
    records.append(dict(pose=sid,id=parent['V67 ID'],name=parent.name,role='localized shoulder under the tracked terminal',station=r['station'],
       parent_axis=parent['support'],original_radii_mm=(1000*W).tolist(),target_radii_mm=(1000*amended).tolist(),
       attachment_on_parent_ring=[j,u],first_original_bloom_year=r['day_first_flower'],native_age_input=year_key,ring_count=len(W),points_per_ring=nn))
    parent_radius=seat_floor
   vals=(target_base+(target_tip-target_base)*(np.arange(9)/8.)**.86).tolist()
  if not focus and 1000*vals[-1]<r['radii_mm'][-1]*1.13:continue
  selected.append(r['id'])
  nn=install(o,vals,r['day_first_flower'],True)
  records.append(dict(pose=sid,id=r['id'],name=o.name,role='existing flowering terminal',station=r['station'],parent_axis=r['ancestor'],station_error_at_authoring_mm=r['tip_error_mm'],
    parent_radius_at_insertion_mm=1000*parent_radius,base_distance_to_parent_axis_mm=1000*root_gap,
    original_radii_mm=r['radii_mm'],native_internodes_mm=r['segment_lengths_mm'],target_radii_mm=[t*1000 for t in vals],
    first_original_bloom_year=r['day_first_flower'],native_age_input=year_key,ring_count=9,points_per_ring=nn))
 assert selected and (sid!='01' or 'trunk-1-late1-3-2'in selected),(sid,len(selected))
 sc['Bearing Wood source']=OLD
 sc['Bearing Wood provenance']='GrapseeAgency/the-mystrious-chat-app @ 322418a11ef27629c7730e46c0b30118d3ed78bb'
 sc['Edition']='Bearing Wood • Ivory Rims continued'
read=bpy.data.texts.new('Bearing Wood • read me')
read.write('An additive shared radial reserve on actual thin fourth-order flowering terminals matched to their original bud cage. Every ring center remains in place. A small local shoulder follows the exact existing supporting fork below the tracked terminal. New radius animates from the year before the existing first bloom; it remains during shed and winter. Existing pose, stock, cup hinges, blades, cameras and bark graph are retained. See README and native readback.')
bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('01'))
bpy.context.preferences.filepaths.save_version=0
if not ledger_only:bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
p=dict(source_sha256=OLD,master_sha256=digest(dest),native_wood_criteria='Fourth-order terminal with a working flowering registry, nearest bud endpoint within 3 mm in original Year-25 controls, tip radius below 1.9 mm, last internode at least 70 mm, internode/radius ratio at least 66. The actual parent radius caps the tapered insertion; only branches with remaining positive support reserve are treated. The traced orchard tip also receives a local radial shoulder at its actual parent junction if needed.',
 target_count=len(records),records=records)
(out/'support-authoring.json').write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
print('Saved',dest.name,dest.stat().st_size,p['master_sha256'],[(sid,sum(r['pose']==sid for r in records)) for sid in trees],flush=True)
