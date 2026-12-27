"""Rhododendron juvenile forest-floor art on exact existing terrain grade.
Moist acidic organic loam, irregular low moss cushions, weathered leaf
fragment litter, proportionate sparse short grass. No root/soil shape
modification, no new lifecycle clock. Ecology-inspired art calibration."""
import math,random
from surface_floor import grass_vertices,root_cylinders,root_corridor_clear,litter_profile,litter_world,LITTER_THICKNESS,smooth
def rho_floor_blade_dimensions(cfg,x,y,L,w):
 # Near the visible seedling root plate, grasses are short subordinate
 # woodland leaves rather than large decorative spikes. Original distant
 # grasses retain exact dimensions; original RNG and positions retained.
 b=cfg['base_radius'];r=math.hypot(x,y)
 s=1-smooth((r-b*2.0)/(b*5.5))
 return L*(1-.53*s),w*(1-.37*s)
def rho_floor_blade_clear(cfg,cylinders,x,y,z,phi,L,w):
 if math.hypot(x,y)>cfg['base_radius']*8.:return True
 rows,tip=grass_vertices(x,y,z,phi,L,w)
 return all(root_corridor_clear(q[0],q[1],cylinders,.003)for row in rows for q in row)and root_corridor_clear(tip[0],tip[1],cylinders,.003)
def adjust_rho_shade_rows(cfg,axes,rows):
 cylinders=root_cylinders(axes);out=[]
 for t,x,y,z,phi,L,w,m in rows:
  LL,ww=rho_floor_blade_dimensions(cfg,x,y,L,w)
  if rho_floor_blade_clear(cfg,cylinders,x,y,z,phi,LL,ww):
   out.append((t,x,y,z,phi,LL,ww,m))
 return out
def rho_floor_litter_clear(cfg,cylinders,grade,x,y,theta,L,W,curl):
 if math.hypot(x,y)>cfg['base_radius']*8.:return True
 for i in range(13):
  for j in range(5):
   p=litter_profile(L,W,curl,theta,i/12,j/2-1)
   q=litter_world(grade,x,y,theta,p)
   if not root_corridor_clear(q[0],q[1],cylinders,.003):return False
 return True
def rho_litter_footprint(x,y,theta,L,W):
 # Conservative full leaf footprint of real source litter profile,
 # including asymmetric edge factor and a tiny physical guard margin.
 return (x+L*.5*math.cos(theta),y+L*.5*math.sin(theta),math.hypot(L*.5,W*.58)+.0006)
def rho_moss_footprint(row):
 x,y,_=row['apex'];r=max(math.hypot(q[0]-x,q[1]-y)for q in row['top'])
 return x,y,r+.0006
def rho_footprints_clear(q,others):
 x,y,r=q
 return all(math.hypot(x-a,y-b)>=r+c for a,b,c in others)

def rho_forest_floor_plan(cfg,axes,grade,existing_litter=()):
 """Small static natural microhabitat, on real source grade and projected
 root capsules. Existing full root corridor is reserved, including buried
 adult extensions. Irregular separate patches with mostly exposed loam."""
 b=cfg['base_radius'];rng=random.Random(cfg['seed']+87163);cyl=root_cylinders(axes)
 moss=[];litter=[];patches=[];moss_footprints=[];existing_litter=list(existing_litter)
 # Unequal isolated pockets in root-free interspaces. No perfect circular
 # lawn, no uniformly green blanket, no new plant growth schedule.
 for i in range(25):
  angle=rng.random()*math.tau;d=b*rng.uniform(1.45,5.8)
  patches.append((d*math.cos(angle),d*math.sin(angle),rng.uniform(.040,.115)))
 for n,(cx,cy,span)in enumerate(patches):
  # Simple physically low irregular cushions rather than tall moss spikes.
  if rng.random()<.82:
   for k in range(rng.randint(3,7)):
    a=rng.random()*math.tau;rad=span*math.sqrt(rng.random());x=cx+rad*math.cos(a);y=cy+rad*math.sin(a)
    if math.hypot(x,y)<b*1.20:continue
    r=rng.uniform(.007,.021);h=rng.uniform(.0017,.0048);phase=rng.random()*math.tau
    outline=[(x+r*(.73+.20*math.sin(j*2.37+phase)+rng.uniform(.0,.14))*math.cos(math.tau*j/9),y+r*(.76+.18*math.cos(j*2.61+phase)+rng.uniform(.0,.16))*math.sin(math.tau*j/9))for j in range(9)]
    if not all(root_corridor_clear(xx,yy,cyl,.006)for xx,yy in outline+[(x,y)]):continue
    bottom=[];top=[]
    for j,(xx,yy)in enumerate(outline):
     lo,hi=grade.pair(xx,yy);bottom.append((xx,yy,lo-.00012));top.append((xx,yy,hi+h*(.22+.20*(.5+.5*math.sin(j*1.7+phase)))))
    apex=(x,y,grade.pair(x,y)[1]+h)
    mat='rho_floor_moss_dark' if rng.random()<.69 else 'rho_floor_moss_olive'
    row=dict(patch=n,bottom=bottom,top=top,apex=apex,height_m=h,material=mat)
    footprint=rho_moss_footprint(row)
    if not rho_footprints_clear(footprint,existing_litter+moss_footprints):continue
    moss.append(row);moss_footprints.append(footprint)
  # Slowly weathered leathery Rhodo fragments/whole small fallen leaves.
  # New forest-floor litter distinct from actual animated annual fall.
  for k in range(rng.randint(3,7)):
   angle=rng.random()*math.tau;d=span*math.sqrt(rng.random());x=cx+d*math.cos(angle);y=cy+d*math.sin(angle)
   if math.hypot(x,y)<b*1.18:continue
   theta=rng.random()*math.tau;L=rng.uniform(.035,.091);W=L*rng.uniform(.25,.36);curl=L*rng.uniform(.08,.25)
   if not rho_floor_litter_clear(cfg,cyl,grade,x,y,theta,L,W,curl):continue
   mat=('litter_deep','litter_decay','litter_decay','litter_tan')[rng.randrange(4)]
   litter.append(dict(patch=n,x=x,y=y,theta=theta,L=L,W=W,curl=curl,material=mat))
 # Keep actual new litter and moss as distinct ground pockets. When an
 # actual litter candidate overlaps a complete cushion or old litter
 # footprint, move it only locally within its original patch using
 # deterministic alternatives; retain physical size and actual curvature.
 occupied=existing_litter+moss_footprints;separated=[]
 for row in litter:
  x0=row['x'];y0=row['y'];theta=row['theta']
  for k in range(25):
   if k==0:x,y=x0,y0
   else:
    radius=.023*(1+(k-1)//8);a=theta+k*2.399963
    x,y=x0+radius*math.cos(a),y0+radius*math.sin(a)
   if not b*1.18<=math.hypot(x,y)<=b*6.6:continue
   q=rho_litter_footprint(x,y,theta,row['L'],row['W'])
   if not rho_footprints_clear(q,occupied):continue
   if not rho_floor_litter_clear(cfg,cyl,grade,x,y,theta,row['L'],row['W'],row['curl']):continue
   moved=dict(row,x=x,y=y,source_x=x0,source_y=y0,local_reseat_m=math.hypot(x-x0,y-y0))
   occupied.append(q);separated.append(moved);break
 return moss,separated

def add_rho_moss_cushion(g,row,M):
 # Actual closed low irregular tissue cushion, 19 vertices, 19 faces.
 # This is a contextual small moss mat, not individual botanical shoots.
 lo=[g.vertex(v)for v in row['bottom']];hi=[g.vertex(v)for v in row['top']];c=g.vertex(row['apex']);m=M[row['material']]
 g.face(tuple(reversed(lo)),m)
 for j in range(len(lo)):
  k=(j+1)%len(lo);g.quad(lo[j],lo[k],hi[k],hi[j],m);g.face((hi[j],hi[k],c),m)
def refine_rhododendron_forest_floor(materials,M,color):
 def context(name):
  ma=materials[M[name]];nd=ma.node_tree.nodes;lk=ma.node_tree.links;bs=nd.get('Principled BSDF')
  def node(t,label):
   n=nd.new(t);n.label=label;return n
  def put(n,k,v):
   if isinstance(v,(float,int,tuple)):n.inputs[k].default_value=v
   else:lk.new(v,n.inputs[k])
  def noise(q,s,d,label):
   n=node('ShaderNodeTexNoise',label);n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=.65;lk.new(q,n.inputs['Vector']);return n.outputs['Fac']
  def ramp(x,lo,hi,a,b,label):
   n=node('ShaderNodeValToRGB',label);n.color_ramp.elements[0].position=a;n.color_ramp.elements[0].color=color(lo);n.color_ramp.elements[1].position=b;n.color_ramp.elements[1].color=color(hi);lk.new(x,n.inputs[0]);return n.outputs['Color']
  def mix(x,y,f,label):
   n=node('ShaderNodeMixRGB',label);put(n,0,f);put(n,1,x);put(n,2,y);return n.outputs[0]
  def span(x,a,b,c,d,label):
   n=node('ShaderNodeMapRange',label);n.clamp=True;n.inputs['From Min'].default_value=a;n.inputs['From Max'].default_value=b;n.inputs['To Min'].default_value=c;n.inputs['To Max'].default_value=d;lk.new(x,n.inputs['Value']);return n.outputs['Result']
  def bump(x,s,d,label,previous=None):
   n=node('ShaderNodeBump',label);n.inputs['Strength'].default_value=s;n.inputs['Distance'].default_value=d;lk.new(x,n.inputs['Height'])
   if previous is not None:lk.new(previous,n.inputs['Normal'])
   return n.outputs['Normal']
  q=node('ShaderNodeTexCoord','Forest floor physical metres').outputs['Object']
  return locals()
 c=context('soil');q=c['q'];bs=c['bs'];lk=c['lk']
 broad=c['noise'](q,18,3.1,'Moist uneven humic loam patches')
 soil=c['ramp'](broad,'332820','675443',.19,.83,'Dark humus and organic brown loam')
 fine=c['noise'](q,290,2.4,'Actual metric small decomposed organic particles')
 soil=c['mix'](soil,c['ramp'](fine,'403229','7c6650',.22,.81,'Subtle fiber and soil particle variation'),.36,'Fine loam organic structure')
 old=bs.inputs['Base Color'].links[0].from_socket
 lk.new(c['mix'](soil,old,.19,'Retain original continuous rooted soil material'),bs.inputs['Base Color'])
 lk.new(c['span'](fine,.15,.85,.82,.96,'Damp organic earth, not wet varnish'),bs.inputs['Roughness'])
 normal=c['bump'](fine,.42,.00068,'Small organic loam surface')
 tiny=c['noise'](q,930,2.1,'Fine grit in shaded humus')
 lk.new(c['bump'](tiny,.23,.00019,'Tiny soil particle relief',normal),bs.inputs['Normal'])
 c['ma']['rho_forest_floor']='Dark moist organic loam on exact unchanged root-contact terrain'
 for name,lo,hi in (('rho_floor_moss_dark','35442a','66764d'),('rho_floor_moss_olive','465837','819064')):
  c=context(name);bs=c['bs'];lk=c['lk'];q=c['q']
  n=c['noise'](q,710,2.5,'Fine mottled low moss cushion')
  lk.new(c['ramp'](n,lo,hi,.20,.82,'Subtle woodland moss greens'),bs.inputs['Base Color'])
  lk.new(c['span'](n,.12,.87,.78,.93,'Matte moss surface'),bs.inputs['Roughness'])
  t=c['noise'](q,1900,2.,'Minute leafy moss-like texture')
  lk.new(c['bump'](t,.25,.00018,'Dense tiny moss cushion texture, not individual shoots'),bs.inputs['Normal'])
 for name,lo,hi in (('grass_shadow','3f512c','788953'),('grass_light','56683a','89975b'),('grass_dry','71603d','9d895e')):
  c=context(name);bs=c['bs'];lk=c['lk'];q=c['q']
  n=c['noise'](q,420,2.,'Quiet shade-grass color variation')
  lk.new(c['ramp'](n,lo,hi,.18,.82,'Muted understory sedge colors'),bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.69
 for name,lo,hi in (('litter_deep','523a29','816044'),('litter_tan','826744','b49b72'),('litter_decay','483a2b','796047')):
  c=context(name);bs=c['bs'];lk=c['lk'];q=c['q']
  n=c['noise'](q,160,2.2,'Irregular weathered evergreen litter tissue')
  fine=c['noise'](q,870,1.9,'Fine dried leaf fibers')
  col=c['mix'](c['ramp'](n,lo,hi,.19,.82,'Weathered mottled leaf litter'),c['ramp'](fine,lo,hi,.22,.80,'Tiny aged tissue color'),.18,'Organic leaf fragment detail')
  lk.new(col,bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.88
  lk.new(c['bump'](fine,.24,.00011,'Subtle dried leaf surface'),bs.inputs['Normal'])
