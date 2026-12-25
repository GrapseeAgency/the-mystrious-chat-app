"""Deterministic, species-specific woody graph. No Blender, textures, or external dependencies."""
from dataclasses import dataclass,asdict
import random,math
TAU=2*math.pi
def e(x):x=max(0.,min(1.,x));return x*x*(3-2*x)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,n):return tuple(x*n for x in a)
def lerp(a,b,t):return add(mul(a,1-t),mul(b,t))
def v(theta,r,z):return (r*math.cos(theta),r*math.sin(theta),z)
def length(a):return math.sqrt(sum(x*x for x in a))
@dataclass
class Axis:
 id:int
 parent:int
 socket:float
 points:tuple
 birth:float
 extension:float
 r0:float
 r1:float
 role:str
 azimuth:float
 foliage:str=''
 retirement:float=99.
 cluster:bool=False
 def at(self,t):
  t=max(0.,min(.999999999,t))*(len(self.points)-1);i=int(t);return lerp(self.points[i],self.points[i+1],t-i)
class Plan:
 def __init__(self,species,seed):
  self.species=species;self.seed=seed;self.rand=random.Random(seed);self.axes=[];self.main=[];self.ages=None
 def axis(self,parent,s,points,birth,dt,r0,r1,role,ang=0.,kind='',retire=99.,flower=False):
  assert points[0]==(0.,0.,0.)and dt>0 and 0<r1<=r0
  i=len(self.axes)
  if parent>=0:
   q=self.axes[parent];assert birth+1e-6>=q.birth+q.extension,(i,parent,birth,q.birth,q.extension)
   retire=min(q.retirement,retire)
  self.axes.append(Axis(i,parent,s,tuple(points),round(birth,5),round(dt,5),r0,r1,role,ang,kind,retire,flower))
  return self.axes[-1]
 def xyz(self,index):
  p=(0.,0.,0.);q=self.axes[index]
  while q.parent>=0:
   m=self.axes[q.parent];p=add(p,m.at(q.socket));q=m
  return p
 def state(self,age):
  alive=[]
  for b in self.axes:
   if b.birth<age<b.retirement:
    g=e((age-b.birth)/b.extension);p=self.xyz(b.id)
    alive.append((b,add(p,mul(b.points[-1],g)),g))
  return dict(age=age,persistent_wood_axes=len(alive),leader_height_m=max(z[1][2] for z in alive if z[0].role=='leader'),
    crown_vertical_extent_m=max(z[1][2] for z in alive)-min(z[1][2] for z in alive),
    symmetry_radius_m=max(math.hypot(*z[1][:2]) for z in alive if z[0].role!='root'),root_extent_m=max([math.hypot(*z[1][:2]) for z in alive if z[0].role=='root']+[0.]),foliated_axes=sum(z[0].foliage!=''for z in alive),
    roots_retained=[b.id for b in self.axes if b.role=='root'and b.birth<age])
 def ledger(self):
  z=[self.state(a)for a in self.ages];assert all(a['leader_height_m']<b['leader_height_m'] for a,b in zip(z,z[1:]))
  assert all(a['persistent_wood_axes']<b['persistent_wood_axes'] for a,b in zip(z,z[1:]))
  return dict(species=self.species,seed=self.seed,axes_total=len(self.axes),original_root_id=0,age_witnesses=z,
    root_attachment_checks=len(self.axes)-1,meristem='Incremental persistent stem sections; each new axis has a stable ID and waits for its supporting axis to reach its socket.',
    seasonal_note=self.seasonal,genome_axes=[asdict(a) for a in self.axes])
def spruce():
 p=Plan('Picea pungens',52791);r=p.rand;p.ages=(.85,2.8,6.2,13.2,23.2,34.2)
 p.seasonal='Evergreen with pale extension and late-spring strobili, maturing pendant cones and winter seed shed; old needle attrition is local and multiyear, not autumn defoliation.'
 last=-1
 # 32 years of irregular, unbroken annual terminal extension.
 for yr in range(32):
  L=(.115+.435*e((yr-1)/12.))*(.88+.24*r.random())*(1-.31*e((yr-25)/8.))
  dx=.02*L*math.sin(yr*.92);dy=.055*L*math.sin(yr*.68+.4)
  rad=lambda j:max(.012,.27*(1-j/32)**1.22+.006)
  b=p.axis(last,1.,[(0.,0.,0.),(dx*.36,dy*.35,L*.52),(dx,dy,L)],yr+.06,.64,
           rad(yr),rad(yr+1),'leader',yr*2.399,'spruce' if yr>0 else 'spruce')
  last=b.id;p.main.append(b.id)
 for j in range(7):
  a=j*TAU/7+r.uniform(-.2,.2);q=.27+r.random()*.34
  p.axis(0,.055,[(0.,0.,0.),v(a,q*.40,.012),v(a,q,-.042)],.73,2.6,.046+r.random()*.026,.005,'root',a)
 for j,lead in enumerate(p.main[1:]):
  t=(j+1)/31; K=4+(j%3==1)+(j%7==0)
  nominal=(2.92*(math.sin(min(1.,t+.13)*math.pi*.78)**.56))*(1-.72*t**1.23)
  for k in range(K):
   ang=k*TAU/K+j*1.092+r.uniform(-.26,.26)
   stemL=nominal*r.uniform(.78,1.22)
   if j<2:stemL*=.78
   old=lead;socket=r.uniform(.78,.97) ; prev=.0
   for q,(frac,extension_year) in enumerate(zip((.040,.115,.245,.350,.250),(0.,3.1,7.3,10.5,15.0))):
    s=stemL*frac;age=j+1.78+extension_year
    if age>34.0:break
    base_radius=max(.0018,stemL*.026*(max(.25,1.0-.19*q))*r.uniform(.82,1.12))
    h=s*(.018+.34*t-.13*e((.35-t)/.35))*(1. if q<3 else 1.45)
    b=p.axis(old,socket,[(0.,0.,0.),v(ang-.08,s*.48,h*.30),v(ang,s,h)],age,.57,base_radius,base_radius*(.82 if q<4 else .39),'whorl arm',ang,'spruce')
    old=b.id;socket=1.
    for d in (-1,1):
     for branchlet,u in enumerate((.36,.73) if q<2 else (.62,)):
      az=ang+d*r.uniform(.65,1.23)
      L=s*r.uniform(.34,.69)*(1. if branchlet==0 else .69)
      raised=L*r.uniform(.09,.28)
      leaf=b.birth+b.extension+.15+r.uniform(0,.20)
      twig=p.axis(b.id,u,[(0.,0.,0.),v(az-.12*d,L*.53,raised*.32),v(az,L,raised)],leaf,.47,max(.001,L*.024),max(.00036,L*.0038),'spray twig',az,'spruce',
                 flower=t>.57 and q>0 and k%2==0 and branchlet==0)
      if (k+j+branchlet+q)%3==0 and leaf<29:
       l=L*r.uniform(.40,.69);az2=az+r.uniform(-.60,.60)
       p.axis(twig.id,.74,[(0.,0.,0.),v(az2,l*.56,l*.1),v(az2,l,l*.33)],leaf+1.12,.43,max(.0008,l*.024),max(.00030,l*.004),'terminal renewal',az2,'spruce')
      if j<17 and (k+q+branchlet+d)%3==0:
       l=L*.32;az2=az+r.uniform(-.39,.39)
       p.axis(twig.id,.87,[(0.,0.,0.),v(az2,l*.55,l*.14),v(az2,l,l*.31)],leaf+5.64+(j%2)*.42,.43,max(.0008,l*.021),.00028,'later terminal renewal',az2,'spruce')
 # Native D3 persistent variable annual internodes; unchanged total adult height.
 lens=[p.axes[i].points[-1][2]for i in p.main]
 gains=[1+.10*math.sin(j*1.47)+.065*math.sin(j*.47)for j in range(len(lens))]
 total=sum(lens)/sum(a*b for a,b in zip(lens,gains))
 for i,k in zip(p.main,gains):
  b=p.axes[i];b.points=tuple((x,y,z*k*total)for x,y,z in b.points)
 return p
def eucalyptus():
 p=Plan('Eucalyptus deglupta',31039);r=p.rand;p.ages=(.85,2.8,5.3,10.5,17.1,27.5)
 p.seasonal='Humid tropical evergreen. Intermittent wet flush, small capped flower clusters, pale stamens and tiny valved capsules at asynchronously authored sites; patchwise bark turnover without a four-season canopy swap.'
 last=-1
 for yr in range(26):
  L=(.28+.95*e((yr-1)/6.))*(.86+.29*r.random())*(1-.26*e((yr-17)/8.))
  dx=L*(.07*math.sin(yr*.26)+.017*math.sin(yr*1.42));dy=L*.044*math.sin(yr*.49-.5)
  rad=lambda j:max(.013,.458*(1-j/26)**1.27+.007)
  b=p.axis(last,1.,[(0.,0.,0.),(dx*.47,dy*.41,L*.54),(dx,dy,L)],yr+.03,.73,rad(yr),rad(yr+1),'leader',yr*.97,'eucjuvenile' if yr<4 else '')
  last=b.id;p.main.append(b.id)
 for j in range(8):
  a=j*TAU/8+r.uniform(-.19,.19);q=.44+r.random()*.57
  p.axis(0,.04,[(0.,0.,0.),v(a,q*.29,.09),v(a,q*.68,.023),v(a,q,-.048)],.80,3.6,.09+r.random()*.045,.009,'root',a)
 for j,lead in enumerate(p.main):
  t=j/25; juvenile=j<10
  for k in range(2+(not juvenile and j%3==0)):
   ang=j*2.399+k*(math.pi if k<2 else 1.35)+r.uniform(-.28,.28)
   span=(.35+3.95*math.sin(math.pi*min(.99,max(.13,(t-.32)/.73)))**.92)*r.uniform(.68,1.22)
   if juvenile:span*=.238+.60*t
   keep=(j+8.5+r.uniform(0.,2.3)) if juvenile else 99.
   parent=lead;socket=.72+r.uniform(0,.24)
   for q,w in enumerate((.45,.33,.22)):
    d=span*w;age=j+.80+q*.98
    if age+.51>=keep:break
    up=d*r.uniform(.28,.76)*(1+.59*t)if q<2 else d*r.uniform(.40,.98)
    turn=ang+.16*q+r.uniform(-.22,.27)
    rad=max(.0027,d*(.055-.012*q))
    b=p.axis(parent,socket,[(0.,0.,0.),v(turn-.12,d*.50,up*.40),v(turn,d,up)],age,.50,rad,rad*(.68 if q<2 else .27),'lateral scaffold',turn,
          'eucjuvenile' if juvenile else 'euc',keep)
    parent=b.id;socket=1.
    for k0 in (0,1,2):
     for side in ((-1,1)if k0!=1 else (1,)):
      a=turn+side*r.uniform(.88,1.83);l=d*r.uniform(.39,.86)*(1.-.12*k0)
      age2=b.birth+b.extension+.14+r.uniform(0.,.19)
      if age2+.42>=keep:continue
      h=l*r.uniform(.29,.75)
      z=p.axis(b.id,.30+k0*.24,[(0.,0.,0.),v(a-.11*side,l*.60,h*.36),v(a,l,h)],age2,.42,max(.0012,l*.017),max(.00048,l*.004),'square leafy shoot',a,
           'eucjuvenile' if juvenile else 'euc',keep,not juvenile and (j+k+k0+q+side)%9==0)
      if not juvenile and (j+k+k0+q+side)%2==0:
       a2=a+side*r.uniform(.37,.82);l2=l*r.uniform(.42,.71)
       p.axis(z.id,.78,[(0.,0.,0.),v(a2,l2*.48,l2*.16),v(a2,l2,l2*.56)],age2+1.03,.35,max(.0008,l2*.016),max(.00037,l2*.004),'crown fan renewal',a2,'euc',
           keep,(j+q+k0)%8==0)
 return p
def build(key):
 from root_ground import roots
 return roots({'spruce':spruce,'eucalyptus':eucalyptus}[key](),key)
if __name__=='__main__':
 import json,sys
 x=build(sys.argv[1]).ledger()
 with open(sys.argv[2],'x')as o:json.dump(x,o,indent=1);o.write('\n')
