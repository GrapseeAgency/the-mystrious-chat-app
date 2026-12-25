"""C2: C1 shared-vertex collars, elongated embedded radial root plate, no bpy.
B2 axis/phenology lineage is imported from the unchanged plant_model module.
All temporal face switches are complementary on the SAME index topology.
"""
from collections import Counter, defaultdict
import math, random
import numpy as np
import plant_model as B
from apical_growth import new_leader_tissues
from season_handoff import apply_season_handoff,OPEN_ATTR
from juvenile_node_coverage import GAP_GROUP,add_juvenile_coverage
from fruit_node_continuity import connect_pods

# Extra keyed ages improve sampled tip/radius trajectories without changing the
# original 24 fps authored calendar or using a different tree at any age.
AGE_FRAMES=(1,9,18,28,38,48,58,70,82,106,132,161,193,226,254,282)
MAX_FRAME=B.MAX_FRAME;SPECS=B.SPECS
FOREVER=MAX_FRAME+2
PI=math.pi

def unit(x):
 x=np.asarray(x,dtype=float);n=np.linalg.norm(x);return x/max(n,1e-12)
def smooth(x):
 x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def sample(path,t):
 """Vectorized exact cubic B2 centreline interpolation."""
 path=np.asarray(path,dtype=float);t=np.asarray(t,dtype=float)
 q=np.clip(t,0.,1.)*(len(path)-1);k=np.minimum(len(path)-2,q.astype(int));u=(q-k)[...,None]
 a=path[np.maximum(0,k-1)];b=path[k];c=path[k+1];d=path[np.minimum(len(path)-1,k+2)]
 return .5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u*u*u)
def tangents(path,t):
 v=sample(path,np.minimum(1.,np.asarray(t)+.014))-sample(path,np.maximum(0.,np.asarray(t)-.014))
 return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def choose_ref(path):
 t=tangents(path,np.linspace(0,1,17));return np.eye(3)[int(np.argmin(np.max(np.abs(t),axis=0)))]
def bases(path,t,ref):
 axis=tangents(path,t);u=np.cross(axis,ref);u=u/np.maximum(np.linalg.norm(u,axis=-1,keepdims=True),1e-12);v=np.cross(axis,u)
 return axis,u,v

def reach(x,f):
 if x['id']=='stem':
  # Shape-preserving monotonic cubic interpolation of the same B2 height
  # anchors, rather than discontinuous piecewise-linear tip velocities.
  xx=np.array([1,38,82,132,193,254,282],float);yy=np.array([x['tiny'],.085,.215,.421,.756,.969,1.],float)
  if f<=xx[0]:return float(yy[0])
  if f>=xx[-1]:return 1.
  h=np.diff(xx);d=np.diff(yy)/h;m=np.zeros_like(yy);m[0]=d[0];m[-1]=0
  for j in range(1,len(yy)-1):
   if d[j-1]*d[j]>0:
    w1=2*h[j]+h[j-1];w2=h[j]+2*h[j-1];m[j]=(w1+w2)/(w1/d[j-1]+w2/d[j])
  k=int(np.searchsorted(xx,f)-1);s=(f-xx[k])/h[k]
  return float((2*s**3-3*s*s+1)*yy[k]+(s**3-2*s*s+s)*h[k]*m[k]+(-2*s**3+3*s*s)*yy[k+1]+(s**3-s*s)*h[k]*m[k+1])
 if x['root']:
  if x.get('c1_root_class')=='primary':return x['initial_reach']+(1-x['initial_reach'])*float(smooth((f-1)/(x['full']-1)))
  return float(smooth((f-x['birth'])/max(1,x['full']-x['birth'])))
 return B.reaches(x,f)

def ground_grade(slug,x,y):
 """Exact C1 garden grade; shared by root design and portrait witnesses."""
 bee=slug=='copper-beech';r=math.hypot(float(x),float(y));edge=1-math.exp(-max(0.,r-1.12)*.36);back=max(0.,min(1.,(y-(13 if bee else 6))/(28 if bee else 11)))
 return -.012*(1-math.exp(-r*r*2.1))+edge*(.062*math.sin(.40*x+.34*y)+.028*math.cos(x*.71-y*.56))+back*((2.8 if bee else 2.3)*math.exp(-((y-(101 if bee else 57))/(29 if bee else 20))**2)*(1.+.43*math.sin(.11*x))+(3.35 if bee else 2.68)*math.exp(-((y-(169 if bee else 108))/(49 if bee else 35))**2)*(1.+.30*math.cos(.071*x)))

def primary_root_profile(slug,x,j):
 bee=slug=='copper-beech';old=np.asarray(x['path'],float);u=unit(np.r_[old[-1,:2],0.]);v=np.array((-u[1],u[0],0.));oldlen=float(np.linalg.norm(old[-1,:2]));T=np.linspace(0.,1.,12)
 # Unequal, gently curved radial paths. Long exposed ridges fade into
 # ground rather than terminating in a hemispherical above-ground nub.
 factor=(1.48+.23*math.sin(j*1.71+.24)) if bee else (1.81+.24*math.sin(j*1.81+.36));L=max(1.68 if bee else .74,oldlen*factor)
 bend=L*(.09+.028*math.sin(j*2.3))*((-1)**j);path=u[None,:]*(L*T[:,None])+v[None,:]*(bend*np.sin(PI*T)[:,None]+.025*L*np.sin(2*PI*T+.4*j)[:,None]*T[:,None])
 radius=x['R'];end=.64+.13*(.5+.5*math.sin(j*2.1+.41));depth=(.28 if bee else .105)*(.84+.19*math.cos(j*1.6));rr=x['endR']+(radius-x['endR'])*(1.-T)**.94
 # Take the actual tapered vertical radius into account. The designed
 # top grades down continuously, and the terminal tip is truly buried.
 crest=radius*(.72-.12*math.cos(j*1.7))*(1.-smooth(T/end));ripple=radius*.045*np.sin(3*PI*T+j*.63)*np.sin(PI*T)
 target_top=crest+ripple-depth*smooth((T-end*.70)/(1.-end*.70));ground=np.array([ground_grade(slug,q[0],q[1]) for q in path]);center=ground+target_top-rr*.80
 path[:,2]=center*smooth(T/.11);path[0]=0.;x['c2_surface_end']=end;x['c2_length_m']=L
 return path

class Graph(dict):pass

def grow_tree(slug):
 s,old=B.grow_tree(slug);a=Graph({k:dict(x,path=np.asarray(x['path'],float).copy()) for k,x in old.items()});a.baseline=old;bee=slug=='copper-beech';rng=random.Random(93106 if bee else 38771)
 # All aerial axis IDs, host seats and emergence dates are preserved.
 # Distal redbud twigs receive small alternating lateral internode bends;
 # beech retains its steadier fan sprays. Never thicken ordinary leaf donors.
 for i,(k,x) in enumerate(list(a.items())):
  x['c1_species']=slug
  if x['root']:
   x['R']*=1.10 if bee else .99
   x['path']=primary_root_profile(slug,x,i);x['initial_reach']=.025 if bee else .043;x['c1_root_class']='primary';x['full']=246 if bee else 230
  elif x['level']>=3:
   q=np.asarray(x['path'],float).copy();L=float(np.linalg.norm(q[-1]-q[0]));u=unit(np.cross(q[-1]-q[0],(0,0,1)))
   if np.linalg.norm(u)>.9:
    tt=np.linspace(0,1,len(q));amp=L*(.017 if bee else .029)
    shift=amp*np.sin(np.pi*tt)*np.sin((5 if bee else 7)*np.pi*tt+.71*i)
    q+=shift[:,None]*u;x['path']=q
 # Below-grade woody network anchors actual structural roots, with shallow
 # surface-root architecture for Fagus and somewhat deeper Cercis sinkers.
 primary=[(k,x) for k,x in a.items() if x.get('c1_root_class')=='primary']
 for j,(host,x) in enumerate(primary):
  for n,u in enumerate((.28,.52,.80) if bee else (.29,.61)):
   p=sample(x['path'],u);axis=unit(tangents(x['path'],u));az=math.atan2(axis[1],axis[0])+(-1 if (j+n)%2 else 1)*rng.uniform(.46,1.24)
   L=(1.03 if bee else .47)*rng.uniform(.63,1.33)*(1.03-.44*u);deep=(.24 if bee else .135)*rng.uniform(.74,1.42)*(1+.55*u)
   T=np.linspace(0,1,10);vx=L*T*np.cos(az)+.11*L*np.sin(PI*T)*np.sin(az);vy=L*T*np.sin(az)-.11*L*np.sin(PI*T)*np.cos(az);q=p+np.stack((vx,vy,np.zeros_like(T)),axis=1)
   goal=ground_grade(slug,q[-1,0],q[-1,1])-deep;q[:,2]=p[2]+(goal-p[2])*T**1.48+.024*(1.8 if bee else .65)*np.sin(PI*T)*(1.-u)
   birth=next(f for f in range(1,283) if reach(x,f)>=u)+4
   key=f'c1-buried-root/{j:02d}/{n:02d}'
   a[key]={'id':key,'path':q,'host':host,'seat':u,'birth':birth,'full':min(282,birth+48+n*8),'R':x['R']*rng.uniform(.24,.36)*(1-.38*u),'endR':.0015 if bee else .0007,'level':1,'root':True,'c1_root_class':'lateral','c1_species':slug}
   # A small genuine buried feeder from alternate side slopes; no floating
   # ornaments. This root can never replace an original aerial axis.
   if n==0:
    fr=a[key];u2=.59;top=sample(fr['path'],u2);head=az+(-1 if j%2 else 1)*.89;T2=np.linspace(0,1,7);lf=L*.68;fx=lf*T2*np.cos(head);fy=lf*T2*np.sin(head);q2=top+np.stack((fx,fy,-deep*.62*T2**.9),axis=1)
    b2=next(f for f in range(fr['birth'],283) if reach(fr,f)>=u2)+3;k2=f'c2-buried-feeder/{j:02d}'
    a[k2]={'id':k2,'path':q2,'host':key,'seat':u2,'birth':min(277,b2),'full':min(282,b2+25),'R':fr['R']*.33,'endR':.00055 if bee else .00025,'level':2,'root':True,'c1_root_class':'feeder','c1_species':slug}
 # Discrete deeper anchor, not a stylized aboveground root ball. It is
 # separated analytically from grade and belongs to the same permanent stem.
 T=np.linspace(0,1,7);depth=.66 if bee else .91
 q=np.stack((.12*T*np.sin(PI*T),-.09*T,-depth*T),axis=1)
 a['c1-buried-sinker']={'id':'c1-buried-sinker','path':q,'host':'stem','seat':0.,'birth':1,'full':254,'R':s['R']*.23,'endR':.001,'level':0,'root':True,'c1_root_class':'sinker','c1_species':slug}
 return s,a

class AgeState(dict):
 def __init__(self):super().__init__();self.reach={};self.base={}

def radius_from(st,a,k,u):
 x=a[k];r=max(st.reach[k],1e-7);t=np.clip(np.asarray(u)/r,0,1);base=st.base[k]
 tip=min(base*.23,max(.00014,x['endR']*(.12+.88*min(1.,r))))
 power=.78 if k=='stem' else .94 if x['root'] else 1.12 if x['level']<=2 else 1.36
 return tip+(base-tip)*np.power(1.-t,power)

def roots_at(a,f,sample_cache=None):
 st=AgeState()
 for k,x in a.items():
  r=st.reach[k]=reach(x,f);host=x['host']
  if host is None:
   st[k]=x['path'][0];b0=x['tiny'];g=max(0.,min(1.,(r-b0)/(1.-b0)));seed=.009 if x['c1_species']=='copper-beech' else .023
   st.base[k]=x['R']*(seed+(1-seed)*g**1.06)
  else:
   h=a[host];v=min(x['seat'],st.reach[host])
   if sample_cache is not None and (v==x['seat'] or v==0.):
    z=(host,float(v));q=sample_cache.get(z)
    if q is None:q=sample(h['path'],v);sample_cache[z]=q
   else:q=sample(h['path'],v)
   st[k]=st[host]+q-h['path'][0]
   parent=float(radius_from(st,a,host,v));g=(max(0.,r))**(.89 if x['root'] else .77)
   target=x['R']*(.014+.986*g)
   st.base[k]=max(.00014,min(target,parent*(.80 if x['root'] else .70 if x['level']==1 else .60)))
 return st

def absolute_point(a,k,u,f):
 x=a[k];r=reach(x,f);offset=sample(x['path'],min(u,r))-x['path'][0]
 if x['host'] is None:return x['path'][0]+offset
 return absolute_point(a,x['host'],x['seat'],f)+offset

def org(slug,s,a):
 # Generate the exact original organ roster/clock on original B2 graph,
 # then re-normalize only the radial seat orientation on altered fine twigs.
 groups=B.org(slug,s,a.baseline);by=defaultdict(list)
 for name,rows in groups.items():
  for row in rows:
   if a[row['owner']]['level']>=3:by[row['owner']].append(row)
 for k,rows in by.items():
  v=np.array([q['seat'] for q in rows]);axis=tangents(a[k]['path'],v);normal=np.array([q['normal'] for q in rows]);direction=np.array([q['axis'] for q in rows]);radial=normal-axis*np.sum(normal*axis,axis=1)[:,None];radial/=np.maximum(np.linalg.norm(radial,axis=1,keepdims=True),1e-12)
  direction+=radial-normal;direction/=np.maximum(np.linalg.norm(direction,axis=1,keepdims=True),1e-12)
  for i,row in enumerate(rows):row['normal']=radial[i].tolist();row['axis']=direction[i].tolist()
 if slug=='rising-sun-redbud':correct_early_redbud_tissue_birth(a,groups)
 groups.update(new_leader_tissues(slug,a,groups,wood_frames(a),reach,tangents,sample))
 apply_season_handoff(slug,a,groups,phenology_spans)
 connect_pods(slug,a,groups,phenology_spans,roots_at,organ_point_cached)
 add_juvenile_coverage(slug,a,groups,reach,tangents,sample,birth_switch,rad,organ_point,ground_grade)
 return groups

def correct_early_redbud_tissue_birth(a,groups):
 # A terminal bud follows a genuine live apex, but cannot expand
 # before owning wood exists. Fixed leaf stations wait for their
 # actual authored node. No organ dimensions, directions, drop/end
 # dates, mature-season markers or other station fields change.
 original_camera_births={}
 for name in ('dormant bud','nursery leaf','juvenile leaf','age-fill leaf'):
  for index,row in enumerate(groups.get(name,())):
   original=float(row['birth']);x=a[row['owner']];start=float(max(original,birth_switch(x)))
   if name!='dormant bud' and reach(x,start)+1e-10<row['seat']:
    first=next(f for f in range(max(1,math.ceil(start)),283) if reach(x,f)+1e-10>=row['seat'])
    start=max(start,float(first))
   if start>=row['end'] or start>row['drop']:raise ValueError('seated activation no longer fits original tissue lifetime')
   # Preserve the previous portrait's conservative fit witnesses;
   # these are guide points only, not actual visible living organs.
   if start!=original:original_camera_births[(name,index)]=original
   row['birth']=start
 a.original_camera_births=original_camera_births
 return groups

def phenology_spans(name,row):
 # Actual old cohort dates remain unchanged. Lengthened, varying expansion
 # and senescence soften the former single-size onset and 15-frame shrink.
 ph=(row['flutter']%(2*PI))/(2*PI)
 if name==GAP_GROUP:return (8.+4.*ph,8.+5.*ph)
 if OPEN_ATTR in row:return (float(row[OPEN_ATTR]),15.+9.*ph)
 if name=='leader active shoot apex':return (8.,14.)
 if name=='leader juvenile leaf':return (7.+4.*ph,8.+4.*ph)
 if name.startswith('falling leaf ') or name=='young detached leaf':return (.6,10.+6*ph)
 if name.startswith('flower cluster'):return (12.+8*ph,12.+10*ph)
 if name in ('male catkins','paired female florets'):return (11.+6*ph,11.+7*ph)
 if 'bud' in name:return (8.+7*ph,14.+8*ph)
 if name.startswith('nursery'):return (9.+7*ph,16.+8*ph)
 if 'leaf' in name or 'spray' in name or name=='young heart':return (16.+10*ph,14.+10*ph)
 return (13.+8*ph,15.+9*ph)

def settled_release_anchor(poses,frames,drop):
 """Exact linear interpolation of the saved point shape-key deck."""
 i=int(np.searchsorted(frames,float(drop),side='right')-1);i=max(0,min(len(frames)-1,i))
 if i==len(frames)-1:return np.asarray(poses[i],np.float32).astype(float)
 q=max(0.,min(1.,(drop-frames[i])/(frames[i+1]-frames[i])))
 return np.asarray(poses[i],np.float32).astype(float)*(1.-q)+np.asarray(poses[i+1],np.float32).astype(float)*q

def settled_leaf_ground(slug,release,row,yaw):
 """Deterministic low resting petiole and grade-aligned dry lamina."""
 x,y,_=release;dx,dy,old_lift=row['drift'];lx=float(x+dx);ly=float(y+dy)
 # 3–5mm, not the old 9–26mm unsupported elevation; along-leaf
 # curvature stays native but flattened after contact.
 q=max(0.,min(1.,(old_lift-.009)/.017));lift=.003+.002*q
 grade=ground_grade(slug,lx,ly)
 eps=.045;c=math.cos(yaw);s=math.sin(yaw)
 gx=(ground_grade(slug,lx+eps*c,ly+eps*s)-ground_grade(slug,lx-eps*c,ly-eps*s))/(2*eps)
 gy=(ground_grade(slug,lx-eps*s,ly+eps*c)-ground_grade(slug,lx+eps*s,ly-eps*c))/(2*eps)
 return (dx,dy,grade+lift),(math.atan(gy),-math.atan(gx),yaw)

def organ_point_cached(a,st,row,f):
 k=row['owner'];v=min(row['seat'],st.reach[k]);p=st[k]+sample(a[k]['path'],v)-a[k]['path'][0]
 return p+np.asarray(row['normal'])*float(radius_from(st,a,k,v))*.97

def organ_point(a,row,f):
 # Camera/anatomy queries use same exact state but avoid recomputing full
 # graph for each organ: only its ancestors are required.
 keys=[];k=row['owner']
 while k is not None:keys.append(k);k=a[k]['host']
 subset={k:a[k] for k in reversed(keys)};return organ_point_cached(subset,roots_at(subset,f),row,f)

def rad(a,k,u,f):
 keys=[];x=k
 while x is not None:keys.append(x);x=a[x]['host']
 sub={x:a[x] for x in reversed(keys)};return float(radius_from(roots_at(sub,f),sub,k,u))

class Layout(dict):
 def __init__(self):super().__init__();self.sockets={};self.face_start=[];self.face_end=[];self.refs={};self.skipped=[];self.graft_candidates=[];self.axis_birth={};self.axis_ring={};self.vertex_count=0

def rings_for(k,x):
 if k=='stem':return np.unique(np.concatenate(([0,.0008,.0017,.003,.0045,.006,.008,.011,.015,.020,.027,.036,.047,.060,.078,.100,.126],np.linspace(.135,1.,57),np.linspace(.011,.132,20))))
 if x['root']:return np.linspace(0,1,34 if x['c1_root_class']=='primary' else 14 if x['c1_root_class']=='lateral' else 9)
 return np.linspace(0,1,29 if x['level']==1 else 15 if x['level']==2 else 7 if x['level']==3 else 5)
def sides_for(k,x):
 return (64 if x['c1_species']=='copper-beech' else 60) if k=='stem' else ((24 if x['c1_root_class']=='primary' else 14 if x['c1_root_class']=='lateral' else 10) if x['root'] else 22 if x['level']==1 else 12 if x['level']==2 else 6)
def eligible(a,k,x):
 if k=='stem' or x.get('c1_root_class')=='sinker':return False
 # True welded junctions on the entire exposed root plate, scaffold and
 # secondary wood. Distal axes remain physically overlapped, tapered, small.
 return x['root'] or x['level']<=2 or (x['level']==3 and x['R']> (.027 if x['c1_species']=='copper-beech' else .009))
def birth_switch(x):
 return 1 if x['birth']==1 else x['birth']+1

def wood_geom(a):
 L=Layout();meta=[];n=0
 for k,x in a.items():
  t=rings_for(k,x);side=sides_for(k,x);L[k]=(n,side,t);L.refs[k]=choose_ref(x['path']);L.axis_birth[k]=birth_switch(x)
  for u in t:
   for j in range(side):meta.append((k,float(u),j,side,x['birth'],x['level']))
  n+=len(t)*side
 # Non-overlapping host holes, at actual emergence direction. A one-cell
 # border around a hole is not reserved globally; instead prohibit shared
 # perimeter vertices, so adjoining grafts cannot create a nonmanifold fan.
 occupied=defaultdict(set);used_vertices=defaultdict(set);patches={}
 for k,x in a.items():
  if not eligible(a,k,x):continue
  host=x['host'];parent=a[host];base,q,t=L[host];u=float(x['seat']);root=x.get('c1_root_class')
  L.graft_candidates.append(k)
  if root=='primary':u=.0017 if x['c1_species']=='copper-beech' else .003
  d=unit(tangents(x['path'],0.0));axis,lat,up=bases(parent['path'],u,L.refs[host]);o=d-axis*np.dot(d,axis)
  if np.linalg.norm(o)<.12:
   L.skipped.append((k,'near axial diverging leader'));continue
  angle=math.atan2(float(np.dot(o,up)),float(np.dot(o,lat)))%(2*PI)
  jc=int(round(angle*q/(2*PI)))%q;childR=x['R'];parentR=max(.0003,parent['R']*(1-u)**.9);ratio=min(.83,childR/parentR)
  wide=max(2,min(7,int(math.ceil((2*math.asin(ratio)+.18)*q/(2*PI)))))
  # Use chord speed at actual seat for sensible axial collar height.
  speed=float(np.linalg.norm(sample(parent['path'],min(1,u+.02))-sample(parent['path'],max(0,u-.02))))/max(.02,min(1,u+.02)-max(0,u-.02))
  half=np.clip((childR*(1.25 if not x['root'] else .95))/max(.05,speed),.0015,.075)
  if root=='primary':lo0,hi0=0,min(4,len(t)-1)
  else:
   lo0=max(0,min(len(t)-2,int(np.searchsorted(t,u-half,side='right')-1)))
   hi0=max(lo0+1,min(len(t)-1,int(np.searchsorted(t,u+half,side='left'))))
   if hi0-lo0>4:
    mid=max(0,min(len(t)-2,int(np.searchsorted(t,u)-1)));lo0=max(0,mid-1);hi0=min(len(t)-1,lo0+4)
  picked=None
  for aw in range(wide,0,-1):
   for ah in range(hi0-lo0,0,-1):
    # Keep source seat central; fallback to smaller rectangular socket.
    mid=(lo0+hi0-1)//2;lo=max(lo0,min(hi0-ah,mid-ah//2));hi=lo+ah
    for shift in (0,-1,1):
     j0=(jc-aw//2+shift)%q
     cells={(z,(j0+j)%q) for z in range(lo,hi) for j in range(aw)}
     boundary=[base+lo*q+(j0+j)%q for j in range(aw+1)]
     boundary += [base+z*q+(j0+aw)%q for z in range(lo+1,hi+1)]
     boundary += [base+hi*q+(j0+j)%q for j in range(aw-1,-1,-1)]
     boundary += [base+z*q+j0 for z in range(hi-1,lo,-1)]
     if len(boundary)!=len(set(boundary)) or cells&occupied[host] or set(boundary)&used_vertices[host]:continue
     picked=(cells,boundary,lo,hi,j0,aw,angle);break
    if picked:break
   if picked:break
  if not picked:
   L.skipped.append((k,'adjacent scaffold collar reservation'));continue
  cells,boundary,lo,hi,j0,aw,angle=picked;occupied[host]|=cells;used_vertices[host]|=set(boundary)
  sw=max(L.axis_birth[k],L.axis_birth[host]);L.sockets[k]={'host':host,'boundary':boundary,'switch':sw,'seat':u,'angle':angle,'axialCells':hi-lo,'angularCells':aw}
  for cell in cells:patches[(host,*cell)]=sw
 # Two extra cambial transition rings round each real saddle. Their lower
 # and upper edge rosters are still shared, without an independent collar.
 for k,sock in L.sockets.items():
  count=len(sock['boundary']);sock['transitionRings']=[list(range(n,n+count)),list(range(n+count,n+2*count))]
  for j in range(2):
   for q in range(count):meta.append((k,0.,q,count,a[k]['birth'],a[k]['level']))
  n+=2*count
 L.vertex_count=n
 faces=[]
 def face(ids,lev,start,end=FOREVER):
  assert len(ids)>=3 and len(set(ids))==len(ids) and start<end
  faces.append(tuple(ids)+(lev,));L.face_start.append(start);L.face_end.append(end)
 for k,x in a.items():
  st=L.axis_birth[k];base,side,t=L[k];lev=x['level']
  for i in range(len(t)-1):
   lo=base+i*side;hi=lo+side
   for j in range(side):
    nxt=(j+1)%side;end=patches.get((k,i,j),FOREVER)
    # A root collar existing from the first frame has no pre-emergent cover.
    if end>st:face((lo+j,lo+nxt,hi+nxt,hi+j),lev,st,end)
  if k not in L.sockets:face(tuple(base+j for j in reversed(range(side))),lev,st)
  face(tuple(base+(len(t)-1)*side+j for j in range(side)),lev,st)
  if k in L.sockets:
   s=L.sockets[k];b=s['boundary'];m=len(b);c=[base+j for j in range(side)];i=j=0
   for ring in s['transitionRings']:
    for j0 in range(m):face((b[j0],b[(j0+1)%m],ring[(j0+1)%m],ring[j0]),lev,s['switch'])
    b=ring
   # Topological zipper mates unlike ring counts without T-junctions or
   # doubled vertices. Its lower edges replace precisely the host patch.
   while i<m or j<side:
    x0=(i+1)*side if i<m else 10**6;y0=(j+1)*m if j<side else 10**6
    if x0==y0:ids=(b[i%m],b[(i+1)%m],c[(j+1)%side],c[j%side]);i+=1;j+=1
    elif x0<y0:ids=(b[i%m],b[(i+1)%m],c[j%side]);i+=1
    else:ids=(b[i%m],c[(j+1)%side],c[j%side]);j+=1
    face(ids,lev,s['switch'])
 assert len(meta)==n and len(faces)==len(L.face_start)==len(L.face_end)
 return faces,meta,L

def mapped(t,r):
 r=max(r,.00018);c=.89*r
 # Retain established seats exactly for the emerged portion; compress all
 # future ring landmarks towards the current tip continuously, never pile
 # dozens of coincident rings on a collapsed endpoint.
 return np.where(t<=c,t,c+(r-c)*(t-c)/(1-c))

def wood_at(a,L,f,state=None,kinematic_cache=None):
 st=roots_at(a,f) if state is None else state;out=np.empty((L.vertex_count,3),np.float32);theta={}
 primary=[x for x in a.values() if x.get('c1_root_class')=='primary'];stem=a['stem'];R=stem['R'];bee=stem['c1_species']=='copper-beech'
 for ix,(k,x) in enumerate(a.items()):
  base,n,t=L[k];r=max(st.reach[k],.00018);P=x['path'];cache_key=(k,float(r))
  # Dormant and fully reached tubes repeat identical ring samples and
  # tangent bases across many poses. Store exactly the same arrays;
  # the same arithmetic, current anatomical radius/anchor never cached.
  reusable=kinematic_cache is not None and r in (.00018,1.)
  saved=kinematic_cache.get(cache_key) if reusable else None
  if saved is None:
   v=mapped(t,r);sampled=sample(P,v);axis,lat,up=bases(P,v,L.refs[k])
   if reusable:
    for val in (v,sampled,axis,lat,up):val.flags.writeable=False
    kinematic_cache[cache_key]=(v,sampled,axis,lat,up)
  else:v,sampled,axis,lat,up=saved
  q=st[k]+sampled-P[0];rr=radius_from(st,a,k,v)
  phase=0.
  if k in L.sockets:
   s=L.sockets[k];boundary=out[s['boundary']].astype(float);center=boundary.mean(axis=0);host=s['host'];h=a[host];uv=min(s['seat'],st.reach[host]);hc=st[host]+sample(h['path'],uv)-h['path'][0]
   ht,hu,hv=bases(h['path'],uv,L.refs[host]);outdir=hu*math.cos(s['angle'])+hv*math.sin(s['angle']);d=axis[0]
   # Smooth convex root/branch shoulder. Fill sagitta of the socket chord
   # instead of inserting a discrete separate collar torus.
   hr=float(radius_from(st,a,host,uv));sag=max(0.,min(.55*hr,hr-float(np.dot(center-hc,outdir))))
   # The C2 actual root portrait showed excessive rounded primary
   # collar shoulders. Only aerial scaffold/secondary attachment is
   # revised: start closer to the actual host surface and taper into
   # the existing shaft, without moving its endpoints or root tissue.
   gentle=not bee and not x['root'] and x['level']<=2
   anchor=center+outdir*(sag+(-.015 if gentle else .08)*rr[0])+d*((.115 if gentle else .34)*rr[0]);delta=anchor-q[0]
   dist=np.linalg.norm(q-q[0],axis=1);fade=np.exp(-dist/max(.001,hr*1.90,rr[0]*2.4));q=q+delta[None,:]*fade[:,None]
   bv=boundary[0]-anchor;phase=math.atan2(float(np.dot(bv,up[0])),float(np.dot(bv,lat[0])))
  if n not in theta:theta[n]=np.arange(n)*2*PI/n
  th=theta[n][None,:]+phase
  bark_amp=.026 if bee else .053
  noise=1+bark_amp*np.sin(3*th+ix*.712+v[:,None]*3.14)+.018*np.sin(5*th+ix*.193-v[:,None]*6.1)+.012*np.sin(2*th+v[:,None]*10.2+ix*.21)
  if k=='stem' or x.get('c1_root_class')=='primary' or x['level']==1 and not x['root']:
   # Localized bark-scale relief: Redbud older bark is subtly ridged and
   # scaly; beech keeps smooth gray surface with only fine patina. It is
   # continuous geometry, not high-frequency silhouette spikes or torus rings.
   distance=np.linalg.norm(q-q[0],axis=1);maturity=min(1.,max(0.,(f-38)/190.));amplitude=(.008 if bee else .022)*maturity
   local=np.exp(-distance/max(.07,(3.6 if k=='stem' else 4.3)*st.base[k])) if k!='stem' else .58+.42*np.exp(-distance/max(.06,st.base[k]*6.))
   a0=9 if n<28 else 17;a1=5 if n<28 else 23
   ridge=np.sin(a0*th+distance[:,None]*(14. if bee else 29.)+ix*.43+.65*np.sin(distance[:,None]*8.3))+ .38*np.sin(a1*th-distance[:,None]*(11. if bee else 18.7)+ix*.91)
   noise+=amplitude*local[:,None]*ridge
  if k=='stem':
   # The real root azimuth and actual cambial age drive several unequal
   # basal ribs. No circular torus or generic spherical bulge.
   z=np.maximum(0.,q[:,2]-q[0,2]);gain=min(1.,st.base[k]/R);height=max(.015,st.base[k]*(1.7 if bee else 1.35));fade=np.exp(-(z/height)**1.05)
   lobes=np.zeros(n)
   for j,p in enumerate(primary):
    d=unit(tangents(p['path'],0.0));phi=math.atan2(float(np.dot(d,up[0])),float(np.dot(d,lat[0])))
    lobes+=(.28+.11*math.sin(j*2.11+.5))*np.exp(5.*(np.cos(theta[n]-phi)-1))
   noise+=fade[:,None]*(.105+.64*gain*lobes[None,:])
  elif x['root']:
   # Asymmetric flattened root shoulder; gravity and burial make the
   # horizontal spread subtly elliptical instead of round dowels.
   vertical=lat[:,2,None]*np.cos(th)+up[:,2,None]*np.sin(th);noise*=1.-.21*(vertical**2)
  else:
   # Low asymmetric branch bark and gentle taper, no artificial annular cuff.
   # A long mechanically swollen lip is not normal cambium.
   # Restrict reduction to the proximal, larger Cercis wood. The
   # shaft and ordinary tip/foliage scales remain exactly the same.
   gentle=not bee and x['level']<=2
   bump=.034 if gentle else .12
   noise+=bump*np.exp(-np.linalg.norm(q-q[0],axis=1)/max(.001,rr[0]*(1.18 if gentle else 1.65)))[:,None]*(1+.22*np.cos(th+ix*.37))
  offs=rr[:,None,None]*noise[:,:,None]*(lat[:,None,:]*np.cos(th)[:,:,None]+up[:,None,:]*np.sin(th)[:,:,None]);verts=q[:,None,:]+offs
  out[base:base+n*len(t)]=verts.reshape(-1,3)
  if k in L.sockets:
   # Subdivide the true hole-to-shaft saddle with a curved cubic bridge.
   # Endpoint tangents follow host bark and the new shoot rather than the
   # hard direct cone of an independent cylindrical collar.
   count=len(boundary);u=np.arange(count)*n/count;ii=np.floor(u).astype(int);aa=(u-ii)[:,None];first=verts[0]
   end=first[ii]*(1-aa)+first[(ii+1)%n]*aa
   delta=end-boundary;norm=boundary-hc;norm-=ht[None,:]*np.sum(norm*ht,axis=1)[:,None];norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-12)
   tangent=delta-norm*np.sum(delta*norm,axis=1)[:,None]
   gentle=not bee and not x['root'] and x['level']<=2
   control0=boundary+(.29 if gentle else .37)*tangent+(.008 if gentle else .025)*rr[0]*norm
   travel=np.linalg.norm(delta,axis=1)[:,None];control1=end-d[None,:]*(.31*travel)
   for z,indices in zip((1./3,2./3),s['transitionRings']):
    w=1-z;out[indices]=w**3*boundary+3*w*w*z*control0+3*w*z*z*control1+z**3*end
 return out

def root_plate_view(slug,a,L,xyz):
 rootR=a['stem']['R'];pieces=[];root_metrics=[]
 for k,x in a.items():
  if not x['root']:continue
  base,n,t=L[k];tube=xyz[base:base+n*len(t)].reshape(len(t),n,3).astype(float)
  surfaced=np.array([max(float(q[2])-ground_grade(slug,q[0],q[1]) for q in ring) for ring in tube]);xy=tube.mean(axis=1)[:,:2];arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
  visible=(surfaced>=.001)&(np.linalg.norm(xy,axis=1)>=rootR*.75)
  if visible.any():
   for ring,flag in zip(tube,visible):
    if flag:pieces.extend(q for q in ring if q[2]>=ground_grade(slug,q[0],q[1])-.003)
  root_metrics.append({'axis':k,'class':x['c1_root_class'],'planarLengthM':float(arc[-1]),'maxVisibleRadialDistanceM':float(np.max(np.linalg.norm(xy[visible],axis=1))) if visible.any() else 0.,'visibleLengthOutsideCollarM':float(arc[visible][-1]-arc[visible][0]) if visible.sum()>1 else 0.,'terminalTopRelativeGradeM':float(surfaced[-1])})
 base,n,t=L['stem'];stem=xyz[base:base+n*len(t)];pieces.extend(q for q in stem if -.005<=q[2]<=rootR*3.0)
 pts=np.asarray(pieces,float);assert len(pts)>10
 # Lower oblique natural viewer, enough horizontal breathing room to see
 # several radial roots and the base at once, rather than wall-to-wall bark.
 aim=np.array((0.,0.,rootR*.64));dir=unit(np.array((.59,-.84,.68)));lens=39.;W=24.*9./16.;H=24.;rad=max(float(np.max(np.linalg.norm(pts[:,:2],axis=1))),rootR*1.75);distance=2.4*rad*lens/W
 for step in range(14):
  eye=aim+dir*distance;forward=unit(aim-eye);right=unit(np.cross(forward,(0.,0.,1.)));up=np.cross(right,forward);q=pts-eye;z=q@forward;assert np.min(z)>0.;xx=.5+(q@right)*lens/(W*z);yy=.5+(q@up)*lens/(H*z);bounds=[float(xx.min()),float(xx.max()),float(yy.min()),float(yy.max())]
  if bounds[0]>.08 and bounds[1]<.92 and bounds[2]>.09 and bounds[3]<.92:break
  distance*=1.08
 else:raise RuntimeError('root plate portrait failed')
 return {'aim':aim.tolist(),'eye':eye.tolist(),'lensMM':lens,'rootPlateVisibleNDC':bounds,'cameraDistanceM':float(distance),'actualVisibleRootAndBaseWitnessVertices':len(pts),'rootMetrics':root_metrics}

SEATED_GROWTH_EXTRA_FRAMES=(125,143,183,205,216,225,233,240,248,263,270,275)
def wood_frames(a):
 scaffold=sorted((x for k,x in a.items() if not x['root'] and x['level']==1),key=lambda x:(x['birth'],-x['R']))[:8]
 old=tuple(sorted(set(AGE_FRAMES)|{birth_switch(x) for x in scaffold}))
 if a['stem']['c1_species']=='rising-sun-redbud':
  # Two missed primary switches (205/225) plus ten highest-impact
  # event dates from the exact source-reach overshoot proxy, paired
  # against actual modeled old stored-deck ring witnesses. Same
  # graph/geometry, no extra branches, no moved source anchors.
  if old!=(1,9,18,28,37,38,48,58,70,82,90,106,119,132,135,152,161,173,192,193,226,254,282):raise ValueError('unexpected prior exact Redbud pose roster')
  live={birth_switch(x) for x in a.values() if not x['root'] and x['id']!='stem'}
  if not set(SEATED_GROWTH_EXTRA_FRAMES)<=live:raise ValueError('new key must correspond to real source wood emergence')
  return tuple(sorted(set(old)|set(SEATED_GROWTH_EXTRA_FRAMES)))
 return old

def proof(slug,ready=None):
 if ready is None:s,a=grow_tree(slug);g=org(slug,s,a);faces,meta,L=wood_geom(a)
 else:s,a,g,faces,meta,L=ready
 base=B.SPECS[slug];root_ids=[k for k,x in a.items() if x['root']];mature=roots_at(a,282);err=0.
 for k,x in a.items():
  if x['host'] is not None:
   h=x['host'];err=max(err,float(np.linalg.norm(mature[k]-(mature[h]+sample(a[h]['path'],min(x['seat'],mature.reach[h]))-a[h]['path'][0]))))
 assert err<1e-10 and all(row['owner'] in a and row['birth']<row['end'] for rows in g.values() for row in rows)
 samples=np.array([absolute_point(a,k,1,282) for k in a if not a[k]['root']]);lo=samples.min(0);hi=samples.max(0)
 return {'taxon':s['taxon'],'axisCount':len(a),'majorBoughs':len(s['arms']),'persistentRootAndBranchSeatMaxErrorM':err,'cambialSharedVertexGraftCount':len(L.sockets),'graftCandidateCount':len(L.graft_candidates),'graftFallbackCount':len(L.skipped),'graftsByLevel':dict(Counter(str(a[k]['level']) for k in L.sockets if not a[k]['root'])),'graftedPrimaryRoots':sum(a[k].get('c1_root_class')=='primary' for k in L.sockets),'graftedBuriedLaterals':sum(a[k].get('c1_root_class')=='lateral' for k in L.sockets),'rootAxisCount':len(root_ids),'heightAtFirstPoseMeters':float(absolute_point(a,'stem',1,1)[2]),'matureTerminalBoundsM':[lo.tolist(),hi.tolist()],'woodVertices':len(meta),'woodPolygons':len(faces),'organStationCount':sum(map(len,g.values())),'groups':{k:len(v) for k,v in g.items()},'keyFrames':list(AGE_FRAMES),'woodKeyFrames':list(wood_frames(a)),'twoCurvedCollarRings':True,'seasons':s['clock'],'references':s['references'],'sourceOnly':True,'distalOverlapStillPresent':True}
