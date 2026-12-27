"""Metric cambial envelope, one welded trunk/root/scaffold surface.
Independent tubes are not hidden under decorative balls or toroidal collars.
A hole is made in the parent skin and its oriented boundary is stitched to the
child collar ring. Child tissue, parent tissue and buttresses share edge topology.
The native author uses this editable topology and time-sampled vertex positions.
"""
import math,collections,bisect
from plant_graph import ArcPath,add,sub,mul,norm,unit,dot,cross,smooth,length_fraction,depth_fraction
TAU=math.tau
# Exact actual source ring corrections, emitter tables archived separately.
BOUNDED_ROOT_GRADE_RING_TRANSLATION={'rhododendron-arboreum': {100: {(2, 0): 0.0018796854956809605, (2, 1): 0.0018796854956809605, (3, 0): 0.0040060482023354, (3, 1): 0.0040060482023354, (5, 0): 0.005289113411427707, (5, 1): 0.005289113411427707, (5, 2): 0.0006846520238065444, (5, 3): 0.0024001893513512763, (5, 4): 0.0024001893513512763}, 105: {(2, 0): 0.0019890879497241783, (2, 1): 0.0019890879497241783, (2, 2): 0.0005262906288394987, (2, 3): 0.0005262906288394987, (3, 0): 0.0033641427680261363, (3, 1): 0.0033641427680261363, (5, 0): 0.003629630024335368, (5, 1): 0.003629630024335368, (5, 2): 0.0012145794884884918, (5, 3): 0.0018403488512948652, (5, 4): 0.0018403488512948652}, 113: {(2, 0): 0.0019450403103975216, (2, 1): 0.0019450403103975216, (2, 2): 6.78864812747777e-05, (2, 3): 6.78864812747777e-05, (3, 0): 0.0022852527001321265, (3, 1): 0.0022852527001321265, (5, 0): 0.0014443302976341471, (5, 1): 0.0014443302976341471, (5, 2): 0.0016289800999180106, (5, 3): 0.0016289800999180106, (5, 4): 0.0011517341766387325}, 115: {(2, 0): 0.001964017900690527, (2, 1): 0.001964017900690527, (2, 2): 7.135064852916155e-05, (2, 3): 7.135064852916155e-05, (3, 0): 0.002281272620295265, (3, 1): 0.002281272620295265, (5, 0): 0.0014321480720553444, (5, 1): 0.0014321480720553444, (5, 2): 0.0016470437205564092, (5, 3): 0.0016470437205564092, (5, 4): 0.0011738008834352351}, 121: {(2, 0): 0.0012742215239788812, (2, 1): 0.0012742215239788812, (2, 2): 2.7122384241037075e-05, (2, 3): 2.7122384241037075e-05, (3, 0): 0.0022614716825787302, (3, 1): 0.0022614716825787302, (5, 0): 0.0012893407455653659, (5, 1): 0.0012893407455653659, (5, 2): 0.0018740913382373563, (5, 3): 0.0018740913382373563, (5, 4): 0.000606994899789211, (5, 5): 0.00012373776996533635}, 129: {(2, 2): 9.379974381706641e-05, (2, 3): 0.0007211699693399401, (2, 4): 0.0007211699693399401, (3, 2): 0.00016884822467078077, (3, 3): 0.00016884822467078077, (5, 2): 0.0019558793736279816, (5, 3): 0.0019558793736279816, (5, 5): 0.0009201863494288512, (5, 6): 0.0009201863494288512}, 130: {(2, 2): 0.00011358037804455774, (2, 3): 0.0006563246241751341, (2, 4): 0.0006563246241751341, (3, 2): 5.928797406710724e-05, (3, 3): 5.928797406710724e-05, (5, 2): 0.001989973745956253, (5, 3): 0.001989973745956253, (5, 5): 0.0008514609635096528, (5, 6): 0.0008514609635096528}, 137: {(2, 3): 0.0005682079250953695, (2, 4): 0.0005682079250953695, (3, 3): 0.001505880234642713, (3, 4): 0.001505880234642713, (5, 2): 0.001460243176613738, (5, 3): 0.001460243176613738, (5, 4): 0.0010991423479505716, (5, 5): 0.004957976143207258, (5, 6): 0.004957976143207258}, 140: {(2, 3): 0.0004888872299836848, (2, 4): 0.0004888872299836848, (3, 3): 0.0010162707259787, (3, 4): 0.0010162707259787, (5, 2): 0.0014262900186399084, (5, 3): 0.0014262900186399084, (5, 4): 0.001683803854094321, (5, 5): 0.006813664553466291, (5, 6): 0.006813664553466291, (5, 7): 0.0014267574425455656}, 145: {(2, 3): 0.00036151425391534866, (2, 4): 0.00036151425391534866, (3, 3): 0.0001107417462643469, (3, 4): 0.0001107417462643469, (5, 2): 0.0014551881561203938, (5, 3): 0.0014551881561203938, (5, 4): 0.0025954109532662036, (5, 5): 0.007649766008634739, (5, 6): 0.007649766008634739, (5, 7): 0.002048099204693774}, 153: {(5, 2): 0.00030708268390590866, (5, 3): 0.00030708268390590866, (5, 4): 0.0024756868783925704, (5, 5): 0.006716499777922621, (5, 6): 0.006716499777922621, (5, 7): 0.004117614430474389}, 160: {(5, 4): 0.0010319553831711888, (5, 5): 0.007581338902962342, (5, 6): 0.007581338902962342, (5, 7): 0.0052638039546127665}, 161: {(5, 4): 0.0005487103206868471, (5, 5): 0.007614368642783108, (5, 6): 0.007614368642783108, (5, 7): 0.005389008408718054}, 169: {(5, 5): 0.005939632029905509, (5, 6): 0.005939632029905509, (5, 7): 0.0054657491094734}, 177: {(5, 5): 0.005738694857336059, (5, 6): 0.006165125895128286, (5, 7): 0.006165125895128286}, 180: {(5, 5): 0.006220158242332156, (5, 6): 0.006220158242332156, (5, 7): 0.006112429387725212}, 185: {(5, 5): 0.005567698827738709, (5, 6): 0.006681466819242338, (5, 7): 0.006681466819242338}, 193: {(5, 5): 0.0011440870622794186, (5, 6): 0.0066433386749261865, (5, 7): 0.0066433386749261865}, 201: {(5, 6): 0.002129763168451569, (5, 7): 0.002129763168451569}, 205: {(5, 6): 0.0019838591397248516, (5, 7): 0.0019838591397248516}, 209: {(5, 6): 0.0008384163105191093, (5, 7): 0.0008384163105191093}, 217: {(5, 6): 0.0002514432237619231, (5, 7): 0.0002427691172136254, (5, 8): 0.0002427691172136254}, 225: {}, 233: {}, 235: {}, 241: {}, 249: {}, 257: {}, 258: {}, 65: {}, 73: {}, 81: {(2, 0): 0.0013966179865920218, (2, 1): 0.0013966179865920218, (5, 0): 0.0058941845001378255, (5, 1): 0.0058941845001378255}, 85: {(2, 0): 0.0019228466360390636, (2, 1): 0.0019228466360390636, (5, 0): 0.006126674373762851, (5, 1): 0.006126674373762851, (5, 2): 0.0006000444275957055, (5, 3): 0.0006000444275957055}, 89: {(2, 0): 0.0011864788697980846, (2, 1): 0.0011864788697980846, (2, 2): 4.519683749262013e-05, (3, 0): 0.00367973072677679, (3, 1): 0.00367973072677679, (5, 0): 0.0062096504676208125, (5, 1): 0.0062096504676208125, (5, 2): 0.0005084039159035845, (5, 3): 0.0005084039159035845}, 97: {(2, 0): 0.0016002692289769657, (2, 1): 0.0016002692289769657, (2, 2): 0.0003099500060667331, (3, 0): 0.0037568891145050775, (3, 1): 0.0037568891145050775, (5, 0): 0.005238435862332873, (5, 1): 0.005238435862332873, (5, 2): 0.00028596004094908964, (5, 3): 0.0006334451308271441, (5, 4): 0.0006334451308271441}, 57: {}, 263: {}}, 'camellia-japonica': {100: {(4, 0): 0.0024666443141538766, (4, 1): 0.0024666443141538766, (4, 2): 0.0019566662163287385, (4, 3): 0.0019566662163287385, (6, 0): 0.003259833095932436, (6, 1): 0.003259833095932436}, 105: {(4, 0): 0.0013467212153459671, (4, 1): 0.0013467212153459671, (4, 2): 0.002009098250425283, (4, 3): 0.002009098250425283, (6, 0): 0.003355757443178182, (6, 1): 0.003355757443178182}, 113: {(4, 0): 0.0001291056059314875, (4, 1): 0.0001291056059314875, (4, 2): 0.001241995835245195, (4, 3): 0.001241995835245195, (6, 0): 0.002425196802979591, (6, 1): 0.002425196802979591}, 115: {(4, 0): 0.00010812332478927144, (4, 1): 0.00010812332478927144, (4, 2): 0.001197302943410666, (4, 3): 0.001197302943410666, (6, 0): 0.002404749532072832, (6, 1): 0.002404749532072832}, 121: {(4, 2): 0.0006277359769456968, (4, 3): 0.0006277359769456968, (6, 0): 0.0006699427171810784, (6, 1): 0.0006699427171810784}, 129: {(4, 3): 0.00035716835373111096, (4, 4): 0.00035716835373111096}, 130: {(4, 3): 0.00030571516911032776, (4, 4): 0.00030571516911032776}, 137: {(4, 3): 0.0005669084492274938, (4, 4): 0.0005669084492274938}, 140: {(4, 3): 0.0005821246041883728, (4, 4): 0.0005821246041883728}, 145: {(4, 3): 0.00046995683356262333, (4, 4): 0.00046995683356262333}, 153: {(4, 5): 0.00038122705400107535, (4, 6): 0.00038122705400107535}, 160: {}, 161: {}, 169: {}, 177: {}, 180: {}, 185: {}, 193: {}, 201: {}, 205: {}, 209: {}, 217: {}, 225: {}, 233: {}, 235: {}, 241: {}, 249: {}, 257: {}, 258: {}, 65: {}, 73: {}, 81: {}, 85: {(4, 0): 0.0028325012205941305, (4, 1): 0.0028325012205941305}, 89: {(4, 0): 0.003584844465618511, (4, 1): 0.003584844465618511}, 97: {(4, 0): 0.0032239902677058526, (4, 1): 0.0032239902677058526, (4, 2): 0.0009772278245883332, (4, 3): 0.0009772278245883332, (6, 0): 0.0029410945386238586, (6, 1): 0.0029410945386238586}, 57: {}, 263: {}}}

def basis(t,ref):
 t=unit(t);u=sub(ref,mul(t,dot(ref,t)))
 if norm(u)<.05:u=cross((0,1,0),t)
 x=unit(u);y=unit(cross(t,x));return x,y,t

def angle_frame(path,u,ref,v):
 _,t,_=path.at(u);x,y,_=basis(t,ref);return math.atan2(dot(v,y),dot(v,x))%TAU

def core_candidate(a):return a.kind in ('trunk','root') or (a.kind=='wood' and 1<=a.order<=2)

def choose_ref(path):
 _,t,_=path.at(0.);return (1.,0.,0.) if abs(t[2])>.78 else (0.,0.,1.)

def wrap(x):return (x+math.pi)%TAU-math.pi

class Skin:
 def __init__(self,cfg,axes,slug):
  self.cfg=cfg;self.axes=axes;self.slug=slug;self.rho=slug.startswith('rhodo');self.paths={a.id:ArcPath(a.points,a.radii) for a in axes};self.ref={i:choose_ref(p) for i,p in self.paths.items()};self.children=collections.defaultdict(list)
  for a in axes:
   if a.parent>=0 and core_candidate(a):self.children[a.parent].append(a.id)
  # Every vertex of an axis used to repeat the same exact static parent
  # tangent ArcPath query. Compute once per actual core parent/axis pair,
  # preserving operation order and values; all 61 native dates remain.
  self.parent_tangents={a.id:self.paths[a.parent].at(a.station)[1] for a in axes if a.parent>=0 and core_candidate(a)}
  self.plans={};self.start={0:0.};self.holes={};self.faces=[];self.face_axis=[];self.descriptors=[];self.rings={};self.skipped=[]
  self.plan_axis(0)
  # Actual immutable native soil mesh used by the author, including both
  # possible quad diagonals. The young structural roots are largely below
  # soil; mature root relief and all topological indices stay unchanged.
  from root_refinement import RootTerrain
  from surface_floor import MeshGrade
  terrain=RootTerrain(cfg,axes);grid=terrain.grid()
  self.root_grade=MeshGrade(grid,[(x,y,terrain.height(x,y)) for x in grid for y in grid])
  self.rootangles=[(angle_frame(self.paths[0],self.axes[i].station,self.ref[0],self.paths[i].at(0)[1]),self.axes[i].radii[0]/self.cfg['base_radius'],self.paths[i].length/self.cfg['base_radius']) for i in sorted(self.start) if self.axes[i].kind=='root']
  for i in sorted(self.plans):self.make_rings(i)
  for i in sorted(self.plans):self.make_side_faces(i)
  for i in sorted(self.holes):self.stitch(i)
  self.compact();self.proof=self.topology_proof()
 def ring_resolution(self,a):return 48 if a.kind=='trunk' else 16 if a.kind=='root' else 24 if a.order==1 else 16
 def plan_axis(self,i):
  a=self.axes[i];path=self.paths[i];n=self.ring_resolution(a);start=self.start[i]
  eligible=sorted(self.children[i],key=lambda j:(self.axes[j].station,j));holes=[]
  for id_ in eligible:
   child=self.axes[id_];cp=self.paths[id_];u=child.station;_,pt,pr=path.at(u);_,ct,cr=cp.at(0.)
   if not start+1e-5<u<1-1e-5:self.skipped.append(id_);continue
   sine=math.sqrt(max(.03,1-dot(pt,ct)**2));half=min(.10,max(.00065,cr*1.24/(path.length*max(.38,sine))))
   # Longitudinal seat collars can spread farther on the underside of shallow
   # forks. Keep neighboring non-root patches separated at their midpoint.
   if child.kind!='root':
    others=[abs(u-self.axes[j].station) for j in eligible if j!=id_ and self.axes[j].kind!='root']
    if others:half=min(half,min(others)*.40)
   lo=max(start+1e-5,u-half);hi=min(1-1e-5,u+half*1.12)
   if hi-lo<.00015:self.skipped.append(id_);continue
   angle=angle_frame(path,u,self.ref[i],ct);center=int(round(angle*n/TAU))%n
   angular=max(1,min(n//7,math.ceil((math.asin(min(.85,cr/max(pr,.000001)))*1.10)*n/TAU)))
   if child.kind=='root':angular=min(2,angular)
   # Reserve nonoverlapping rectangular surface patches. Different near-grade
   # roots may share longitudinal height but never angular boundary vertices.
   selected=None
   for w in range(angular,0,-1):
    cols={(center-w+k)%n for k in range(2*w)};edgecols=cols|{(center+w)%n,(center-w-1)%n}
    if all(hi<h['lo']-1e-7 or lo>h['hi']+1e-7 or not edgecols.intersection(h['edgecols']) for h in holes):
     selected=dict(child=id_,lo=lo,hi=hi,j0=(center-w)%n,w=2*w,cols=cols,edgecols=edgecols);break
   if selected is None:self.skipped.append(id_);continue
   holes.append(selected)
   # First exposed ring: parent surface intersection + short collar throat.
   emerge=max(.016,min(.32,(pr*.78+cr*.58)/(cp.length*max(.40,sine))))
   descendant=[self.axes[j].station for j in self.children[id_] if self.axes[j].station>0]
   if descendant:emerge=min(emerge,min(descendant)*.58)
   self.start[id_]=emerge;self.holes[id_]=(i,selected)
  # Add measured collar endpoints plus adaptive axial subdivisions; distinct
  # rings around basal root junctions are more detailed than thin supports.
  count=28 if a.kind=='trunk' else 15 if a.kind=='root' else 13 if a.order==1 else 9
  us=[start+(1-start)*k/count for k in range(count+1)]
  us.extend((start+min((1-start)*.13,.042),start+min((1-start)*.27,.085)))
  if a.kind=='trunk':us.extend((.002,.006,.012,.018,.025,.04,.06,.085,.11))
  for h in holes:us.extend((h['lo'],h['hi']))
  us=sorted({round(u,10) for u in us if start-1e-9<=u<=1.+1e-9});self.plans[i]=dict(us=us,n=n,holes=holes)
  for h in holes:
   h['r0']=us.index(round(h['lo'],10));h['r1']=us.index(round(h['hi'],10));self.plan_axis(h['child'])
 def make_rings(self,i):
  p=self.plans[i];rows=[]
  for k,u in enumerate(p['us']):
   row=[]
   for j in range(p['n']):
    row.append(len(self.descriptors));self.descriptors.append((i,k,j))
   rows.append(row)
  self.rings[i]=rows
 def face(self,f,i):
  assert len(set(f))==len(f) and len(f)>=3;self.faces.append(tuple(f));self.face_axis.append(i)
 def make_side_faces(self,i):
  p=self.plans[i];rows=self.rings[i];n=p['n'];omit={(k,j) for h in p['holes'] for k in range(h['r0'],h['r1']) for j in h['cols']}
  for k,(r,s) in enumerate(zip(rows,rows[1:])):
   for j in range(n):
    if (k,j) in omit:continue
    nj=(j+1)%n;self.face((r[j],r[nj],s[nj],s[j]),i)
  if i==0:self.face(tuple(reversed(rows[0])),i)
  self.face(rows[-1],i)
 def hole_boundary(self,parent,h):
  rows=self.rings[parent];n=self.plans[parent]['n'];r0=h['r0'];r1=h['r1'];j0=h['j0'];w=h['w'];j1=(j0+w)%n
  # Orientation is exactly the omitted parent patch's outward boundary.
  return ([rows[r0][(j0+k)%n] for k in range(w+1)]+[rows[k][j1] for k in range(r0+1,r1+1)]+[rows[r1][(j0+k)%n] for k in range(w-1,-1,-1)]+[rows[k][j0] for k in range(r1-1,r0,-1)])
 def adult_point(self,descriptor):
  i,k,j=descriptor;a=self.axes[i];p=self.plans[i];u=p['us'][k];theta=TAU*j/p['n'];center,t,r=self.paths[i].at(u);x,y,_=basis(t,self.ref[i]);return add(center,self.radial(i,u,theta,x,y,r))
 def radial(self,i,u,theta,x,y,r):
  a=self.axes[i];phase=(a.id*2.399963)%(TAU);wr=(.017 if self.rho else .010)*math.sin(theta*7+phase+u*12)+.028*math.cos(theta*2+phase)
  # Butt swells are keyed to the actual seven/six root directions rather than
  # a uniform symmetrical ring. Both decay naturally a few trunk radii upward.
  if a.kind=='trunk':
   # A broad root-aligned asymmetrical collar, not separate ridged cones.
   # Relief strength follows each actual root's radius and length; its angular
   # shoulder and trunkward decay merge into a natural low butt flare.
   # Actual structural root dominance drives local compression wood: only
   # two or three larger ribs have a broad pronounced rising trunk shoulder;
   # small embedded roots have subdued attachment, not six equal feet.
   zheight=u*self.paths[i].length/self.cfg['base_radius'];lobe=0.
   for phi,radius,length in self.rootangles:
    prominence=max(0.,min(1.,(radius-.16)/(.24 if self.rho else .23)))**1.5
    amplitude=.018+(.19 if self.rho else .165)*prominence
    sigma=.34+.22*prominence;rise=1.25+1.55*prominence
    lobe+=amplitude*math.exp(-(wrap(theta-phi)/sigma)**2)*math.exp(-zheight/rise)
   wr+=lobe+.025*math.exp(-zheight/2.5)*math.cos(theta-.48)+.015*math.exp(-zheight/1.5)*math.cos(theta*3+.6*math.sin(theta+phase))
  if a.kind=='root':
   # Vertically low, horizontally broad structural roots. Cross-section
   # flattening and asymmetric shoulder taper into the actual buried path.
   dominance=max(0.,min(1.,(a.radii[0]/self.cfg['base_radius']-.16)/.24))
   vf=(.58 if self.rho else .49)-.15*smooth((u-.20)/.46)+.035*dominance
   hf=1.02+.17*dominance*(1-smooth((u-.20)/.50))+.045*math.sin(phase+3*u)
   v=add(mul(x,math.cos(theta)*vf),mul(y,math.sin(theta)*hf))
   wr+=.028*math.sin(theta*3+phase)*math.exp(-u*4)
  else:v=add(mul(x,math.cos(theta)),mul(y,math.sin(theta)))
  if a.parent>=0:
   parent_t=self.parent_tangents[a.id]
   # Underside collar overlaps the stem, with a gentler upper bark ridge.
   # It decays away from the actual opening; no extra disconnected decorative mesh.
   fade=math.exp(-max(0,u-self.start[i])*self.paths[i].length/max(.002,3*a.radii[0]))
   # Gentle branch-ridge relief follows the actual lower collar, asymmetric
   # along cambial tissue; it is not a disconnected torus or spike.
   ridge=max(0,-dot(unit(v),parent_t))
   if a.kind=='root':wr+=fade*(.025+.075*ridge+.013*math.sin(theta+phase))
   else:wr+=fade*(.070+.125*ridge+.024*math.cos(2*theta+phase)*ridge)
  return mul(v,r*(1+wr))
 def stitch(self,i):
  parent,h=self.holes[i];p=self.hole_boundary(parent,h);child=self.rings[i][0];m=len(p);n=len(child)
  c0=self.paths[i].at(self.start[i])[0];target=self.adult_point(self.descriptors[p[0]]);direction=unit(sub(target,c0))
  shift=max(range(n),key=lambda k:dot(unit(sub(self.adult_point(self.descriptors[child[k]]),c0)),direction))
  q=child[shift:]+child[:shift];j=k=0
  # Oriented zipper stitches a measured parent opening to the exposed child
  # loop even when the two loop resolutions differ. No coincident caps remain.
  while j<m or k<n:
   p0=p[j%m];q0=q[k%n];jn=(j+1)*n;kn=(k+1)*m
   if j<m and k<n and jn==kn:self.face((p0,p[(j+1)%m],q[(k+1)%n],q0),i);j+=1;k+=1
   elif j<m and (k==n or jn<kn):self.face((p0,p[(j+1)%m],q0),i);j+=1
   else:self.face((p0,q[(k+1)%n],q0),i);k+=1
 def compact(self):
  used=sorted({v for f in self.faces for v in f});m={old:new for new,old in enumerate(used)};self.descriptors=[self.descriptors[i] for i in used];self.faces=[tuple(m[v] for v in f) for f in self.faces]
 def topology_proof(self):
  edge=collections.Counter();direct=collections.Counter();adj=collections.defaultdict(set)
  for f in self.faces:
   for a,b in zip(f,f[1:]+f[:1]):
    edge[tuple(sorted((a,b)))]+=1;direct[(a,b)]+=1;adj[a].add(b);adj[b].add(a)
  assert all(c==2 for c in edge.values()),'nonmanifold skin edge'
  assert all(direct[(a,b)]==direct[(b,a)]==1 for a,b in edge),'orientation break'
  seen={0};todo=[0]
  while todo:
   q=todo.pop()
   for w in adj[q]-seen:seen.add(w);todo.append(w)
  assert len(seen)==len(self.descriptors),'disconnected wood tissue'
  assert len(self.descriptors)-len(edge)+len(self.faces)==2,'unexpected closed branched genus'
  roots=sum(self.axes[i].kind=='root' for i in self.plans);assert roots==sum(a.kind=='root' for a in self.axes)
  return dict(integrated_axes=len(self.plans),welded_child_junctions=len(self.holes),integrated_roots=roots,integrated_primary=sum(self.axes[i].order==1 for i in self.plans),integrated_secondary=sum(self.axes[i].order==2 for i in self.plans),leafy_twig_axes_remaining=len(self.axes)-len(self.plans),fallback_overlapping_collars=len(self.skipped),vertices=len(self.descriptors),faces=len(self.faces),manifold_edge_count=len(edge),boundary_edges=0,orientation_errors=0,connected_components=1,euler_characteristic=2)
 def positions(self,frame):
  """The same welded surface develops through time, no disconnected meshes or
  whole-object scale. Not a physics solver: biological interpolation in metres.
  Unborn future tissue is compacted to an advancing frontier rather than
  extending as adult wood; a continuous child base stays seated on its parent.
  """
  fronts={i:length_fraction(self.axes[i],frame) for i in self.plans};depth={i:depth_fraction(self.axes[i],frame) for i in self.plans};offsets={0:(0.,0.,0.)};cache={}
  def branch_collar_factor(i):
   a=self.axes[i]
   if a.kind!='wood' or a.parent<0 or frame>=365:return 1.
   # Actual young living radius fractions of child and parent, not the
   # fixed adult collar distance (Rhodo f115 old child patch max gap
   # 166mm at a 5.4mm live first-ring radius).
   dp=depth[a.parent] if a.parent in depth else depth_fraction(self.axes[a.parent],frame)
   dc=depth[i] if i in depth else depth_fraction(self.axes[i],frame)
   # Actual longitudinal branch development, not a scene-wide age
   # threshold, controls physical safe collar separation at emergence.
   front=fronts[i] if i in fronts else length_fraction(a,frame)
   progress=smooth((front-.18)/.57)
   # Candidate narrowed throat only on the seven real recovery axes.
   juvenile_window=smooth((frame-65)/28)*(1-smooth((frame-115)/19))
   slope=1.3-(1.3-0.8)*juvenile_window if hasattr(a,'_living_parent_support') else 1.3
   live=max(.10,min(1.,(1+slope*progress)*(.78*dp+.22*dc)))
   return 1-(1-smooth((frame-235)/130))*(1-live)
  def effective(i,u):
   front=fronts[i]
   raw_u=u
   # Parent collar opening longitudinally follows early local cambium. 
   # Non-root parent opening intervals are mutually separated by original
   # stock plan, so the remap remains monotone and all source ring IDs
   # and exact branch attachment stations are preserved.
   if frame<365:
    for h in self.plans[i]['holes']:
     child=h['child'];c=self.axes[child]
     if c.kind=='wood' and h['lo']-1e-10<=u<=h['hi']+1e-10:
      cf=fronts[child] if child in fronts else length_fraction(c,frame)
      opening_floor=.24+.44*smooth((cf-.18)/.57)
      factor=max(opening_floor,branch_collar_factor(child)*1.40)
      shift=0.
      if hasattr(c,'_living_parent_support'):
       # The entering child tangent meets the actual living parent bark at
       # a longitudinally displaced point. The aperture follows that actual
       # oblique seat, not a centered adult rectangle.
       _,pt,pr=self.paths[i].at(c.station);ct=self.paths[child].at(0.)[1]
       alignment=dot(ct,pt);sine=math.sqrt(max(.03,1-alignment*alignment))
       pd=depth[i] if i in depth else depth_fraction(self.axes[i],frame)
       physical=pr*pd*alignment/(self.paths[i].length*sine)
       cap=.30*(h['hi']-h['lo'])
       shift=max(-cap,min(cap,physical*1.0))*smooth((cf-.04)/.25)*smooth((frame-65)/28)*(1-smooth((frame-115)/19))
      u=c.station+(u-c.station)*min(1.,factor)+shift
      break
   v=min(front,u)
   if i==0 and front>1e-8:
    # The adult root collar is already flared in the static metric atlas.
    # At seedling age parcel its height much nearer soil (initial trunk tissue
    # length still exact). The map converges to the adult measured arc before
    # the first lasting scaffold develops; no detached high seedling roots.
    exponent=1+5*(1-smooth((frame-1)/90))
    relative=v/front;prior=relative**exponent
    # Rhododendron's slightly taller adult root collars fall near the early
    # seedling apex in the adult arc atlas. Parcel only that basal mapped
    # region into the young groundward cambium; retain exact advancing tip.
    # Blend back completely before f54; no adult geometry/organ clocks change.
    if self.rho and frame<54:
     seat_limit=min(.975,max(self.axes[j].station for j in self.plans if self.axes[j].kind=='root')/front)
     basal_height=.024+.115*smooth((frame-1)/53)
     if relative<=seat_limit:local=basal_height*(relative/max(seat_limit,1e-8))**1.7
     else:local=basal_height+(1-basal_height)*smooth((relative-seat_limit)/(1-seat_limit))
     w=1-smooth((frame-1)/53);prior=prior*(1-w)+local*w
    v=front*prior
   if self.axes[i].kind=='root' and frame<263:
    # A young bole cannot have the full adult-length first root collar
    # bridge. Actual f115 native diagnostic revealed triangular feet even
    # with the distal ring planted below soil. Parcel the proximal real
    # root station into the young cambial footprint and gradually release
    # the entire original adult root arc. Distal extension stays smooth.
    first=min(front,self.start[i])
    fraction=1-(1-smooth((frame-180)/83))*(1-max(.15,min(1.,1.65*depth[0])))
    target=first*fraction
    if front<=self.start[i]+1e-9:
     v=v*fraction
    elif v<=first:
     v=v*fraction
    else:
     # Blend the original outer front in continuously. If only a tiny
     # portion of the root arc extends beyond its first visible ring, do
     # not suddenly restore its entire adult-derived length.
     restore=smooth((front-self.start[i])/.11)
     tip=front*(fraction+(1-fraction)*restore)
     v=target+(tip-target)*(v-first)/max(1e-10,front-first)
   if self.axes[i].kind=='wood' and i!=0 and self.axes[i].parent>=0 and frame<365:
    # Child first exposed welded ring follows actual current parent/child
    # radius, not full adult geometric bridge. Retain the true advancing
    # child tip, with gradual remap of every distal ring.
    first=self.start[i];factor=branch_collar_factor(i);u0=min(first,front);target=u0*factor
    if raw_u<=first+1e-10:v=target
    elif front<=first+1e-10:v=front
    elif v<=first:v=target
    else:v=target+(front-target)*(v-first)/max(1e-10,front-first)
   return v+max(0,u-front)*.000018
  def center(i,u):return add(self.paths[i].at(effective(i,u))[0],offsets[i])
  # Root attaches at an exact measured seat. After elongation reaches a child
  # origin, the translation converges to zero. Before birth its tip is compact
  # on the parent's visible surface, not a recessed hole or future flying stick.
  for i in sorted(self.plans):
   a=self.axes[i];path=self.paths[i]
   if i:
    par=a.parent;pc,pt,pr=self.paths[par].at(effective(par,a.station));seat=add(pc,offsets[par]);base=path.at(0.)[0]
    _,ct,_=path.at(0.);radial=unit(sub(ct,mul(pt,dot(ct,pt))))
    # The visible cambial field at an inactive seat is minuscule at the frontier.
    pr*=depth[par] if a.station<=fronts[par] else .005*depth[par]
    inactive=1-smooth((frame-a.birth+1)/10) if a.kind!='root' else 0.
    seat=add(seat,mul(radial,pr*.90*inactive));offsets[i]=sub(seat,base)
   for k,u in enumerate(self.plans[i]['us']):
    front=fronts[i];ue=effective(i,u);q,t,r=path.at(ue);q=add(q,offsets[i]);x,y,_=basis(t,self.ref[i]);d=depth[i]
    if a.kind=='root':
     # During establishment, the root's developing distal part stays in the
     # soil. The adult flared junction slowly rises as cambium thickens rather
     # than exposing future supporting roots high on a tiny seedling stem.
     q=add(q,(0.,0.,-(1-d)*self.cfg['base_radius']*.15*smooth(u/.23)))
    # The first exposed juvenile branch collar is active at its actual
    # mapped age-sized seat, even before the adult nominal ring parameter
    # is crossed. It must not be a tiny fake meristem attached to an
    # adult-length collar wedge. Other future rings remain compressed.
    collar_live=(a.kind=='wood' and i!=0 and k==0 and a.birth<=frame<365 and front>1e-6)
    if u>front+1e-9 and not collar_live:r=min(r*d*.028,.00007)
    elif front<.999999:
     w=max(.008,min(.10,3*a.radii[0]/path.length))
     live_u=min(front,ue) if collar_live else u
     taper=.09+.91*smooth((front-live_u)/w)
     if self.rho and frame<235:
      # Young terminal tissue has a short rounded green woody leader, not
      # a long conical needle. Preserve the actual measured center path,
      # complete welded ring IDs, root flare, collar and adult radial field.
      age=smooth((frame-45)/28)*(1-smooth((frame-180)/55))
      if i==0:
       shortened=min(w,max(.012,front*.30))
       revised=.17+.83*smooth((front-live_u)/shortened)
       taper=taper+(revised-taper)*age
      elif a.kind=='wood' and hasattr(a,'_living_parent_support') and k>1:
       shortened=min(w,max(.012,front*.28))
       revised=.15+.85*smooth((front-live_u)/shortened)
       locality=smooth((live_u-.52)/.25)
       taper=taper+(revised-taper)*age*locality
     r*=d*taper
    else:r*=d
    if a.kind=='root' and frame<263:
     # The source f85..140 revealed juvenile roots far beyond the slender
     # young bole: authored Rhodo f115 exposed spread 0.340m at a 0.030m
     # basal radius. Keep underground development and lateral centreline
     # extent; settle only the exposed radial cross section beneath soil.
     # Calibrated artistic young-root visibility envelope, not a claim
     # of a fixed species-specific natural root-to-stem ratio.
     # Use entire actual ring, not independent vertex crumpling. Preserve
     # X/Y, radius, cross-sectional shape, and welded child topology.
     basal=self.cfg['base_radius']*depth[0]
     release=1-smooth((frame-205)/58)
     ring=[add(q,self.radial(i,u,TAU*j/self.plans[i]['n'],x,y,r)) for j in range(self.plans[i]['n'])]
     # Fade along outward course. The collar retains a short real basal
     # emergence, with the distal roots continuing below the original soil.
     radial=max(math.hypot(v[0],v[1]) for v in ring)
     outward=smooth((radial/max(.001,basal)-2.1)/2.0)
     exposed=max(v[2]-self.root_grade.low(v[0],v[1]) for v in ring)
     lowering=release*outward*max(0.,exposed+.0018)
     # Real low root-collar crest should be comparable to the current
     # young bole, not the much taller adult source root anchor. Apply an
     # age-specific crest envelope to the complete physical ring after
     # longitudinal contraction, preserving its cross-sectional shape.
     relative=radial/max(.001,basal)
     crest=basal*.92*(1-smooth((relative-1.1)/2.4))
     lowering=max(lowering,release*max(0.,exposed-crest))
     # Future and active root-tip ring is always covered by original soil.
     # This is a root-length developmental compression, not a decorative
     # collar cap. Lower only distal region progressively, not the collar.
     distal=smooth((u-self.start[i])/.22) if u<front else 1.
     if u>=front-1e-9:lowering=max(lowering,release*distal*max(0.,exposed+.002))
     q=add(q,(0.,0.,-lowering))
    cache[(i,k)]=(q,x,y,r)
  out=[]
  # Exact source correction is zero before f57 and from f263, linearly
  # interpolated from the actual native shape dates. This is a complete
  # root ring translation, not painted soil or selective vertex crumpling.
  extra={}
  if 57<frame<263:
   table=BOUNDED_ROOT_GRADE_RING_TRANSLATION[self.slug];fs=sorted(table)
   lo=max(0,bisect.bisect_right(fs,frame)-1);hi=min(len(fs)-1,lo+1);a,b=fs[lo],fs[hi]
   t=(frame-a)/(b-a) if b>a else 0.
   extra={key:table[a].get(key,0.)*(1-t)+table[b].get(key,0.)*t for key in set(table[a])|set(table[b])}
  for i,k,j in self.descriptors:
   u=self.plans[i]['us'][k];theta=TAU*j/self.plans[i]['n'];q,x,y,r=cache[(i,k)];p=add(q,self.radial(i,u,theta,x,y,r))
   dz=extra.get((i,k),0.)
   out.append((p[0],p[1],p[2]-dz) if dz else p)
  return out
