"""Japanese camellia's own sheltered, humus-rich forest floor.
Habitat calibration: Oregon State Landscape Plants / Virginia Tech Extension
Camellia japonica (moist acid organic well-drained soil, shallow roots).
Static habitat, not artificial autumn leaf release or a second lifecycle.
"""
import math,random
from surface_floor import smooth,grass_vertices,root_cylinders,root_corridor_clear,litter_world,LITTER_THICKNESS
from organs import _cam_leaf_profile
from rhododendron_forest_floor import rho_litter_footprint as footprint,rho_footprints_clear as disjoint,rho_moss_footprint as moss_footprint,add_rho_moss_cushion as add_cam_moss_cushion

def cam_grass_dimensions(cfg,x,y,L,w):
 b=cfg['base_radius'];r=math.hypot(x,y)
 s=1-smooth((r-1.8*b)/(6.2*b))
 return L*(1-.61*s),w*(1-.28*s)

def cam_grass_clear(cfg,cyl,x,y,z,phi,L,w):
 if math.hypot(x,y)>cfg['base_radius']*10:return True
 rows,tip=grass_vertices(x,y,z,phi,L,w)
 return all(root_corridor_clear(q[0],q[1],cyl,.0035)for q in [p for row in rows for p in row]+[tip])

def cam_shade_rows(cfg,axes,rows):
 cyl=root_cylinders(axes);out=[]
 for t,x,y,z,phi,L,w,m in rows:
  L,w=cam_grass_dimensions(cfg,x,y,L,w)
  if cam_grass_clear(cfg,cyl,x,y,z,phi,L,w):out.append((t,x,y,z,phi,L,w,m))
 return out

def cam_litter_profile(L,W,curl,theta,u,v):
 # Reuse the exact S2 living Camellia broad elliptical contour, short point,
 # asymmetric curled, slightly torn mature litter rather than Rhodo straps.
 phase=theta*2.23
 width=_cam_leaf_profile(u)
 tiny=1+.032*v*math.sin(8*u+phase)+.018*abs(v)*math.sin(31*u+phase)
 nick=.11*max(0,v)**3*math.exp(-((u-(.52+.18*math.sin(phase)))/.08)**2)
 across=.5*W*width*v*(tiny-nick)
 uplift=curl*(.30*smooth((u-.72)/.28)+.09*smooth((.20-u)/.20)+.23*abs(v)**2*width*(.72+.28*math.sin(phase+4*u+v)**2))
 return L*u,across,LITTER_THICKNESS/2-.00008+uplift

def cam_litter_clear(cfg,cyl,grade,x,y,theta,L,W,curl):
 if math.hypot(x,y)>cfg['base_radius']*10:return True
 for i in range(13):
  for j in range(5):
   q=litter_world(grade,x,y,theta,cam_litter_profile(L,W,curl,theta,i/12,j/2-1))
   if not root_corridor_clear(q[0],q[1],cyl,.0035):return False
 return True

def cam_floor_plan(cfg,axes,grade,existing_litter=()):
 # Distinct seed, irregular sheltered crescents and smaller elliptic leaves.
 # The soil/root geometry and all preexisting dated detached organs are untouched.
 b=cfg['base_radius'];rng=random.Random(cfg['seed']+219037);cyl=root_cylinders(axes)
 occupied=list(existing_litter);moss=[];litter=[]
 for n in range(32):
  theta=rng.random()*math.tau
  if rng.random()<.66:theta=rng.uniform(.12,2.90)
  r=b*rng.uniform(1.5,7.3);cx=r*math.cos(theta);cy=r*math.sin(theta)
  span=rng.uniform(.027,.095)
  for k in range(rng.randint(2,6)):
   a=rng.random()*math.tau;d=span*math.sqrt(rng.random());x=cx+d*math.cos(a);y=cy+d*math.sin(a)
   if math.hypot(x,y)<1.25*b:continue
   radius=rng.uniform(.0055,.016);h=rng.uniform(.0012,.0031);phase=rng.random()*math.tau
   outline=[]
   for j in range(9):
    a=math.tau*j/9;rr=radius*(.78+.15*math.sin(j*2.6+phase)+rng.uniform(0,.13))
    outline.append((x+rr*math.cos(a),y+rr*.78*math.sin(a)))
   if not all(root_corridor_clear(xx,yy,cyl,.006)for xx,yy in outline+[(x,y)]):continue
   bottom=[];top=[]
   for j,(xx,yy) in enumerate(outline):
    lo,hi=grade.pair(xx,yy);bottom.append((xx,yy,lo-.00012));top.append((xx,yy,hi+h*(.32+.13*math.sin(j*1.7+phase))))
   row=dict(patch=n,bottom=bottom,top=top,apex=(x,y,grade.pair(x,y)[1]+h),material='cam_floor_moss_olive' if rng.random()<.28 else 'cam_floor_moss_dark')
   fp=moss_footprint(row)
   if disjoint(fp,occupied):moss.append(row);occupied.append(fp)
  for k in range(rng.randint(3,7)):
   a=rng.random()*math.tau;d=span*math.sqrt(rng.random());x0=cx+d*math.cos(a);y0=cy+d*math.sin(a)
   th=rng.random()*math.tau;L=rng.uniform(.043,.087);W=L*rng.uniform(.43,.59);curl=L*rng.uniform(.11,.28)
   mat=('cam_litter_ocra','cam_litter_wet','cam_litter_wet','cam_litter_umber')[rng.randrange(4)]
   for j in range(21):
    d=.018*(1+(j-1)//7) if j else 0.;a=th+j*2.399963;x=x0+d*math.cos(a);y=y0+d*math.sin(a)
    if not 1.25*b<math.hypot(x,y)<8.2*b:continue
    fp=footprint(x,y,th,L,W)
    if not disjoint(fp,occupied)or not cam_litter_clear(cfg,cyl,grade,x,y,th,L,W,curl):continue
    litter.append(dict(patch=n,x=x,y=y,theta=th,L=L,W=W,curl=curl,material=mat,reseat_m=d));occupied.append(fp);break
 return moss,litter

def refine_camellia_floor(materials,M,color):
 # Local metric relief and subdued brown organic soil. No external textures,
 # displacement, added material per organ, or changes to any plant shader.
 def surface(name,lo,hi,scale,rough,distance,weight=1.):
  m=materials[M[name]];n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF')
  coord=n.new('ShaderNodeTexCoord');coord.label='Camellia woodland physical metres'
  def noise(s,label):
   a=n.new('ShaderNodeTexNoise');a.label=label;a.inputs['Scale'].default_value=s;a.inputs['Detail'].default_value=2.7;l.new(coord.outputs['Object'],a.inputs['Vector']);return a.outputs['Fac']
  f=noise(scale,'Organic patch variation');r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.18;r.color_ramp.elements[0].color=color(lo);r.color_ramp.elements[1].position=.83;r.color_ramp.elements[1].color=color(hi);l.new(f,r.inputs[0]);col=r.outputs['Color']
  if b.inputs['Base Color'].is_linked and weight<1:
   old=b.inputs['Base Color'].links[0].from_socket;mix=n.new('ShaderNodeMixRGB');mix.inputs[0].default_value=weight;l.new(old,mix.inputs[1]);l.new(col,mix.inputs[2]);col=mix.outputs[0]
  l.new(col,b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough
  micro=noise(scale*5.1,'Fine humic or leaf tissue structure');bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.28;bump.inputs['Distance'].default_value=distance;l.new(micro,bump.inputs['Height']);l.new(bump.outputs['Normal'],b.inputs['Normal'])
 surface('soil','392b24','795a42',44,.92,.00052,.78)
 for row in (('cam_floor_moss_dark','30412a','69764b',780,.89,.00014),('cam_floor_moss_olive','4d5d32','849052',750,.87,.00016),('cam_litter_ocra','7e522d','b18b59',155,.82,.00010),('cam_litter_wet','503c28','856743',135,.72,.00013),('cam_litter_umber','392d25','70503a',175,.90,.00012),('litter_deep','473526','755639',145,.85,.00012),('litter_tan','796041','b4a07b',180,.83,.00012),('litter_decay','4d3b2c','7f6447',150,.89,.00012),('grass_shadow','415231','758650',340,.72,.00007),('grass_light','576842','8b9560',360,.72,.00007),('grass_dry','78643e','a89462',350,.80,.00007)):
  surface(*row)
