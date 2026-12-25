#!/usr/bin/env python3
"""Actual source collision-aware deformed seat search; fixed source policy across all ages.
No Blender. Deterministic candidate motion only within real measured host tissue and
small rigid anatomical branch deflection derived from a proven source contact.
"""
from pathlib import Path
from collections import defaultdict,Counter
import sys,hashlib,json,time,math
import numpy as np
from scipy.spatial.transform import Rotation
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'src'));import cambial_wood as C
from true_host_seats import TrueHostSeats
slug=D.parent.name;bee=slug=='copper-beech';P=D.parent/('revision-c2-6-juvenile-node-coverage' if bee else 'revision-c3-7-cultivar-lamina-pigment')
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
F=lambda x:hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def need(c,m):
 if not c:raise AssertionError(m)
def intersect(A,B,eps=1e-9):
 Ea=np.roll(A,-1,axis=1)-A;Eb=np.roll(B,-1,axis=1)-B
 na=np.cross(Ea[:,0],Ea[:,1]);nb=np.cross(Eb[:,0],Eb[:,1]);res=np.ones(len(A),bool)
 axes=[na,nb]+[np.cross(Ea[:,i],Eb[:,j]) for i in range(3) for j in range(3)]+[np.cross(na,Ea[:,i]) for i in range(3)]+[np.cross(nb,Eb[:,i]) for i in range(3)]
 for x in axes:
  keep=np.flatnonzero(res)
  if not len(keep):break
  q=x[keep];n=np.linalg.norm(q,axis=1);ok=n>1e-20
  if not ok.any():continue
  keep=keep[ok];q=q[ok]/n[ok,None];pa=np.einsum('nki,ni->nk',A[keep],q);pb=np.einsum('nki,ni->nk',B[keep],q)
  sep=(pa.min(1)>pb.max(1)+eps)|(pb.min(1)>pa.max(1)+eps);res[keep[sep]]=False
 return res
class CollisionGraph:
 def __init__(self,M,faces,L):
  self.M=M;self.N=len(M.keys);self.face0=[np.asarray(x[:-1],int) for x in faces];self.start=np.array(L.face_start);self.end=np.array(L.face_end);T=[];ti=[];owner=[];cap=[]
  for fi,v in enumerate(self.face0):
   k=int(max(M.owner[v]))
   for j in range(1,len(v)-1):
    tri=(int(v[0]),int(v[j]),int(v[j+1]));T.append(tri);ti.append(fi);owner.append(k)
    cap.append(all(M.owner[x]!=k or x<M.base[k]+M.side[k]*3 for x in tri))
  self.T=np.array(T,int);self.fi=np.array(ti,int);self.owner=np.array(owner,int);self.cap=np.array(cap,bool)
  self.by=defaultdict(list)
  for i,k in enumerate(owner):self.by[k].append(i)
  self.by={k:np.asarray(v,int) for k,v in self.by.items()}
  self.anc=[];self.children=[[] for i in range(self.N)]
  for i,p in enumerate(M.parents):
   self.anc.append(([i]+self.anc[p]) if p>=0 else [i])
   if p>=0:self.children[p].append(i)
  self.desc=[]
  for i in range(self.N):
   out=[];todo=[i]
   while todo:
    k=todo.pop();out.append(k);todo.extend(self.children[k])
   self.desc.append(np.asarray(out,int))
 def state(self,f,old,new,R,T,core):
  return CollisionState(self,f,old,new,R,T,core)
class CollisionState:
 def __init__(self,G,f,old,new,R,T,core):
  self.G=G;self.f=f;self.old=old;self.new=new;self.R=R.copy();self.delta=T.copy();self.core=dict(core)
  mask=(G.start[G.fi]<=f)&(f<G.end[G.fi]);self.groups={k:v[mask[v]] for k,v in G.by.items() if np.any(mask[v])}
  self.glo=np.full((G.N,3),np.inf);self.ghi=np.full((G.N,3),-np.inf)
  for k,v in self.groups.items():
   q=new[G.T[v]].reshape(-1,3);self.glo[k]=q.min(0);self.ghi[k]=q.max(0)
 def pair_contacts(self,k,j,x0=None,y0=None):
  G=self.G;u=self.groups[k];v=self.groups[j]
  A=self.new[G.T[u]].astype(float) if x0 is None else x0;B=self.new[G.T[v]].astype(float) if y0 is None else y0
  lo=A.min(1);hi=A.max(1);lb=B.min(1);hb=B.max(1);direct=G.M.parents[j]==k or G.M.parents[k]==j;child=j if G.M.parents[j]==k else k
  total=0;examples=[]
  for chunk in range(0,len(u),128):
   ii,jj=np.nonzero(((lo[chunk:chunk+128,None,:]<=hb[None,:,:]+1e-9)&(hi[chunk:chunk+128,None,:]>=lb[None,:,:]-1e-9)).all(axis=2))
   ii=ii+chunk
   if not len(ii):continue
   x=u[ii];y=v[jj]
   valid=~np.any(G.T[x,:,None]==G.T[y,None,:],axis=(1,2))
   if direct:
    # Actual assigned child proximal source rings are intentionally
    # embedded in its parent, not an unrelated collision.
    valid&=~(G.cap[x] if child==k else G.cap[y])
   ii=ii[valid];jj=jj[valid];x=x[valid];y=y[valid]
   if not len(x):continue
   yes=intersect(A[ii],B[jj]);x=x[yes];y=y[yes]
   if not len(x):continue
   was=intersect(self.old[G.T[x]].astype(float),self.old[G.T[y]].astype(float));x=x[~was];y=y[~was]
   if len(x):total+=len(x);examples.append((int(G.fi[x[0]]),int(G.fi[y[0]])))
  return total,(examples[0] if examples else None)
 def global_pairs(self):
  G=self.G;ids=np.array(sorted(self.groups,key=lambda k:self.glo[k,0]),int);lo=self.glo[ids];hi=self.ghi[ids];low=lo[:,0]
  candidates=[]
  for ii,k in enumerate(ids):
   end=np.searchsorted(low,hi[ii,0]+1e-9,side='right')
   if end<=ii+1:continue
   jj=np.arange(ii+1,end);good=np.all((lo[jj]<=hi[ii]+1e-9)&(hi[jj]>=lo[ii]-1e-9),axis=1)
   js=ids[jj[good]];changed=np.any(np.abs(self.delta[js]-self.delta[k])>1e-12,axis=1)|np.any(np.abs(self.R[js]-self.R[k])>1e-12,axis=(1,2))
   candidates.extend((int(k),int(j)) for j in js[changed])
  # Batch all potential triangle pairs to avoid a Python SAT call per
  # pair. No process or native scene, deterministic source triangles.
  xs=[];ys=[];total=0;res=defaultdict(lambda:[0,None])
  def flush():
   nonlocal total
   if not xs:return
   x=np.concatenate(xs);y=np.concatenate(ys);xs.clear();ys.clear();total=0
   old=self.old;new=self.new
   valid=~np.any(G.T[x,:,None]==G.T[y,None,:],axis=(1,2));k=G.owner[x];j=G.owner[y];direct=(G.M.parents[k]==j)|(G.M.parents[j]==k)
   childcap=np.where(G.M.parents[k]==j,G.cap[x],G.cap[y]);valid&=~(direct&childcap)
   x=x[valid];y=y[valid]
   if not len(x):return
   yes=intersect(new[G.T[x]].astype(float),new[G.T[y]].astype(float));x=x[yes];y=y[yes]
   if not len(x):return
   was=intersect(old[G.T[x]].astype(float),old[G.T[y]].astype(float));x=x[~was];y=y[~was]
   for a,b in zip(x,y):
    k,j=int(G.owner[a]),int(G.owner[b]);key=tuple(sorted((k,j)));z=res[key];z[0]+=1;z[1]=[int(G.fi[a]),int(G.fi[b])] if z[1] is None else z[1]
  for k,j in candidates:
   u=self.groups[k];v=self.groups[j];A=self.new[G.T[u]];B=self.new[G.T[v]];lo=A.min(1);hi=A.max(1);lb=B.min(1);hb=B.max(1)
   for c in range(0,len(u),128):
    ii,jj=np.nonzero(((lo[c:c+128,None,:]<=hb[None,:,:]+1e-9)&(hi[c:c+128,None,:]>=lb[None,:,:]-1e-9)).all(axis=2))
    if len(ii):xs.append(u[ii+c]);ys.append(v[jj]);total+=len(ii)
    if total>=32768:flush()
  flush()
  return res
 def local_conflicts(self,pivot,Q,moved):
  # Rigid candidate changes precisely the subtree, all outside geometry
  # unchanged. Evaluate all new intersections joining its entire subtree
  # to all other actual source axes, not just the originally hit twig.
  G=self.G;sub=G.desc[pivot];mask=np.zeros(G.N,bool);mask[sub]=True;out={};p0=self.core[pivot][-1]
  others=np.array([k for k in self.groups if not mask[k]],int)
  for k in sub:
   if k not in self.groups:continue
   u=self.groups[k];A=(np.einsum('ij,nkj->nki',Q,self.new[G.T[u]].astype(float)-p0)+moved).astype(np.float32).astype(float);lo=A.min(axis=(0,1));hi=A.max(axis=(0,1))
   ok=np.all((self.glo[others]<=hi+1e-9)&(self.ghi[others]>=lo-1e-9),axis=1)
   for j in others[ok]:
    count,_=self.pair_contacts(int(k),int(j),x0=A)
    if count:out[tuple(sorted((int(k),int(j))))]=count
  return out
def axis_angle(matrix):
 v=Rotation.from_matrix(matrix).as_rotvec();n=float(np.linalg.norm(v))
 return [0.,0.,1.,0.] if n<1e-12 else [*map(float,v/n),n]
def candidate_transform(ctx,i,seat,rot):
 M=ctx.G.M;core=ctx.core[i];inner,cr,allowed,sn,_,C,axis,X,Y,shift,p0=core;parent=M.parents[i]
 newp=p0 if seat is None else C+allowed*seat[1]*(math.cos(seat[0])*X+math.sin(seat[0])*Y)
 if rot is None:Q=np.eye(3)
 else:Q=ctx.R[parent]@M.rigid_rotation(rot[:3],rot[3])@ctx.R[i].T
 return Q,newp
def local_policy_candidates(ctx,i,seat,rot,face_pair,k,j):
 M=ctx.G.M;core=ctx.core[i];pivot=core[-1];par=M.parents[i];Rcur=ctx.R[i];P=ctx.R[par]
 if core[2]>1e-6:
  for radial in (1.,.55,0.):
   for angle in ([0.] if radial==0. else np.arange(8)*math.pi/4):
    yield ([float(angle),radial],rot,'measuredCoreSeat')
 # Naturally deflect this exact branch (not root/scaffold) about fixed
 # parent-local original direction. Minimal collision-based option.
 u,v=face_pair;A=ctx.new[ctx.G.face0[u]].mean(0);B=ctx.new[ctx.G.face0[v]].mean(0)
 sub=set(map(int,ctx.G.desc[i]));first=int(max(M.owner[ctx.G.face0[u]]));a,b=(A,B) if first in sub else (B,A);direction=a-b;line=a-pivot
 axis=np.cross(line,direction);n=np.linalg.norm(axis)
 b0=M.base[i];n0=M.side[i];r0=ctx.new[b0:b0+n0].mean(0);r1=ctx.new[b0+n0:b0+2*n0].mean(0);t=r1-r0;t=t/max(np.linalg.norm(t),1e-15)
 u0=np.cross(t,np.array([0.,0.,1.]));u0=u0 if np.linalg.norm(u0)>.05 else np.cross(t,np.array([1.,0.,0.]));u0/=max(np.linalg.norm(u0),1e-15);v0=np.cross(t,u0)
 dirs=[axis/n] if n>1e-10 else []
 dirs += [u0,v0]
 for a0 in (2.,4.,7.,10.,14.,18.,24.):
  for vec in dirs:
   for sign in (1.,-1.):
    Q=M.rigid_rotation(vec,math.radians(a0)*sign);local=axis_angle(P.T@Q@Rcur)
    if local[3]>math.radians(32.):continue
    yield (seat,local,'measuredCollisionRigidDeflection')
def info(ctx,res):
 return {'frame':ctx.f,'newUnintendedTriangleContacts':sum(z[0] for z in res.values()),'newUnintendedAxisPairCount':len(res),'pairs':[{'axes':[ctx.G.M.keys[k],ctx.G.M.keys[j]],'triangles':n,'faces':f} for (k,j),(n,f) in res.items()]}
def main():
 import argparse
 parser=argparse.ArgumentParser();parser.add_argument('--mature-only',action='store_true');parser.add_argument('--start-from',type=Path);parser.add_argument('--max-sweeps',type=int,default=20);args=parser.parse_args()
 p=D/'proof/STRICT-LOCAL-SEGMENT-DETACHED-TARGETS.json'
 target=json.load(p.open());selected=set(target['strictTargetAxes'])
 E=P/'native-juvenile-stock-v4/EXPECTED-STOCK-SEASONAL-READBACK.json';prior=json.load(E.open());need(target['sourceManifestSHA256']==prior['sourceManifestSHA256'],'exact prior source evidence')
 sp,a=C.grow_tree(slug);faces,meta,L=C.wood_geom(a);M=TrueHostSeats(a,L,meta);G=CollisionGraph(M,faces,L);indices={M.ord[k] for k in selected};need(all(not M.welded[i] and not M.root[i] and not M.scaffold[i] for i in indices),'actual target only rigorously detached earlier unwelded descendants')
 dates=tuple(C.wood_frames(a));fs=[282] if args.mature_only else list(reversed(dates))
 seat={};rot={};clean=[];events=[];audit=[];ct={}
 if args.start_from:
  q=json.load(args.start_from.open());need(q['sourceTargetEvidenceSHA256']==H(p),'exact previously selected target list')
  seat=q['measuredSeatPolicy'];rot=q['collisionDeflectionPolicy']
 # Source pose computation exact prior source and bounded one CPU; only
 # original source geometry arrays cached, no native memory lane.
 statecache={};states={f:C.roots_at(a,f,statecache) for f in fs};del statecache;kin={};olds={}
 def original(f):
  if f not in olds:
   xyz=C.wood_at(a,L,f,states[f],kin);need(F(xyz)==prior['expectedSavedWoodPoseFloat32SHA256'][str(f)],'exact prior actual native-matched source coordinate deck');olds[f]=xyz
  return olds[f]
 def ctx(f):
  if f not in ct:
   old=original(f);new,T=M.wood_pose(old,states[f],seat_policy=seat,selected=selected,rotation_policy=rot)
   ct[f]=G.state(f,old,new,M.rotations,T,M.last_core)
  return ct[f]
 def candidates(k,j):
  # Change only a physically targeted detached axis on a path not
  # shared by both colliding bodies; root/scaffold cannot move.
  a0=set(G.anc[k]);b0=set(G.anc[j]);diff=(a0^b0)&indices
  return sorted(diff,key=lambda i:(len(G.desc[i]),float(M.a[M.keys[i]]['R']),-len(G.anc[i])))
 def label_score(res):
  return len(res),sum(z for z in res.values())
 def choose(f,current,res,k,j,facepair,checked):
  for i in candidates(k,j):
   if i in checked or i not in current.core or C.birth_switch(a[M.keys[i]])>f:continue
   name=M.keys[i];currentseat=seat.get(name);currentrot=rot.get(name);p0=current.core[i][-1]
   baseline=current.local_conflicts(i,np.eye(3),p0);bas=label_score(baseline)
   if bas[0]==0:continue
   best=None
   for newseat,newrot,kind in local_policy_candidates(current,i,currentseat,currentrot,facepair,k,j):
    if newseat==currentseat and newrot==currentrot:continue
    Q,p1=candidate_transform(current,i,newseat,newrot);vv=current.local_conflicts(i,Q,p1);score=label_score(vv)
    if score>=bas:continue
    if best is not None and score>=best[0]:continue
    # Every already source-clean exact age must remain clean.
    okay=True
    for age in clean:
     if age==f or C.birth_switch(a[name])>age:continue
     cc=ctx(age)
     if i not in cc.core:continue
     q0,p01=candidate_transform(cc,i,newseat,newrot)
     if cc.local_conflicts(i,q0,p01):okay=False;break
    if not okay:continue
    best=(score,i,newseat,newrot,kind,vv,bas)
    if score==(0,0):break
   if best is not None:return best
  return None
 def save(tag,blocked=False):
  result={'kind':'Exact measured host seats and fixed collision-driven small branch rigid deflection policy; source-only, native not run','species':slug,'sourceTargetEvidenceSHA256':H(p),'selectedStrictDetachedAxes':sorted(selected),'measuredSeatPolicy':seat,'collisionDeflectionPolicy':rot,'allSelectedTargetsStillEnabled':True,'actualSourceCleanDates':clean,'requestedSourceDates':fs,'actualCollisionEvents':events,'actualAudits':audit,'blockedResidual':blocked,'nativeStarted':False,'limits':['Every selected target remains enabled; no collision is silently waived or target dropped. Source fan-triangle exact SAT under physical 1nm tolerance, assigned proximal three-ring contacts intended and far assigned or unrelated contacts not accepted. Final native topology and optics remain separate.']}
  o=D/'proof'/('COLLISION-POLICY-'+tag+'.json')
  with o.open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
  print('CHECKPOINT',slug,tag,H(o),'clean',len(clean),'adjusted',len(seat),len(rot),flush=True)
  return result
 for f in fs:
  t=time.monotonic();current=ctx(f);res=current.global_pairs()
  print(slug,f,'initial unresolved source pairs',len(res),'triangles',sum(z[0] for z in res.values()),flush=True)
  sweep=0
  while res and sweep<args.max_sweeps:
   sweep+=1;work=sorted(res.items(),key=lambda kv:kv[1][0],reverse=True);progress=0;checked=set()
   for (k,j),(n,facepair) in work:
    if n==0 or (k,j) not in res:continue
    current=ctx(f);best=choose(f,current,res,k,j,facepair,checked)
    if best is None:continue
    score,i,newseat,newrot,kind,vv,bas=best;name=M.keys[i];checked.add(i)
    if newseat is None:seat.pop(name,None)
    else:seat[name]=newseat
    if newrot is None:rot.pop(name,None)
    else:rot[name]=newrot
    events.append({'sourceDate':f,'axis':name,'actualCollisionAxes':[M.keys[k],M.keys[j]],'actualContactWitnessFaceIndices':facepair,'choice':kind,'priorLocalNewContactPairsTriangles':bas,'candidateLocalNewContactPairsTriangles':score,'sourceAngleRadians':newrot[3] if newrot else 0.,'allPreviouslyCleanSourceDatesPreservedInLocalSearch':True})
    ct.clear();progress+=1
    print(slug,f,'resolved pivot',name,kind,bas,'->',score,'angle',round(math.degrees(newrot[3]),2) if newrot else 0.,flush=True)
    # Existing global known conflict pairs incident to the moved subtree
    # are invalidated. If local solution eliminated all, remove them;
    # otherwise full global exact source audit rebuilds witness pairs.
    if score==(0,0):
     sub=set(map(int,G.desc[i]));res={ab:z for ab,z in res.items() if not ((ab[0] in sub)^(ab[1] in sub))}
    else:break
    if progress>=8:break
   actual=ctx(f).global_pairs();res=actual
   print(slug,f,'sweep',sweep,'new unresolved pairs',len(res),'progress',progress,flush=True)
   if progress==0:break
  audit.append(info(ctx(f),res)|{'sweeps':sweep})
  if res:
   save(('MATURE' if args.mature_only else 'DATE')+'-'+str(f)+'-BLOCKED',True)
   # Do not pretend the requested whole collision-free source passed.
   return 3
  clean.append(f);save(('MATURE' if args.mature_only else 'DATE')+'-'+str(f)+'-PASS')
 print('SOURCE REQUESTED DATES DONE',slug,len(clean),'seat policies',len(seat),'deflections',len(rot),flush=True);return 0
if __name__=='__main__':sys.exit(main())
