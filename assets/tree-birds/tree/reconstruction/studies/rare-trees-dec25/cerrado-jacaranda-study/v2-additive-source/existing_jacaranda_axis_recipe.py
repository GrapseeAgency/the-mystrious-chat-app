"""Frozen pure provisional Jacaranda V1 mathematical axis lineage; not a native scene reconstruction."""
from mathutils import Vector as V
from math import sin, cos, pi, sqrt, atan2, exp
from bisect import bisect_right
import random
A=False
R=random.Random(184107)
Z=V((0,0,1))
O=V((0,0,0))
W=2*pi
def cut(x):return min(1.,max(0.,x))
def s(x):
 x=cut(x);return x*x*(3.-2.*x)
def ramp(x,a,b):return s((x-a)/(b-a))
def window(x,a,b,c,d):return ramp(x,a,b)*(1-ramp(x,c,d))
def interp(x,pts):
 i=min(len(pts)-2,max(0,bisect_right([p[0]for p in pts],x)-1))
 a,y=pts[i];b,z=pts[i+1];return y+(z-y)*cut((x-a)/(b-a))
def elong(a,b,rt):return max(0,min(1,(a-b)/rt))
def heading(a):return V((cos(a),sin(a),0))
class Axis:
 def __init__(self,n,parent,t,end,born,life,girth,amplitude,rng,root=False):
  self.n=n;self.par=parent;self.t=t;self.end=V(end);self.b=born;self.span=life;self.r=girth;self.tw=amplitude;self.ph=rng;self.root=root
  self.children=[];self.depth=(parent.depth+1 if parent else 0); self.a=atan2(end[1],end[0])
  if parent: parent.children.append(self)
 def e(self,age):
  f=elong(age,self.b,self.span);return f**(.79 if self.depth<2 else .88)
 def rad(self,t,age):
  grown=self.e(age)
  thick=(.00125*self.r/.225+(.29*grown+.71*cut((age-self.b)/(1.-self.b)))**.66)
  return max(.000018,self.r*thick*(1-.91*t**1.22)*(1+(.17 if self.depth==0 else .05)*exp(-t*16)))
 def local(self,t):
  D=self.end; h=heading(self.a+pi/2.)
  b=(sin(t*pi)*self.tw+.15*self.tw*sin(W*t+self.ph)*sin(pi*t))
  if not self.par and not self.root:
   return V((D.x*t+b,D.y*t+.4*b,D.z*t))
  arch=(.20 if A else .152)*max(.05,D.z)*sin(pi*t)
  return V((D.x*t,D.y*t,D.z*t+arch))+h*b
 def point(self,t,age,f):
  q=min(t,self.e(age));o=self.local(q)
  if self.par:o+=self.par.point(self.t,age,f)
  gustz=max(0,o.z); fx=max(0, o.z-(self.par.point_quiet(self.t,age).z if self.par else 0))
  if not self.root:
   u=(.00115 if self.depth<2 else .0081)*fx*max(.12,q)
   o+=V((u*sin(.129*f+self.ph),.73*u*sin(.183*f+self.ph*.44),.12*u*cos(.201*f+self.ph)))
  return o
 def point_quiet(self,t,age):
  return self.local(min(t,self.e(age)))+(self.par.point_quiet(self.t,age)if self.par else O)
 def points(self,age,f,n=12):
  pp=[self.point(i/(n-1),age,f)for i in range(n)]
  # Small numerical separation for latent un-emerged ring topology.
  if all((x-pp[0]).length<2.e-8 for x in pp):pp=[pp[0]+Z*i*1.e-7 for i in range(n)]
  return pp
axes=[]
def make(parent,t,end,born,life,r,tw,root=False):
 q=Axis(len(axes),parent,t,end,born,life,r,tw,R.uniform(0,W),root);axes.append(q);return q
tr=make(None,0,(-.16,.16,3.35 if A else 3.62),0,.46,.236 if A else .205,.12)
# Unequal root toes from the same woody collar into the soil, not a floating cylinder.
for j in range(6):
 h=heading(j*W/6+R.uniform(-.22,.24))
 vp=h*R.uniform(.45,.85)+V((0,0,-.133))
 make(tr,.006,vp,.012,R.uniform(.29,.46),R.uniform(.034,.062),R.uniform(.007,.03),True)
# Spread and altitude are hand staged; no even balloon or axis-aligned crown.
count=7 if A else 8
prim=[]
for i in range(count):
 a=(i*W/count)+R.uniform(-.33,.31);low=i in (0,4);t=R.uniform(.60,.81)if low else R.uniform(.78,.978)
 h=heading(a)
 reach=R.uniform(2.4,3.46)if A else R.uniform(1.95,2.98);rise=R.uniform(1.43,2.52)if A else R.uniform(2.1,3.48)
 p=make(tr,t,h*reach+Z*rise,R.uniform(.265,.37),R.uniform(.41,.50),R.uniform(.079,.115),R.uniform(.08,.2));prim.append(p)
 for j in range(R.randint(4,5)):
  t=.39+j*.135+R.uniform(-.038,.038)
  a2=a+(-1 if j%2 else 1)*R.uniform(.53,1.47)
  if j>=3:a2=a+R.uniform(-.71,.71)
  q=make(p,t,heading(a2)*R.uniform(.78,1.50)+Z*R.uniform(.29,1.01 if A else 1.13),p.b+R.uniform(.18,.27),R.uniform(.19,.29),R.uniform(.031,.058),R.uniform(.036,.11))
  for k in range(R.randint(3,5)):
   ti=.32+k*.145+R.uniform(-.052,.052)
   a3=a2+(-1 if k%2 else 1)*R.uniform(.55,1.32)
   h3=heading(a3)*R.uniform(.25,.74)+Z*R.uniform(.16,.59 if A else .78)
   sp=make(q,ti,h3,q.b+R.uniform(.10,.24),R.uniform(.15,.25),R.uniform(.011,.023),R.uniform(.013,.048))
   for z in range(R.randint(2,3)):
    tt=.51+z*.19+R.uniform(-.063,.062)
    a4=a3+(-1 if z%2 else 1)*R.uniform(.31,1.22)
    make(sp,tt,heading(a4)*R.uniform(.18,.51)+Z*R.uniform(.07,.32 if A else .44),sp.b+R.uniform(.07,.13),R.uniform(.13,.18),R.uniform(.0044,.010),R.uniform(.007,.032))
# Juvenile branches remain in the same trunk graph but are not decorative mature grafts.
for i,(t,a,span,sz)in enumerate(((.090,.15,.18,.45),(.159,2.71,.22,.55),(.251,-1.1,.23,.66),(.345,.75,.22,.63),(.412,2.97,.29,.51))):
 p=make(tr,t,heading(a)*sz+Z*(.38 if i<3 else .49),.06+i*.026,span,.026-.002*i,.02)
 make(p,.70,heading(a+.84)*.24+Z*.24,p.b+.12,.18,.009,.015)
def age(f):
 return interp(f,((1,.032),(48,.077),(108,.147),(175,.245),(245,.431),(315,.632),(380,.867),(451,1.),(840,1.)))
ages=[1,15,30,48,70,90,108,132,154,175,198,220,245,270,290,315,338,362,380,401,425,451]
wind=sorted(set(ages+list(range(462,841,12))+[840]))
