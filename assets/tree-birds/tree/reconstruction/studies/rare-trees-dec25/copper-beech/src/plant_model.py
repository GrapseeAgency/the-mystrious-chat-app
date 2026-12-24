"""Deterministic wood graph and organ clock; metres, Z-up, no bpy dependency."""
from math import sin,cos,pi,exp,sqrt
import math,random
import numpy as np
AGE_FRAMES=(1,18,38,58,82,106,132,161,193,226,254,282)
MAX_FRAME=672
SPECS={
 'rising-sun-redbud':{
   'label':'The Rising Sun redbud', 'taxon':"Cercis canadensis 'JN2'",'H':4.65,'R':.148,'shoot':.194,
   'trunk':[(0,0,0),(.02,.005,.7),(-.025,.018,1.38),(.06,.014,2.27),(-.09,.08,3.15),(-.25,.13,3.95),(-.43,.10,4.65)],
   # Co-dominants below 30 cm and a broad, interrupted, asymmetric crown.
   'arms':[(.048,3.06,2.23,3.05),(.063,.66,1.61,3.29),(.19,5.48,1.90,2.60),(.32,2.04,1.60,2.22),
           (.45,4.30,1.37,1.75),(.56,.12,1.32,1.37),(.70,2.85,.93,1.04),(.80,5.14,.67,.63)],
   'clock':{'Dormant brown buds':291,'Rose-lavender pea flowers on bare old wood':347,
       'Apricot hearts unfold':410,'Gold and lime canopy':467,'Summer green with young orange tips':515,'Autumn ochre and dry pods':560,'Bare winter with a few retained pods':651},
   'references':['https://plantfinder.mobot.org/PlantFinderDetails.aspx?taxonid=257370',
                 'https://www.rhs.org.uk/plants/285375/cercis-canadensis-the-rising-sun-jn2/details',
                 'https://plants.ces.ncsu.edu/plants/cercis-canadensis/']},
 'copper-beech':{
   'label':'Copper beech','taxon':"Fagus sylvatica 'Purpurea' (Purple-leaved Group)",'H':21.6,'R':.481,'shoot':.226,
   'trunk':[(0,0,0),(.12,.025,3.0),(-.08,.28,6.7),(.30,.38,11.1),(.52,.20,15.1),(.41,-.30,18.4),(0.16,-.42,21.6)],
   'arms':[(.217,3.26,6.90,9.25),(.257,.24,5.83,9.85),(.298,5.24,6.55,8.90),(.364,2.16,5.82,8.1),
           (.412,4.10,5.15,8.2),(.478,.80,5.17,7.64),(.532,2.86,4.10,6.22),(.593,5.80,3.76,5.37),
           (.661,1.78,3.20,5.12),(.720,4.77,2.75,4.20),(.785,.23,2.18,3.01),(.877,2.95,1.59,2.01)],
   'clock':{'Smooth gray wood and pencil buds':290,'Purple bronze leaf burst and inconspicuous catkins':365,
       'Deep purple summer crown':470,'Opening four-valved beech mast':548,'Copper senescence':583,'Dormancy with a few lower retained leaves':651},
   'references':['https://www.rhs.org.uk/plants/7138/fagus-sylvatica-f-purpurea/details',
                 'https://plants.ces.ncsu.edu/plants/fagus-sylvatica/',
                 'https://www.woodlandtrust.org.uk/trees-woods-and-wildlife/british-trees/a-z-of-british-trees/common-beech']}}
def clamp(x):return max(0.,min(1.,float(x)))
def ease(x,a,b):
 t=clamp((x-a)/(b-a));return t*t*(3-2*t)
def vec(v):return np.array(v,dtype=float)
def unit(p,f=(0,0,1)):
 a=vec(p);n=np.linalg.norm(a);return a/n if n>1e-11 else vec(f)
def at(p,t):
 h=clamp(t)*(len(p)-1);k=min(len(p)-2,int(h));u=h-k
 # Cubic interpolation gives species-specific curved axes without rigid sticks.
 a,b,c,d=p[max(0,k-1)],p[k],p[k+1],p[min(len(p)-1,k+2)]
 return .5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u*u*u)
def direction(p,t):return unit(at(p,min(1.,t+.02))-at(p,max(0.,t-.02)))
def lerps(a,b,t):return np.asarray(a)*(1.-t)+np.asarray(b)*t
def pack(v):return [float(x) for x in v]
def directed(origin,rise,reach,theta,rng,beech,sub=0):
 u=vec((cos(theta),sin(theta),0));v=vec((-sin(theta),cos(theta),0));o=vec(origin)
 plane=reach*rng.uniform(-.15,.15)
 f0=.72 if beech else .55
 return np.asarray([o+u*(reach*(f0*t+(1-f0)*t*t))+v*(plane*sin(t*pi)*(.6+.4*t))+
    vec((0,0,rise*(.40*t+.60*t**1.75)+reach*(.12 if beech else .15)*sin(pi*t))) for t in np.linspace(0,1,8)])
def reaches(x,f):
 if x['id']=='stem':
  if f<=1:return x['tiny']
  pts=[(1,x['tiny']),(38,.085),(82,.215),(132,.421),(193,.756),(254,.969),(282,1.)]
  return float(np.interp(f,[t for t,v in pts],[v for t,v in pts]))
 if x['root']:return .17+.83*ease(f,9,235)
 if f<=x['birth']:return 0.
 return ease(f,x['birth']-1,x['full'])
def grow_tree(slug):
 s=SPECS[slug];bee=slug=='copper-beech';rng=random.Random(920112 if bee else 115638)
 a={'stem':{'id':'stem','path':np.asarray(s['trunk'],float),'host':None,'seat':0.,'birth':1,'full':281,
            'R':s['R'],'endR':.009 if bee else .0039,'level':0,'root':False,'tiny':s['shoot']/s['H']}}
 def append(k,host,t,path,b,f,r,e,l,root=False):
  a[k]={'id':k,'path':path,'host':host,'seat':t,'birth':int(b),'full':int(f),'R':r,'endR':e,'level':l,'root':root}
 for j in range(6 if bee else 4):
  th=(j+.25)*2*pi/(6 if bee else 4)+rng.uniform(-.22,.22);L=(1.32 if bee else .47)*rng.uniform(.79,1.28)
  pt=np.array([[L*t*cos(th),L*t*sin(th),(.045 if bee else .028)*sin(t*pi)-.067*t**1.7] for t in np.linspace(0,1,6)])
  append('root/%02d'%j,'stem',0.,pt,1,210,s['R']*(.46 if bee else .31)*rng.uniform(.77,1.12),.005 if bee else .003,0,True)
 primary=[]
 for j,(u,th,reach,rise) in enumerate(s['arms']):
  p=at(a['stem']['path'],u)
  birth=round(np.interp(u,[0,.09,.218,.421,.756,.969,1],[1,67,104,145,197,225,237])+rng.uniform(3,10))
  birth=min(218,birth); full=min(280,birth+(79 if bee else 86)-j*3)
  k=f'arm/{j:02d}'
  append(k,'stem',u,directed(p,rise,reach,th,rng,bee),birth,full,
     s['R']*(.62 if j<=1 and not bee else .49 if j<=3 else .29)*rng.uniform(.78,1.16),(.011 if bee else .0049),1)
  primary.append((k,th))
 for level in (2,3,4):
  incoming=primary;primary=[]
  for k,th in incoming:
   host=a[k];path=host['path'];size=float(np.linalg.norm(path[-1]-path[0]))
   if level==4 and size <(.66 if bee else .24):continue
   cnt=(6 if bee else 6) if level==2 else (4 if bee else 4) if level==3 else (3 if bee else 2)
   for j in range(cnt):
    v=(.33 if level<4 else .49)+(.62 if level<4 else .49)*(j+rng.uniform(.32,.78))/cnt
    pos=at(path,v);angle=th+(1 if j%2 else -1)*rng.uniform(.39,1.08)+(rng.uniform(-.42,.39) if j==0 else 0.)
    divergence=min(.53,max(.28,rng.uniform(.27,.52)))
    reach=max(.06,size*divergence*(1.07 if bee else .93)*(1.02-.45*v))
    rise=size*rng.uniform(.09,.32)*(1.13 if bee else .95)
    if level==4:rise*=.82
    # Smooth envelope contains terminal fans; root and first-order architecture is not rehung.
    candidate=directed(pos,rise,reach,angle,rng,bee,level)
    top=s['H']*(1.016 if bee else 1.033)
    if candidate[-1,2]>top:
     limit=max(.062,(top-pos[2])/max(.01,candidate[-1,2]-pos[2]));candidate[:,2]=pos[2]+(candidate[:,2]-pos[2])*limit
    # Only allow new formations after that exact parent ring exists.
    b=max(host['birth']+12,min(250,host['birth']+(host['full']-host['birth'])*(.35+.55*v)+rng.uniform(1,7)))
    e=min(282,max(b+15,host['full']+15+rng.uniform(-9,12)))
    rr=max(.0019 if not bee else .0032,host['R']*(1-.5*v)*rng.uniform(.44,.62))
    child=f'{k}/{j:02d}'
    append(child,k,v,candidate,b,e,rr,max(.00135,rr*.17),level)
    primary.append((child,angle))
 return s,a
def absolute_point(a,k,u,f):
 rec=a[k];cap=reaches(rec,f)
 t=min(u,cap);offset=at(rec['path'],t)-rec['path'][0]
 if rec['host'] is None:return rec['path'][0]+offset
 return absolute_point(a,rec['host'],rec['seat'],f)+offset
def radial(a,k,u,f):
 rec=a[k];r=rec['R'];e=rec['endR'];b=reaches(rec,f)
 if k=='stem':gain=.032+.968*(b**.9)
 elif rec['root']:gain=.15+.85*ease(f,1,255)
 else:gain=.03+.97*(b**.91)
 base=e+(r-e)*(1-u)**(.88 if rec['level']<=1 else 1.4)
 # Three unequal old flutes at grade are reflected in the actual tube rings.
 return max(.00024,base*gain)
def wood_geom(a):
 faces=[];meta=[];axis_ranges={};n=0
 for k,ob in a.items():
  side=16 if k=='stem' else 10 if ob['root'] or ob['level']==1 else 7 if ob['level']==2 else 5
  if k=='stem':u=np.array([0,.003,.006,.010,.015,.021,.028,.037,.048,.061,.079,.1,.126]+[float(x) for x in np.linspace(.155,1,27)])
  else:u=np.linspace(0,1,14 if ob['level']<2 else 8 if ob['level']==2 else 6)
  axis_ranges[k]=(n,side,u)
  for i,t in enumerate(u):
   for j in range(side):
    meta.append((k,float(t),j,side,ob['birth'],ob['level']))
   if i:
    lo=n+(i-1)*side;hi=lo+side
    for j in range(side):
     m=(j+1)%side;faces.append((lo+j,lo+m,hi+m,hi+j,ob['level']))
  faces.append(tuple([n+j for j in reversed(range(side))]+[ob['level']]))
  faces.append(tuple([n+(len(u)-1)*side+j for j in range(side)]+[ob['level']]))
  n+=len(u)*side
 return faces,meta,axis_ranges
def wood_at(a,ranges,f):
 result=[];current={}
 tables={}
 for ix,(k,(base,n,rings)) in enumerate(ranges.items()):
  ob=a[k];r=reaches(ob,f)
  if ob['host'] is None:root=ob['path'][0]
  else:
   h=a[ob['host']];parent=current[ob['host']]
   root=parent+at(h['path'],min(ob['seat'],reaches(h,f)))-h['path'][0]
  current[k]=root
  if n not in tables:
   th=np.arange(n)*(2*pi/n);tables[n]=(th,np.cos(th)[:,None],np.sin(th)[:,None])
  th,c,s=tables[n]
  rows={}
  for t in rings:
   v=min(t,max(.00016,r))
   if v not in rows:
    o=root+at(ob['path'],v)-ob['path'][0]
    axis=direction(ob['path'],v);basis=unit(np.cross(axis,vec((0,1,0))),(1,0,0));high=unit(np.cross(axis,basis))
    rr=radial(a,k,float(v),f)*(.0008 if r==0 and not ob['root'] else 1.)
    noise=(1+(.125 if k=='stem' and v<.06 else .046)*np.sin(3*th+.77*ix+v*3)+.021*np.sin(5*th+.41*ix))[:,None]
    rows[v]=o,rr*noise*(basis*c+high*s)
   o,m=rows[v]
   flare=1+.15*(1-t/.18)**2 if ob['level'] and t<.18 else 1.
   fade=max(.024,1-14*(t-r)) if t>r+1e-8 else 1.
   result.extend(o+m*(flare*fade))
 return np.asarray(result,dtype=np.float32)
def org(slug,s,a):
 bee=slug=='copper-beech';rng=random.Random(731171 if bee else 441211); youth=random.Random(171474 if bee else 133116); groups={}
 def add(key,k,t,theta,sz,b,e,release=999,land=.32,fall=21):
  rg=youth if key.startswith('young ') else rng
  pos=at(a[k]['path'],t);axis=direction(a[k]['path'],t);lm=unit(np.cross(axis,(0,0,1)),(1,0,0));up=unit(np.cross(axis,lm))
  axial=unit(lm*cos(theta)+up*sin(theta))
  if 'leaf' in key or 'spray' in key or key=='young heart':orient=unit(.41*axis+.86*axial+vec((0,0,.19)))
  elif 'male' in key or 'pod' in key:orient=unit(.16*axial+vec((0,0,-1)))
  else:orient=unit(axial*.83+vec((0,0,.35)))
  # Both petiole and cauliflorous attachments start on the actual current bark.
  drift=(rg.uniform(-1,1)*land+.23*land,rg.uniform(-1,1)*land,.009+rg.random()*.017)
  groups.setdefault(key,[]).append({'owner':k,'seat':float(t),'axis':pack(orient),'normal':pack(axial),'scale':float(sz),'birth':float(b),'end':float(e),
                        'drop':float(release),'fall':float(fall),'drift':drift,'flutter':rg.uniform(0,2*pi)})
 # Tiny vegetative nursery stage; old stem stays at the same root. JN2
 # is represented as a tiny own-root liner, not a true-to-type seed claim.
 for j in range(4):
  add('nursery leaf','stem',.012+j*.008,2.399963*j,.48+j*.05,1+j*3,57+j*6,42+j*6,.022,14)
 for i,(k,x) in enumerate(a.items()):
  if x['root']:continue
  lev=x['level']
  if k=='stem':
   if not bee:
    for j in range(51):
     t=.04+.79*j/51;add('flower cluster '+str(j%3),k,t,j*2.399963,rng.uniform(.78,1.04),324+rng.uniform(-5,9),394+rng.uniform(-8,2))
   for j in range(7):
    t=.041+.018*j;add('juvenile leaf',k,t,j*2.399963,.64+rng.random()*.21,41+j*7,152+j*5,122+j*6,.09,18)
   continue
  if lev>0 and x['birth']<245:
   # Before the adult calendar, progressively greater living distal areas
   # get actual deciduous leaf flushes. A young tree is not a bare wire
   # until the final flower cycle. Onset follows the *physical* axis reach.
   n=(2 if lev==1 else 3) if bee else (6 if lev<=2 else 3)
   for j in range(n):
    u=.26+.67*(j+.50)/n
    # Inverse birth easing sampled on the same integer source clock.
    earliest=next((f for f in range(x['birth']+1,284) if reaches(x,f)>=u),284)
    b=max(earliest+2, x['birth']+9)
    if b>257:continue
    if b<126:
     end=143+youth.uniform(-4,7);fall=end-youth.uniform(11,17)
     if b+12<fall:
      add('young spray' if bee else 'young heart',k,u,i*.66+j*2.399963,youth.uniform(.54,.84),b,end,fall,.32 if bee else .19,16)
    b=max(b,155+youth.uniform(-5,9))
    fall=260+youth.uniform(-10,8)+(j/n)*5
    if b+8<fall:
     add('young spray' if bee else 'young heart',k,u,i*.66+j*2.399963,youth.uniform(.66,.93),b,293+youth.uniform(-6,9),fall,.36 if bee else .23,21)
  if lev<=2 and not bee:
   for j in range((10 if lev==1 else 8)):
    t=.18+.76*(j+.45)/(10 if lev==1 else 8);add('flower cluster '+str(i%3),k,t,i*.332+j*2.399963,.69+rng.random()*.49,324+rng.uniform(-8,17),393+rng.uniform(-7,8))
  if lev==3 and not bee and i%5!=1:
   for j in range(4):
    t=.35+.58*(j+.62)/4;add('flower cluster '+str(i%3),k,t,j*2.399963+i*.42,.67+rng.random()*.40,322+rng.uniform(0,19),391+rng.uniform(-1,10))
  if lev>=3:
   # Small organ meshes are instanced; bronze beech uses alternate
   # leafy sprays rather than a round foliage shell. All visible blades have
   # their own petiole and veins. No billboard canopy at any age.
   n=(8 if bee else 8) if lev==4 else (9 if bee else 8)
   for j in range(n):
    u=.265+.715*(j+.52)/n;theta=j*2.399963+i*.337+rng.uniform(-.25,.25)
    later=(j/n)*(12 if bee else 19)+rng.uniform(-10,9)
    b=(351 if bee else 400)+later
    drop=min(619,548+rng.uniform(0,69)+(6 if bee else 0));duration=min(32,15+float(x['path'][-1,2])*(.77 if bee else 2.3))
    keep=bee and x['path'][-1,2]<s['H']*.52 and i%6==0 and j%3==1
    key=('adult spray ' if bee else 'adult leaf ')+str((i+j)%4 if bee else min(3,int(4*j/n)))
    sz=(.70+.55*rng.random())*(1.11 if bee and lev==3 else 1.)
    add(key,k,u,theta,sz,b,721 if keep else 697 if (i+j)%5==0 else drop+duration+rng.uniform(9,23),
        999 if keep else drop,s['H']*(.18 if bee else .35),duration)
   if i%2==0 and x['birth']<207:
    for h in range(2 if bee else 3):
     b=x['birth']+23+h*4;add('age-fill leaf',k,.36+.28*h,i*.72+h*2.399963,.65+rng.random()*.29,b,295-h*3,261+h*2,.37 if bee else .21,17)
   if i%3==0:
    add('dormant bud',k,.995,i*.58,.75+rng.random()*.45,269,400 if bee else 406)
    add('next-year bud',k,.995,i*.58,1.,539+rng.uniform(-5,18),711)
   if bee and i%17==2:
    add('male catkins',k,.50,i*.42,1.,349+rng.uniform(-4,13),403)
    add('paired female florets',k,.71,i*.66,1.,354+rng.uniform(-1,9),406)
    add('four-valved nut cupule',k,.71,i*.66,.88+rng.random()*.25,521+rng.uniform(-5,21),647)
   if not bee and i%21==4:
    add('flat pods',k,.71,i*.51,.87+rng.random()*.29,451+rng.uniform(-7,19),706 if i%2 else 634)
 return groups
def organ_point(a,r,f):
 k=r['owner'];u=r['seat'];reach=reaches(a[k],f);o=absolute_point(a,k,u,f)
 rr=radial(a,k,min(reach,u),f)
 return o+vec(r['normal'])*rr*.95
def proof(slug):
 s,a=grow_tree(slug);g=org(slug,s,a);faces,mt,ranges=wood_geom(a)
 assert all(x['host'] is None or x['host'] in a for x in a.values())
 err=0.
 for f in AGE_FRAMES:
  for k,x in a.items():
   if x['host'] is None:continue
   err=max(err,float(np.linalg.norm(absolute_point(a,k,0.,f)-absolute_point(a,x['host'],x['seat'],f))))
 assert err==0 and all(x['owner'] in a and x['birth']<x['end'] and x['drop']>=x['birth'] for q in g.values() for x in q)
 samples=[absolute_point(a,k,1,282) for k in a if not a[k]['root']];hi=np.max(samples,0);lo=np.min(samples,0)
 return {'taxon':s['taxon'],'axisCount':len(a),'majorBoughs':len(s['arms']),'persistentRootAndBranchSeatMaxErrorM':err,
   'heightAtFirstPoseMeters':float(absolute_point(a,'stem',1,1)[2]),'matureTerminalBoundsM':[pack(lo),pack(hi)],
   'woodVertices':len(mt),'woodPolygons':len(faces),'organStationCount':sum(map(len,g.values())),
   'groups':{k:len(v) for k,v in g.items()},'keyFrames':list(AGE_FRAMES),'seasons':s['clock'],'references':s['references']}
if __name__=='__main__':
 import sys,json
 print(json.dumps(proof(sys.argv[1]),indent=2))
