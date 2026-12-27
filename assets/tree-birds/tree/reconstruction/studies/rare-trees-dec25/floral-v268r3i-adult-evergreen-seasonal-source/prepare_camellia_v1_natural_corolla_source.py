"""Additive actual Camellia corolla morphology and intact-corolla release.
No native launch, no change to animation_plan.py or S2 leaf/bud source."""
import argparse,pathlib,shutil
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('shader',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();assert not a.output.exists();shutil.copytree(a.base,a.output,ignore=shutil.ignore_patterns('__pycache__'))
shutil.copy2(a.shader,a.output/'camellia_flower_surface.py')
o=a.output/'organs.py';s=o.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,old;s=s.replace(old,new)
replace('self.rho_mature_leaf_metres={};self.rho_mature_leaf_uv={}','self.rho_mature_leaf_metres={};self.rho_mature_leaf_uv={};self.cam_petal_uv={};self.cam_petal_metres={};self.cam_petal_frames={};self.cam_corolla_adnate_ids=[];self.cam_corolla_fixed_ids=[]')
replace('''  return me

def V(x):''','''  if self.cam_petal_metres:
   assert set(self.cam_petal_metres)==set(self.cam_petal_uv)
   for name,values in (('cam_petal_metres',self.cam_petal_metres),('cam_petal_uv',self.cam_petal_uv)):
    at=me.attributes.new(name,type='FLOAT_VECTOR',domain='POINT')
    at.data.foreach_set('vector',[x for i in range(len(self.v))for x in values.get(i,(0.,0.,0.))])
   me['actual_camellia_petal_surface_vertices']=len(self.cam_petal_metres)
  return me

def V(x):''')
lo=s.index('def petal(g,o,angle,R,W,mat,back,rng,tx):');hi=s.index('def cam_flower(',lo)
s=s[:lo]+'''def petal(g,o,angle,R,W,mat,back,rng,tx):
 # Same seed/individual petal count and actual dimensions, but a natural
 # broad obovate fleshy cup; small emarginate rounded distal shoulder.
 X=V((math.cos(angle),math.sin(angle),0));Y=V((-math.sin(angle),math.cos(angle),0));O=V(o)
 phase=rng.uniform(0,TAU);join=.22
 def pg(u,v,i):
  if u<=join:
   t=u/join;radial=.0042+.0020*t
   zz=.002+.010*t
   width=.0036+.0060*t
  else:
   t=(u-join)/(1-join)
   radial=.0062+(R+.003-.0062)*(.80*t+.20*t*t)
   zz=.012+.0095*math.sin(PI*t*.62)-.0035*t*t
   width=.0096+(W-.0096)*math.sin(PI*t*.71)**.72
   width*=1-.16*t**7
   radial-=.0033*t**8*abs(v)**2+.0018*t**10*math.exp(-v*v*9)
   zz+=.0040*t*t*v*v+.00065*math.sin(v*5+phase)*t**3
  return tuple(O+X*radial+Y*(width*.5*v)+V((0,0,zz)))
 first=len(g.v);shell_grid(g,pg,15,8,mat,back,.00048,tx)
 # The actual basal joined tissue remains fixed throughout opening.
 # The free blade unrolls from the real annular corolla/filament collar;
 # do not clamp points to a radial spear or collapse its physical thickness.
 pivot=V(pg(join,0,0));PR=(pivot-O).dot(X);PZ=(pivot-O).z
 for i in range(16):
  u=i/15;t=max(0.,(u-join)/(1-join));turn=1.20*smooth_cam(t/.45)*(.86+.14*t)
  for j in range(9):
   v=j/4-1;q=V(pg(u,v,i))
   for side in (0,1):
    idx=first+i*18+j*2+side;point=q+V((0,0,.00024 if side==0 else -.00024))
    d=point-O;rad=d.dot(X);across=d.dot(Y)
    if u<=join:folded=point
    else:
     dr=rad-PR;dz=d.z-PZ
     rr=PR+dr*math.cos(turn)-dz*math.sin(turn)
     zz=PZ+dr*math.sin(turn)+dz*math.cos(turn)
     folded=O+X*rr+Y*(across*(1-.42*t))+V((0,0,zz))
    g.folded_v[idx]=tuple(tx(folded))
    g.cam_petal_uv[idx]=(u,v,phase/TAU);g.cam_petal_metres[idx]=(rad,across,d.z)
    g.cam_petal_frames[idx]=(u,v,tuple(X),tuple(Y),tuple(O),phase)
    if u<=join:g.cam_corolla_fixed_ids.append(idx)

def smooth_cam(x):
 x=max(0.,min(1.,x));return x*x*(3-2*x)

def cam_adnate_corolla_band(g,M,tx):
 # Actual closed annular tissue joins the petal bases, physically overlaps
 # the original conjoined filament tube, and remains with the corolla.
 N=32;outer=[];inner=[];first=len(g.v)
 for z,ro,ri in ((.0025,.0058,.0033),(.0064,.0068,.0038),(.0118,.0072,.0050)):
  outer.append([g.vertex(tx((ro*math.cos(TAU*j/N),ro*math.sin(TAU*j/N),z)))for j in range(N)])
  inner.append([g.vertex(tx((ri*math.cos(TAU*j/N),ri*math.sin(TAU*j/N),z)))for j in range(N)])
 for l in range(2):
  for j in range(N):
   k=(j+1)%N;g.quad(outer[l][j],outer[l][k],outer[l+1][k],outer[l+1][j],M["cam_petal_light"])
   g.quad(inner[l][k],inner[l][j],inner[l+1][j],inner[l+1][k],M["cam_petal_back"])
 for j in range(N):
  k=(j+1)%N;g.quad(outer[0][k],outer[0][j],inner[0][j],inner[0][k],M["cam_petal_back"])
  g.quad(outer[-1][j],outer[-1][k],inner[-1][k],inner[-1][j],M["cam_petal_light"])
 g.cam_corolla_fixed_ids.extend(list(outer[0])+list(inner[0]))
 return first

'''+s[hi:]
replace(''' # Conjoined outer filaments visibly form a pale central tube; no yellow solid ball.
 tube(g,[(0,0,.001),(0,0,.007),(0,0,.013)],[.0046,.0061,.0060],M["cam_filament"],24,tx)''',''' # Genuine annular corolla base, physically joined to the existing
 # conjoined filament tube. All existing filament/anther anatomy retained.
 attached_start=cam_adnate_corolla_band(g,M,tx)
 filament_start=len(g.v)
 tube(g,[(0,0,.001),(0,0,.007),(0,0,.013)],[.0046,.0061,.0060],M["cam_filament"],24,tx)
 g.cam_corolla_fixed_ids.extend(range(filament_start,filament_start+24))''')
replace(''' tube(g,[(0,0,.003),(0,0,.018),(.0002,0,.025)],[.00057,.00049,.00035],M["cam_style"],7,tx)''',''' g.cam_corolla_adnate_ids=list(range(attached_start,len(g.v)))
 # Gynoecium remains seated on the calyx when the adnate corolla falls.
 tube(g,[(0,0,.003),(0,0,.018),(.0002,0,.025)],[.00057,.00049,.00035],M["cam_style"],7,tx)''')
token='def local_anthesis_donor(cfg,variant,rho,M):'
replace(token,'''def cam_corolla_senescence_fields(g,members):
 # C. japonica petals are basally joined to the androecium. Leave the
 # original calyx/style and their coordinates intact; one adnate corolla
 # unit releases at the existing first .64 threshold / original date.
 # Restrained loss of turgor prior to whole-corolla abscission.
 inds=tuple(i for q in members for i in q)+tuple(g.cam_corolla_adnate_ids)
 assert len(set(inds))==len(inds);selected=set(inds);fixed=set(g.cam_corolla_fixed_ids)
 assert fixed<=selected
 fields=[(p,2.,0.)for p in g.v];threshold=.64;base=(0.,0.,.0025)
 for i in inds:
  q=V(g.v[i]);w=q
  if i not in fixed and i in g.cam_petal_frames:
   u,v,X,Y,O,phase=g.cam_petal_frames[i];X=V(X);Y=V(Y);O=V(O);t=max(0.,(u-.22)/.78)
   d=q-O;rad=d.dot(X);across=d.dot(Y)
   radial_pull=.075*t*t*max(0.,rad-.0062)
   edgecurl=.0014*t*t*abs(v)**2*math.sin(phase+v*2)
   droop=(.0042+.0020*math.sin(phase)**2)*t**1.65
   w=q-X*radial_pull-Y*(across*.085*t)+V((0,0,-droop+edgecurl))
  elif i not in fixed:
   # Filament/anther and annular tissue remain part of the actual unit;
   # tiny upper-tissue wilt, no violent center collapse.
   t=smooth_cam((q.z-.009)/.020);w=q+V((0,0,-.0011*t))
  fields[i]=(tuple(w),threshold,1.)
 assert all(sum(i in selected for i in f)in (0,len(f))for f in g.f)
 g.senescence_members=[(inds,base,threshold)];g.senescence_fields=fields
 return g

'''+token)
replace(''' annual_tissue_fields(g,seats,rho,flower=True)
 return g''',''' if rho:annual_tissue_fields(g,seats,rho,flower=True)
 else:cam_corolla_senescence_fields(g,members)
 return g''')
replace('''  if j in g.rho_mature_leaf_metres:
   out.rho_mature_leaf_metres[new_id]=g.rho_mature_leaf_metres[j]
   out.rho_mature_leaf_uv[new_id]=g.rho_mature_leaf_uv[j]''','''  if j in g.rho_mature_leaf_metres:
   out.rho_mature_leaf_metres[new_id]=g.rho_mature_leaf_metres[j]
   out.rho_mature_leaf_uv[new_id]=g.rho_mature_leaf_uv[j]
  if j in g.cam_petal_metres:
   out.cam_petal_metres[new_id]=g.cam_petal_metres[j]
   out.cam_petal_uv[new_id]=g.cam_petal_uv[j]''')
o.write_text(s)
o=a.output/'native_anatomy.py';s=o.read_text()
replace('def make_bloom_geometry(bpy):','def make_bloom_geometry(bpy,camellia_smooth=False):')
replace(''' l.new(pos.outputs['Position'],delta.inputs[0]);l.new(closed.outputs['Attribute'],delta.inputs[1]);l.new(delta.outputs[0],scale.inputs[0]);l.new(frac.outputs[0],scale.inputs['Scale']);l.new(closed.outputs['Attribute'],add.inputs[0]);l.new(scale.outputs[0],add.inputs[1]);l.new(inp.outputs['Geometry'],setp.inputs['Geometry']);l.new(add.outputs[0],setp.inputs['Position']);l.new(setp.outputs['Geometry'],out.inputs['Geometry'])''',''' blend=frac.outputs[0]
 if camellia_smooth:
  square=n.new('ShaderNodeMath');square.operation='MULTIPLY';l.new(blend,square.inputs[0]);l.new(blend,square.inputs[1])
  twice=n.new('ShaderNodeMath');twice.operation='MULTIPLY';l.new(blend,twice.inputs[0]);twice.inputs[1].default_value=2.
  cubic=n.new('ShaderNodeMath');cubic.operation='SUBTRACT';cubic.inputs[0].default_value=3.;l.new(twice.outputs[0],cubic.inputs[1])
  eased=n.new('ShaderNodeMath');eased.operation='MULTIPLY';l.new(square.outputs[0],eased.inputs[0]);l.new(cubic.outputs[0],eased.inputs[1]);blend=eased.outputs[0]
 l.new(pos.outputs['Position'],delta.inputs[0]);l.new(closed.outputs['Attribute'],delta.inputs[1]);l.new(delta.outputs[0],scale.inputs[0]);l.new(blend,scale.inputs['Scale']);l.new(closed.outputs['Attribute'],add.inputs[0]);l.new(scale.outputs[0],add.inputs[1]);l.new(inp.outputs['Geometry'],setp.inputs['Geometry']);l.new(add.outputs[0],setp.inputs['Position']);l.new(setp.outputs['Geometry'],out.inputs['Geometry'])''')
o.write_text(s)
o=a.output/'author.py';s=o.read_text()
replace('from rhododendron_mature_surface import refine_rhododendron_mature_anatomy','from rhododendron_mature_surface import refine_rhododendron_mature_anatomy\nfrom camellia_flower_surface import refine_camellia_flower_surface')
replace('stage("materials_ready",materials=len(materials))','''if not rho:
 refine_camellia_flower_surface(materials,M,color)
 seasonal_material_colour('cam_anther','native_senescence_amount','a77538',.38)
 seasonal_material_colour('cam_filament','native_senescence_amount','c4a88a',.23)
stage("materials_ready",materials=len(materials))''')
replace('bloom_nodes,bloom_socket=make_bloom_geometry(bpy)','bloom_nodes,bloom_socket=make_bloom_geometry(bpy,camellia_smooth=not rho)')
o.write_text(s)
