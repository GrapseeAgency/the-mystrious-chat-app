"""Explicit distal living shoot templates and their supported persistent attachments.

All vertices are model metres. These are actual woody shoot, solitary needle,
petiole and leaf blade faces, not volumetric foliage or enlarged cards. Native
Blender instances retain each source mesh editable while avoiding millions of
independent objects. Deterministic, independent of the original generator RNG.
"""
import random, math
from dataclasses import dataclass, field
T=2*math.pi

def add(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,s):return tuple(x*s for x in a)
def sub(a,b):return add(a,mul(b,-1))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a):return math.sqrt(sum(x*x for x in a))
def unit(a):return mul(a,1/max(1e-12,norm(a)))
def mix(a,b,t):return add(mul(a,1-t),mul(b,t))
def basis(p):
 u=unit(p);x=unit(cross(u,(0,0,1)if abs(u[2])<.9 else(0,1,0)));return u,x,unit(cross(u,x))
def ring(v,w,a):return add(mul(v,math.cos(a)),mul(w,math.sin(a)))
def path_at(path,t):
 t=min(0.999999999,max(0.,t))*(len(path)-1);i=int(t);return mix(path[i],path[i+1],t-i)
def path_length(path):return sum(norm(sub(b,a))for a,b in zip(path,path[1:]))
def path_direction(path,t):return unit(sub(path_at(path,min(1,t+.002)),path_at(path,max(0,t-.002))))
@dataclass
class Template:
 vertices:list=field(default_factory=list)
 faces:list=field(default_factory=list)
 material:list=field(default_factory=list)
 leaf_count:int=0
 shoot_count:int=0
 organ_lengths:list=field(default_factory=list)
 native_twig_length:float=0.
 bark_radii:list=field(default_factory=list)
 bark_centers:list=field(default_factory=list)
 def face(self,f,m):self.faces.append(tuple(f));self.material.append(m)
 def tube(self,path,r0,r1,mat=0,sides=6):
  j0=len(self.vertices);N=4
  for j in range(N):
   t=j/(N-1);p=path_at(path,t);u,v,w=basis(path_direction(path,t));r=r0*(1-t)+r1*t
   for i in range(sides):self.vertices.append(add(p,mul(ring(v,w,i*T/sides),r)));self.bark_radii.append(r);self.bark_centers.append(p)
  for j in range(N-1):
   for i in range(sides):self.face((j0+j*sides+i,j0+j*sides+(i+1)%sides,j0+(j+1)*sides+(i+1)%sides,j0+(j+1)*sides+i),mat)
  self.face(tuple(j0+i for i in reversed(range(sides))),mat);self.face(tuple(j0+(N-1)*sides+i for i in range(sides)),mat)
 def stem(self,p,r0,r1):
  self.tube(p,r0,r1);self.shoot_count+=1;self.native_twig_length+=path_length(p)
 def needle(self,start,axis,L,r,turn):
  # Actual four-angled Picea needle. Individually rooted, modestly curved, acute tip.
  u,v,w=basis(axis);path=(start,add(start,mul(u,L*.54)),add(add(start,mul(u,L)),mul(v,L*turn)))
  i=len(self.vertices);N=4
  for j in range(N):
   t=j/(N-1);p=path_at(path,t);q=r*((1-t)**.48*.96+.04)
   for k in range(4):self.vertices.append(add(p,mul(ring(v,w,.77+k*T/4),q)));self.bark_radii.append(0.);self.bark_centers.append(p)
  for j in range(N-1):
   for k in range(4):self.face((i+j*4+k,i+j*4+(k+1)%4,i+(j+1)*4+(k+1)%4,i+(j+1)*4+k),1)
  self.face(tuple(i+(N-1)*4+k for k in range(4)),1);self.leaf_count+=1;self.organ_lengths.append(L)
 def broad_leaf(self,start,axis,L,breadth,roll,rng):
  # True short petiole and broad, ovate/lanceolate adult eucalypt blade.
  u,v0,w0=basis(axis);v=ring(v0,w0,roll);w=unit(cross(u,v));petiole=min(.016,L*.115)
  p=add(start,mul(u,petiole));self.tube((start,mix(start,p,.53),p),.00085,.0004,0,4)
  base=len(self.vertices);N=8
  for i in range(N):
   t=i/(N-1);half=max(.00033,breadth*.5*math.sin(math.pi*t)**.80);cent=add(add(p,mul(u,(L-petiole)*t)),mul(w,-L*.09*t*t))
   for k in range(5):
    d=(k-2)/2;self.vertices.append(add(add(cent,mul(v,half*d)),mul(w,L*.026*(1-d*d)*math.sin(math.pi*t))));self.bark_radii.append(0.);self.bark_centers.append(cent)
  for i in range(N-1):
   for k in range(4):self.face((base+i*5+k,base+i*5+k+1,base+(i+1)*5+k+1,base+(i+1)*5+k),1)
  self.leaf_count+=1;self.organ_lengths.append(L)

def spruce_module(variant):
 r=random.Random(713209+variant*997);m=Template();height=r.uniform(.245,.335)
 main=((0.,0.,0.),(.009,-.006,height*.48),(.016,.006,height));shoots=[]
 def stem(path,ra,rb):m.stem(path,ra,rb);shoots.append((path,ra,rb))
 stem(main,.0040,.0015)
 for j in range(7):
  t=.19+j*.115;start=path_at(main,t);a=j*2.399+variant*.49+r.uniform(-.20,.20);L=r.uniform(.100,.185)*(1-.40*t)
  tip=add(start,(math.cos(a)*L*.85,math.sin(a)*L*.85,L*.50));middle=add(start,(math.cos(a+.09)*L*.43,math.sin(a+.09)*L*.43,L*.23))
  path=(start,middle,tip);stem(path,.0018,.00065)
  if j%2==0:
   s=path_at(path,.56);b=a+r.choice((-1,1))*r.uniform(.67,1.05);l=r.uniform(.038,.072);p=(s,add(s,(math.cos(b)*l*.42,math.sin(b)*l*.42,l*.18)),add(s,(math.cos(b)*l*.78,math.sin(b)*l*.78,l*.51)));stem(p,.00085,.0003)
 for path,ra,rb in shoots:
  # Needle bases are close-spaced along real stem length, spiraling around each true shoot.
  n=max(5,int(path_length(path)/.0027))
  for j in range(n):
   t=.065+.898*(j+.5)/n;p=path_at(path,t);u,v,w=basis(path_direction(path,t));side=ring(v,w,j*2.39996+r.uniform(-.18,.18));seat=add(p,mul(side,(ra*(1-t)+rb*t)*.84))
   direction=unit(add(mul(side,.95),mul(u,r.uniform(.14,.50))));m.needle(seat,direction,r.uniform(.016,.029),r.uniform(.00052,.00088),r.uniform(-.14,.16))
 return m

def eucalyptus_module(variant):
 r=random.Random(451249+variant*967);m=Template();height=r.uniform(.60,.83)
 main=((0.,0.,0.),(.045,-.035,height*.43),(.11,.025,height));shoots=[]
 def stem(path,ra,rb):m.stem(path,ra,rb);shoots.append((path,ra,rb))
 stem(main,.007,.0023)
 for j in range(7):
  t=.15+j*.116;start=path_at(main,t);a=(j%2)*math.pi+j*.54+variant*.82+r.uniform(-.26,.26);L=r.uniform(.30,.53)*(1-.31*t)
  tip=add(start,(math.cos(a)*L*.84,math.sin(a)*L*.84,L*.43));middle=add(start,(math.cos(a+.13)*L*.44,math.sin(a+.13)*L*.44,L*.23))
  path=(start,middle,tip);stem(path,.0035,.0010)
  if j%2==1:
   s=path_at(path,.63);b=a+r.choice((-1,1))*r.uniform(.84,1.2);l=r.uniform(.15,.27);stem((s,add(s,(math.cos(b)*l*.42,math.sin(b)*l*.42,l*.15)),add(s,(math.cos(b)*l*.83,math.sin(b)*l*.83,l*.38))),.0017,.0005)
 for path,ra,rb in shoots:
  n=max(2,int(path_length(path)/.070))
  for j in range(n):
   t=.12+.83*(j+.50)/n;p=path_at(path,t);u,v,w=basis(path_direction(path,t));phi=j*1.57+r.uniform(-.24,.24)
   for side in (0,1):
    radial=ring(v,w,phi+side*math.pi+r.uniform(-.12,.12));seat=add(p,mul(radial,(ra*(1-t)+rb*t)*.85));d=unit(add(mul(radial,.87),mul(u,r.uniform(.19,.48))))
    L=r.uniform(.086,.142);width=L*r.uniform(.33,.49);m.broad_leaf(seat,d,L,width,r.uniform(-.35,.35),r)
 return m

def module(species,variant):return (spruce_module if species=='spruce'else eucalyptus_module)(variant)

def stations(species,axis):
 r=random.Random((865401 if species=='spruce'else 61753)+axis.id*65537);L=path_length(axis.points)
 if species=='spruce':
  if axis.role not in ('whorl arm','spray twig','terminal renewal','later terminal renewal') or L<.025:return []
  f=axis.role=='whorl arm';step=.114 if f else .083;N=max(1,min(7,int(L/step+.5)))
  start=.30 if f else .15;len_scale=max(.22,min(1.15,L/.20+.18))
 else:
  if axis.foliage!='euc' or axis.role not in ('lateral scaffold','square leafy shoot','crown fan renewal') or L<.10:return []
  f=axis.role=='lateral scaffold';step=.42 if f else .25;N=max(1,min(5,int(L/step+.5)))
  start=.38 if f else .20;len_scale=max(.34,min(1.27,L/.67+.25))
 ans=[]
 for i in range(N):
  t=start+(.96-start)*(i+.37)/N;phase=(i%2)*math.pi+r.uniform(-.70,.70)+(axis.id%5)*.38
  birth=axis.birth+axis.extension+.17+r.uniform(.05,.29)+.13*t
  scale=len_scale*r.uniform(.87,1.12)
  if birth>=axis.retirement:continue
  ans.append(dict(t=t,phi=phase,scale=scale,birth=birth,retire=axis.retirement,turn=r.uniform(.52,.93),tone=r.uniform(.44,.78)))
 return ans
