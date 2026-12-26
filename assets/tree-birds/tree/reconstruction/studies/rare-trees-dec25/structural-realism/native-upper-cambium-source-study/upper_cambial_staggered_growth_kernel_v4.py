"""Pure exact source upper-cambial support candidate kernel. Holds every
lower renewal-shoot bracket plus one clearance ring, original trunk
cap and terminal tip, source branch cap and all downstream attachment
brackets. Primary necks widen only as supported; crowded Jac pairs use
a short natural opposing curvature in their actually unoccupied
proximal sections, no child geometry/clock movement. The numerical
load proxy is an artistic design constraint, not universal allometry.
No native Blender or source I/O.
"""
import numpy as np,math
def metrics(a):
 c=a.astype('f8').mean(1);r=np.sqrt(np.mean(np.sum((a.astype('f8')-c[:,None,:])**2,axis=2),axis=1))
 assert np.all(r>0.);return c,r
def at(x,t):
 v=t*(len(x)-1);j=min(len(x)-2,int(v));return x[j]*(1-v+j)+x[j+1]*(v-j)
def radially(a,target):
 c,r=metrics(a);fac=target/r
 q=a.copy()
 for j in range(len(r)):
  if fac[j]!=1.:q[j]=(c[j]+(a[j].astype('f8')-c[j])*fac[j]).astype('f4')
 return q.astype('f4')
def taper_candidate(trunk,branches,W,prim,auth):
 tc,tr=metrics(trunk);br={i:metrics(branches[i])[1]for i in prim}
 demand={i:float(np.max(br[i][3:8]))for i in prim};stations={i:W[i]['parent_station']for i in prim}
 # Conservative actual visible stem diameter proxy. Approximate area
 # budget, not an absolute hydraulic law. Siblings at virtually same
 # native parent station share the local load. Require parent radius
 # >= each established shaft / .90 and at least 82% RMS area demand.
 need={}
 for i in prim:
  s=stations[i];q=[r for j,r in demand.items()if stations[j]>=s-.02]
  need[i]=max(demand[i]/.90,.82*math.sqrt(sum(r*r for r in q)))
 target=tr.copy()
 for i in sorted(prim,key=lambda i:stations[i],reverse=True):
  u=stations[i]*12.;j=int(u);v=u-j;d=need[i]
  assert 6<=j<=11
  if j==11:target[j]=max(target[j],(d-v*tr[12])/(1.-v))
  else:target[j]=max(target[j],d);target[j+1]=max(target[j+1],d)
 # Lower renewal shoots join below station .412; their two parent
 # bracket rings must remain exact, not merely their centerline.
 # Every existing direct trunk leaf is already inactive at these
 # adult candidate dates. Hold root and all lower five native rings.
 lower=max(int(x['parent_station']*12)+1 for x in W if x['parent']==0 and x['id'] not in prim)
 assert lower==5;lower+=1 # one extra intact ring for actual renewal-shoot clearance
 def taper_floor(weight):
  p=target.copy()
  for j in range(11,lower,-1):
   gap=.001 if j==11 else max(.001,weight*.45*(tr[j]-tr[j+1]))
   p[j]=max(p[j],p[j+1]+gap)
  required=p[lower+1]
  return p,required
 low=0.;high=1.;p0,q0=taper_floor(0.)
 limit=1.15*tr[lower];assert q0<=limit+1.e-10,(q0,limit)
 for _ in range(35):
  mid=(low+high)*.5;p,req=taper_floor(mid)
  if req<=limit:low=mid
  else:high=mid
 target,_=taper_floor(low)
 assert np.array_equal(target[:lower+1],tr[:lower+1]) and target[12]==tr[12]
 # A small actual crown-base union swelling is allowed above every
 # retained lower renewal-shoot bracket, not a general reverse taper.
 assert target[lower+1]<=limit+1.e-10 and np.all(np.diff(target[lower+1:])<=1.e-10)and np.max(target-tr)<.115
 tp=radially(trunk,target);ct,rt=metrics(tp)
 assert np.array_equal(tp[:lower+1],trunk[:lower+1])and np.array_equal(tp[-1],trunk[-1])and float(np.max(np.linalg.norm(ct-tc,axis=1)))<3.e-7
 # Existing primary shafts only. Keep cap and all exact radial/center
 # stations directly supporting any native subordinate child or organ.
 bp={};rows=[]
 for i in prim:
  old=branches[i];c,r=metrics(old);s=stations[i]
  site=[x['parent_station']for x in W if x['parent']==i]
  direct=[x['station']for k in ('leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses')for x in auth[k]if x['axis']==i]
  assert site and not direct
  L=int(min(site)*12.);assert 4<=L<=5
  support=float(at(rt,s));assert support>=need[i]-2.e-7
  aim=min(.88*support,1.04*demand[i]);rr=r.copy()
  if r[1]<.90*demand[i]:
   for j in range(1,L):
    v=(j-1)/(L-1);rr[j]=max(r[j],aim*(1-v)+r[L]*v)
  p=radially(old,rr);cc,rp=metrics(p)
  assert np.array_equal(p[0],old[0])and np.array_equal(p[L:],old[L:])and np.max(np.linalg.norm(cc-c,axis=1))<3.e-7
  bp[i]=p;rows.append(dict(axis=i,first_immutable_native_child_bracket_ring=L,old_native_parent_radius_m=float(at(tr,s)),new_native_parent_radius_m=support,actual_existing_distal_shaft_radius_m=demand[i],support_proxy_floor_m=need[i],old_proximal_ring1_radius_m=float(r[1]),candidate_proximal_ring1_radius_m=float(rp[1]),old_proximal_minimum_radius_m=float(np.min(r[1:L])),candidate_proximal_minimum_radius_m=float(np.min(rp[1:L])),actual_new_wood_centroid_delta_m=float(np.max(np.linalg.norm(cc-c,axis=1))),changed_branch_ring_ids=[j for j in range(13)if not np.array_equal(p[j],old[j])]))
 return tp,bp,rows

def tangent(c,j):
 v=c[min(len(c)-1,j+1)]-c[max(0,j-1)];n=np.linalg.norm(v);assert n>1.e-7
 return v/n
def rotate_between(a,b):
 v=np.cross(a,b);s=np.linalg.norm(v);c=float(a@b)
 if s<1.e-8:return np.eye(3)
 assert c>-.99
 x,y,z=v;V=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
 return np.eye(3)+V+V@V*(1-c)/(s*s)

def proximal_length(old,i,j,W):
 a,b=old[i],old[j]
 L=min(int(min(x['parent_station']for x in W if x['parent']==k)*12)for k in (i,j));assert L>=4
 return float((np.linalg.norm(np.diff(a.astype('f8').mean(1)[:L+1],axis=0),axis=1).sum()+np.linalg.norm(np.diff(b.astype('f8').mean(1)[:L+1],axis=0),axis=1).sum())*.5)
def sweep_pair(old,bp,W,i,j,frac,amp):
 bi=old[i].astype('f8')+(bp[i].astype('f8')-old[i].astype('f8'))*frac
 bj=old[j].astype('f8')+(bp[j].astype('f8')-old[j].astype('f8'))*frac
 c=bi.mean(1);d=bj.mean(1);L=min(int(min(x['parent_station']for x in W if x['parent']==k)*12)for k in (i,j))
 assert L>=4;newc=c.copy();newd=d.copy()
 for k in range(1,L):
  ave=tangent(c,k)+tangent(d,k);ave/=np.linalg.norm(ave);v=c[k]-d[k];v-=ave*(v@ave);assert np.linalg.norm(v)>.005;v/=np.linalg.norm(v)
  u=k/L;w=math.sin(math.pi*u)*(1-u);w/=.60
  newc[k]+=amp*w*v;newd[k]-=amp*w*v
 ni=bi.copy();nj=bj.copy()
 for k in range(1,L):
  ri=rotate_between(tangent(c,k),tangent(newc,k));rj=rotate_between(tangent(d,k),tangent(newd,k))
  ni[k]=newc[k]+(bi[k]-c[k])@ri.T;nj[k]=newd[k]+(bj[k]-d[k])@rj.T
 return ni.astype('f4'),nj.astype('f4')
def smooth(f,a,b):
 u=float(np.clip((f-a)/(b-a),0.,1.));return u*u*(3.-2*u)
def candidate(old,ref,auth,prim,slug,f):
 W=auth['stable_axis_history'];assert slug in ('jac','silk')
 if f<=338:return {i:old[i].copy()for i in [0]+prim},0.
 tr,bp,_=taper_candidate(old[0],{i:old[i]for i in prim},W,prim,auth)
 # The parent builds cambial support before the neck diameter follows.
 # Jac crowded boughs first open their actual unoccupied proximal paths.
 # Separate smooth ramps, source leaves have already naturally retired.
 wt=smooth(f,338.,425.);wo=smooth(f,401.,425.);wn=smooth(f,380.,451.);wpaired=smooth(f,425.,451.)
 out={0:(old[0].astype('f8')+(tr.astype('f8')-old[0].astype('f8'))*wt).astype('f4')}
 if slug=='jac':
  paired=set()
  for i,j,amp in [(75,137,.075),(393,439,.06)]:
   sz=proximal_length(old,i,j,W)/proximal_length(ref,i,j,W);assert .1<=sz<=1.2
   # Mature source pose remains the exact already proven final candidate
   # bytes. During interstage, move the unoccupied path first, then
   # thicken its already-opened source shaft to the final candidate.
   ni,nj=sweep_pair(old,bp,W,i,j,1.,amp*sz)
   oi,oj=sweep_pair(old,old,W,i,j,1.,amp*sz)
   for k,opened,widened in ((i,oi,ni),(j,oj,nj)):
    if wo==wpaired==1.:v=widened
    else:v=(old[k].astype('f8')+(opened.astype('f8')-old[k].astype('f8'))*wo+(widened.astype('f8')-opened.astype('f8'))*wpaired).astype('f4')
    out[k]=v;paired.add(k)
  for i in prim:
   if i not in paired:out[i]=(old[i].astype('f8')+(bp[i].astype('f8')-old[i].astype('f8'))*wn).astype('f4')
 else:
  i=376;bp[i]=old[i].copy() # Already moderately tapered; preserve actual crowded sibling shaft
  for i in prim:
   wneck=0. if i==376 else wn
   out[i]=(old[i].astype('f8')+(bp[i].astype('f8')-old[i].astype('f8'))*wneck).astype('f4')
 for i in out:
  if i==0:assert np.array_equal(out[i][:7],old[i][:7])and np.array_equal(out[i][-1],old[i][-1])
  else:
   L=int(min(x['parent_station']for x in W if x['parent']==i)*12)
   assert np.array_equal(out[i][0],old[i][0])and np.array_equal(out[i][L:],old[i][L:])
 return out,wn
