"""Maple / open-grown habit. All new growth roots on the dated wood graph."""
import math, random, hashlib
from math import sin,cos,sqrt,pi
from mathutils import Vector, Quaternion, Matrix
from collections import defaultdict,Counter

Z=Vector((0,0,1))
def world(v):return Vector((v[0],-v[2],v[1]))
def flat(v):
    a=Vector((v.x,v.y,0))
    return a.normalized() if a.length>.00001 else Vector((1,0,0))
def swing(v,ang):return Quaternion(Z,ang)@v
def clamp(x,l=0,h=1):return min(h,max(l,x))
def uid(K):return 'art9b-'+hashlib.sha256(K.encode()).hexdigest()[:20]
def lerp(a,b,t):return a*(1-t)+b*t
def jitter(R,s=1.):return Vector((R.uniform(-s,s),R.uniform(-s,s),R.uniform(-s,s)))
def path_at(P,t):
    f=clamp(t)*(len(P)-1);i=min(len(P)-2,int(f))
    return P[i].lerp(P[i+1],f-i),(P[i+1]-P[i]).normalized()

class Renewal:
    def __init__(self,doc):
        self.W={w['id']:w for w in doc['wood'] if w['lengthM']>1e-9}
        self.shoots={};self.forks=defaultdict(list);self.count=Counter()
        self.R=random.Random(432857)
        self.bins=defaultdict(list)
        for k,w in self.W.items():
            if w['parentId'] in self.W:self.forks[w['parentId']].append((k,w['along']))
        self.extend()
        self.alloc()
    def free(self,v,dist):
        x,y,z=[math.floor(t/.17) for t in v]
        for i in range(x-1,x+2):
            for j in range(y-1,y+2):
                for k in range(z-1,z+2):
                    for p in self.bins.get((i,j,k),()):
                        if (p-v).length<dist:return False
        return True
    def insert(self,v):
        self.bins[tuple(math.floor(t/.17) for t in v)].append(v)
    def spawn(self,year,par,t,first,direction,L,vigor,leader=False):
        R=self.R
        if year==1:
            w=self.W[par];start=world(w['baseM']).lerp(world(w['endM']),t)
        else:start=path_at(self.shoots[par]['P'],t)[0]
        d=direction.normalized()
        # A young leader is stiffer than a lateral. Through the outer skirt the
        # initial upstroke bends down; the terminal pair turns towards sky again.
        curl=R.uniform(-.12,.11)
        bend=R.uniform(.015,.10)*L
        if d.z<.30:bend+=L*R.uniform(.06,.15)
        side=Z.cross(flat(d))
        P=[start];n=max(4,round(L/.071));wig=jitter(R,.025)
        for a in range(1,n+1):
            q=a/n
            p=start+L*d*q+Z*(bend*sin(pi*q)+L*.045*sin(2*pi*q))+side*L*curl*sin(pi*q)
            p+=jitter(R,L*.028)+wig*(.35*sin(pi*q))
            P.append(p)
        near=.094 if year<4 else .076
        if not self.free(P[-1],near):return
        # Selective extension into light, with a lower shaded bay on the right
        # and a break between skirt and upright leader. Keep all source axes.
        x,y,z=P[-1];s=x+.17*y
        if z<.69 or z>4.67:return
        if year>=2 and z<1.55+.35*sin(1.52*x+.55) and abs(s)<1.45 and y<.75:return
        if year>=2 and 1.23<s<1.98 and z<1.63 and y<.60:return
        if year>1 and s<-1.72 and z>3.13+.4*cos(y*2.1):return
        if year>1 and s>1.35 and z>3.57-.31*(s-1.4):return
        if (P[-1].x/3.48)**2+(P[-1].y/3.20)**2>1.1:return
        self.insert(P[-1]);self.count[year]+=1
        key='A%d.%04d'%(year,self.count[year])
        onset=129+(year-1)*180+R.uniform(2,15)
        dur=R.uniform(35,58)
        self.shoots[key]=dict(P=P,L=L,par=par,t=t,yr=year,born=onset,dur=dur,vigor=vigor,leader=leader)
        self.forks[par].append((key,t))
    def extend(self):
        R=self.R
        # Anchor on the exact lateral and extension axes of author_continuation.
        for i in range(16):
            for k in range(4):
                for side in (0,1):
                    key=uid('shoot/%d/%d/%d'%(i,k,side));w=self.W[key]
                    d=world(w['axis']);tip=world(w['endM'])
                    outward=flat(tip); brio=(.84+.105*k)*R.uniform(.75,1.1)
                    for ix,t in enumerate((1,.70,.41)):
                        if ix>=1 and R.random()<(0.27 if k<2 else .10):continue
                        away=swing(flat(d),(-1 if (i+k+side+ix)%2 else 1)*(0 if ix==0 else R.uniform(.73,1.35)))
                        raiseby=R.uniform(-.18,.74)+(.26 if k>=2 else -.02)
                        if tip.z>2.85:raiseby+=.15
                        direction=(away*.63+outward*.55+Z*raiseby+jitter(R,.14)).normalized()
                        L=R.uniform(.245,.5)*brio*(1.04 if ix==0 else .80)
                        self.spawn(1,key,t,d,direction,L,brio,ix==0)
            key=uid('scaffold/%d/3'%i);w=self.W[key];d=world(w['axis'])
            for j,a in enumerate((0,.8,-1)):
                direction=swing(flat(d),a)*.82+Z*R.uniform(.16,1.01)
                self.spawn(1,key,[1,.73,.51][j],d,direction,R.uniform(.39,.61),1.16,j==0)
        # Carry through the source's unusually low left fork and high advancing leader.
        for j,(key,w) in enumerate(self.W.items()):
            if w['kind']!='framework' or w['rings'][0]['radiusM']<.00135:continue
            p=world(w['endM']);d=world(w['axis'])
            if p.z<.69 or math.hypot(p.x,p.y)<.82 or j%2:continue
            for a in [1,-1]:
                direction=swing(flat(p),a*R.uniform(.62,1.56))*.78+Z*R.uniform(.25,.84)
                self.spawn(1,key,.72,d,direction,R.uniform(.25,.50),.95,False)
        for year in [2,3,4]:
            parents=[(k,v) for k,v in self.shoots.items() if v['yr']==year-1]
            R.shuffle(parents)
            for pk,v in parents:
                P=v['P'];tip=P[-1];d=(tip-P[0]).normalized();z=tip.z
                outward=flat(tip);mask=math.hypot(tip.x,tip.y)
                brio=clamp(v['vigor']*R.uniform(.86,1.15),.62,1.18)
                if R.random()<( .17 if mask<1.05 else .047 ):continue
                sign=R.choice([-1.,1.])
                # Opposite buds with asymmetric release; terminal extension plus
                # occasional lateral fan at a prior node, not a spherical scatter.
                for n,t in enumerate((1,.71,.71,.42)):
                    if n==2 and R.random()<.25:continue
                    if n==3 and R.random()<.50:continue
                    sign=-sign
                    yaw=R.uniform(-.32,.32) if n==0 else sign*R.uniform(.68,1.32)
                    guide=swing(flat(d),yaw)
                    up=.5*d.z+R.uniform(-.33,.52)
                    if mask>1.92:up-=(mask-1.92)*.84+.10
                    if mask<1.3:up+=.31
                    if z>3.78:up-=(z-3.78)*1.1
                    if z<1.53:up+=(1.53-z)*1.3
                    if n==0 and v['leader']:up+=.14
                    direction=guide*.8+outward*R.uniform(.03,.44)+Z*clamp(up,-.92,1.1)+jitter(R,.17)
                    L=R.uniform(.245,.47)*(.93**(year-2))*brio*(1.17 if n==0 else .92)
                    self.spawn(year,pk,t,d,direction,L,brio,n==0)
    def alloc(self):
        # Pipe-like size envelope: count supported terminal demand upwards,
        # then taper each segment through its fork stations. Units are metres.
        W,S,F=self.W,self.shoots,self.forks
        self.weight={};self.radii={}
        for key in list(S)[::-1]+list(W)[::-1]:
            x=1.0 if key in S else .026
            self.weight[key]=x+sum(self.weight.get(a,0.) for a,t in F.get(key,[]))
        self.root=next(k for k,w in W.items() if not w['parentId'])
        self.unit=.101/self.weight[self.root]**.5
        for key in list(W)+list(S):
            if key in W:
                w=W[key];A=[r['along'] for r in w['rings']];R=[r['radiusM'] for r in w['rings']]
                ns=[world(r['centerM']) for r in w['rings']]
            else:
                ns=S[key]['P'];A=[i/(len(ns)-1) for i in range(len(ns))];R=[0.]*len(ns)
            rr=[]
            for t,p,old in zip(A,ns,R):
                load=self.weight[key]
                for child,u in F.get(key,[]):
                    if u==1:continue
                    # Shoulder across a fork rather than an abrupt step.
                    a=clamp((t-u+.065)/.315)
                    load-=self.weight.get(child,0.)*(a*a*(3-2*a))
                load=max(load,0.)
                if key in S:
                    load=max(.08,load-.86*t)
                    rad=self.unit*sqrt(load)*.96
                    rad=max(.00062,rad)
                else:
                    prev=old*(1.23 if w['kind'] not in ('framework','authored-scaffold') else 1.55)
                    rad=sqrt((self.unit**2)*load+prev*prev)
                    if self.weight[key]<.07:rad=max(prev,old+.00009)
                    if p.z<.29 and self.weight[key]>20:rad*=1+.37*math.exp(-p.z*13)
                    if w['kind']=='authored-scaffold' and w['along']==.65:rad*=1+.16*math.exp(-t*7)
                rr.append(rad)
            if key in W and w['along']==1 and w['parentId'] in self.radii:
                rr[0]=self.radii[w['parentId']][-1]
            self.radii[key]=rr
    def report(self):
        return dict(added_per_flush=dict(self.count),root=self.root,juvenile_diameter_m=self.W[self.root]['rings'][0]['radiusM']*2,final_diameter_m=self.radii[self.root][0]*2,
                   minXYZ=[min(v['P'][-1][i] for v in self.shoots.values()) for i in range(3)],maxXYZ=[max(v['P'][-1][i] for v in self.shoots.values()) for i in range(3)])
