import numpy as np, io, math, hashlib
from PIL import Image
def rgb(s): return np.array([int(s[i:i+2],16) for i in (0,2,4)],dtype=float)/255
def smooth(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def step(e,w,x):return smooth((x-e)/w+.5)
def box(a,b,w,x):return step(a,w,x)*(1-step(b,w,x))
def integ(c,d,k):return c*(1-k[...,None])+d*k[...,None]
def pigment(s,k,n=768):
 W=n;H=n//2
 v,u=np.mgrid[0:H,0:W];u=u/(W-1);v=v/(H-1)
 th=v*math.tau;d=np.cos(th);sides=np.abs(np.sin(th))
 base,vent,cap,wing,edge,bill,foot=map(rgb,s['pal'])
 # Gently broken edges preserve feather tracts and avoid hard airbrushed masks.
 a=u+.006*np.sin(th*19+u*25)+.003*np.cos(th*31-u*16)
 d1=d+.018*np.sin(u*111+th*7)
 dorsal=step(-.06,.42,d1); c=integ(np.broadcast_to(vent,(*u.shape,3)),base,dorsal)
 def paint(col,w):
  nonlocal c;c=integ(c,rgb(col) if isinstance(col,str) else col,np.clip(w,0,1))
 face=step(.655,.046,a);chest=step(.45,.05,a)*(1-step(.0,.3,d))
 line=step(.70,.045,a)*np.exp(-((d1-.14)/.15)**2)*sides
 if k=='palila':
  paint(cap,step(.60+.065*d,.05,a));paint('35382f',line*step(.80,.07,a))
 elif k=='iiwi':
  paint(cap,step(.56,.25,a)*.52);paint('ab3828',line*.3)
 elif k=='akiapolaau':
  paint(cap,step(.49+.12*d,.07,a));paint('414031',line*step(.765,.06,a));paint('aca044',step(.51,.12,a)*step(.55,.3,d)*.33)
 elif k=='black_robin':
  paint('383330',(1-dorsal)*.45);paint('222323',face*.45)
 elif k=='hihi':
  paint('d5aa3b',box(.375+.13*d,.585+.04*d,.062,a));paint('242428',step(.556+.055*d,.038,a))
  paint('dfd8c8',box(.655,.748,.04,a)*np.exp(-((d-.19)/.20)**2)*sides)
 elif k=='mauritius_fody':
  paint('bf772d',(1-step(.23,.08,a))*step(.14,.4,d))
  paint(cap,step(.51+.08*d,.06,a));paint('ab351e',chest*.27);paint('3f352b',line)
 elif k=='araripe_manakin':
  paint(cap,step(.34,.08,a)*step(.65-.16*a,.10,d));paint('f0e7d6',(1-dorsal)*.20)
 elif k=='gouldian_finch':
  paint('357d7e',(1-step(.18,.05,a))*step(.08,.3,d))
  paint('82578a',box(.39+.06*d,.616+.06*d,.044,a)*(1-step(.08,.33,d)))
  paint('20888d',box(.577+.05*d,.674+.01*d,.04,a));paint('dcad2d',box(.10,.42,.052,a)*(1-step(.14,.4,d)))
  paint('2e3032',step(.65+.015*d,.03,a))
  paint(cap,step(.711+.04*d,.032,a)*step(-.44,.10,d));paint('b65437',step(.84,.06,a)*step(.57,.25,d)*.25)
 elif k=='golden_cheeked_warbler':
  paint('27282c',chest);paint(cap,step(.62,.045,a)*step(-.59,.09,d1)*(1-step(.66,.13,d1)));paint('292a29',line)
  frac=(a*35 + d*.6)%1; streak=np.exp(-((frac-.45)/.13)**2)*box(.24,.57,.06,a)*box(-.79,-.3,.14,d)
  paint('393a38',streak*.9)
 elif k=='marvelous_spatuletail':
  paint('262d30',box(.10,.66,.07,a)*(1-step(-.89,.08,d)))
  paint('3b9b8e',step(.62,.05,a)*(1-step(.015,.17,d)))
  paint('574b8f',step(.70,.06,a)*step(.40,.15,d))
  paint('52656a',face*box(-.12,.35,.16,d1))
 elif k=='ordinary':
  paint('927556',face*.48)
  paint('d2bb97',box(.635,.94,.065,a)*np.exp(-((d1-.41)/.12)**2)*.72)
  paint('503e32',line*.78)
  paint('d7b996',box(.66,.93,.09,a)*box(-.59,-.16,.22,d)*.51)
  paint('ba8063',chest*.36)
 # Original rowed feather tract: narrow darker rims, diffuse axial shafts,
 # fascia broken by uneven lengths; second high-frequency band for barb texture.
 seed=int.from_bytes(hashlib.sha256(k.encode()).digest()[:4],'big')
 row=a*33+np.sin(2*th+a*9)*.8; ri=np.floor(row); fv=row-ri
 across=(v*58 + .5*(ri%2) + .36*np.sin(a*13+th*2))%1-.5
 arch=.24+.58*(1-(np.abs(across)*2)**1.60)
 scale=(.83+.17*np.sin(ri*7.9+np.floor(v*58)*1.9+seed%179))
 contour=np.exp(-((fv-arch)/.075)**2)*scale
 shaft=np.exp(-(across/.055)**2)*np.sin(fv*math.pi)**2
 vnoise=np.sin(a*2430+16*np.abs(across)+np.sin(th*282))*.021
 rng=np.random.default_rng(seed)
 # Feather centres catch light while the overlapping edge occludes the
 # next row. Longer streaks follow the breast and shorter ones the crown.
 grain=np.sin(185*th+9*np.sin(a*18+th*13)+np.sin(a*71+th*20))
 value=1-.24*contour+.077*shaft+.047*grain+.048*np.cos(across*6.28)+.016*np.sin(a*511+th*53)+vnoise+rng.uniform(-.019,.019,u.shape)
 c=np.clip(c*value[...,None],0,1)
 out=io.BytesIO();Image.fromarray(np.uint8(c*255+.5)).save(out,'PNG',optimize=True);return out.getvalue()

