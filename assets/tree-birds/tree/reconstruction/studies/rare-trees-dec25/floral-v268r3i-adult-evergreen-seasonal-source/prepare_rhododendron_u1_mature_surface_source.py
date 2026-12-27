"""Additive Rhododendron mature leaf / bark surface source. No native operation."""
import argparse,pathlib,shutil
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('shader',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();assert not a.output.exists();shutil.copytree(a.base,a.output,ignore=shutil.ignore_patterns('__pycache__'))
shutil.copy2(a.shader,a.output/'rhododendron_mature_surface.py')
o=a.output/'organs.py';s=o.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,old;s=s.replace(old,new)
replace('self.capsule_valves=[];self.capsule_seed_ids=[]','self.capsule_valves=[];self.capsule_seed_ids=[];self.rho_mature_leaf_metres={};self.rho_mature_leaf_uv={}')
replace('''  return me

def V(x):''','''  if self.rho_mature_leaf_metres:
   assert set(self.rho_mature_leaf_metres)==set(self.rho_mature_leaf_uv)
   for name,values in (('rho_mature_leaf_metres',self.rho_mature_leaf_metres),('rho_mature_leaf_uv',self.rho_mature_leaf_uv)):
    at=me.attributes.new(name,type='FLOAT_VECTOR',domain='POINT')
    at.data.foreach_set('vector',[x for i in range(len(self.v)) for x in values.get(i,(0.,0.,0.))])
   me['actual_mature_rho_metric_leaf_vertices']=len(self.rho_mature_leaf_metres)
  return me

def V(x):''')
replace(''' up_mat=M["leaf_new"] if young else M[rng.choice(("leaf_dark","leaf_green","leaf_deep"))]
 tube(g,[(0,0,0),(petiole*.55,0,.001),(petiole,0,.0009)],[.0012 if rho else .0009,.001,.00075],vein_m,6,tx)
 L=length;W=width; phase=rng.uniform(0,TAU); nu=34 if rho else 48''',''' top_name="leaf_new" if young else rng.choice(("leaf_dark","leaf_green","leaf_deep"))
 mature_rho=rho and not young and mature_surface
 up_mat=M["rho_mature_"+top_name] if mature_rho else M[top_name]
 if mature_rho:under_m=M["rho_mature_indumentum"]
 tube(g,[(0,0,0),(petiole*.55,0,.001),(petiole,0,.0009)],[.0012 if rho else .0009,.001,.00075],M["rho_mature_petiole"] if mature_rho else vein_m,6,tx)
 L=length;W=width; phase=rng.uniform(0,TAU); nu=34 if rho else 48
 # Same random draw/order; true pair count available to mature surface.
 pairs=rng.randint(18,22) if rho else rng.randint(7,9)''')
replace('''  furrow=-.00035*math.sin(PI*u)*math.exp(-v*v*25) if rho else .00016*math.sin(PI*u)*math.exp(-v*v*25)
  return (petiole+u*L,half*v,center+arch+roll+furrow+.0009*v*math.sin(PI*u)*math.sin(phase+u*4))''','''  furrow=-.00035*math.sin(PI*u)*math.exp(-v*v*25) if rho else .00016*math.sin(PI*u)*math.exp(-v*v*25)
  if mature_rho:
   # Physical impressed dorsal midrib and shallow interveinal tissue
   # bullation; entire blade silhouette, thickness, petiole are retained.
   furrow-=.00022*math.sin(PI*u)*math.exp(-v*v*29)
   pairphase=(u-.085*min(1.,abs(v)/.90)-.09)*pairs/.77-.5
   between=math.sin(PI*pairphase)**2
   arch+=.00015*between*math.sin(PI*u)*abs(v)*(1-abs(v))
  return (petiole+u*L,half*v,center+arch+roll+furrow+.0009*v*math.sin(PI*u)*math.sin(phase+u*4))''')
replace(''' path=[b(u/12,0,.00046) for u in range(13)]
 tube(g,path,[.00052*(1-i/13)+.00008 for i in range(13)],vein_m,5,tx)
 # Lateral pairs as true thin surfaces: 18-23 Rhododendron / 7-9 Camellia.
 pairs=rng.randint(18,22) if rho else rng.randint(7,9)''',''' path=[b(u/12,0,-.00040 if mature_rho else .00046) for u in range(13)]
 tube(g,path,[.00052*(1-i/13)+.00008 for i in range(13)],M["rho_mature_lower_midrib"] if mature_rho else vein_m,5,tx)
 # Mature Rhodo dorsal veins are impressed; actual fine ribs are below.
 # Lateral pairs remain exact original 18-22 Rhodo / 7-9 Camellia.''')
replace('''   line=[b(u,0,.00039),b(u+(uu-u)*.2,side*.30,.00038),b(u+(uu-u)*.58,side*.64,.00035),b(uu,side*.90,.00031)]
   # Rhodo lateral veins are subdued; both blades have continuous petiole/midrib.
   tube(g,line,[.00012,.000105,.000075,.000025],M["leaf_vein_shadow"] if rho else vein_m,4,tx)
 g.leaf_pivots.append((first_leaf_vertex,len(g.v),tuple(base)))''','''   off=(-.00037,-.00037,-.00035,-.00033) if mature_rho else (.00039,.00038,.00035,.00031)
   line=[b(u,0,off[0]),b(u+(uu-u)*.2,side*.30,off[1]),b(u+(uu-u)*.58,side*.64,off[2]),b(uu,side*.90,off[3])]
   tube(g,line,[.00012,.000105,.000075,.000025],M["rho_mature_lower_lateral"] if mature_rho else M["leaf_vein_shadow"] if rho else vein_m,4,tx)
 if mature_rho:
  # Real leaf-local physical metres and individual paired-vein coordinate
  # fields, not Object-Generated coordinates shared across entire sprays.
  for j in range(first_leaf_vertex,len(g.v)):
   d=V(g.v[j])-V(base);q=(d.dot(x),d.dot(y),d.dot(z))
   u=max(0.,min(1.,(q[0]-petiole)/L))
   profile=(math.sin(PI*u)**.78)*(.83+.34*u)
   half=W*.5*max(.009,profile)
   vv=max(-1.,min(1.,q[1]/max(half,.0001)))
   g.rho_mature_leaf_metres[j]=q;g.rho_mature_leaf_uv[j]=(u,vv,float(pairs))
 g.leaf_pivots.append((first_leaf_vertex,len(g.v),tuple(base)))''')
replace(''' target.f.extend(tuple(off+i for i in f) for f in source.f);target.mi.extend(source.mi);target.leaf_count+=source.leaf_count''',''' target.f.extend(tuple(off+i for i in f) for f in source.f);target.mi.extend(source.mi);target.leaf_count+=source.leaf_count
 target.rho_mature_leaf_metres.update({off+i:q for i,q in source.rho_mature_leaf_metres.items()})
 target.rho_mature_leaf_uv.update({off+i:q for i,q in source.rho_mature_leaf_uv.items()})''')
replace('''[.0035,.0029,.0022,.00175],M["twig_rho"],8)''','''[.0035,.0029,.0022,.00175],M["rho_mature_shoot"],8)''')
replace('''[.0048 if rho else .0038,.0035,.0025,.0021],M["twig_rho"] if rho else M["twig_cam"],8)''','''[.0048 if rho else .0038,.0035,.0025,.0021],M["rho_mature_shoot"] if rho else M["twig_cam"],8)''')
replace('''  out.vertex(pos-V(base))
 for f,mat in zip(g.f,g.mi):''','''  new_id=out.vertex(pos-V(base))
  if j in g.rho_mature_leaf_metres:
   out.rho_mature_leaf_metres[new_id]=g.rho_mature_leaf_metres[j]
   out.rho_mature_leaf_uv[new_id]=g.rho_mature_leaf_uv[j]
 for f,mat in zip(g.f,g.mi):''')
replace('def leaf(g,rho,base,phi,length,width,petiole,tilt,rng,M,young=False):','def leaf(g,rho,base,phi,length,width,petiole,tilt,rng,M,young=False,mature_surface=False):')
replace('leaf(sub,True,seat,angle,L,W,Lp,tilt,rng,M,young=False)','leaf(sub,True,seat,angle,L,W,Lp,tilt,rng,M,young=False,mature_surface=True)')
replace('leaf(g,rho,V((0,0,S*u)),angle,L,W,Lp,tilt,rng,M,young=renewal)','leaf(g,rho,V((0,0,S*u)),angle,L,W,Lp,tilt,rng,M,young=renewal,mature_surface=(rho and not renewal))')
o.write_text(s)
o=a.output/'author.py';s=o.read_text()
replace('from bark_refinement import refine_bark','from bark_refinement import refine_bark\nfrom rhododendron_mature_surface import refine_rhododendron_mature_anatomy')
replace('stage("materials_ready",materials=len(materials))','''if rho:
 material("rho_mature_leaf_dark","243f2b",.37,.36,.025,translucency=.075)
 material("rho_mature_leaf_green","355439",.37,.36,.025,translucency=.085)
 material("rho_mature_leaf_deep","1c3425",.39,.34,.022,translucency=.065)
 material("rho_mature_indumentum","c2baa1",.87,.20,.012,translucency=.025)
 material("rho_mature_petiole","958c6c",.70,.23,noise=(710,"74684a","b4a886"),bump=(2200,.17,.00010),metric_colour=True)
 material("rho_mature_lower_midrib","acaa89",.68,.23,noise=(850,"8c886c","bcb69a"),metric_colour=True)
 material("rho_mature_lower_lateral","b7b29a",.75,.20)
 material("rho_mature_shoot","77745d",.70,.24,noise=(260,"655a43","92907a"),metric_colour=True)
 refine_rhododendron_mature_anatomy(materials,M,color)
 for name in ("rho_mature_leaf_dark","rho_mature_leaf_green","rho_mature_leaf_deep","rho_mature_indumentum","rho_mature_petiole","rho_mature_lower_midrib","rho_mature_lower_lateral"):
  seasonal_material_colour(name,'native_senescence_amount','96723b',.67)
stage("materials_ready",materials=len(materials))''')
o.write_text(s)
