#!/usr/bin/env python3
"""Pure source rigid attachment and local/global triangle collision evidence.
Exact source vertex identities and deterministic fan triangulation. Not Blender.
"""
from pathlib import Path
from collections import defaultdict,Counter
import sys,hashlib,json,time,math
import numpy as np
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'src'));import cambial_wood as C
from true_host_seats import TrueHostSeats
slug=D.parent.name;bee=slug=='copper-beech';P=D.parent/('revision-c2-6-juvenile-node-coverage' if bee else 'revision-c3-7-cultivar-lamina-pigment')
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def need(c,m):
 if not c:raise AssertionError(m)
S=P/'physical-distal-seat-audit-v1/EXACT-SOURCE-DISTAL-BASE-SEPARATION.json';E=P/'native-juvenile-stock-v4/EXPECTED-STOCK-SEASONAL-READBACK.json'
previous=json.load(E.open());proof=json.load(S.open())
sp,a=C.grow_tree(slug);faces,meta,L=C.wood_geom(a);model=TrueHostSeats(a,L,meta)
owners=model.owner;keys=model.keys;par=model.parents;F0=np.array(L.face_start);F1=np.array(L.face_end)
# Every polygon's old fan indices stay exact. The triangle SAT is a
# deterministic source triangulation; no inference about Blender's
# alternate diagonal on an irregular quad, or optical appearance.
T=[];ti=[];owner=[];local=[]
for face_i,face in enumerate(faces):
 v=list(face[:-1]);oid=int(max(owners[v]))
 for j in range(1,len(v)-1):
  tr=(v[0],v[j],v[j+1]);T.append(tr);ti.append(face_i);owner.append(oid)
  # Existing child cap/first three rings, used to distinguish deliberate
  # physical assigned-parent contact from a new far-down branch crossing.
  local.append(all(owners[x]!=oid or x<model.base[oid]+model.side[oid]*3 for x in tr))
T=np.array(T,int);ti=np.array(ti,int);owner=np.array(owner,int);local=np.array(local,bool)
def distbox(lo1,hi1,lo2,hi2):
 return np.linalg.norm(np.maximum(0.,np.maximum(lo1-hi2,lo2-hi1)),axis=-1)
def intersect(A,B,eps=1e-9):
 # Vectorized triangle separating-axis test incl coplanar in-plane
 # edge-normal axes; axis normalization makes eps physical metres.
 Ea=np.roll(A,-1,axis=1)-A;Eb=np.roll(B,-1,axis=1)-B
 na=np.cross(Ea[:,0],Ea[:,1]);nb=np.cross(Eb[:,0],Eb[:,1]);res=np.ones(len(A),bool)
 axes=[na,nb]+[np.cross(Ea[:,i],Eb[:,j]) for i in range(3) for j in range(3)]+[np.cross(na,Ea[:,i]) for i in range(3)]+[np.cross(nb,Eb[:,i]) for i in range(3)]
 for x in axes:
  keep=np.flatnonzero(res)
  if len(keep)==0:break
  q=x[keep];n=np.linalg.norm(q,axis=1);ok=n>1e-20
  if not ok.any():continue
  keep=keep[ok];q=q[ok]/n[ok,None];pa=np.einsum('nki,ni->nk',A[keep],q);pb=np.einsum('nki,ni->nk',B[keep],q)
  sep=(pa.min(1)>pb.max(1)+eps)|(pb.min(1)>pa.max(1)+eps)
  res[keep[sep]]=False
 return res
def collision_audit(old,new,delta,f):
 active=(F0[ti]<=f)&(f<F1[ti]);ids=np.flatnonzero(active)
 allT=T[ids];own=owner[ids];local0=local[ids]
 A=new[allT].astype(float);B=old[allT].astype(float);lo=A.min(1);hi=A.max(1)
 # One exact translation per old active face (shared welded owners move
 # identically); if not true, never claim rigid topology preservation.
 dd=delta[model.owner[allT]];need(np.max(np.abs(dd-dd[:,:1,:]))<1e-10,'actual shared face vertices have different translation')
 inds=defaultdict(list)
 for i,k in enumerate(own):inds[int(k)].append(i)
 groups={k:np.asarray(v,int) for k,v in inds.items()};glo={k:lo[v].min(0) for k,v in groups.items()};ghi={k:hi[v].max(0) for k,v in groups.items()}
 ids0=np.array(sorted(groups,key=lambda k:glo[k][0]),int);L0=np.array([glo[k] for k in ids0]);H0=np.array([ghi[k] for k in ids0]);low=L0[:,0];eps=1e-9
 broad=0;narrow=0;found=0;newpairs=[];assigned_new=0;farassigned=0;existing=0
 for i,k in enumerate(ids0):
  end=np.searchsorted(low,H0[i,0]+eps,side='right')
  if end<=i+1:continue
  jj=np.arange(i+1,end);ok=np.all((L0[jj]<=H0[i]+eps)&(H0[jj]>=L0[i]-eps),axis=1);jj=jj[ok]
  # Same exact rigid displacement leaves every relative face unchanged.
  jj=jj[np.any(np.abs(delta[ids0[jj]]-delta[k])>1e-12,axis=1)]
  for t in jj:
   j=int(ids0[t]);broad+=1;u=groups[int(k)];v=groups[j]
   # Actual source tetra/quad fan triangles broadphase. Chunking limits
   # memory even when a large trunk/scaffold owner is involved.
   newcount=oldcount=0;example=None;far=0;direct=int(par[j])==k or int(par[k])==j
   for base in range(0,len(u),128):
    uu=u[base:base+128]
    ok=(lo[uu,None,:]<=hi[v][None,:,:]+eps)&(hi[uu,None,:]>=lo[v][None,:,:]-eps)
    ii,jj0=np.nonzero(ok.all(axis=2))
    if not len(ii):continue
    x=uu[ii];y=v[jj0]
    # Topologically shared vertex, child-parent weld or triangle fan is
    # not an unintended collision; no pair with an identical translation
    # is compared. Other assigned-parent base contacts are classified.
    same=np.any(allT[x,:,None]==allT[y,None,:],axis=(1,2));x=x[~same];y=y[~same]
    if not len(x):continue
    z=intersect(A[x],A[y]);x=x[z];y=y[z];narrow+=len(z)
    if not len(x):continue
    was=intersect(B[x],B[y]);oldcount+=int(np.count_nonzero(was));x=x[~was];y=y[~was]
    if not len(x):continue
    newcount+=len(x)
    if direct:
     child=k if par[k]==j else j;islocal=local0[x] if child==k else local0[y]
     far+=int(np.count_nonzero(~islocal))
    if example is None:example=[int(ti[ids[x[0]]]),int(ti[ids[y[0]]])]
   existing+=oldcount
   if newcount:
    if direct:assigned_new+=newcount;farassigned+=far
    else:
     found+=newcount
     newpairs.append({'axisA':keys[k],'axisB':keys[j],'newSourceTriangulatedContactPairs':newcount,'exampleSourceFaceIndices':example})
 return {'frame':f,'movedOwnerPairsWithOverlappingActualSourceBounds':broad,'sourceTriangleAABBPreselectedPairs':narrow,'sameTriangleContactsAlreadyPresent':existing,'newIntendedAssignedParentTriangleContacts':assigned_new,'newAssignedParentBeyondFirstThreeRingContacts':farassigned,'newNonassignedTriangleContacts':found,'newNonassignedAxisPairCount':len(newpairs),'newNonassignedExamples':newpairs[:50],'scope':'Actual active old and corrected source fan triangles, axis/triangle AABB broadphase, normalized separating-axis narrowphase with coplanar axes. Assigned parent contacts are physically intended; any nonassigned new triangle contact is reported. Not native triangulation or continuous-between-key collision proof.'}
def local_proof(old,new,delta,st,f):
 # Actual same protected coordinates, rigid within branch, plus measured
 # centreline and actual complete proximal cap centroid coincidence.
 c0=[];c1=[];rad=[];closest=[];n=0;bad=0;maxrel=0.
 centres=[]
 for b,s,t in zip(model.base,model.side,model.nring):
  centres.append(new[b:b+s*t].astype(float).reshape(t,s,3).mean(axis=1))
 for i,k in enumerate(keys):
  p=par[i]
  if p<0 or model.root[i] or model.welded[i] or C.birth_switch(a[k])>f:continue
  u=min(a[k]['seat'],st.reach[keys[p]]);v=C.mapped(model.params[p],st.reach[keys[p]])
  centre=np.array([np.interp(u,v,centres[p][:,j]) for j in range(3)])
  error=float(np.linalg.norm(centre-centres[i][0]));closest.append(error);n+=1
  # Actual local radius of child base compared with old; full source
  # geometry translation preserves the ring/shape, never an oversize join.
  b=model.base[i];s=model.side[i];ov=old[b:b+s].astype(float);nv=new[b:b+s].astype(float)
  orad=np.linalg.norm(ov-ov.mean(0),axis=1);nrad=np.linalg.norm(nv-nv.mean(0),axis=1)
  maxrel=max(maxrel,float(np.max(np.abs(orad-nrad))))
  if error>3e-6:bad+=1
 need(bad==0,'actual measured parent cap-centre seat disagreement')
 return {'frame':f,'actualActiveUnweldedAerialAxesSeatedAtMeasuredParentCentre':n,'actualMaximumSeatCentroidErrorM':max(closest,default=0.),'actualRingRadiusTranslationRoundoffMaximumM':maxrel,'actualProtectedRootScaffoldVerticesUnchanged':int(np.count_nonzero(model.protected)),'actualChangedSourceWoodVertexCount':int(np.count_nonzero(np.any(old!=new,axis=1))),'sourceOldWoodCoordinateSHA256':F(old),'sourceNewWoodCoordinateSHA256':F(new),'actualSharedGraftTranslationsIdentical':True}
dates=C.wood_frames(a);target=[int(x) for x in sys.argv[1:]] if len(sys.argv)>1 else list(dates)
out=[]
for f in target:
 need(f in dates,'exact source date');st=C.roots_at(a,f);old=C.wood_at(a,L,f,st);need(F(old)==previous['expectedSavedWoodPoseFloat32SHA256'][str(f)],'actual prior exact stored source pose')
 new,delta=model.wood_pose(old,st);x=local_proof(old,new,delta,st,f);print(slug,f,'seat',x['actualActiveUnweldedAerialAxesSeatedAtMeasuredParentCentre'],x['actualMaximumSeatCentroidErrorM'],flush=True)
 t=time.monotonic();z=collision_audit(old,new,delta,f);print(slug,f,'pairs',z['movedOwnerPairsWithOverlappingActualSourceBounds'],'new nonassigned',z['newNonassignedAxisPairCount'],'tri contacts',z['newNonassignedTriangleContacts'],'new far assigned',z['newAssignedParentBeyondFirstThreeRingContacts'],'seconds',round(time.monotonic()-t,2),flush=True)
 out.append({'sourceGeometry':x,'collisionEvidence':z})
 p=D/'proof'/('DEFORMED-HOST-GEOMETRY-%04d.json'%f)
 with p.open('x') as h:json.dump(out[-1],h,indent=2,sort_keys=True);h.write('\n')
