"""Deterministic wood graph and organ clock; metres, Z-up, no bpy dependency."""
from math import sin,cos,pi,exp,sqrt
import math,random
import numpy as np
AGE_FRAMES=(1,18,38,58,82,106,132,161,193,226,254,282)
MAX_FRAME=672
SPECS={
 'rising-sun-redbud':{
   'label':'The Rising Sun redbud', 'taxon':"Cercis canadensis 'JN2'",'H':4.65,'R':.148,'shoot':.194,
   'trunk':[(0,0,0),(.025,.005,.63),(-.10,.035,1.29),(-.13,.094,2.10),(-.39,.20,2.99),(-.30,.34,3.79),(-.62,.39,4.65)],
   # Broad, low unequal co-dominant limbs. The dominant forks spread
   # horizontally before rising to the broken umbrella of real Cercis.
   'arms':[(.038,3.01,2.52,2.23),(.055,.54,2.34,2.62),(.14,5.68,2.22,2.18),
           (.236,1.94,2.21,1.96),(.347,4.27,1.96,1.72),(.437,.29,1.91,1.62),
           (.556,2.79,1.47,1.54),(.663,5.05,1.23,1.09),(.765,1.01,1.02,.78),
           (.856,3.90,.71,.49)],
   'clock':{'Dormant brown buds':291,'Rose-lavender pea flowers on bare old wood':347,
       'Apricot hearts unfold':410,'Gold and lime canopy':467,'Summer green with young orange tips':515,'Autumn ochre and dry pods':560,'Bare winter with a few retained pods':651},
   'references':['https://plantfinder.mobot.org/PlantFinderDetails.aspx?taxonid=257370',
                 'https://www.rhs.org.uk/plants/285375/cercis-canadensis-the-rising-sun-jn2/details',
                 'https://plants.ces.ncsu.edu/plants/cercis-canadensis/']},
 'copper-beech':{
   'label':'Copper beech','taxon':"Fagus sylvatica 'Purpurea' (Purple-leaved Group)",'H':21.6,'R':.481,'shoot':.226,
   'trunk':[(0,0,0),(.12,.025,3.0),(-.08,.28,6.7),(.30,.38,11.1),(.52,.20,15.1),(.41,-.30,18.4),(0.16,-.42,21.6)],
   # Old horizontal scaffold with ascending crown lobes and low shade
   # branches. A vigorous leader remains, but not a narrow pole tree.
   'arms':[(.170,3.19,7.85,5.42),(.204,.11,7.21,4.66),(.246,5.05,8.35,5.87),
           (.292,1.95,7.12,5.95),(.351,4.07,7.69,5.57),(.392,.86,7.16,5.38),
           (.454,2.57,6.37,5.57),(.508,5.81,5.88,4.95),(.570,1.42,5.55,4.17),
           (.628,4.65,5.05,3.95),(.686,.39,4.14,3.51),(.742,2.92,3.57,3.17),
           (.799,5.27,2.79,2.41),(.856,1.87,2.15,1.63),(.918,4.02,1.33,.77)],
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
 bow=reach*rng.uniform(-.25,.25);sn=reach*rng.uniform(-.11,.11)
 # Primary limbs develop an outward shoulder; lateral fans carry shallow
 # wave, dip and recovery rather than rigid sticks rising in parallel.
 f0=.91 if beech else .82
 hump=(.18 if beech else .15) if sub<=1 else .085
 return np.asarray([o+u*(reach*(f0*t+(1-f0)*t*t))+v*(bow*sin(t*pi)+sn*sin(t*2*pi))+
    vec((0,0,rise*(.44*t+.56*t**1.45)+reach*hump*sin(pi*t)-reach*(.035 if sub>1 else .018)*sin(2*pi*t))) for t in np.linspace(0,1,8)])
def reaches(x,f):
 if x['id']=='stem':
  if f<=1:return x['tiny']
  pts=[(1,x['tiny']),(38,.085),(82,.215),(132,.421),(193,.756),(254,.969),(282,1.)]
  return float(np.interp(f,[t for t,v in pts],[v for t,v in pts]))
 if x['root']:return .17+.83*ease(f,9,235)
 if f<=x['birth']:return 0.
 return ease(f,x['birth']-1,x['full'])
def grow_tree(slug):
 s=dict(SPECS[slug]);bee=slug=='copper-beech'
 if not bee:
  factor=.89
  s['H']*=factor;s['trunk']=[tuple(factor*v for v in q) for q in s['trunk']]
  s['arms']=[(u,th,factor*r,factor*h) for u,th,r,h in s['arms']]
 rng=random.Random(920112 if bee else 115638)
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
  available=next((f for f in range(1,282) if reaches(a['stem'],f)>=u),281)
  birth=min(262,max(available+2,round(np.interp(u,[0,.09,.218,.421,.756,.969,1],[1,67,104,145,197,225,237])+rng.uniform(3,10))))
  full=min(282,max(birth+15,birth+(73 if bee else 79)-j*3))
  k=f'arm/{j:02d}'
  append(k,'stem',u,directed(p,rise,reach,th,rng,bee),birth,full,
     s['R']*(.62 if j<=1 and not bee else .49 if j<=3 else .31 if j<8 else .24)*rng.uniform(.78,1.16),(.011 if bee else .0049),1)
  primary.append((k,th))
 for level in (2,3,4,5):
  incoming=primary;primary=[]
  for ii,(k,th) in enumerate(incoming):
   host=a[k];path=host['path'];size=float(np.linalg.norm(path[-1]-path[0]))
   # Real differentiated finer shoot network. Only the most vigorous suitable
   # fourth-order axes produce fifth-order terminal wood; dense where useful.
   if level==4 and size<(.52 if bee else .19):continue
   if level==5 and (size<(.28 if bee else .115) or (ii%7==0 if bee else ii%5==0)):continue
   cnt=({2:8,3:5,4:3,5:(2 if ii%3==0 else 1)} if bee else {2:7,3:5,4:3,5:(2 if ii%2==0 else 1)})[level]
   for j in range(cnt):
    v=(.16 if level==2 else .22 if level==3 else .34)+(.81 if level==2 else .75 if level==3 else .63)*(j+rng.uniform(.28,.78))/cnt
    pos=at(path,v)
    angle=th+(1 if j%2 else -1)*rng.uniform(.51,1.46)+(rng.uniform(-.55,.45) if j==0 else 0.)
    # The outer crown is a loose mosaic of many overlapping fan tiers.
    divergence=rng.uniform(.30,.64 if level==2 else .55)
    reach=max(.10 if bee else .055,size*divergence*(1.1 if bee else 1.01)*(1.16-.45*v))
    rise=size*rng.uniform(-.14,.29 if level<4 else .23)
    if level==2:rise+=size*rng.uniform(.065,.18)
    if level>=4:rise*=.74
    top=s['H']*(1.018 if bee else 1.028)
    candidate=directed(pos,rise,reach,angle,rng,bee,level)
    if max(candidate[:,2])>top:
     excursion=max(candidate[:,2])-pos[2];limit=max(.035,(top-pos[2])/max(.01,excursion))
     candidate[:,2]=pos[2]+(candidate[:,2]-pos[2])*limit
    available=next((f for f in range(host['birth']+1,283) if reaches(host,f)>=v),283)
    # The seat is physically available at the next sampled growth instant;
    # very late unattainable terminal children are omitted rather than popped.
    b=max(host['birth']+6,available+int(rng.uniform(1,5)))
    if b>=278:continue
    e=min(282,max(b+6,host['full']+int(rng.uniform(6,21))))
    rr=max(.00115 if not bee else .0021,host['R']*(1-.52*v)*rng.uniform(.42,.63))
    child=f'{k}/{j:02d}'
    append(child,k,v,candidate,b,e,rr,max(.00068 if not bee else .0011,rr*.19),level)
    primary.append((child,angle))
 if bee:
  # Actual B1 midsummer scout showed separated horizontal leafy tufts.
  # Preserve ALL existing wood, and append short real side shoots from
  # existing prior-year branches into measured under-covered interior cells.
  # This does not spread/scale the old crown, trunk, or root ball.
  from collections import Counter
  art=random.Random(238611)
  old=list(a.items());cell=.84
  coordinates=np.concatenate([x['path'] for k,x in old if not x['root']])
  low=coordinates.min(0);high=coordinates.max(0)
  def box(point):return tuple(int(math.floor(float(x)/cell)) for x in point)
  counts=Counter()
  # A weighted proxy for known original alternate adult shoot seats; this
  # is an authoring distribution field, not a new opaque canopy mesh.
  for k,x in old:
   if x['root'] or x['level']<2:continue
   L=float(np.linalg.norm(x['path'][-1]-x['path'][0]))
   n=min({2:7,3:9,4:8,5:6}[x['level']],max(3,round(L/.125)))
   for j in range(n):
    counts[box(at(x['path'],.14+.84*(j+.55)/n))]+=1
  crown_samples=coordinates[coordinates[:,2]>4.2]
  # Height-dependent existing radial limit: all new interior endpoints
  # stay inside this old sampled crown extent, not a new outer shell.
  bands={}
  for q in crown_samples:
   b=int(math.floor(q[2]/1.5));bands[b]=max(bands.get(b,0.),math.hypot(q[0],q[1]))
  def inside(p):
   if not (4.65<=p[2]<=high[2]-.11):return False
   if any(p[j]<low[j]+.15 or p[j]>high[j]-.15 for j in (0,1)):return False
   b=int(math.floor(p[2]/1.5));radius=max(bands.get(b-1,0.),bands.get(b,0.),bands.get(b+1,0.))
   return math.hypot(p[0],p[1])<=radius-.12
  def density(p):
   c=box(p);n=counts[c]
   side=sum(counts[tuple(c[j]+(off if j==axis else 0) for j in range(3))] for axis in range(3) for off in (-1,1))
   return n+.28*side
  tasks=[]
  for i,(k,x) in enumerate(old):
   lev=x['level']
   if x['root'] or not 1<=lev<=4 or x['birth']>=256:continue
   if lev==4 and i%5 not in (0,2):continue
   L=float(np.linalg.norm(x['path'][-1]-x['path'][0]))
   if L<(.43 if lev<4 else .18):continue
   count={1:5,2:4,3:2,4:1}[lev]
   for j in range(count):
    u=.19+.66*(j+art.uniform(.25,.78))/count
    tasks.append((k,u,L,j,i))
  art.shuffle(tasks)
  added=0
  for host,u,L,j,i in tasks:
   if added>=1370:break
   x=a[host];lev=x['level'];where=at(x['path'],u)
   if not inside(where):continue
   axis=direction(x['path'],u);az=math.atan2(axis[1],axis[0])
   available=next((f for f in range(x['birth']+1,283) if reaches(x,f)>=u),283)
   birth=max(x['birth']+7,available+int(art.uniform(2,7)))
   if birth>=270:continue
   # Late wood remains genuinely shorter/finer; shoot-length bounds follow
   # the available old branch size and never mimic a huge false leaf.
   hi={1:1.96,2:1.34,3:.88,4:.49}[lev]
   reach=min(hi,max(.24,L*art.uniform(.30,.59)))
   candidates=[]
   for j0 in range(9):
    turn=(1 if j0%2 else -1)*art.uniform(.65,2.38)
    theta=az+turn
    r0=reach*art.uniform(.72,1.0)
    # Stagger true lateral side branches up and down between existing
    # bands. Branches still meet their real host at the exact base ring.
    rise=r0*art.uniform(-.55,.78)
    branch=directed(where,rise,r0,theta,art,True,min(5,lev+1))
    if not all(inside(p) for p in branch[1:]):continue
    samples=[at(branch,t) for t in (.28,.52,.76,.95)]
    # Favor gaps rather than piling more lamina on already dense ends.
    score=sum(1./(1.+density(p)/4.) for p in samples)
    score+=.16/(1.+density(samples[-1]))
    candidates.append((score,branch,theta))
   if not candidates:continue
   score,branch,theta=max(candidates,key=lambda q:q[0])
   # Retain real naturally open passages and avoid excessive center mass.
   if score<.75:continue
   l=min(5,lev+1)
   rr=max(.0022,radial(a,host,u,282)*art.uniform(.22,.38))
   endr=max(.0009,rr*.23)
   key=f'interior-b2/{i:04d}/{j:02d}'
   full=min(282,max(birth+8,x['full']+int(art.uniform(6,17))))
   append(key,host,u,branch,birth,full,rr,endr,l)
   a[key]['crown_overlap_b2']=True
   length=float(np.linalg.norm(branch[-1]-branch[0]));n=min(8,max(3,round(length/.13)))
   for v in range(n):
    counts[box(at(branch,.14+.84*(v+.55)/n))]+=1
   added+=1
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
  side=18 if k=='stem' else 10 if ob['root'] or ob['level']==1 else 8 if ob['level']==2 else 5
  if k=='stem':u=np.array([0,.003,.006,.010,.015,.021,.028,.037,.048,.061,.079,.1,.126]+[float(x) for x in np.linspace(.155,1,27)])
  else:u=np.linspace(0,1,18 if ob['level']<2 else 9 if ob['level']==2 else 7 if ob['level']<=3 else 5)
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
 bee=slug=='copper-beech';rng=random.Random(731171 if bee else 441211); youth=random.Random(171474 if bee else 133116); groups={};axis_basis_cache={}
 def add(key,k,t,theta,sz,b,e,release=999,land=.32,fall=21):
  rg=youth if key.startswith('young ') else rng
  # Exact direction and basis for an identical permanent owner/seat
  # are independent of cohort, color, phase and every RNG draw.
  cache_key=(k,float(t));basis=axis_basis_cache.get(cache_key)
  if basis is None:
   axis=direction(a[k]['path'],t);lm=unit(np.cross(axis,(0,0,1)),(1,0,0));up=unit(np.cross(axis,lm));basis=(axis,lm,up);axis_basis_cache[cache_key]=basis
  axis,lm,up=basis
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
      sz=youth.uniform(.54,.84);theta=i*.66+j*2.399963
      add('young spray' if bee else 'young heart',k,u,theta,sz,b,fall+3 if bee else end,999 if bee else fall,.32 if bee else .19,16)
      if bee and (i+j)%3==0:add('young detached leaf',k,u,theta,sz,fall-3,end,fall,.32,16)
    b=max(b,155+youth.uniform(-5,9))
    fall=260+youth.uniform(-10,8)+(j/n)*5
    if b+8<fall:
     sz=youth.uniform(.66,.93);theta=i*.66+j*2.399963;end=293+youth.uniform(-6,9)
     add('young spray' if bee else 'young heart',k,u,theta,sz,b,fall+3 if bee else end,999 if bee else fall,.36 if bee else .23,21)
     if bee and (i+j)%3==0:add('young detached leaf',k,u,theta,sz,fall-3,end,fall,.36,21)
  if bee and x.get('crown_overlap_b2'):
   length=float(np.linalg.norm(x['path'][-1]-x['path'][0]))
   n=min(8,max(4,round(length/.11)))
   for j in range(n):
    u=.15+.82*(j+.55)/n;theta=i*.557+j*2.399963+rng.uniform(-.18,.18)
    group=(i+j)%4;birth=349+(j/n)*14+rng.uniform(-9,12)
    # Overlap shoots keep real single-season deciduous tissue (same
    # prototype blade size as B1), not a painted permanent shell.
    fall=min(619,548+rng.uniform(0,69));duration=min(32,16+float(x['path'][-1,2])*.77)
    keep=x['path'][-1,2]<s['H']*.52 and i%13==0 and j%4==1
    sz=rng.uniform(.82,1.16)
    add('adult spray '+str(group),k,u,theta,sz,birth,721 if keep else fall+rng.uniform(0,7),999)
    if not keep and (i+j)%3==0:
     release=fall+rng.uniform(-2,4)
     add('falling leaf '+str(group),k,u,theta,sz,release-2,697 if (i+j)%7==0 else release+duration+rng.uniform(8,24),
       release,s['H']*.22,duration)
   add('dormant bud',k,.995,i*.62,rng.uniform(.79,1.1),272,400)
   add('next-year bud',k,.995,i*.62,1.,539+rng.uniform(-5,18),711)
   continue
  if not bee and lev<=4 and (lev<=2 or lev==3 and i%5!=1 or lev==4 and i%3==1):
   length=float(np.linalg.norm(x['path'][-1]-x['path'][0]))
   # Spring redbud flower fascicles are on actual prior-year/older wood:
   # close untreated nodes along trunk and curved secondary twig scaffolding.
   count=min(26 if lev<=1 else 14 if lev==2 else 7 if lev==3 else 3,max(2,round(length/(.115 if lev<3 else .09))))
   for j in range(count):
    t=.12+.85*(j+.48)/count
    add('flower cluster '+str((i+j)%3),k,t,i*.31+j*2.399963,rng.uniform(.77,1.16),321+rng.uniform(-6,20),394+rng.uniform(-7,9))
  if lev>=2:
   length=float(np.linalg.norm(x['path'][-1]-x['path'][0]))
   # Thousands of ordinary-size actual alternate leaves on a much denser
   # secondary/terminal support graph, not scaled-up false leaf discs.
   if bee:
    n=min({2:7,3:9,4:8,5:6}[lev],max(3,round(length/.125)))
   else:
    n=min({2:10,3:12,4:9,5:7}[lev],max(3,round(length/.065)))
   for j in range(n):
    u=.14+.84*(j+.55)/n;theta=j*2.399963+i*.337+rng.uniform(-.26,.26)
    later=(j/n)*(12 if bee else 19)+rng.uniform(-10,9)
    b=(351 if bee else 400)+later
    drop=min(619,548+rng.uniform(0,69)+(6 if bee else 0));duration=min(32,15+float(x['path'][-1,2])*(.77 if bee else 2.3))
    keep=bee and x['path'][-1,2]<s['H']*.52 and i%10==0 and j%4==1
    group=(i+j)%4 if bee else min(3,int(4*j/n))
    key=('adult spray ' if bee else 'adult leaf ')+str(group)
    sz=(.77+.46*rng.random())*(1.04 if bee and lev==3 else 1.)
    if bee:
     # Sprays stay on woody supports and thin through autumn; the separate
     # single blades below are detached, not fictional falling twigs.
     add(key,k,u,theta,sz,b,721 if keep else drop+rng.uniform(0,7),999)
     if not keep and (i+j)%3==0:
      release=drop+float(rng.uniform(-2,4))
      add('falling leaf '+str(group),k,u,theta,sz,release-2,697 if (i+j)%7==0 else release+duration+rng.uniform(8,24),
          release,s['H']*.22,duration)
    else:
     add(key,k,u,theta,sz,b,697 if (i+j)%5==0 else drop+duration+rng.uniform(9,23),
        drop,s['H']*.35,duration)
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
def roots_at(a,f):
 roots={}
 for k,x in a.items():
  if x['host'] is None:roots[k]=x['path'][0]
  else:
   h=a[x['host']];roots[k]=roots[x['host']]+at(h['path'],min(x['seat'],reaches(h,f)))-h['path'][0]
 return roots
def organ_point_cached(a,roots,r,f):
 k=r['owner'];u=r['seat'];reach=reaches(a[k],f)
 o=roots[k]+at(a[k]['path'],min(u,reach))-a[k]['path'][0]
 rr=radial(a,k,min(reach,u),f)
 return o+vec(r['normal'])*rr*.95
def proof(slug,ready=None):
 if ready is None:
  s,a=grow_tree(slug);g=org(slug,s,a);faces,mt,ranges=wood_geom(a)
 else:s,a,g,faces,mt,ranges=ready
 assert all(x['host'] is None or x['host'] in a for x in a.values())
 err=0.
 for f in AGE_FRAMES:
  positions=roots_at(a,f)
  for k,x in a.items():
   if x['host'] is None:continue
   h=a[x['host']];seat=positions[x['host']]+at(h['path'],min(x['seat'],reaches(h,f)))-h['path'][0]
   err=max(err,float(np.linalg.norm(positions[k]-seat)))
   if f in (1,132,282) and not x['root'] and x['birth']<=f:
    err=max(err,float(np.linalg.norm(positions[k]-absolute_point(a,k,0.,f))))
 assert err<1e-12 and all(x['owner'] in a and x['birth']<x['end'] and x['drop']>=x['birth'] for q in g.values() for x in q)
 samples=[absolute_point(a,k,1,282) for k in a if not a[k]['root']];hi=np.max(samples,0);lo=np.min(samples,0)
 return {'taxon':s['taxon'],'axisCount':len(a),'majorBoughs':len(s['arms']),'persistentRootAndBranchSeatMaxErrorM':err,'crownDensitySourceOnlyRevisionB':True,
   'heightAtFirstPoseMeters':float(absolute_point(a,'stem',1,1)[2]),'matureTerminalBoundsM':[pack(lo),pack(hi)],
   'woodVertices':len(mt),'woodPolygons':len(faces),'organStationCount':sum(map(len,g.values())),
   'groups':{k:len(v) for k,v in g.items()},'keyFrames':list(AGE_FRAMES),'seasons':s['clock'],'references':s['references']}
if __name__=='__main__':
 import sys,json
 print(json.dumps(proof(sys.argv[1]),indent=2))
