#!/usr/bin/env python3
"""Actual complete mature woody global static collision scan of V10.1
whole-primary anatomical source candidate. Conservative BVH, original vs
new paired exact SAT on every potentially contacting changed triangle.
No native/actor/lifecycle acceptance.
"""
import argparse,hashlib,json,sys,time,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from copper_fagus_whole_primary_anchor_search_v10_1 import descendants
from copper_fagus_aerial_collar_surface_search_v5 import FagusSurfaceBridge
from copper_fagus_aerial_collar_local_contact_source_v9_subset import FagusCollarContactRemoval
from copper_beech_lower_bole_collar_source_v4_candidate import FagusLowerBoleCollar
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def unit(v):return v/max(float(np.linalg.norm(v)),1e-15)
class Node:
 __slots__=('lo','hi','left','right','ids','n','changed')
 def __init__(self,idx,lo,hi,ch):
  self.lo=lo[idx].min(0);self.hi=hi[idx].max(0);self.n=len(idx);self.changed=bool(np.any(ch[idx]));self.left=self.right=self.ids=None
  if len(idx)<=48:self.ids=idx;return
  c=(lo[idx]+hi[idx])*.5;axis=int(np.argmax(np.ptp(c,axis=0)));mid=len(idx)//2;order=np.argpartition(c[:,axis],mid);self.left=Node(idx[order[:mid]],lo,hi,ch);self.right=Node(idx[order[mid:]],lo,hi,ch)
def scan(T,active,old,new,exact_sat):
 ids=np.flatnonzero(active);tri=T[ids];a=old[tri].astype(float);b=new[tri].astype(float);alo=a.min(1);ahi=a.max(1);blo=b.min(1);bhi=b.max(1);lo=np.minimum(alo,blo)-1e-9;hi=np.maximum(ahi,bhi)+1e-9;ch=np.any(a!=b,axis=(1,2));root=Node(np.arange(len(tri),dtype=np.int32),lo,hi,ch)
 total=oldcount=newcount=0;newpairs=[];removed=[];leafpairs=0;nodes=0
 stack=[(root,root)]
 while stack:
  A,B=stack.pop();nodes+=1
  if not(A.changed or B.changed) or np.any(A.lo>B.hi) or np.any(A.hi<B.lo):continue
  if A.ids is not None and B.ids is not None:
   leafpairs+=1;ia=A.ids;ib=B.ids;hit=((lo[ia,None]<=hi[ib][None])&(hi[ia,None]>=lo[ib][None])).all(2)&(ch[ia,None]|ch[ib][None])
   if A is B:hit&=ia[:,None]<ib[None,:]
   u,v=np.nonzero(hit);u,v=ia[u],ib[v];keep=~np.any(tri[u,:,None]==tri[v,None,:],axis=(1,2));u,v=u[keep],v[keep];total+=len(u)
   if not len(u):continue
   or0=((alo[u]<=ahi[v]+1e-9)&(ahi[u]>=alo[v]-1e-9)).all(1);nr0=((blo[u]<=bhi[v]+1e-9)&(bhi[u]>=blo[v]-1e-9)).all(1)
   ro=np.zeros(len(u),bool);rn=ro.copy();ro[or0]=exact_sat(a[u[or0]],a[v[or0]]);rn[nr0]=exact_sat(b[u[nr0]],b[v[nr0]])
   oldcount+=int(ro.sum());newcount+=int(rn.sum());newpairs.extend(np.sort(np.stack((ids[u[rn&~ro]],ids[v[rn&~ro]]),1),axis=1).tolist());removed.extend(np.sort(np.stack((ids[u[ro&~rn]],ids[v[ro&~rn]]),1),axis=1).tolist());continue
  if A is B:
   stack.extend(((A.left,A.left),(A.left,A.right),(A.right,A.right)))
  elif B.ids is not None or (A.ids is None and A.n>=B.n):
   stack.extend(((A.left,B),(A.right,B)))
  else:stack.extend(((A,B.left),(A,B.right)))
 return {'actualActiveTriangles':len(ids),'actualChangedTriangles':int(ch.sum()),'actualConservativeBVHNodePairTests':nodes,'actualLeafPairTests':leafpairs,'actualAllPotentialNonadjacentChangedTrianglePairs':total,'actualOldContacts':oldcount,'actualNewContacts':newcount,'actualNewPairs':newpairs,'actualRemovedPairs':removed}
def apply(x,L,tree,rows):
 y=x.copy()
 for r in rows:
  k=r['branch'];mix,amount,blend=r['actualSelectedParameters'];B=FagusSurfaceBridge(L,k,y);d=unit(B.child.mean(0));back=max(0.,-float(((B.E-B.B)@d).min()));shift=unit((1-mix)*B.normal+mix*d)*back*amount;need(np.array_equal(shift,np.asarray(r['actualSelectedShiftWorldM'])),'exact measured selected source shift')
  sub=descendants(tree,k);scope=np.unique(np.concatenate([np.r_[np.arange(L[i][0],L[i][0]+L[i][1]*len(L[i][2])),*(np.asarray(z,int) for z in L.sockets[i]['transitionRings'])] if i in L.sockets else np.arange(L[i][0],L[i][0]+L[i][1]*len(L[i][2])) for i in sub]));rigid=np.setdiff1d(scope,B.scope);old=y[B.scope].copy()
  y[rigid]=(y[rigid].astype(float)+shift).astype('<f4')
  for j,z in enumerate(B.rows):y[z]=(old.reshape(2,-1,3)[j].astype(float)+shift*((j+1)/3.)).astype('<f4')
  if blend:
   Q=FagusSurfaceBridge(L,k,y);y[B.scope]=Q.make((1.2,1.,.025,0.,blend))
 return y
def main():
 tick=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh source proof')
 from build_root_clear_near_groundcover_source_v3 import model,read_keys
 base,faces,terrain,grade,parent,*_=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None));need(H(parent)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2','actual exact root source')
 import cambial_wood as cw
 from host_wind_routes import HostWindRoutes,deformed
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);org=cw.org('copper-beech',sp,tree)
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'));from root_collar_fairing import RootCollarGeometry,exact_sat
 G=RootCollarGeometry(tree,L,faces);T=G.T;TF=G.TF;p4=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V4-CANDIDATE.json';need(H(p4)=='45136eb5b9eaf26983469c263163035e3ff96ee04fa3ace59f923f7195726b56','actual V4 source');q=J(p4)
 pv=HERE/'COPPER-FAGUS-AERIAL-COLLAR-LOCAL-CONTACT-SOURCE-V9-SUBSET-CANDIDATE.json';need(H(pv)=='bae1ed86f41156385598d77305e879e8d33e495316e29ba218238342a3fbfe88','actual V9 full source');v=J(pv);search=HERE/'COPPER-FAGUS-AERIAL-COLLAR-LOCAL-CONTACT-SEARCH-V6-1.json';need(H(search)==v['actualMatureSearchSourceProofSHA256'],'actual exact V9 source mature search')
 p10=HERE/'COPPER-FAGUS-WHOLE-PRIMARY-ANCHOR-SEARCH-V10-1.json';need(H(p10)=='df6586728584f8d8cd961ec48e8dbdb2c733a0ca030a94b5188e8fe538cb509c','actual complete V10.1 local source result');z=J(p10);need(not z['held'] and z['actualLocalContactsRemoved']==179,'actual local source candidate')
 bad=np.unique(T[np.asarray(q['actualV1V2ConflictTriangleIDs'],int)].ravel());protect=np.unique(T[np.isin(T,bad).any(1)].ravel());shape=FagusLowerBoleCollar(tree,L,org,base,cw,protect);old,_=shape.apply(base[282],282);need(F(old)==v['newShapeKeyHashes'][-1]['old'],'actual original V4 source geometry');vv=FagusCollarContactRemoval(L,J(search),{282:old},{213049,213069});old,_=vv.apply(old,282);need(F(old)==z['actualOriginalGeometrySHA256'],'actual V9 mature source');new=apply(old,L,tree,z['actualBranchSearchRows']);need(F(new)==z['actualCandidateMatureGeometrySHA256'],'actual exact V10.1 new whole mature geometry');del base
 active=(G.start[TF]<=282)&(G.end[TF]>282);r=scan(T,active,old,new,exact_sat);print('ACTUAL_FAGUS_V10_GLOBAL_REST',r['actualOldContacts'],r['actualNewContacts'],len(r['actualNewPairs']),flush=True)
 src=a.root/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src';pol=J(src/'TRUE-HOST-WIND-MOTION-POLICY.json');routes=HostWindRoutes(tree,L,meta,pol['actualWindRiskAxes']);need(F(routes.wood_route)==pol['exactWoodRouteFieldSHA256'],'actual original route IDs');controls=read_keys(a.raw,pol['exactControlPoseHashes'],114);st=cw.roots_at(tree,282);c0=routes.control(old,st);c1=routes.control(new,st);need(F(c0)==F(controls[282]),'actual original mature route control coordinates')
 wind=[]
 if not r['actualNewPairs']:
  for f in (282,330,400,540,672):
   a0=deformed(old,routes.wood_route,c0,f);a1=deformed(new,routes.wood_route,c1,f);w=scan(T,active,a0,a1,exact_sat);w['frame']=f;wind.append(w);print('ACTUAL_FAGUS_V10_GLOBAL_WIND',f,w['actualOldContacts'],w['actualNewContacts'],len(w['actualNewPairs']),flush=True)
   if w['actualNewPairs']:break
 out={'kind':'Actual Fagus whole primary anchor complete mature global rest woody contact scan, sampled wind only if rest passes; all affected actor and chronology gates still required, no native/optics','actualV10LocalSourceProofSHA256':H(p10),'actualOldMatureGeometrySHA256':F(old),'actualCandidateMatureGeometrySHA256':F(new),'actualGlobalMatureRest':r,'actualGlobalSampledWind':wind,'actualOldRouteControlSHA256':F(c0),'actualNewRouteControlSHA256':F(c1),'held':bool(r['actualNewPairs'] or any(w['actualNewPairs'] for w in wind)),'nativeStarted':False,'wallSeconds':round(time.monotonic()-tick,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),not out['held'],flush=True)
if __name__=='__main__':main()
