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
   base_radius=.205,canopy_radius=1.91,base_of_crown=.30,primary_axes=15,secondary_n=4,tertiary_n=3,twig_n=3,
   leaf_min=.07,leaf_max=.146,shoot_length=.075,bloom_fraction=.60,evergreen=True,flower_form="terminal many-flowered 5-lobed tubular bells"),
 "camellia-japonica":dict(taxon="Camellia japonica L.",common="Japanese camellia",seed=621607,adult_height_m=4.8,
   base_radius=.135,canopy_radius=1.26,base_of_crown=.22,primary_axes=15,secondary_n=5,tertiary_n=3,twig_n=3,
   leaf_min=.055,leaf_max=.102,shoot_length=.095,bloom_fraction=.58,evergreen=True,flower_form="solitary/paired subterminal & axillary 6-7 petal cups")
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
   if kind=="trunk":v*=1+.30*math.exp(-t*20)
   rad.append(v)
  a=Axis(len(axes),parent,station,order,P,rad,int(birth),int(end),terminal,kind); axes.append(a); return a
 P=[]
 for i in range(17):
  t=i/16
  # Persistent curved wood, not a scaled stock mesh.
  x=H*(.019*math.sin(t*4.7)+.038*t*t-.008*t*math.sin(t*12))
  y=H*(.016*math.sin(t*5.9)-.008*t*t)
  P.append((x,y,H*t))
 main=axis("trunk",-1,0,0,P,base,.011,1,276)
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
  return R*(.22+.82*math.sin(PI*h)**(.60 if rho else .50))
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
  return axis(kind,parent.id,station,order,p,rad,max(.0014,rad*.14),b,b+span,order==4)
 # Main scaffold: alternate spiral primary branches, narrower toward terminal leader.
 n=cfg["primary_axes"]
 for i in range(n):
  f=cfg["base_of_crown"]+(.935-cfg["base_of_crown"])*(i+.30)/(n-1+.30)
  ph=i*2.399963229728653+rng.uniform(-.33,.33)
  e=math.sin(PI*(f-cfg["base_of_crown"])/(1-cfg["base_of_crown"]))**.6
  L=R*(.54+.32*e)*rng.uniform(.83,1.14)
  a=branch(main,f,1,ph,L,rng.uniform(.16,.76) if rho else rng.uniform(.35,1.02),base*(.30-.15*f)*rng.uniform(.83,1.13),max(19,round(51-20*f)))
  for j in range(cfg["secondary_n"]):
   t=.35+.65*j/(cfg["secondary_n"]-1); phi=ph+(j%2*2-1)*rng.uniform(.47,1.36)+(j==cfg["secondary_n"]-1)*.09
   b=branch(a,t,2,phi,L*rng.uniform(.42,.65),rng.uniform(.22,.96),a.radii[0]*rng.uniform(.28,.47)*(1-.30*t),22)
   for k in range(cfg["tertiary_n"]):
    tt=.44+.56*k/(cfg["tertiary_n"]-1); ph2=phi+(k%2*2-1)*rng.uniform(.59,1.50)
    c=branch(b,tt,3,ph2,L*rng.uniform(.21,.33),rng.uniform(.10,1.20),b.radii[0]*rng.uniform(.25,.43),15)
    for m in range(cfg["twig_n"]):
     tm=.50+.50*m/(cfg["twig_n"]-1); theta=ph2+(m%2*2-1)*rng.uniform(.30,1.30)
     d=branch(c,tm,4,theta,L*rng.uniform(.09,.17),rng.uniform(.15,1.2),c.radii[0]*rng.uniform(.29,.5),10,"twig")
     # A terminal axis has a genuine distal woody extension in shoot geometry.
     p,tangent=along(d.points,1.)
     sites.append(dict(axis=d.id,point=p,tangent=tangent,birth=d.end+2,flower=rng.random()<cfg["bloom_fraction"],variant=rng.randrange(8),phase=rng.random()))
 # Juvenile leaves on original leader (preserved at new state, progressively shed in mature crown).
 for t in (.045,.075,.105,.145,.19,.24):
  p,v=along(main.points,t); sites.append(dict(axis=0,point=p,tangent=v,birth=math.ceil(main.birth+(main.end-main.birth)*t)+2,flower=False,variant=rng.randrange(8),phase=rng.random(),juvenile=True))
 # Pioneer true leaves on actively extending wood, before final branchlet tips mature.
 # Their petioles attach directly to a real axial station; no temporary woody
 # object is deleted. Old pioneer foliage tapers out as distal crowns establish.
 for a in axes:
  if a.order==0:
   stations=(.29,.35,.41,.47,.53,.59,.65,.71,.77,.83,.89)
  elif a.order==1:
   stations=(.23,.48,.72,.94)
  elif a.order==2:
   stations=(.34,.63,.92)
  elif a.order==3:
   stations=(.71,.94)
  else:continue
  for t in stations:
   age=math.ceil(a.birth+(a.end-a.birth)*t)+3
   if age>278:continue
   q,v=along(a.points,t)
   fade_start=min(334,max(age+35,a.end+25 if a.order else 300))
   fade_end=min(359,fade_start+24)
   assert fade_end>fade_start>age+25
   sites.append(dict(axis=a.id,point=q,tangent=v,station=t,birth=age,flower=False,
     variant=rng.randrange(8),phase=rng.random(),interim=True,fade_start=fade_start,fade_end=fade_end))
 # Terminal leader crown shoot.
 p,v=along(main.points,1.);sites.append(dict(axis=0,point=p,tangent=v,birth=main.end+2,flower=True,variant=0,phase=.1))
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
 return dict(species=cfg["taxon"],height_m=cfg["adult_height_m"],axes=len(axes),terminal_sites=sum(not x.get("interim",False) for x in sites),pioneer_sites=sum(x.get("interim",False) for x in sites),flower_sites=sum(x["flower"] for x in sites),max_birth=max(x["birth"] for x in sites),max_wood_end=max(a.end for a in axes),evergreen=cfg["evergreen"],attachment_check="exact arc station and temporal ordering",root_anchor=list(axes[0].points[0]))
if __name__=="__main__":
 slug=sys.argv[1]
 print(json.dumps(validate(slug),indent=2))
