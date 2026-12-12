import numpy as np,math,collections
from scipy.interpolate import CubicSpline
from field import FORMS
from texture import rgb
V=np.array
pi=math.pi
def unit(x):
 x=np.array(x,dtype=float); return x/max(np.linalg.norm(x),1e-12)
def mix(a,b,t):return np.asarray(a)*(1-t)+np.asarray(b)*t
def law(t):t=np.clip(t,0,1); return t*t*(3-2*t)
def sw(a,b,t):return float(law((t-a)/(b-a)))
def linear_color(c):return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
MORPHS=['wing_spread.L','wing_spread.R','toes_open.L','toes_open.R','blink.L','blink.R','tail_spread','grip_narrow','grip_wide','call']
def nm(p):
 return np.array(p,float)
class Bird:
 def __init__(self,key,lod):
  self.k=key; self.s=s=FORMS[key];self.lo=lod;self.parts=collections.defaultdict(list);self.pos=[];self.color=[];self.uv=[];self.j=[];self.w=[];self.d=[];self.toe_checks=[]
  self.sx,self.wd,self.hd,self.cr,self.hp,self.ws,self.leg=s['g']
  self.hum=key=='marvelous_spatuletail';self.grip=s['r'];self.footsep=8.3*self.wd
  self.theta=1
  # The torso and crown form one continuous silhouette. A round separate head is never layered onto the body.
  self.profile=np.array([[-38,27,.55,.6],[-35,29,5.5,5.0],[-28,31,10.3,9.5],[-18,34,15.6,14.5],[-6,37.3,18,18.8],[4,39.0,17.8,21.1],[13,43.1,15.9,19.7],[18.4,49.3,14.8,15.8],[23.1,54.4,13.3,14.1],[28,56.2,11.7,12.3],[32.2,55.9,8.5,9.3],[35.4,54.7,4.6,5.5],[37,54.4,.55,.8]],float)
  self.profile[:,0]*=self.sx;self.profile[:,2]*=self.wd;self.profile[:,3]*=self.hd
  mask=np.linspace(0,1,len(self.profile));self.profile[:,1]=(self.profile[:,1]-20)*self.hp+20+self.leg
  self.profile[:,1]+=np.maximum(mask-.54,0)*5*(self.cr-1)
  # Allometric differences at individual stations, not eleven recolours of one mounted form.
  # (head width, crown depth, breast depth, anterior shift, rump dip, keel length).
  ah,az,be,fw,rd,kl={
   'palila':(1.10,1.10,1.18,-1.,-3.,.97),'iiwi':(.94,.98,.97,2.,-2.,1.01),
   'akiapolaau':(1.10,1.06,1.14,.1,-2.,.95),'black_robin':(1.17,1.16,1.15,-3.,-4.,.90),
   'hihi':(.98,.96,.96,1.,1.5,1.03),'mauritius_fody':(.94,.96,1.04,-1.3,-2.,.98),
   'araripe_manakin':(1.07,1.06,1.13,-2.,-2.4,.94),'gouldian_finch':(1.15,1.10,1.07,-2.4,-2.,.92),
   'golden_cheeked_warbler':(.95,1.02,.92,2.2,1.,1.08),'marvelous_spatuletail':(.90,.93,.94,3.,1.1,1.13),
   'ordinary':(1.04,1.04,1.09,-.9,-3.,1.0)}[key]
  hmask=np.asarray([sw(.54,.78,t) for t in mask]);bel=np.exp(-((mask-.42)/.22)**2)
  self.profile[:,2]*=1+(ah-1)*hmask;self.profile[:,3]*=(1+(az-1)*hmask)*(1+(be-1)*bel)
  self.profile[:,0]*=kl;self.profile[:,0]+=fw*hmask;self.profile[:,1]+=rd*(1-hmask)*(1-mask)**1.2
  self.profile[:,1]+=(1.7*bel-3.7)*(0.85 if key=='black_robin' else 1)
  # Shape dorsal and ventral contours separately. A vertical loft pinches
  # the throat into a steep cone. Carry the breast forward below the cheek
  # and extend the occiput back into the mantle above the shoulder.
  face=np.array([sw(.39,.72,u) for u in mask])
  self.profile[:,0]+=face*(2.6 if not self.hum else 1.6)
  self.profile[:,1]+=face*(-2.6 if not self.hum else -1.)
  self.profile[:,1]+=np.array([0,0,0,0,.3,.6,1.6,1.8,.3,-.5,.1,1.,1.3])*self.hp
  self.profile[:,3]*=[1,1,1,1,1,1,1.02,1.15,1.04,1.03,1.09,1.16,1.]
  self.profile[:,2]*=[1,1,1,1,1,1,1.03,1.01,1.03,1.08,1.13,1.12,1]
  # Round the skull above the orbit without pushing the throat down.
  dorsal=np.array([0,0,0,0,-1,-2.7,-4.4,-4.5,.3,2.3,1.6,.4,0])*self.hd
  # Short-faced finches and robins need a broader poll relative to the
  # bill. Preserve a smooth back-to-crown line even at maximum breadth.
  compact=sw(.99,.89,kl)
  dorsal+=compact*np.array([0,0,0,0,0,0,.6,.7,-1.5,-2.2,-1.4,-.4,0])
  self.profile[:,0]+=compact*np.array([0,0,0,0,0,0,0,.4,1.1,2,2.7,3,3.2])
  self.profile[:,1]+=dorsal*.5
  self.profile[:,3]+=dorsal*.5
  if self.hum:self.profile[:,1]-=5
  # Broad orbital vault, tucked nape, fuller crop. Model the front of
  # the bird in sections perpendicular to its resting line of sight.
  fore,roundness,crop={
   'ordinary':(.8,1.05,1.4), 'palila':(-.4,1.12,1.6), 'iiwi':(2,1,.65),
   'black_robin':(-.7,1.09,1.9), 'araripe_manakin':(0,1.04,1.35),
   'akiapolaau':(.9,1.02,1.25), 'mauritius_fody':(1,1.06,1.2),
   'gouldian_finch':(-.5,1.10,1.85), 'golden_cheeked_warbler':(1.85,1.02,.6),
   'hihi':(1,1.04,1.2), 'marvelous_spatuletail':(1.7,1.01,.15)
  }[key]
  self.profile[:,0]+=fore*face
  self.profile[:,2]*=1+(roundness-1)*hmask
  self.profile[:,1]+=np.array([0,0,0,0,0,-.35,.15,.14,-.12,-.52,-.8,-.6,-.5])*self.hd
  self.profile[:,3]+=np.array([0,0,0,0,.3,-.25,.2,.3,-.28,-.65,-.3,.15,0])*self.hd
  self.profile[:,0]+=np.array([0,0,0,0,0,.45,1,.9,.15,0,0,0,0])*crop
  self.spline=CubicSpline(mask,self.profile,axis=0)
  self.shear=CubicSpline(mask,np.array([0,0,0,0,1,3,5,5.1,2.9,.5,-.4,-.3,0])*self.sx)
  self.posj={'Mount':np.zeros(3),'Torso':V([0,-3,27*self.hp+self.leg]),'Head':V([0,16*self.sx,46*self.hp+self.leg]),'Tail':V([0,-26*self.sx,30*self.hp+self.leg]),'TailTip':V([0,-37*self.sx,27*self.hp+self.leg])}
  neck=self.spline(.67)
  self.posj['Head']=V([0,neck[0]-2,neck[1]-4])
  self.parents={'Mount':None,'Torso':'Mount','Head':'Torso','Tail':'Torso','TailTip':'Tail'}
  self.skinNames=['Mount','Torso','Head','Tail','TailTip']
  for sign,side in [(1,'L'),(-1,'R')]:
   shoulder=V([sign*12.0*self.wd,5*self.sx,46.5*self.hp+self.leg]); self.posj['Wing.'+side]=shoulder;self.posj['Wrist.'+side]=shoulder+V([sign*1,-7,-2]);self.posj['Foot.'+side]=V([sign*self.footsep,-.45*sign,0.0])
   for n,pa in [('Wing.'+side,'Torso'),('Wrist.'+side,'Wing.'+side),('Foot.'+side,'Mount')]:
    self.parents[n]=pa;self.skinNames.append(n)
  self.body()
  if not self.lo:
   self.contour_feathers()
   self.filaments()
  # Gular flutter uses the same weight as the lower mandible. The toes,
  # eye and upper bill do not move when the throat expands.
  for i,(u,v) in enumerate(self.uv):
   throat=math.exp(-((u-.695)/.091)**2)*max(0,-math.cos(2*pi*v))**3
   if throat>.02:self.d[i]['call']=V([0,.85,-1.12])*throat*self.wd
  self.beak();self.details();self.wings();self.tail();self.feet()
  # Calibrate actual bill-tip / tail-tip distance, not a scale inferred from a file name.
  self.factor=s['length']/np.linalg.norm(np.asarray(self.billtip)-self.tailtip)
 def vertex(self,pos,col,w,uv=(.5,.5),m=None):
  i=len(self.pos);self.pos.append(np.array(pos,float));self.color.append(np.clip(col,0,1));self.uv.append(uv)
  if isinstance(w,str):w={w:1}
  w={a:b for a,b in w.items() if b>1e-8};tt=sum(w.values());nw=list(w.items())
  self.j.append([self.skinNames.index(a) for a,b in nw]+[0]*(4-len(nw)));self.w.append([b/tt for a,b in nw]+[0.]*(4-len(nw)));self.d.append({key:np.array(v,float) for key,v in (m or {}).items()});return i
 def tri(self,mat,*vs):self.parts[mat].append(vs)
 def quad(self,mat,a,b,c,d,inv=False):
  if inv:self.tri(mat,a,c,b);self.tri(mat,a,d,c)
  else:self.tri(mat,a,b,c);self.tri(mat,a,c,d)
 def point(self,u,theta):
  y,z,rx,rz=self.spline(u)
  return V([rx*math.sin(theta),y-self.shear(u)*math.cos(theta),z+rz*math.cos(theta)])
 def body(self):
  nr,ns=(25,24) if self.lo else (49,48);ids=[]
  for i in range(nr):
   u=i/(nr-1);cur=[]
   for j in range(ns+1):
    th=2*pi*j/ns;p=self.point(u,th)
    h=sw(.44,.70,u);col=np.ones(3);cur.append(self.vertex(p,col,{'Torso':1-h,'Head':h},(u,j/ns)))
   ids.append(cur)
  for i in range(nr-1):
   for j in range(ns):self.quad(0,ids[i][j],ids[i][j+1],ids[i+1][j+1],ids[i+1][j])
  for row,inv in [(0,False),(-1,True)]:
   p=np.mean([self.pos[n] for n in ids[row][:-1]],axis=0);z=self.vertex(p,np.ones(3),'Torso' if row==0 else 'Head',(float(row==-1),.5))
   for j in range(ns):self.tri(0,z,ids[row][j+int(inv)],ids[row][j+int(not inv)])
 def contour_feathers(self):
  # Fine overlapping pennaceous tips. Sample the parent tract for colour
  # and skin weights, keeping the bases tucked beneath the body surface.
  rng=np.random.default_rng(364)
  for i in range(10):
   for j in range(21):
    u0=.30+.038*i+rng.uniform(-.006,.006)
    v0=.5+(j-10+.5*(i%2))*.023+rng.uniform(-.003,.003)
    rows=[]
    for t,width,rise in [(0,.007,-.23),(.52,.015,.13),(.84,.011,.27),(1,.002,.32)]:
     row=[]
     for q in (-1,0,1):
      u=u0-.061*t
      v=v0+width*q+(v0-.5)*t*.023
      theta=2*pi*v
      normal=V([math.sin(theta),0,math.cos(theta)])
      pt=self.point(u,theta)+normal*(rise-.14*abs(q))*self.wd
      h=sw(.44,.70,u)
      row.append(self.vertex(pt,np.ones(3),{'Torso':1-h,'Head':h},(u,v)))
     rows.append(row)
    for a,b in zip(rows,rows[1:]):
     for j0 in range(2):self.quad(0,a[j0],b[j0],b[j0+1],a[j0+1])
 def filaments(self):
  # Break the smooth contour with tapered vanes, laid caudally from
  # crown to rump. Their pigment and skinning follow the underlying tract.
  rng=np.random.default_rng(870)
  for _ in range(1100):
   u=rng.uniform(.18,.89);v=rng.random()
   if u>.68 and abs(math.cos(2*pi*v))<.5:continue
   scale=self.wd*(1-.43*sw(.57,.79,u))
   reach=rng.uniform(.019,.049)*scale
   width=rng.uniform(.0008,.0034)
   drift=rng.uniform(-.006,.006)
   ids=[]
   for t,side,rise in [(0,-1,-.09),(0,1,-.09),(.65,-.63,.23),(.65,.63,.23),(1,0,.39)]:
    a=u-t*reach; b=(v+side*width+t*drift)%1
    theta=2*pi*b; h=sw(.44,.70,a)
    pt=self.point(a,theta)+V([math.sin(theta),0,math.cos(theta)])*rise*scale
    ids.append(self.vertex(pt,np.ones(3),{'Torso':1-h,'Head':h},(a,b)))
   a,b,c,d,e=ids
   self.quad(0,a,c,d,b);self.tri(0,c,e,d)
 def tube(self,pts,rads,cols,w,mat=2,n=8,morphpaths=None,oval=1):
  ps=np.asarray(pts,dtype=float);n=max(4,n); rings=[];N=len(ps);morphpaths=morphpaths or {}
  for i,p in enumerate(ps):
   t=unit(ps[min(i+1,N-1)]-ps[max(0,i-1)])
   axis=V([1.,0,0]) if abs(t[0])<.88 else V([0.,0,1]);d1=unit(axis-t*np.dot(t,axis));d2=np.cross(d1,t)
   group=w[i] if isinstance(w,list) else w;c=cols[i] if np.asarray(cols).ndim==2 else cols;ring=[]
   for j in range(n):
    a=j*2*pi/n;q=rads[i]*(math.cos(a)*d1+math.sin(a)*d2*oval)
    mor={k:(qarr[i]-p) for k,qarr in morphpaths.items()}
    ring.append(self.vertex(p+q,c,group,m=mor))
   rings.append(ring)
  for i in range(N-1):
   for j in range(n):self.quad(mat,rings[i][j],rings[i][(j+1)%n],rings[i+1][(j+1)%n],rings[i+1][j],inv=True)
  for i in (0,N-1):
   for j in range(1,n-1):self.tri(mat,rings[i][0],rings[i][j+(i==0)],rings[i][j+(i!=0)])
  return rings
 def ell(self,center,rad,c,w,mat,side=0,blink=False,no=8,lat=6):
  ce=nm(center);rad=np.asarray(rad);rings=[]
  for i in range(lat+1):
   la=-pi/2+i*pi/lat;row=[]
   for j in range(no):
    lg=2*pi*j/no; p=ce+rad*V([math.cos(la)*math.cos(lg),math.cos(la)*math.sin(lg),math.sin(la)])
    morph={}
    if blink:
     sd='L' if side>0 else 'R';morph['blink.'+sd]=V([-side*(.65+abs(p[0]-ce[0])*.4),0,(ce[2]-p[2])*.94])
    row.append(self.vertex(p,c,w,m=morph))
   rings.append(row)
  for i in range(lat):
   for j in range(no):self.quad(mat,rings[i][j],rings[i][(j+1)%no],rings[i+1][(j+1)%no],rings[i+1][j])
 def beak(self):
  length,width,height,drop,ratio=self.s['bill'];y0,z0,_,_=self.spline(.945)
  # Upper/lower bill each have a domed section, a dark commissure and a distinct length.
  # Akiapolaau has a genuinely short, straight chisel below the curved upper bill.
  self.billtip=V([0,y0+length,z0-drop]);base=rgb(self.s['pal'][5])
  for top in (True,False):
   L=length*(1 if top else ratio);rn=10 if self.lo else 16;steps=7 if self.lo else 12;rings=[]
   for i in range(steps):
    t=i/(steps-1);yy=y0+L*t;dd=drop*(t**1.72)*(1 if top else (ratio**2 if ratio<.8 else 1))
    zz=z0-dd-(.10+.10*(1-t) if not top else 0)
    # Taper sides toward needle or stout terminal chip with no open tip.
    ra=(1-t)**(.78 if self.k in ('palila','gouldian_finch','ordinary') else .52)
    ww=max(.06,width*ra*(1 if top else .90));hh=max(.045,height*ra)*(1.05 if top else (.95 if ratio<.8 else .67))
    ring=[]
    for j in range(rn):
     phi=2*pi*j/rn;cs=math.cos(phi);x=ww*math.sin(phi);z=zz+(max(cs,0)*hh if top else min(cs,0)*hh);cc=base*(.93+.09*t+.08*max(cs,0))
     if self.k=='gouldian_finch':cc=mix(cc,rgb('ae7165'),sw(.78,1.,t)*.65)
     if top and cs<-.1 or not top and cs>.1:cc*=.58
     # Articulate about the gape. No stretching of the hooked upper tip.
     angle=.26 if not self.hum else .115
     gape={} if top else {'call':V([0,L*t*(math.cos(angle)-1),-L*t*math.sin(angle)])}
     ring.append(self.vertex((x,yy,z),cc,'Head',m=gape))
    rings.append(ring)
   for i in range(steps-1):
    for j in range(rn):self.quad(2,rings[i][j],rings[i][(j+1)%rn],rings[i+1][(j+1)%rn],rings[i+1][j])
  for sign in (-1,1):
   t=.16;ww=width*(1-t)**.7;p=(sign*ww*.91,y0+length*t,z0-drop*t**1.72+height*(1-t)*.26)
   self.ell(p,(.14,1.05,.35),rgb('34312c'),'Head',2,no=8,lat=4)
 def details(self):
  eu=.742;ey,ez,rx,rz=self.spline(eu);zr=.288;ey-=self.shear(eu)*zr
  for side in (-1,1):
   ox=side*(rx*math.sqrt(1-zr*zr)-.25);ce=V([ox,ey,ez+zr*rz]); rr=(2.34 if not self.hum else 1.82)*self.wd**.22
   # Recessed ring of short orbital feathers around the cornea.
   if not self.lo:
    for j in range(27):
     a=2*pi*j/27
     loc=ce+V([side*.03,rr*1.14*math.cos(a),rr*1.11*math.sin(a)])
     tint=mix(rgb(self.s['pal'][2]),rgb('564235'),.63)
     self.ell(loc,(.48,.39,.36),tint*(.94+.13*math.sin(7*a)),'Head',1,no=5,lat=3)
   # Convex dark cornea, iris and pupil.
   self.ell(ce+V([side*.02,0,0]),(rr*.33,rr*1.27,rr*1.22),rgb('514a3d') if self.k not in ('araripe_manakin','black_robin') else rgb('45413f'),'Head',1,no=12,lat=8)
   self.ell(ce+V([side*.15,0,0]),(rr*.38,rr,rr*.93),rgb('3b302b'),'Head',3,side,True,no=14,lat=8)
   self.ell(ce+V([side*.46,rr*.08,0]),(rr*.26,rr*.79,rr*.80),rgb('070b0e'),'Head',3,side,True,no=18,lat=12)
   # Corneal sky reflection follows eyelid closure in the mobile shader.
   self.ell(ce+V([side*(.46+rr*.245),rr*.24,rr*.29]),(rr*.04,rr*.14,rr*.124),rgb('e6f2fd'),'Head',3,side,True,no=8,lat=5)
  if self.k in ('araripe_manakin','hihi'):
   if self.k=='araripe_manakin':
    for j in range(-3,4):
     x=j*.95;crest=[]
     for u,lift in [(.64,-.6),(.705,.9),(.77,2.95),(.826,4.50),(.89,5.9),(.925,6.4)]:
      yy,zz,rx,rz=self.spline(u);crest.append([x*(1-(u-.64)*.3),yy-self.shear(u)+(u-.64)*4.,zz+rz*math.sqrt(max(.1,1-(x/rx)**2))+lift-.24*abs(j)])
     self.blade(crest,None,lambda t:V([1.,0,0]),None,[.70,1.26,1.32,1.06,.76,.09],rgb('b82f20')*(1+.019*j),'Head',1)
   else:
    for side in (-1,1):
     for j in range(4):
      yy,zc,rx,rz=self.spline(.685); yy-=.5*j; zz=zc+j*.7; pts=[[side*rx*.95,yy,zz],[side*(rx+.6),yy-3.4,zz+.7],[side*(rx+.92),yy-6.4,zz+1.65]]
      self.blade(pts,None,lambda t:V([0,.1,1]),None,[.2,.75,.035],rgb('e0ddd1')*(1-.024*j),'Head',1)
 def blade(self,points,dest,dirs,dirs2,widths,col,weights,side=1,mat=1,tag=None,extra=None,feather_class='',wingbar=False):
  # Each vane has an offset rachis, convex camber, a thin asymmetric distal profile and graded pigmentation.
  ps=np.asarray(points);ds=np.asarray(dest) if dest is not None else None;N=len(ps); rows=[]
  sam=[-1.,-.78,-.18,.04,.13,.72,1.] if not self.lo else [-1.,.02,1.]
  for i,p in enumerate(ps):
   t=i/(N-1);b=unit(dirs(t));bn=unit(dirs2(t)) if ds is not None else None
   tangent=unit(ps[min(i+1,N-1)]-ps[max(0,i-1)]);nn=unit(np.cross(b,tangent))
   if nn[0]*side<0 and abs(b[2])>.55 or nn[2]<0 and abs(b[2])<=.55:nn=-nn
   if ds is not None:
    nt=unit(ds[min(i+1,N-1)]-ds[max(0,i-1)]);nn2=unit(np.cross(bn,nt))
    if nn2[2]<0:nn2=-nn2
   row=[]
   for q in sam:
    l=widths[i]*(1 if q>=0 else .77);off=q*l
    pt=p+b*off+nn*((1-q*q)*widths[i]*.095)
    mo={}
    if tag and ds is not None:mo[tag]=ds[i]+bn*off+nn2*((1-q*q)*widths[i]*.095)-pt
    if extra:mo.update(extra(t,pt))
    cc=col(t,q) if callable(col) else np.array(col)
    cc=cc*(.83+.17*(1-abs(q))+.055*math.cos(26*t+q*5))
    if abs(q)<.1:cc=mix(cc,np.clip(cc*1.16+.022,0,1),.75)
    if wingbar:cc=mix(cc,rgb('f2f0e6'),sw(.65,.83,t)*.98)
    we=weights(t) if callable(weights) else weights
    row.append(self.vertex(pt,cc,we,uv=((q+1)*.5,t),m=mo))
   rows.append(row)
  for i in range(N-1):
   for j in range(len(sam)-1):
    p0,p1,p2=[self.pos[x] for x in (rows[i][j],rows[i][j+1],rows[i+1][j+1])];no=np.cross(p1-p0,p2-p0)
    target=V([side,0,.2]) if ds is not None else V([0,0,1.])
    self.quad(mat,rows[i][j],rows[i][j+1],rows[i+1][j+1],rows[i+1][j],np.dot(no,target)<0)

 def wings(self):
  base,vent,cap,wing,edge,bill,foot=map(rgb,self.s['pal'])
  pgrid=self.spline(np.linspace(0,1,201))
  def closepos(side,y,z,lift=0):
   yy=y*self.sx;zc,rx,rz=[np.interp(yy,pgrid[:,0],pgrid[:,i]) for i in (1,2,3)]
   x=rx*math.sqrt(max(.17,1-((z-zc)/max(rz,1))**2))
   x=mix(x,(11+.25*(y+25))*self.wd,sw(19,34,-y))
   return V([side*(x+.95*self.wd+lift-(3.5*self.wd+lift*.62)*sw(-3,9,y)),yy,z])
  for side,sd in [(1,'L'),(-1,'R')]:
   shoulder=self.posj['Wing.'+sd];scow=self.ws*(.80 if self.hum else 1.); lift=self.leg
   def worldopen(x,y,z):
    return shoulder+V([side*x*scow,y*self.sx,z])
   tag='wing_spread.'+sd
   # Primary and secondary remiges under three rows of coverts.
   for fam,count in [('p',9),('s',7),('g',9),('m',8),('l',11)]:
    if self.lo: count={'p':7,'s':5,'g':6,'m':5,'l':5}[fam]
    for j in range(count):
     f=j/(count-1);offset=(.085 if sd=='L' else -.09)*math.sin(j*.91)
     if fam=='p': # outer primaries longest and narrowest
      y0=-7-8*f;y1=-37-17*f+(3 if self.hum else 0);z0=44+5*f;z1=20-1.4*f
      oc=(28+16*f,4-f*3,2);ot=(48+37*f,-32+25*f,-1+3*f)
      width=3.5+1.05*(1-f);layer=0; tint=.91+.12*f
     elif fam=='s':
      y0=4-11*f;y1=-21-18*f;z0=40+4*f;z1=26-4*f
      oc=(3+27*f,1+4*f,0);ot=(10+40*f,-28-4*f,-2+f)
      width=5.2;layer=.72;tint=1.02
     elif fam=='g':
      y0=8-13*f;y1=-11-17*f;z0=43+5*f;z1=30+2*f
      oc=(3+35*f,3+2*f,1.5);ot=(8+40*f,-15-5*f,.9)
      width=4.3;layer=1.16;tint=1.02
     elif fam=='l':
      # Lesser coverts wrap the humerus and close the gap above the secondaries.
      y0=12-17*f;y1=-2-20*f;z0=40+9*f;z1=34+7*f+1.8*math.sin(pi*f)
      oc=(1+26*f,5,1.9);ot=(3+29*f,-4-4*f,2.5)
      width=3.15;layer=1.87;tint=1.08
     else:
      y0=8-14*f;y1=-2.5-18*f;z0=44.4+4*f;z1=33+4*f
      oc=(2+32*f,3+2*f,1.6);ot=(4+33*f,-6-6*f,2.0)
      width=4.2;layer=1.48;tint=1.06
     y1+=.51*math.sin(4*j+offset); z1+=.37*math.cos(j*2.33)
     z0=(z0-18)*self.hp+18+lift;z1=(z1-18)*self.hp+18+lift
     if self.hum:z0-=5;z1-=5
     P=[];D=[];widths=[];N=6 if self.lo else 9
     for i in range(N):
      t=i/(N-1);b=math.sin(t*pi);P.append(closepos(side,(1-t)*y0+t*y1,(1-t)*z0+t*z1+1.2*b,layer+.44*b+.48*j/count-3.55*(1-sw(0,.42,t))))
      xo,yo,zo=mix(oc,ot,t);D.append(worldopen(xo,yo,zo+b*1.4))
      widths.append((.10+width*max(0,math.sin(pi*t*.98))**(.55 if fam=='p' else .40))*(.17 if t==1 else 1)*self.wd)
     def co(t,q):
      c=wing*tint*(1.04+.076*math.sin(j*3.54))
      if fam in ('g','m'):
       c=mix(c,base,.38 if self.k not in ('araripe_manakin','iiwi','mauritius_fody','hihi','golden_cheeked_warbler') else .11)
      c=mix(c,edge,max(0,(abs(q)-.50))*1.3)
      if fam=='l':
       c=mix(c,base,.66 if self.k in ('ordinary','gouldian_finch','palila','mauritius_fody','akiapolaau') else .15)
       if self.k=='hihi':c=mix(c,rgb('eab63e'),1-sw(.54,.88,f))
      if self.k=='iiwi' and fam=='s' and j<2:c=mix(c,rgb('dedbc9'),sw(.40,.82,t)*.97)
      if self.k=='hihi' and fam=='m' and f<.78:c=mix(c,rgb('d6ac3b'),.89)
      return np.clip(c,0,1)
     def wg(t):
      p=np.clip((f*.60+.12+t*.40) if fam=='p' else ((f*.46+t*.12) if fam=='s' else f*.47),0,.91)
      return {'Wing.'+sd:1-p,'Wrist.'+sd:p}
     sd1=lambda t: V([side*(-.10+.05*t),-.38,1.0]); od=unit(V([side*(-(ot[1]-oc[1])),ot[0]-oc[0],.09]))
     bar=(self.k=='golden_cheeked_warbler' and fam in ('g','m') or self.k=='ordinary' and (fam=='g' or fam=='m' and j<=int(.56*(count-1))) or self.k=='hihi' and fam=='g')
     self.blade(P,D,sd1,lambda t:od,widths,co,wg,side,tag=tag,wingbar=bar)
   # Smooth propatagium and proximal coverts close the shoulder and continuous leading edge.
   rows=[]; wingtip=38 if not self.hum else 32
   for i in range(7):
    f=i/6;row=[]
    for j in range(5):
     t=j/4;cl=closepos(side,7.3-17*f-10*t,(45+2*f-5*t)*self.hp+self.leg-(5 if self.hum else 0),.68+.38*math.sin(t*pi))
     op=worldopen(1+wingtip*f,6.3+1.0*f-9*t,1.2+2.1*math.sin(t*pi)+f)
     wgt=f*.48;c=mix(wing,base,.17 if self.k not in ('araripe_manakin','iiwi') else .03)
     row.append(self.vertex(cl,c,{'Wing.'+sd:1-wgt,'Wrist.'+sd:wgt},m={tag:op-cl}))
    rows.append(row)
   for i in range(6):
    for j in range(4):self.quad(1,rows[i][j],rows[i][j+1],rows[i+1][j+1],rows[i+1][j],inv=(side<0))
 def tail(self):
  T,W,cock=self.s['tail']
  if self.k=='hihi':cock+=14
  s=self.s;col=rgb(s['pal'][3]);edge=rgb(s['pal'][4]);base=V([0,-28*self.sx,30*self.hp+self.leg]);self.tailtip=base.copy()
  if self.hum:base[2]-=4
  if self.k=='palila':col=mix(col,edge,.32)
  if self.k=='gouldian_finch':col=rgb('3d4a4a')
  for j in range(2 if self.hum else (8 if self.lo else 12)):
   f=(j-0.5)*.75 if self.hum else -1+2*j/((8 if self.lo else 12)-1)
   ln=(T*(1-.10*abs(f)) if not self.hum else T*.32)
   if self.k=='gouldian_finch':ln+=6.2*(1-abs(f))**7
   zz=cock-16.5 if not self.hum else -4;pts=[];w=[]
   for i in range(8):
    t=i/7;off=f*(3.8+W*.92*t);p=base+V([off,-t*ln,zz*t+(1-f*f)*(1.2+1.1*t)+1.8*math.sin(t*pi)])
    pts.append(p);w.append(.07+(2.6 if self.hum else 3.05)*max(0,math.sin(pi*t*.99))**.48)
   if np.linalg.norm(pts[-1]-self.billtip)>np.linalg.norm(self.tailtip-self.billtip):self.tailtip=pts[-1]
   def fan(t,p):return {'tail_spread':V([f*(9.5 if not self.hum else 4)*t**1.5,abs(f)*3*t,abs(f)*.4*t])}
   self.blade(pts,None,lambda t:V([1,0,0]),None,w,lambda t,q:mix(col,edge,abs(q)**5*.47),lambda t:{'Tail':1-t*.8,'TailTip':t*.8},extra=fan)
  if not self.hum:
   # The overlapping inner rectrices present a continuous cambered fan when closed.
   # Model the obscured underside as well as the individual upper vanes; an edge-on
   # study must not resolve to twelve separate wires. Not used for the four-feather hummer.
   rows=[]; nr=8 if self.lo else 13; cols=9 if self.lo else 17
   for i in range(nr):
    t=i/(nr-1);row=[]
    for j in range(cols):
     a=-1.+2*j/(cols-1); terminal=T*(.984-.095*abs(a)**1.6)
     if self.k=='gouldian_finch':terminal+=5.8*(1-abs(a))**6
     width=3.5+W*.93*t**.78; off=a*width
     z=(cock-16.5)*t+(.58+.33*t)*(1-a*a)+1.7*math.sin(t*pi)-.40
     p0=base+V([off,-t*terminal,z]);w0={'Tail':1-.8*t,'TailTip':.8*t}
     # Dark body of each inner vane with a very fine lengthwise division.
     cc=mix(col,edge,.04+.13*(abs(a)**5))*(.93+.06*math.cos(j*1.1))
     row.append(self.vertex(p0,cc,w0,m={'tail_spread':V([a*9.5*t**1.5,abs(a)*3*t,abs(a)*.4*t])}))
    rows.append(row)
   for i in range(nr-1):
    for j in range(cols-1):self.quad(1,rows[i][j],rows[i][j+1],rows[i+1][j+1],rows[i+1][j],inv=True)
  if self.hum:
   for sign in (-1,1):
    P=[];R=[]
    for i in range(15):
     t=i/14
     p=base+V([sign*(2*(1-t)-20*t**1.65),-T*t,-18*t+17*math.sin(pi*t)**1.1])
     P.append(p);R.append(.52-.17*t)
    self.tube(P,R,rgb('514756'),[{'Tail':1-t*.95,'TailTip':t*.95} for t in np.linspace(0,1,len(P))],mat=1,n=5)
    pts=[P[-1]+V([-sign*(t*8),-26*t,1.0*t+4*math.sin(pi*t)]) for t in np.linspace(0,1,11)]
    self.blade(pts,None,lambda t:V([.77,-sign*.14,-.63]),None,[.15+12.25*max(0,math.sin(t*pi))**.68 for t in np.linspace(0,1,11)],lambda t,q:mix(rgb('3b384e'),rgb('5b5277'),(q+1)*.45), 'TailTip')
    self.tailtip=pts[-1]
 def feet(self):
  foot=rgb(self.s['pal'][6]);ker=mix(foot,rgb('3f3932'),.64);gr=self.grip
  # Top-of-bark pivot: cylinder center (0,0,-grip). Opposed hallux has its own track.
  for sign,sd in [(1,'L'),(-1,'R')]:
   xx=sign*self.footsep
   # Alternating contact around the top (not a sideways shift that would bury one foot).
   theta=.045*sign;footbone='Foot.'+sd; skin=V([xx,math.sin(theta)*(gr+.46),-gr+math.cos(theta)*(gr+.46)])
   ankle=V([sign*self.footsep*.91,-4.8,12.8+self.leg*.35]);hock=V([sign*self.footsep*.96,-3.3,18+self.leg*.7]);thigh=V([sign*8*self.wd,3.4,24*self.hp+self.leg]);
   self.tube([thigh,hock,ankle,skin],[2.3,1.52,1.18,.87],[mix(foot,rgb(self.s['pal'][1]),.28),foot,foot,foot],[{'Torso':1},{'Torso':.78,footbone:.22},{'Torso':.34,footbone:.66},footbone],n=7 if self.lo else 9)
   self.ell(skin,(1.4,1.16,.70),foot,footbone,2,no=8,lat=5)
   if not self.lo:
    scut=np.asarray(ankle)-skin
    for iy in (1,2,3,4):
     tt=iy/6.4;p0=skin+scut*(tt-.016);p1=skin+scut*(tt+.016);bw={'Torso':.34*tt,footbone:1-.34*tt}
     self.tube([p0,p1],[.91+.28*tt,.91+.29*tt],foot*.80,bw,n=7)

   for idx,(dx,ang,baseang) in enumerate([(-2.7,1.83,.06),(0.05,2.42,.13),(2.47,1.62,.12),(-.5,-2.05,-.03)]):
    # Three anterior toes, one opposed posterior toe. Centreline sits a toe radius off bark.
    if self.hum:dx*=.80
    pts=[];r=[];opened=[];narrow=[];wide=[]
    for i in range(8):
     t=i/7; a=theta+baseang*(1-t)+ang*sw(0,.98,t); rad=.57*(1-.43*t)
     if idx==3:rad*=1.03
     p=V([xx+sign*dx*(.27+.73*t),(gr+rad)*math.sin(a),-gr+(gr+rad)*math.cos(a)])
     pts.append(p);r.append(rad)
     opened.append(V([xx+sign*dx*(.24+1.18*t),skin[1]+(1 if ang>0 else -1)*(abs(ang)*gr*t*.90),skin[2]-.69*t+1.5*math.sin(pi*t)]))
     nr=gr*.73;wr=gr*1.27
     narrow.append(V([p[0],(nr+rad)*math.sin(a),-nr+(nr+rad)*math.cos(a)]));wide.append(V([p[0],(wr+rad)*math.sin(a),-wr+(wr+rad)*math.cos(a)]))
    toe='toes_open.'+sd;self.tube(pts,r,[foot*(.94+.055*(i%2)) for i in range(8)],footbone,n=5 if self.lo else 7,morphpaths={toe:np.array(opened),'grip_narrow':np.array(narrow),'grip_wide':np.array(wide)})
    pts2=[];n2=[];w2=[];o2=[];rr=[]
    for j in range(5):
     t=j/4;a=theta+ang+math.copysign(.48*t,ang);rc=r[-1]*(1-t)+.022*t;rr.append(rc)
     def cp(R):return V([pts[-1][0]+sign*.22*t,(R+rc)*math.sin(a),-R+(R+rc)*math.cos(a)])
     pts2.append(cp(gr));n2.append(cp(gr*.73));w2.append(cp(gr*1.27));o2.append(opened[-1]+V([sign*.2*t,math.copysign(1.65*t,ang),-.7*t*t]))
    self.tube(pts2,rr,ker,footbone,n=5,morphpaths={toe:np.array(o2),'grip_narrow':np.array(n2),'grip_wide':np.array(w2)})
    self.toe_checks.append(dict(side=sd,digit=('II','III','IV','I')[idx],outlinePositions=[p.tolist() for p in pts],padRadii=r,clawTip=pts2[-1].tolist()))

