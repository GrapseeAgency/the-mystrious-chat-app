"""Deterministic, metric native tree graph. No Blender dependency.
Each axis is an immutable ordered path. A later axis starts at an EXACT
arc-length station of its parent and cannot appear until that station exists.
"""
import math,random,json,sys
from dataclasses import dataclass,asdict
PI=math.pi
TAU=2*PI
SPECIES={
 "rhododendron-arboreum":dict(taxon="Rhododendron arboreum Sm.",common="Tree rhododendron",seed=315204,adult_height_m=7.40,
   base_radius=.205,canopy_radius=2.23,base_of_crown=.25,primary_axes=18,secondary_n=5,tertiary_n=4,twig_n=4,
   leaf_min=.07,leaf_max=.146,shoot_length=.112,bloom_fraction=.31,evergreen=True,flower_form="terminal many-flowered 5-lobed tubular bells"),
 "camellia-japonica":dict(taxon="Camellia japonica L.",common="Japanese camellia",seed=621607,adult_height_m=4.8,
   base_radius=.135,canopy_radius=1.44,base_of_crown=.19,primary_axes=17,secondary_n=5,tertiary_n=4,twig_n=4,
   leaf_min=.055,leaf_max=.102,shoot_length=.142,bloom_fraction=.36,evergreen=True,flower_form="solitary/paired subterminal & axillary 6-7 petal cups")
}
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,k):return tuple(x*k for x in a)
def norm(a):return math.sqrt(sum(x*x for x in a))
def unit(a):
 n=norm(a)
 return mul(a,1/n) if n>1e-10 else (0.,0.,1.)
def lerp(a,b,t):return add(mul(a,1-t),mul(b,t))
def along(P,t):
 d=[norm(sub(b,a)) for a,b in zip(P,P[1:])]
 target=max(0.,min(1.,t))*sum(d)
 for i,L in enumerate(d):
  if target<=L or i==len(d)-1:
   return lerp(P[i],P[i+1],min(1,max(0,target/(L or 1)))),unit(sub(P[i+1],P[i]))
  target-=L
 return P[-1],unit(sub(P[-1],P[-2]))
def angle_vec(phi,rise):
 return unit((math.cos(phi),math.sin(phi),rise))
def az(v):return math.atan2(v[1],v[0])
def smooth(t):t=max(0,min(t,1));return t*t*(3-2*t)

@dataclass
class Axis:
 id:int
 parent:int
 station:float
 order:int
 points:list
 radii:list
 birth:int
 end:int
 terminal:bool
 kind:str

def graph(slug):
 cfg=SPECIES[slug]; rng=random.Random(cfg["seed"]); H=cfg["adult_height_m"]; R=cfg["canopy_radius"]; base=cfg["base_radius"]; rho=slug.startswith("rhodo")
 axes=[]; sites=[]
 def axis(kind,parent,station,order,P,r0,r1,birth,end,terminal=False):
  # Radius taper follows length, trunk has explicitly shaped root flare.
  rad=[]
  for i,p in enumerate(P):
   t=i/(len(P)-1)
   v=r1+(r0-r1)*(1-t)**(.92 if order==0 else 1.26)
   if kind=="trunk":v*=(1+.36*math.exp(-t*20))*(1+.047*math.sin(17*t+0.4)*math.sin(PI*t))
   rad.append(v)
  a=Axis(len(axes),parent,station,order,P,rad,int(birth),int(end),terminal,kind); axes.append(a); return a
 P=[]
 for i in range(29):
  t=i/28
  # Persistent curved wood, not a scaled stock mesh.
  x=H*(.031*math.sin(t*4.7)+.047*t*t-.014*t*math.sin(t*9))
  y=H*(.023*math.sin(t*5.4)-.014*t*t+.009*t*math.sin(t*11))
  P.append((x,y,H*t))
 main=axis("trunk",-1,0,0,P,base,.0075,1,258)
 # Root taper at grade, no floating base. Roots continue beneath soil.
 for i in range(7 if rho else 6):
  ang=TAU*i/(7 if rho else 6)+rng.uniform(-.17,.17); L=base*rng.uniform(2.3,4.9)
  p0=(0,0,.10*base); p1=(L*.27*math.cos(ang),L*.27*math.sin(ang),base*.34)
  p2=(L*.63*math.cos(ang),L*.63*math.sin(ang),-.02)
  p3=(L*math.cos(ang),L*math.sin(ang),-.16*base)
  axis("root",0,0,-1,[p0,p1,p2,p3],base*.53,base*.045,1,105+i*5)
 def rim(z):
  # An asymmetric ovoid/dome; enforce open portrait composition, keep natural adult proportions.
  h=max(0,min(1,(z/H-cfg["base_of_crown"])/(1-cfg["base_of_crown"])))
  return R*(.25+.81*math.sin(PI*h)**(.51 if rho else .43))
 def endpoint(q):
  x,y,z=q
  z=min(H*1.025,max(H*.12,z)); bound=rim(z)
  r=math.hypot(x,y)
  if r>bound:x*=bound/r;y*=bound/r
  return x,y,z
 def branch(parent,station,order,phi,L,rise,rad,span,kind="wood"):
  q,tan=along(parent.points,station); end=endpoint(add(q,mul(angle_vec(phi,rise),L)))
  if norm(sub(end,q))<.35*L:
   end=endpoint(add(q,mul(angle_vec(phi+1.45,rise+.23),L*.84)))
  # No arbitrary gaps at forks: the beginning is parent station exactly.
  p=[q]; delta=sub(end,q); side=(-math.sin(phi),math.cos(phi),0)
  bend=rng.uniform(-.13,.13)*L
  for i in range(1,6):
   t=i/5
   pp=add(lerp(q,end,t),add(mul(side,math.sin(PI*t)*bend),(0,0,-.08*L*math.sin(PI*t))))
   p.append(pp)
  # Child timing uses parent's FULL LENGTH arc station, conservative two-frame margin.
  b=math.ceil(parent.birth+(parent.end-parent.birth)*station)+3
  return axis(kind,parent.id,station,order,p,rad,max(.00095,rad*.13),b,b+span,order>=4)
 # Main scaffold: unequal, ascending primaries, real lateral leaf-bearing spurs.
 # V1e deliberately thickens the crown by adding separate, attached woody axes,
 # not by inflating leaf dimensions or hiding gaps with alpha masks.
 def terminal_site(a,flower_prob):
  p,tangent=along(a.points,1.)
  sites.append(dict(axis=a.id,point=p,tangent=tangent,birth=a.end+2,flower=rng.random()<flower_prob,variant=rng.randrange(8),phase=rng.random()))
 def leafy_spur(parent,t,azimuth,ord_,span=8,kind="leafy-spur",flower_prob=None):
  length=rng.uniform(.13,.24) if rho else rng.uniform(.10,.20)
  side=azimuth+(1 if rng.random()<.5 else -1)*rng.uniform(.70,1.55)
  # True advancing vegetative twig with its own immutable, connected path.
  q=branch(parent,t,ord_,side,length,rng.uniform(.42,1.4),max(.0022,parent.radii[0]*rng.uniform(.11,.21)),span,kind)
  terminal_site(q,(.035 if rho else .12) if flower_prob is None else flower_prob)
 n=cfg["primary_axes"]
 for i in range(n):
  u=(i+.30)/(n-1+.30); u=min(.985,max(.004,u+rng.uniform(-.016,.016)))
  f=cfg["base_of_crown"]+(.936-cfg["base_of_crown"])*u
  ph=i*2.399963229728653+rng.uniform(-.52,.52)
  e=math.sin(PI*(f-cfg["base_of_crown"])/(1-cfg["base_of_crown"]))**.58
  L=R*(.55+.35*e)*rng.uniform(.80,1.19)
  a=branch(main,f,1,ph,L,rng.uniform(.20,.92) if rho else rng.uniform(.32,1.22),base*(.31-.15*f)*rng.uniform(.82,1.17),max(20,round(46-24*f)))
  for st in (.43,.73):leafy_spur(a,st,ph,2)
  for j in range(cfg["secondary_n"]):
   t=min(.98,.25+.72*j/(cfg["secondary_n"]-1)+rng.uniform(-.025,.025)); phi=ph+(j%2*2-1)*rng.uniform(.53,1.38)+(j==cfg["secondary_n"]-1)*.12
   bb=branch(a,t,2,phi,L*rng.uniform(.40,.67),rng.uniform(.24,1.13),a.radii[0]*rng.uniform(.27,.48)*(1-.32*t),18)
   leafy_spur(bb,.60,phi,3)
   for k in range(cfg["tertiary_n"]):
    tt=min(.98,.30+.67*k/(cfg["tertiary_n"]-1)+rng.uniform(-.035,.035)); ph2=phi+(k%2*2-1)*rng.uniform(.65,1.58)
    cc=branch(bb,tt,3,ph2,L*rng.uniform(.20,.36),rng.uniform(.18,1.35),bb.radii[0]*rng.uniform(.25,.45),13)
    for st in (.43,.73):leafy_spur(cc,st,ph2,4)
    for m in range(cfg["twig_n"]):
     tm=min(.995,.30+.69*m/(cfg["twig_n"]-1)+rng.uniform(-.035,.035)); theta=ph2+(m%2*2-1)*rng.uniform(.46,1.54)
     d=branch(cc,tm,4,theta,L*rng.uniform(.09,.19),rng.uniform(.18,1.48),cc.radii[0]*rng.uniform(.29,.5),9,"twig")
     terminal_site(d,cfg["bloom_fraction"])
 # Juvenile leaves on original leader (preserved at new state, progressively shed in mature crown).
 for t in (.045,.075,.105,.145,.19,.24):
  p,v=along(main.points,t); sites.append(dict(axis=0,point=p,tangent=v,birth=math.ceil(main.birth+(main.end-main.birth)*t)+2,flower=False,variant=rng.randrange(8),phase=rng.random(),juvenile=True))
 # Pioneer true leaves on actively extending wood, before final branchlet tips mature.
 # Their petioles attach directly to a real axial station; no temporary woody
 # object is deleted. Old pioneer foliage tapers out as distal crowns establish.
 for a in axes:
  if a.order==0:
   stations=(.275,.315,.355,.395,.435,.475,.515,.555,.595,.635,.675,.715,.755,.795,.835,.875,.915,.955)
  elif a.order==1:
   stations=(.16,.32,.48,.63,.78,.93)
  elif a.order==2:
   stations=(.25,.45,.65,.85)
  elif a.order==3:
   stations=(.38,.59,.80,.95)
  else:continue
  for t in stations:
   age=math.ceil(a.birth+(a.end-a.birth)*t)+3
   if age>264 or a.kind=="leafy-spur":continue
   q,v=along(a.points,t)
   fade_start=min(330,max(age+42,a.end+42 if a.order else 289))
   fade_end=min(357,fade_start+27)
   assert fade_end>fade_start>age+25
   sites.append(dict(axis=a.id,point=q,tangent=v,station=t,birth=age,flower=False,
     variant=rng.randrange(8),phase=rng.random(),interim=True,fade_start=fade_start,fade_end=fade_end))
 # Terminal leader crown shoot.
 p,v=along(main.points,1.);sites.append(dict(axis=0,point=p,tangent=v,birth=main.end+2,flower=True,variant=0,phase=.1))
 # V1g preserves the complete V1f graph/site arrays as a byte-identical
 # prefix and adds genuine interior vegetative supports in a separate RNG stream.
 # The mature broadleaf canopy needs staggered inner foliage, not just outer
 # silhouettes. Each added short woody axis originates at an exact old axis seat.
 if rho:
  original_axes=tuple(axes)
  rng=random.Random(cfg["seed"]+831911)
  for a in original_axes:
   if a.kind!="wood" or a.order not in (1,2,3):continue
   tangent=unit(sub(a.points[-1],a.points[0]));phi=az(tangent)
   stations={1:(.20,.33,.57),2:(.22,.40,.80),3:(.20,)}[a.order]
   for k,t in enumerate(stations):
    # Real, nonuniform renewed side shoots of the inner crown, not floating leaves.
    # A small fraction flower; the earlier V1f flower schedule remains unchanged.
    leafy_spur(a,t,phi,a.order+1,span=8,kind="inner-leafy-spur",flower_prob=.025)
 return cfg,axes,sites

def validate(slug):
 cfg,axes,sites=graph(slug)
 for a in axes:
  assert len(a.points)==len(a.radii) and all(r>0 for r in a.radii)
  assert a.end>a.birth and len(a.points)>1
  assert all(norm(sub(b,c))>.000001 for b,c in zip(a.points,a.points[1:]))
  if a.parent>=0 and a.order>=1:
   p=axes[a.parent];q,_=along(p.points,a.station)
   assert norm(sub(a.points[0],q))<1e-9
   assert a.birth>=math.ceil(p.birth+(p.end-p.birth)*a.station)
 for s in sites:
  a=axes[s["axis"]]
  assert s["birth"]>=a.birth
  if s.get("interim"):
   pt,_=along(a.points,s["station"]);assert norm(sub(s["point"],pt))<1e-10 and s["birth"]>=math.ceil(a.birth+(a.end-a.birth)*s["station"])
  elif not s.get("juvenile"):assert norm(sub(s["point"],a.points[-1]))<1e-10 and s["birth"]>=a.end
 return dict(species=cfg["taxon"],height_m=cfg["adult_height_m"],axes=len(axes),terminal_sites=sum(not x.get("interim",False) for x in sites),woody_leafy_spurs=sum(a.kind in ("leafy-spur","inner-leafy-spur") for a in axes),inner_leafy_spurs=sum(a.kind=="inner-leafy-spur" for a in axes),pioneer_sites=sum(x.get("interim",False) for x in sites),flower_sites=sum(x["flower"] for x in sites),max_birth=max(x["birth"] for x in sites),max_wood_end=max(a.end for a in axes),evergreen=cfg["evergreen"],attachment_check="exact arc station and temporal ordering",root_anchor=list(axes[0].points[0]))
if __name__=="__main__":
 slug=sys.argv[1]
 print(json.dumps(validate(slug),indent=2))
