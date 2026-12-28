from pathlib import Path
p=Path(__file__).with_name('derive_d6_r568_actual_interstitial_juvenile_needle_candidates.py');exec(compile(p.read_text(),str(p),'exec'))
from continuity_wood import integrated_support
h=hashlib.sha256(json.dumps(accepted,sort_keys=True,separators=(',',':')).encode()).hexdigest();assert h=='5468256b97e432c0434175aecbee565a9820d7858c628a8eb444b479f3c89d17'
# Robust exact segment-edge distance handles degenerate microscopic stem edges.
def segdist(a,b,c,d):
 u=b-a;v=d-c;w=a-c;A=u@u;B=u@v;C=v@v;D=u@w;E=v@w;den=A*C-B*B;cand=[]
 if A<1e-28 and C<1e-28:return float(np.linalg.norm(a-c))
 if A<1e-28:return float(np.linalg.norm(a-c-np.clip(E/C,0,1)*v))
 if C<1e-28:return float(np.linalg.norm(a-c+np.clip(-D/A,0,1)*u))
 for s in (0.,1.):cand.append((s,float(np.clip((E+B*s)/C,0,1))))
 for t in (0.,1.):cand.append((float(np.clip((B*t-D)/A,0,1)),t))
 if den>1e-24:
  s=(B*E-C*D)/den;t=(A*E-B*D)/den
  if 0<=s<=1 and 0<=t<=1:cand.append((s,t))
 return min(float(np.linalg.norm(w+s*u-t*v))for s,t in cand)
# Actual source original D6 mathematical current rest poses, real wood topology, no native or wind claim.
gain=age/34.2*(.6+.4*age/34.2);V=(np.asarray(B['thin'])+(np.asarray(B['full'])-np.asarray(B['thin']))*gain);owner=np.asarray(B['owner'])
for id in np.unique(owner):
 o,s=world(int(id));z=owner==id;V[z]=o+(V[z]-np.asarray(P.xyz(int(id))))*s
bodies={'trunk':(V,B['faces'],32)};prev={}
def tubular(b):
 side=8;N=6;full=[];thin=[];F=[]
 for j in range(N):
  t=j/(N-1);p=np.asarray(b.at(t));u=J.unit(np.asarray(b.at(min(1,t+.017)))-np.asarray(b.at(max(0,t-.017))));v=J.unit(np.cross(u,(0.,0.,1.)if abs(u[2])<.89 else(0.,1.,0.)));w=J.unit(np.cross(u,v));r=(1-t)*b.r0+t*b.r1
  if j==0:p-=u*(min(r,.045)*.16)
  if j==N-1:p+=u*(min(r,.045)*.16)
  for i in range(side):
   q=i*math.tau/side+.074*math.sin(t*4+b.id*.07);d=(v*math.cos(q)+w*math.sin(q))*r*(1+.068*math.sin(3*q+b.id*.19)+.025*math.cos(5*q-t*3));full.append(p+d);thin.append(p+d*.018)
 for j in range(N-1):
  for i in range(side):F.append((j*side+i,j*side+(i+1)%side,(j+1)*side+(i+1)%side,(j+1)*side+i))
 F.extend((tuple(range(side-1,-1,-1)),tuple((N-1)*side+i for i in range(side))))
 return np.asarray(thin),np.asarray(full),F,side
for b in P.axes:
 if b.role=='leader'or not(b.birth<age<b.retirement):continue
 o,s=world(b.id)
 if integrated_support(P,b):
  Q=branch_geometry(P,'spruce',B,b,prev.get(b.parent));prev[b.id]=Q;thin=np.asarray(Q['thin']);full=np.asarray(Q['full']);F=Q['faces'];side=Q['sides']
 else:thin,full,F,side=tubular(b)
 g=gain if b.role=='root'else .26+.74*np.clip((age-b.birth)/8.,0,1);q=thin+(full-thin)*g
 if integrated_support(P,b)and b.parent in prev:
  pa=P.axes[b.parent];q[:side]=thin[:side]+(full[:side]-thin[:side])*(.26+.74*np.clip((age-pa.birth)/8.,0,1))
 bodies[b.id]=(o+q*s,F,side)
def triang(F,d):
 T=[]
 for f in F:
  if len(f)==4:
   a,b,c,z=f;T.extend(((a,b,c),(a,c,z))if d==0 else((a,b,z),(b,c,z)))
  else:T.extend((f[0],f[j],f[j+1])for j in range(1,len(f)-1))
 return np.asarray(T,'i4')
def point_seg(p,a,b):
 u=b-a;l=u@u
 return float(np.linalg.norm(p-a-u*np.clip(((p-a)@u)/l,0,1)))if l>1e-28 else float(np.linalg.norm(p-a))
def inside(p,a,e,f):
 ee=e@e;ef=e@f;ff=f@f;v=p-a;ve=v@e;vf=v@f;den=ee*ff-ef*ef
 if den<1e-28:return False
 u=(ve*ff-vf*ef)/den;w=(vf*ee-ve*ef)/den;return u>=0 and w>=0 and u+w<=1
def point_tri(p,T):
 a,b,c=T;e=b-a;f=c-a;n=np.cross(e,f);l=np.linalg.norm(n)
 if l>1e-14:
  n/=l;d=(p-a)@n;q=p-d*n
  if inside(q,a,e,f):return abs(float(d))
 return min(point_seg(p,a,b),point_seg(p,b,c),point_seg(p,c,a))
def segtri(p,q,T):
 a,b,c=T;n=np.cross(b-a,c-a);l=np.linalg.norm(n)
 if l>1e-14:
  n/=l;d=(q-p)@n
  if abs(d)>1e-15:
   t=((a-p)@n)/d
   if 0<=t<=1 and inside(p+(q-p)*t,a,b-a,c-a):return 0.
 return min(point_tri(p,T),point_tri(q,T),segdist(p,q,a,b),segdist(p,q,b,c),segdist(p,q,c,a))
cache={}
for id,(v,f,s)in bodies.items():
 for d in (0,1):
  T=v[triang(f,d)];cache[id,d]=(T,T.min(1),T.max(1))
out=[]
for r,clear in accepted:
 id=r['axis'];host='trunk'if r['kind']==0 else id;v,F,side=bodies[host];p,q,rad=capsule(r);u=r['edge_fraction'];i,j=r['wood_index0'],r['wood_index1'];seat=(1-u)*v[i]+u*v[j];seaterr=np.linalg.norm(p-seat);c0=v[i//side*side:(i//side+1)*side].mean(0);c1=v[j//side*side:(j//side+1)*side].mean(0);radial=J.unit(seat-((1-u)*c0+u*c1));dot=float(radial@J.unit(q-p));assert seaterr<1e-10 and dot>.80
 result=[];held=[]
 for d in (0,1):
  body_rows={}
  for k in bodies:
   a=p+(q-p)*.20 if k==host else p;b=q;T,lo,hi=cache[k,d];low=np.minimum(a,b)-rad-.00005;high=np.maximum(a,b)+rad+.00005;ix=np.flatnonzero(np.all(hi>=low,axis=1)&np.all(lo<=high,axis=1))
   if not len(ix):continue
   dis=min(segtri(a,b,T[t])for t in ix);body_rows[str(k)]=[int(len(ix)),float(dis-rad)]
   if dis-rad<.00005:held.append((d,str(k),float(dis-rad)))
  result.append(body_rows)
 out.append({'id':[id,r['index']],'seat_error':float(seaterr),'outward_dot':dot,'body_checks':result,'held':held})
print('body_counts',len(bodies),'result',json.dumps({'tested':len(out),'passed':sum(not r['held']for r in out),'held':sum(bool(r['held'])for r in out),'max_seat_error':max(r['seat_error']for r in out),'min_outward_dot':min(r['outward_dot']for r in out),'narrow_tests':sum(z[0]for r in out for d in r['body_checks']for z in d.values()),'held_ids':[(r['id'],r['held'])for r in out if r['held']],'accepted_ids':[r['id']for r in out if not r['held']],'raw_result_sha256':hashlib.sha256(json.dumps(out,sort_keys=True,separators=(',',':')).encode()).hexdigest()},sort_keys=True),flush=True)
