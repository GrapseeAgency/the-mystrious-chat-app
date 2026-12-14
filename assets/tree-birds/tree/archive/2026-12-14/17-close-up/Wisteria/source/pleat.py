"""Petal articulation in the same flower frames. Basis, bud, turn and
wilt change independently. Every published banner hand-off remains exact.
Script is run by kasaneiro.py at authoring time, not needed for playback."""
import numpy as np
from math import sin,cos,pi
from random import Random

# Five transverse sections measured in fractions of a floret's own
# standard half-span. Coordinates: towards the observer, outwards, up.
# The inner edge of the wing curls round the keeled pair like a spoon.
WING=np.array([
 [[-.015,.035,-.033],[-.014,.047,-.019],[-.014,.056,-.006],[-.015,.059,.008],[-.016,.058,.019]],
 [[.164,.018,-.185],[.185,.069,-.118],[.186,.099,-.058],[.164,.11,-.002],[.11,.108,.026]],
 [[.401,.029,-.539],[.487,.164,-.382],[.505,.235,-.249],[.47,.278,-.126],[.383,.271,-.050]],
 [[.699,.021,-.679],[.824,.108,-.558],[.878,.245,-.405],[.818,.347,-.272],[.72,.398,-.221]],
 [[.819,.087,-.682],[.964,.184,-.633],[1.054,.289,-.521],[.982,.353,-.416],[.84,.39,-.365]]
])
# The two keel plies actually meet along the ventral seam. Their rounded
# shoulders taper beneath the wings, never a separate rigid triangular tooth.
KEEL=np.array([
 [[-.014,0,-.04],[-.014,.008,-.034],[-.014,.015,-.025],[-.014,.019,-.016],[-.014,.019,-.007]],
 [[.15,0,-.229],[.16,.039,-.206],[.17,.057,-.166],[.175,.044,-.11],[.175,.01,-.078]],
 [[.343,0,-.532],[.374,.071,-.489],[.424,.109,-.404],[.448,.058,-.321],[.443,.014,-.254]],
 [[.602,0,-.648],[.643,.07,-.615],[.69,.094,-.541],[.704,.055,-.442],[.684,.015,-.369]],
 [[.784,0,-.551],[.814,.044,-.538],[.813,.045,-.481],[.79,.019,-.426],[.753,.004,-.405]]
])
def norm(x):return x/max(1e-10,np.linalg.norm(x))
def reference(x):
 d=norm(x[8:12].mean(0)*[1.,1.,0.]);y=x[30]-x[28]
 y=norm(y-(d@y)*d);z=np.cross(d,y)
 L=np.linalg.norm(x[46]-x[42])*.525
 assert L>.008 and z[2]>.9
 return L,np.stack([d,y,z])
def net(a,k):return a[27+k*25:52+k*25].reshape(5,5,3)
def seat(a,opened):
 # The apex ring previously overlapped both wings, with all five sepals
 # pointing through them. Recurve the small teeth outwards at the cup.
 # Base and central ring midpoints do not move; the older stalk lands there.
 ring=a[17:22];base=ring.mean(0);radius=ring-base
 ring[:,0]=base[0]+(.184+.05*opened)*radius[:,0]
 ring[:,1:]=base[1:]+(.88+.051*opened)*radius[:,1:]
 brim=a[22:27];r=brim-brim.mean(0)
 theta=.206+np.arange(5)*2.*pi/5.
 brim[:,1:]=np.array([0.,-.002])+(.168+.012*opened)*np.c_[np.cos(theta),np.sin(theta)]+.109*r[:,1:]
 brim[:,0]=.002+.001*opened+.006*r[:,2]+.002*r[:,1]
 tip=a[152:157];stem=(brim+np.roll(brim,-1,axis=0))*.5
 # Tuck lower sepals behind the corolla and back over the cup.
 P=stem[:,1:];P=P/np.maximum(1.e-6,np.linalg.norm(P,axis=1)[:,None])
 tip[:,1:]=stem[:,1:]+P*np.array([.055,.062,.094,.093,.081])[:,None]
 tip[:,1]-=np.array([.005,.002,-.018,.009,.019])
 tip[:,0]=stem[:,0]+-.032+(.17+.83*opened)*np.array([.011,.009,.024,.017,.023])
def mark_banner(x,step,asym,crimp):
 p=net(x,0);K=np.linspace(0,1,5)[:,None];u=np.linspace(-1,1,5)[None,:]
 # A median crease rises to a high point. Lateral lobes roll back and
 # become thinner at the rim. Don't touch either heel or older cast panels.
 r=np.array([0.,-.046,.117,-.045,0.])[None,:]
 p[:,:,0]+=step*(np.sin(.71*pi*K)*r-.105*K**1.45*u*u+
   .057*K**2*(1.-abs(u))*crimp+.061*asym*K*u)
 p[:,:,2]+=step*(K**2.8*np.array([-.126,-.061,.295,-.091,-.13])[None,:]+
   .034*asym*u*K-.046*K*u**2)
 p[:,:,1]+=step*.048*np.sin(K*pi)*u
 p[1,:,2]+=step*np.array([.015,-.041,-.071,-.022,.036])
def fold(name,stages,locked):
 b,m,v,f=stages
 L,B=reference(v)
 q=[(a-a[29])@B.T/L for a in stages]
 r=Random('Kasaneiro: '+name)
 age=r.uniform(.81,1.18);asym=r.uniform(-1.,1.);dip=r.uniform(.84,1.133)
 flare=r.uniform(.875,1.12);shiver=r.uniform(-1.,1.)
 # The same foot of each of the five petals travels with cap 22:27.
 # The previous independent wing time mixed the moving *stem* as well.
 # Now only rotation and unfolding lag, never attachment.
 for j,w in enumerate((0.,.49,1.,1.)):seat(q[j],w)
 if not locked:
  mark_banner(q[1],.37,asym,shiver)
  mark_banner(q[2],1.,asym,shiver)
  mark_banner(q[3],1.,asym,shiver)
  # A higher crown needs a proportionally longer arc. Preserve
  # Fuji's nearly constant halfway reach despite the deeper fold.
  path=net(q[1],0);dist=.5*(np.linalg.norm(q[0][49])+np.linalg.norm(q[2][49]))
  offset=norm(path[4,2])*dist-path[4,2]
  path+=(np.linspace(0.,1.,5)[:,None,None]**1.76)*(1.-.14*np.linspace(-1.,1.,5)[None,:,None]**2)*offset
  p=net(q[3],0)
  p[3:,:,0]+=np.array([[.025],[.094]])*np.array([-1,1,.4,-1,1])*shiver
  p[4,:,2]-=np.array([.138,.058,.079,.046,.172])*age
 for side in (-1.,1.):
  wing=1 if side<0 else 2;keel=wing+2
  K=np.linspace(0,1,5)[:,None];u=np.linspace(-1,1,5)[None,:]
  p=net(q[2],wing);p[:]=WING
  p[:,:,1]*=side
  p[:,:,1]*=1.+K*(flare-1.+.103*asym*side)
  p[:,:,0]+=K**1.24*(.042*shiver+.029*asym*side)+.021*np.sin(pi*K)*u
  p[:,:,2]*=1.+K*(dip-1.+.092*side*asym)
  p[4,2,2]-=.031*(1.+side*shiver)
  p[3,4,1]+=side*.024*shiver
  p[2,4,0]+=.041*asym
  a=net(q[2],keel);a[:]=KEEL
  a[:,:,0]+=K**1.24*.036*shiver
  a[:,:,1]*=side
  a[:,:,2]*=1.+K*(dip-1.)
  for k in (wing,keel):
   v0=net(q[2],k);b0=net(q[0],k);m0=net(q[1],k);f0=net(q[3],k)
   b0[0]=v0[0];b0[0,:,0]-=.006
   b0[1,:,0]=b0[1,:,0]*.64+.036
   b0[1,:,1]*=.78
   b0[1,:,2]*=.89
   # A slightly delayed angle on one side; a longer delay for
   # the keel enclosed beneath. The opposed edges stay in contact.
   w=.381+.064*side*asym if k==wing else .294
   m0[:]=(1.-w)*b0+w*v0
   m0[:,:,0]+=np.sin(K*pi)*(.062 if k==wing else .024)
   m0[:,:,2]-=np.sin(K*pi)*(.059 if k==wing else .048)
   m0[:,:,1]+=np.sin(K*pi)*side*(.022 if k==wing else .019*(u+1))
   f0[:]=v0
   if k==wing:
    fall=(.297+.058*side*asym)*age*K**1.76
    f0[:,:,2]-=fall*(1.+.211*u)
    f0[:,:,0]-=.21*age*K**2.3*(1.-.22*u)
    f0[:,:,1]+=side*K**2.25*(.055+(.166-.057*age)*u-.114*u*u)
    f0[4,0,1]+=side*.091
    f0[4,4,0]+=.069*shiver
   else:
    f0[:,:,2]-=.184*age*K**1.65
    f0[:,:,0]-=.108*age*K**2.5
    f0[:,:,1]*=1.+.211*age*K
 # Petal claws emerge in layers. In the bud the standard wraps
 # the two wings. In the open flower the wings flank the keel.
 for j,a in enumerate(q):
  p=net(a,0)
  if not locked or j<2:
   p[0,:,0]=[-.002,-.001,0.,-.001,-.002]
   p[0,:,2]=[-.004,-.003,0.,-.003,-.004]
   p[1,:,0]=np.maximum(p[1,:,0],np.array([.124,.184,.196,.182,.119]))
  for wing,keel,side in [(1,3,-1.),(2,4,1.)]:
   p=net(a,wing);g=net(a,keel)
   for x in [p,g]:
    x[1:,:,0]=np.maximum(x[1:,:,0],.118)
    x[0,:,0]=[-.011,-.011,-.010,-.008,-.007]
   p[0,:,2]=[-.067,-.059,-.053,-.044,-.038]
   g[0,:,2]=[-.061,-.057,-.052,-.043,-.033]
   g[:,:,1]*=.60
   g[:,:,1]=side*np.minimum(.065,np.maximum(0.,side*g[:,:,1]))
   p[:,:,1]=side*np.maximum(.081,np.abs(p[:,:,1]))
   p[0,:,1]=side*np.array([.052,.064,.071,.077,.079])
   p[1,:,1]=side*np.maximum(np.abs(p[1,:,1]),[.067,.081,.092,.101,.111])
   if j==3:
    p[:,0,1]=side*np.array([.052,.067,.086,.093,.134])
   if j<2:
    if j==0:
     p[1,:,-1]-=.082
     p[1,:,0]*=.91
     p[1:-1,:,1]*=.805
     p[1:-1,:,2]-=.031
     p[1:-1,:,-1]*=.961
     p[4,:,2]*=.921
    p[4,:,1]=side*(np.array([.044,.046,.047,.047,.045])*(1.-j*.48)+.53*j*np.abs(p[4,:,1]))
    g[4,:,1]=side*np.array([0.,.009,.012,.009,.004])
   # Tuck the distal edge of each wing in front of the keel. The
   # narrow insertion remains behind it. Folding the two blades
   # together without this turn would push them into the keel.
   amount=(0.,.277,1.,.752)[j]
   p[1:,0,1]*=1.-amount*np.array([.017,.081,.754,.924])
   p[1:,1,1]*=1.-amount*np.array([.0,.03,.151,.28])
   p[1:,:,0]+=amount*np.outer([.017,.141,.18,.132],[1.,.71,.144,0.,0.])
   p[1:,:,2]-=amount*np.outer([.012,.054,.069,.052],[1.,.48,.13,0.,0.])
   g[1:,:,0]*=1.-amount*np.array([.096,.17,.19,.2])[:,None]
   g[1:,:,2]+=amount*np.outer([.01,.026,.045,.062],[1.,1.,.81,.62,.58])
   g[1:,:,1]*=1.+amount*np.array([0.,.01,.14,.419])[:,None]
 # Close the lower edge all the way to the lip, even at mid turn.
 for a in q:
  l=net(a,3);r=net(a,4)
  line=.5*(l[:,0]+r[:,0])
  l[:,0]=line;r[:,0]=line
 for k,(old,p) in enumerate(zip(stages,q)):
  a=(p@B)*L+old[29]
  old[17:27]=a[17:27]
  old[52:]=a[52:]
  if k<2 or not locked:old[27:52]=a[27:52]
 return stages

