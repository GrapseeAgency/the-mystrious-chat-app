"""Deterministic metric woody topology and lamina construction for Rare Trees pair.
No native imports, no imagery or external geometry. Designed for Blender shape-key rig.
"""
from math import sin,cos,sqrt,pi,tau,exp
from random import Random
from dataclasses import dataclass,replace
import hashlib,json
GOLDEN=pi*(3.-sqrt(5.))
def mix(a,b,t):return a+(b-a)*t
def clamp(t,a=0.,b=1.):return max(a,min(b,t))
def sm(a,b,x):
 t=clamp((x-a)/(b-a));return t*t*(3-2*t)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,k):return tuple(x*k for x in a)
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def lerp(a,b,k):return add(a,mul(sub(b,a),k))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def length(a):return sqrt(dot(a,a))
def norm(a):
 mag=length(a)
 return mul(a,1./mag) if mag>1e-9 else (0.,0.,1.)
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def around(d,t):
 return norm((d[0]*cos(t)-d[1]*sin(t),d[0]*sin(t)+d[1]*cos(t),0.))
@dataclass(frozen=True)
class Axis:
 id:int; parent:int; t:float; order:int; start:float; full:float
 l:float; radius:float; angle:float; rise:float; drift:float
 rings:int; sides:int; cork:float; phase:float
class Plant:
 def __init__(self,c):
  self.c=c;self.is_g=c["kind"]=="ginkgo";r=Random(c["seed"]);a=[]
  def axis(parent,t,order,start,full,L,R,angle,rise,drift,cork=0.):
   rings,sides={-1:(7,7),0:(44,14),1:(15,10),2:(8,7),3:(5,6),4:(3,5),5:(3,6),6:(7,5)}[order]
   q=Axis(len(a),parent,t,order,start,full,L,R,angle,rise,drift,rings,sides,cork,r.uniform(0,tau));a.append(q)
   return q
  self.stem=axis(-1,0,0,0,1,c["height"],c["base_radius"],0.,1.,0.)
  for i in range(7):
   axis(0,r.uniform(0.,.011),-1,.04+r.uniform(0,.05),.75+r.uniform(0,.18),
        r.uniform(.62,1.52)*c["root_spread"],r.uniform(.082,.152),i*tau/7+r.uniform(-.19,.19),-.12,r.uniform(-.18,.18))
  prim=[]
  # Excurrent sweetgum has tighter early conical tiers. Ginkgo develops irregular ascending
  # prominent scaffold axes, not whorls of evenly-spaced horizontal branches.
  n=c["boughs"]
  for j in range(n):
   u=j/(n-1);st=.15+.77*u+r.uniform(-.010,.010)
   angle=j*GOLDEN+r.uniform(-.36,.36)
   start=.14+u*.51+r.uniform(-.05,.045)
   if j<4:start=.12+j*.018
   if self.is_g:
    L=c["crown_scale"]*(.56+.69*sin((.10+.83*u)*pi))*(1.-.72*u**3)*r.uniform(.81,1.15)
    rise=r.uniform(.53,.83);rad=r.uniform(.125,.205)*(1.-.55*u)
    if j in (3,7):L*=1.14;rise+=.14;rad*=1.24
   else:
    L=c["crown_scale"]*(.62+.68*sin((.12+.82*u)*pi))*(1.-.81*u**2.2)*r.uniform(.84,1.15)
    rise=r.uniform(.30,.57);rad=r.uniform(.117,.179)*(1.-.51*u)
   prim.append(axis(0,st,1,start,min(.99,start+.56),L,rad,angle,rise,r.uniform(-.29,.29),
                    0 if self.is_g else r.choice((0.,0.,.09,.14,.24))))
  second=[]
  for parent in prim:
   n=r.randint(6,9) if self.is_g else r.randint(7,10)
   for j in range(n):
    t=.18+.76*(j+.3)/n+r.uniform(-.024,.024)
    side=(-1)**j
    start=min(.87,parent.start+.085+.18*t+r.uniform(-.03,.06))
    length0=parent.l*(.18+.30*sin(pi*t*.88))*r.uniform(.74,1.17)*(1.-.46*t**2)
    angle=parent.angle+side*r.uniform(.49,1.18);rise=r.uniform(.42,.86) if self.is_g else r.uniform(.12,.63)
    second.append(axis(parent.id,t,2,start,min(1,start+.37),length0,parent.radius*r.uniform(.21,.33)*(1.-.42*t),angle,rise,
                       r.uniform(-.34,.34),0 if self.is_g else r.choice((0.,0.,0.,.17,.29,.42))))
  third=[]
  for parent in second:
   n=r.randint(3,5)
   for j in range(n):
    t=.33+.59*(j+.21)/n+r.uniform(-.033,.025)
    start=min(.94,parent.start+.072+.086*t+r.uniform(-.02,.039))
    angle=parent.angle+(-1)**j*r.uniform(.45,1.07)
    new=axis(parent.id,t,3,start,min(1,start+.26),parent.l*r.uniform(.21,.49)*(1.-.24*t),
         parent.radius*r.uniform(.23,.48),angle,r.uniform(.31,.91) if self.is_g else r.uniform(.15,.71),
         r.uniform(-.32,.32),0 if self.is_g else r.choice((0.,0.,0.,0.,.21,.43)))
    third.append(new)
  for parent in third:
   if r.random() < (.19 if self.is_g else .38):
    axis(parent.id,r.uniform(.46,.86),4,min(.955,parent.start+r.uniform(.04,.11)),1.,parent.l*r.uniform(.28,.45),
         parent.radius*r.uniform(.26,.46),parent.angle+r.choice((-1,1))*r.uniform(.42,1.03),r.uniform(.38,.93),
         r.uniform(-.38,.38))
  # Additive adult ginkgo experiment; never changes the existing axes or their original IDs.
  if self.is_g:
   adj=Random(c["seed"]+401017)
   side=[]
   def short(parent,t,j):
    start=min(.94,parent.start+.145+adj.uniform(.005,.027))
    return axis(parent.id,t,5,start,min(1.,start+.095),adj.uniform(.031,.072),
      min(.0037,parent.radius*.61),parent.angle+(-1)**j*adj.uniform(.69,1.57),
      adj.uniform(.68,1.06),adj.uniform(-.14,.14))
   for b in second:
    if adj.random()>.79:continue
    for j in range(3):
     t=.40+j*.181+adj.uniform(-.032,.026)
     start=min(.876,b.start+adj.uniform(.076,.114))
     fwd=axis(b.id,t,4,start,min(1.,start+.195),b.l*adj.uniform(.177,.308),b.radius*adj.uniform(.295,.420),
              b.angle+(-1)**j*adj.uniform(.48,1.05),adj.uniform(.48,.83),adj.uniform(-.25,.22))
     side.append(fwd)
     for k in range(4):
      short(fwd,.25+.20*k+adj.uniform(-.023,.018),k)
   for b in third:
    if adj.random()>.37:continue
    for k in range(2):short(b,.49+.29*k+adj.uniform(-.035,.037),k)
  # V3 same-plant anatomical refinement. Existing axes keep ID, parent and birth clock;
  # mature reference changes the relative lengths and scaffold positions, not a second trunk.
  pre=tuple(a);ar=Random(c["seed"]+93871)
  if self.is_g:
   zseq=(.20,.27,.31,.32,.35,.39,.40,.45,.49,.52,.53,.56,.60,.64,.66,.69,.74,.76,.80,.83,.88,.91,.94,.965)
   strong={2,4,7,11,14,17,20}
  else:
   zseq=(.20,.26,.29,.34,.36,.40,.41,.46,.50,.51,.54,.57,.58,.61,.64,.65,.68,.70,.72,.75,.78,.81,.82,.85,.88,.91,.94,.970)
   strong={3,5,8,10,13,16,18,21,23}
  primary=0
  for b in pre:
   if b.order==1:
    j=primary;primary+=1;u=j/(len(zseq)-1)
    # Broad oval crown concentrates long primary scaffolds in the middle.
    prominence=1.0 if j in strong else ar.uniform(.56,.78)
    profile=.27+.94*sin(pi*(.085+.88*u))**.85
    falloff=1.-(.66 if self.is_g else .58)*u**2.5
    length0=(4.85 if self.is_g else 5.45)*profile*falloff*prominence*ar.uniform(.86,1.17)
    rad=b.radius*(1.14 if j in strong else ar.uniform(.61,.84))
    rise=ar.uniform(.42,.90) if self.is_g else ar.uniform(.28,.84)
    if j in strong:rise+=.08
    a[b.id]=replace(b,t=zseq[j],l=length0,radius=rad,angle=b.angle+ar.uniform(-.62,.62),rise=rise,drift=ar.uniform(-.52,.52))
   elif b.order>=2:
    par=a[b.parent];pold=pre[b.parent]
    size=clamp(par.l/pold.l,.57,1.53) if pold.l>0 else 1.
    old_rise=b.rise
    if b.order!=5 or not self.is_g:
     # Offshoots turn unevenly toward local light instead of a stack of equal rail branches.
     length0=b.l*size**.63*ar.uniform(.83,1.27)
     ang=b.angle+(par.angle-pold.angle)*.83+ar.uniform(-.22,.22)
     rise=clamp(old_rise+ar.uniform(-.18,.22),.15,1.07)
     a[b.id]=replace(b,l=length0,angle=ang,rise=rise,drift=ar.uniform(-.41,.41),radius=b.radius*size**.38)
    else:
     a[b.id]=replace(b,angle=b.angle+(par.angle-pold.angle)*.83)
  # Add short real foliage-bearing shoot architecture to the sunlit and intermediate crowns;
  # no opaque filler, textured spheres, camera-facing leaves or enlarged replacement donors.
  adj=Random(c["seed"]+508182);seedaxes=tuple(a)
  if not self.is_g:
   ext=[]
   for b in seedaxes:
    if b.order!=2:continue
    for j in range(2):
     t=.31+.41*j+adj.uniform(-.047,.05);birth=min(.79,b.start+.07+t*.10)
     q=axis(b.id,t,4,birth,min(1.,birth+.21),min(1.12,b.l*adj.uniform(.29,.49)),
        b.radius*adj.uniform(.26,.41),b.angle+(-1)**j*adj.uniform(.62,1.27),adj.uniform(.32,.92),adj.uniform(-.3,.3))
     ext.append(q)
   for b in [x for x in seedaxes if x.order==3]+ext:
    num=(adj.randint(2,4) if b.order==3 else 2)
    for j in range(num):
     t=.21+.72*(j+.30)/num+adj.uniform(-.035,.035);birth=min(.81,b.start+.072+.075*t)
     # 18–85 cm annual terminal sprays, each with distinct supported alternate leaf nodes.
     spr=clamp(b.l*adj.uniform(.30,.62),.18,.85)
     axis(b.id,t,5,birth,min(1.,birth+.16),spr,min(.0048,max(.0017,b.radius*.33)),
          b.angle+(-1)**j*adj.uniform(.6,1.7),adj.uniform(.18,1.10),adj.uniform(-.36,.36))
  else:
   sprays=[q for q in seedaxes if q.order in (2,3,4)]
   for b in sprays:
    if adj.random()<.10:continue
    n=2 if adj.random()<.64 else 1
    for j in range(n):
     t=.40+.47*(j+.2)/n+adj.uniform(-.067,.067)
     birth=min(.81,b.start+.075+t*.058)
     # Longer, twig-like branchlets create discontinuous tiers of real short shoots.
     fwd=axis(b.id,t,6,birth,min(1.,birth+.18),clamp(b.l*adj.uniform(.27,.56),.19,.72),
        min(.008,max(.0026,b.radius*.35)),b.angle+(-1)**j*adj.uniform(.55,1.48),adj.uniform(.31,.96),adj.uniform(-.29,.29))
     spnum=adj.randint(3,4)
     for u in range(spnum):
      t0=.21+.69*(u+.4)/spnum+adj.uniform(-.025,.025);b0=min(.84,birth+.055)
      axis(fwd.id,t0,5,b0,min(1.,b0+.085),adj.uniform(.029,.069),min(.0038,fwd.radius*.52),
           fwd.angle+(-1)**u*adj.uniform(.53,1.71),adj.uniform(.50,1.07),adj.uniform(-.2,.2))
  # V4: append physical leafy shoulder laterals between the existing V3 outer sprays.
  # Prior scaffold geometry, root, birth, donor dimensions and indexed sites stay exact.
  # Broad layered foliage grows from ordinary live branch collars, never a floating fill.
  self.baseline_axes=len(a)
  if self.is_g:
   sh=Random(c["seed"]+491372)
   shoulder=[]
   primaries=[q for q in a if q.order==1]
   for b in primaries:
    u=primaries.index(b)/(len(primaries)-1)
    # Primary shoulder clusters differ in count/length and occupy varied depths.
    n=sh.randint(5,7) if u<.77 else sh.randint(3,5)
    turn=sh.choice((-1,1))
    for j in range(n):
     t=.17+.63*(j+.4)/n+sh.uniform(-.034,.039)
     birth=max(.43,min(.83,b.start+.12+.10*t+sh.uniform(-.025,.035)))
     L=clamp(b.l*sh.uniform(.26,.49),.45,1.72)
     q=axis(b.id,t,2,birth,min(1.,birth+.22),L,b.radius*sh.uniform(.18,.27)*(1-.32*t),
           b.angle+turn*(-1)**j*sh.uniform(.72,1.79),sh.uniform(.48,1.17),sh.uniform(-.36,.36))
     shoulder.append(q)
   # Fine long shoots from existing inner secondary wood: staggered, real upward and
   # oblique growth, with foliage distributed across the shoulder rather than rail ends.
   def support(parent,t,L,j):
    birth=max(.47,min(.83,parent.start+.065+.075*t+sh.uniform(-.016,.025)))
    fwd=axis(parent.id,t,6,birth,min(1.,birth+.16),L,
           min(.007,max(.0028,parent.radius*.30)),parent.angle+(-1)**j*sh.uniform(.62,1.65),
           sh.uniform(.37,1.12),sh.uniform(-.33,.33))
    n=sh.randint(4,6)
    for j0 in range(n):
     at=.12+.81*(j0+.4)/n+sh.uniform(-.022,.022)
     born=min(.86,birth+.052+sh.uniform(-.012,.013))
     axis(fwd.id,at,5,born,min(1.,born+.091),sh.uniform(.030,.072),
          min(.0038,fwd.radius*.54),fwd.angle+(-1)**j0*sh.uniform(.69,1.71),
          sh.uniform(.48,1.08),sh.uniform(-.20,.20))
   for b in shoulder:
    n=sh.randint(5,7)
    for j in range(n):
     t=.15+.77*(j+.35)/n+sh.uniform(-.031,.032)
     support(b,t,clamp(b.l*sh.uniform(.34,.66),.24,.81),j)
   for b in [q for q in a[:self.baseline_axes] if q.order==2]:
    if sh.random()<.15:continue
    n=1 if sh.random()<.66 else 2
    for j in range(n):
     t=.16+.49*(j+.5)/n+sh.uniform(-.052,.052)
     support(b,t,clamp(b.l*sh.uniform(.30,.57),.24,.78),j)
  self.axes=a
  self.offset={};at=0
  self.faces=[];self.face_role=[];self.me=False
  for b in self.axes:
   self.offset[b.id]=at
   for k in range(b.rings-1):
    for j in range(b.sides):
     self.faces.append((at+k*b.sides+j,at+k*b.sides+(j+1)%b.sides,at+(k+1)*b.sides+(j+1)%b.sides,at+(k+1)*b.sides+j))
     self.face_role.append(0 if b.order in (-1,0) else (1 if b.order in (1,2) else (3 if b.order==5 else 2)))
   self.faces.append(tuple(at+(b.rings-1)*b.sides+j for j in range(b.sides)))
   self.face_role.append(1 if b.order in (-1,0,1,2) else (3 if b.order==5 else 2))
   at+=b.rings*b.sides
  self.n_verts=at
 def centres(self,age):
  out=[]; widths=[]
  h=mix(self.c["early_height"],self.c["height"],sm(0.,1.,age)**1.19)
  for b in self.axes:
   ls=[]; rs=[]
   if b.order==0:
    for k in range(b.rings):
     x=k/(b.rings-1)
     stem_top=h*x
     # Non-uniform internode spacing stores longer basal sections before subdividing crown.
     xy=self.c["lean"]*sm(.10,1.,age)
     ls.append((xy*(.8*x**1.8+.29*sin(2.5*x))*sm(0.,.2,x),xy*.57*sin(3.25*x)*x,stem_top))
     r0=mix(.0085,self.c["base_radius"],sm(.02,1,age)**1.29)
     if self.is_g:r0*=1.0+.18*exp(-((x-.26)/.12)**2)*sm(.43,1.,age)
     rr=r0*max(.019,(1.-x)**1.13)*(1.+.63*exp(-x*40)*sm(.10,.8,age))
     rs.append(rr)
   else:
    p=self.axes[b.parent];t=b.t*(p.rings-1);j=min(p.rings-2,int(t));f=t-j
    start=lerp(out[p.id][j],out[p.id][j+1],f)
    if b.order==-1:
     start=(start[0],start[1],min(.038,start[2]))
    live=sm(b.start,b.full,age)
    reach=live**.83
    if b.order>=1:
     reach*=.83+.17*sm(.34,1.,age)
    baseR=b.radius*live**.73;scale=baseR
    if b.order>=1:
     scale=min(baseR, mix(widths[p.id][j],widths[p.id][j+1],f)*(.72 if b.order==1 else .69))
     # collar starts just inside the parent bark, then expands through the fork.
     reach=max(0.,reach)
    for k in range(b.rings):
     x=k/(b.rings-1);z=x*b.l*reach
     az=b.angle+b.drift*x+.048*sin(b.phase+6*x)*x
     dx=cos(az)*z*(1. if b.order==-1 else (.88+.12*sin(pi*x)))
     dy=sin(az)*z
     if b.order==-1:
      dz=-z*(.05+.42*x*x)+.08*sin(pi*x)*reach
      rr=scale*max(.08,(1-x)**1.25)*(1.+.23*sin(pi*x))
     else:
      dz=z*(b.rise-.26*x)+reach*b.l*.14*x*x
      if not self.is_g:dz+=.13*z*x*x*(1. if b.order>1 else .65)
      rr=scale*max(.036,(1-x)**1.20)*(1.+.26*exp(-x*12.))
     ls.append(add(start,(dx,dy,dz)));rs.append(rr)
   widths.append(rs);out.append(ls)
  return out,widths
 def wood(self,age):
  axes,r=self.centres(age);vs=[]
  for b in self.axes:
   ls=axes[b.id]
   for k,c in enumerate(ls):
    t=k/(b.rings-1)
    direction=norm(sub(ls[min(k+1,b.rings-1)],ls[max(k-1,0)]))
    d=norm(cross(direction, (0.,1.,0.) if abs(direction[2])>.88 else (0.,0.,1.)))
    e=norm(cross(direction,d))
    for j in range(b.sides):
     theta=j*tau/b.sides
     butt=(.12*cos(theta*3+b.phase)+.09*cos(theta*5-.7))*exp(-19*t)*sm(.1,.8,age) if b.order==0 else .023*sin(theta*3+b.phase+t*7)
     # Longitudinal cork flanges are narrow geometry, not merely brown-texture stripes.
     cork=b.cork*(max(0.,cos(2*theta+b.phase))**8+.48*max(0.,cos(3*theta+b.phase+.7))**12)
     cork*=sin(pi*t)**1.3*sm(.32,.95,age)
     radius=r[b.id][k]*(1+butt+cork)
     vs.append(add(c,add(mul(d,radius*cos(theta)),mul(e,radius*sin(theta)))))
  assert len(vs)==self.n_verts
  return vs
 def host(self,b,t,phase):
  k=max(0,min(b.rings-1,round(t*(b.rings-1))));j=int(((phase%tau)/tau)*b.sides)%b.sides
  return self.offset[b.id]+k*b.sides+j
 def organs(self):
  r=Random(self.c["seed"]+991);rows=[];repro=[]
  def seed(b,t,angle,scale,variant,spur,kind):
   j=len(rows)+len(repro)
   # Point reference is a true bark-ring vertex, sampled later from animated native wood.
   row=dict(index=j,branch=b.id,host=self.host(b,t,angle),age=clamp(b.start+(.065 if b.order==0 else .022)+t*.059),
            spin=angle,tilt=r.uniform(-.61,.58),roll=r.uniform(-.43,.47),scale=scale,phase=r.random(),
            variant=variant,spur=spur,kind=kind)
   (rows if kind=="leaf" else repro).append(row)
  main=self.axes[0]
  for i in range(10):
   # Nursery cohort stays on the initially visible leader. Suppressed below mature live crown.
   seed(main,.44+.049*i,GOLDEN*i,r.uniform(.78,1.02),i%4,-1,"leaf")
  for b in self.axes[:self.baseline_axes]:
   if b.order not in (2,3,4):continue
   if self.is_g:
    # Short-shoot leaves are clustered at one anatomical station; long shoots retain alternate singles.
    n=r.randint(2,4) if b.order<=3 else 1
    for j in range(n):
     t=.22+.67*(j+.25)/n+r.uniform(-.036,.036)
     cluster=4 if r.random()>.52 else r.choice((3,5))
     spur=10000*b.id+j
     spin=b.angle+r.uniform(-.72,.72)
     for k in range(cluster):
      seed(b,t,spin+tau*k/cluster,r.uniform(.78,1.13),r.randrange(3),spur,"leaf")
      rows[-1]["host"]=self.host(b,t,spin)
     if b.order==3 and j==n-1 and r.random()<.32:
      seed(b,min(.99,t+.10),b.angle+GOLDEN*j,r.uniform(.73,1.06),3,0,"leaf")
     if b.order in (2,3) and r.random()<.103:
      seed(b,t,spin,r.uniform(.76,1.19),0,spur,"pollen")
   else:
    n=r.randint(5,9) if b.order==3 else r.randint(3,6)
    offset=r.uniform(0,tau)
    for j in range(n):
     t=.24+.75*(j+.24)/n+r.uniform(-.030,.027)
     var=(3 if r.random()<.075 else r.randrange(3))
     seed(b,t,offset+j*GOLDEN,r.uniform(.72,1.22),var,0,"leaf")
    if b.order in (2,3) and r.random()<.17:
     t=r.uniform(.55,.97);s=r.uniform(0,tau)
     seed(b,t,s,r.uniform(.78,1.15),0,0,"capsule")
     seed(b,min(.98,t+.075),s+GOLDEN,r.uniform(.72,1.05),0,0,"raceme")
  if self.is_g:
   # Add real geometric short shoots to the original existing clusters, with exact indexed seats.
   for b in self.axes[:self.baseline_axes]:
    if b.order!=5:continue
    p=.94
    # Three to five fans radiate from the persistent woody spur tip as a single node.
    count=3+b.id%3;orient=b.angle+r.uniform(-.31,.31)
    for j in range(count):
     seed(b,p,orient+j*tau/count,r.uniform(.79,1.11),r.randrange(3),30000*b.id,"leaf")
     rows[-1]["host"]=self.host(b,p,orient)
    if r.random()<.054:seed(b,p,orient,r.uniform(.77,1.07),0,30000*b.id,"pollen")
  # Extra foliage belongs to the appended actual shoots or the first real juvenile branch.
  rr=Random(self.c["seed"]+166901)
  if self.is_g:
   for b in self.axes[:self.baseline_axes]:
    if b.order!=6:continue
    # Alternate fans along each new long shoot, distinct from clustered true spur leaves.
    k=rr.randint(3,5)
    for j in range(k):
     t=.27+.66*(j+.42)/k
     seed(b,t,b.angle+j*GOLDEN,rr.uniform(.83,1.10),3,0,"leaf")
  else:
   for b in self.axes[:self.baseline_axes]:
    if b.order!=5:continue
    # New small twig carries regular true blade spacing, with its actual parent branch.
    k=rr.randint(8,12)
    phase=rr.uniform(0,tau)
    for j in range(k):
     t=.12+.87*(j+.32)/k
     seed(b,t,phase+j*GOLDEN,rr.uniform(.80,1.18),rr.randrange(4),0,"leaf")
  for b in self.axes[:self.baseline_axes]:
   # Existing young scaffold sprouts true source leaves while emerging, not only bare rails.
   if b.order!=1 or b.start>.235:continue
   for j in range(5):
    t=.36+.58*(j+.30)/5
    seed(b,t,b.angle+j*GOLDEN,rr.uniform(.79,1.02),j%4,0,"leaf")
  if self.is_g:
   # Stable V3 organ records are already complete, so no earlier seat, palette, phase or
   # original pollen ID changes. New foliage has real indexed short-shoot and long-shoot
   # hosts, separate age and ground witnesses, and the same physical unscaled fan donors.
   sr=Random(self.c["seed"]+491373)
   for b in self.axes[self.baseline_axes:]:
    if b.order==5:
     count=3+b.id%3;orient=b.angle+sr.uniform(-.38,.38);p=.94
     for j in range(count):
      seed(b,p,orient+j*tau/count,sr.uniform(.81,1.10),sr.randrange(3),30000*b.id,"leaf")
      rows[-1]["host"]=self.host(b,p,orient)
    elif b.order==6:
     n=sr.randint(3,4)
     for j in range(n):
      t=.14+.77*(j+.42)/n
      seed(b,t,b.angle+j*GOLDEN,sr.uniform(.81,1.10),3,0,"leaf")
  for row in rows:
   if row["spur"]==-1:continue
   # Real lamina inclinations vary by light/droop, not forced to face the camera;
   # this avoids a crown made only of horizontal edge-on blades.
   r0=Random(self.c["seed"]+row["index"]*19+781)
   roll=row["roll"];base=r0.uniform(.36,1.06) if self.is_g else r0.uniform(.30,1.02)
   row["tilt"]=base*(-1 if r0.random()<.47 else 1)
   row["roll"]=r0.uniform(-.70,.70)*.80+roll*.20
  return rows,repro
def lamina(kind,i):
 """Native leaf mesh with supported planar topology, curl and fine 3D venation."""
 import math
 is_g=kind=="ginkgo";sz=[.92,1.00,1.11,.88][i]
 # insertion at origin; blade junction is petiole length from anchor.
 pet=(.050 if is_g else .066)*sz;blade=(.055 if is_g else .117)*sz
 def vec(x,y,u=1.):
  return (x,pet+y,blade*(.065*(y/blade)**2-.11*abs(x/blade)**1.6 + .020*sin(x*95+i)*u))
 boundary=[]
 if is_g:
  # Radial fan, many small scallops; shallow central sinus or a longer-split long-shoot variant.
  N=73
  for j in range(N):
   t=-1.19+2.38*j/(N-1)
   rr=blade*(1+.042*cos(25*t+i*.3)+.027*sin(8*t+.54*i))
   rr*=1.-([.046,.089,.134,.208][i])*exp(-((t+.024)/(.118 if i!=3 else .078))**2)
   x=rr*sin(t)*.84;y=rr*cos(t);boundary.append((x,y))
  for k in range(7,0,-1):
   p=k/8;x,y=boundary[N-1];boundary.append((x*p,y*p**1.12))
  boundary.append((0.,0.))
  for k in range(1,8):
   p=k/8;x,y=boundary[0];boundary.append((x*p,y*p**1.12))
  vein_paths=[]
  for k in range(13):
   t=-1.1+2.2*k/12
   a=(sin(t)*blade*.49*.84,cos(t)*blade*.49)
   for side in (-1,1):
    u=t+side*.048
    vein_paths.append([(0.,0.),(a[0]*.52,a[1]*.52),a,(sin(u)*blade*.92*.84,cos(u)*blade*.91)])
 else:
  # Botanically oriented star: broad shoulders, five palmate lobes, fine serrate margin.
  P=[(0.,0.),(-.23,.025),(-.55,.16),(-.51,.35),(-.91,.47),(-.60,.53),
     (-.43,.55),(-.68,.82),(-.77,1.035),(-.55,.91),(-.23,.78),(-.125,.86),(0.,1.08),
     (.137,.865),(.242,.783),(.545,.906),(.77,1.035),(.66,.82),(.42,.56),(.64,.55),
     (.89,.48),(.50,.35),(.57,.16),(.22,.025)]
  # Revive basal lobules on the sporadic 7-lobe variant; no wholesale maple silhouette.
  if i==3:P[2]=(-.65,.21);P[-2]=(.65,.21)
  for j,p in enumerate(P):
   q=P[(j+1)%len(P)]
   for k in range(5):
    t=k/5;x=mix(p[0],q[0],t);y=mix(p[1],q[1],t)
    edge=.009*sin(pi*t)*(1. if k%2 else -.60)
    x=(x+edge*(-1 if x<0 else 1))*blade*.63*(1.+.043*i)
    y=(y+.013*sin(i+7*x)*sm(.07,.38,y))*blade
    boundary.append((x,y))
  lobes=[(-.88,.46),(-.72,1.),(0.,1.06),(.72,1.),(.87,.46)]
  vein_paths=[]
  for idx,(x,y) in enumerate(lobes):
   x*=blade*.63*(1+.043*i);y*=blade
   vein_paths.append([(0,0),(x*.35,y*.34),(x*.69,y*.68),(x*.98,y*.97)])
   for k,t in enumerate((.38,.51,.64,.73)):
    a=(x*t,y*t)
    for d in (-1,1):
     dx=blade*(.085 if idx in (0,4) else .108)*d*(1-.45*t)
     vein_paths.append([a,(a[0]+dx*.56,a[1]+blade*.065),(a[0]+dx,a[1]+blade*.096)])
 N=len(boundary);v=[vec(0.,.028*blade)];f=[];mat=[]
 for j,u in enumerate((.29,.59,1.)):
  for x,y in boundary:v.append(vec(x*u,y*u+(.028*blade)*(1.-u),u))
  for k in range(N):
   n=(k+1)%N
   f.append((0,1+n,1+k) if j==0 else (1+(j-1)*N+k,1+(j-1)*N+n,1+j*N+n,1+j*N+k))
   mat.append(0)
 # Petiole welded optically at the fan junction. Tube has a broad rooted foot + joint.
 for t0,t1 in ((0.,.46),(.46,.82),(.82,1.)):
  ri=blade*(.013 if is_g else .010)
  for h in (t0,t1):
   for j in range(5):
    phi=tau*j/5;a0=ri*(1.-.33*h);v.append((cos(phi)*a0,pet*h,sin(phi)*a0-.006*sin(pi*h)))
  m0=len(v)-10
  for j in range(5):f.append((m0+j,m0+(j+1)%5,m0+5+(j+1)%5,m0+5+j));mat.append(1)
 # Slender non-emissive optical vein ribbons (not printed textures); subtle dyed translucent veins.
 for p in vein_paths:
  for a,b in zip(p,p[1:]):
   a=vec(*a);b=vec(*b);d=norm((b[1]-a[1],a[0]-b[0],0.))
   ww=blade*(.00155 if is_g else .00215)
   z=(0.,0.,blade*.0045);n=len(v)
   v.extend((add(add(a,mul(d,ww)),z),add(add(a,mul(d,-ww)),z),add(add(b,mul(d,-ww*.5)),z),add(add(b,mul(d,ww*.5)),z)))
   f.append((n,n+1,n+2,n+3));mat.append(2)
 return v,f,mat
