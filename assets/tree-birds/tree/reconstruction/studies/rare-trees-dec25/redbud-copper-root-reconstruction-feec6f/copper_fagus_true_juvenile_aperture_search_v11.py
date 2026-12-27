#!/usr/bin/env python3
"""Actual Fagus true juvenile aperture reparameterization search.
The fixed mature host grid opening is narrowed on the original measured host
surface; child origin and complete subtree are transported coherently; a real
scaled saddle joins the same indexed edge rosters. Source diagnostic only.
No native, global chronology, actor or detached transfer acceptance.
"""
import argparse,hashlib,json,sys,time,types,itertools
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from copper_fagus_aerial_collar_surface_search_v5 import FagusSurfaceBridge
from copper_fagus_whole_primary_anchor_search_v10_1 import descendants
from copper_beech_lower_bole_collar_source_v4_candidate import FagusLowerBoleCollar
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def unit(v):return v/max(float(np.linalg.norm(v)),1e-15)
class JuvenileSocket:
 def __init__(self,x,L,tree,k):
  self.L=L;self.tree=tree;self.k=k;self.B=FagusSurfaceBridge(L,k,x)
  s=L.sockets[k];bs,ns,ts=L['stem'];b,n,t=L[k];self.b=b;self.n=n;self.t=t
  # Interior host grid plus actual perimeter; no neighboring socket material
  # point is touched. Outer adjacent faces stretch monotonically over same
  # true host surface since all lattice coordinates remain ordered.
  lo=self.B.uv.min(0).astype(int);hi=self.B.uv.max(0).astype(int)
  uv=np.asarray([(u,v) for u in range(lo[0],hi[0]+1) for v in range(lo[1],hi[1]+1)],float);self.hostuv=uv;self.hostids=np.asarray([bs+int(u)*ns+(int(v)+self.B.j0)%ns for u,v in uv],int)
  self.boundary=np.asarray(s['boundary'],int);need(set(self.boundary)<=set(self.hostids),'all actual host aperture boundary points included')
  for j,r in L.sockets.items():
   if j!=k and r['host']=='stem':need(not set(self.hostids)&set(r['boundary']),'no other stem socket boundary changed')
  sub=descendants(tree,k);need(all(not tree[i]['root'] for i in sub),'actual aerial only subtree')
  self.subtree=np.unique(np.concatenate([np.r_[np.arange(L[i][0],L[i][0]+L[i][1]*len(L[i][2])),*(np.asarray(r,int) for r in L.sockets[i]['transitionRings'])] if i in L.sockets else np.arange(L[i][0],L[i][0]+L[i][1]*len(L[i][2])) for i in sub]));self.rigid=np.setdiff1d(self.subtree,self.B.scope);self.scope=np.unique(np.r_[self.hostids,self.subtree]);self.local=np.unique(np.r_[self.hostids,self.B.scope,np.arange(b,b+n*min(4,len(t)))])
  self.childcenter=x[b:b+n].astype(float).mean(0);self.childtangent=unit(self.B.child.mean(0));self.BR=self.B.R
  Q=self.B.Q;uv0=self.B.center;endpoints=self.B.patch(np.asarray([[lo[0],uv0[1]],[hi[0],uv0[1]],[uv0[0],lo[1]],[uv0[0],hi[1]]]))
  self.semiaxes=np.asarray([np.linalg.norm(endpoints[1]-endpoints[0])*.5,np.linalg.norm(endpoints[3]-endpoints[2])*.5]);need(np.min(self.semiaxes)>1e-6,'actual host surface aperture physical widths')
 def make(self,x,param):
  ratio,normalOffset,axialOffset,curvature=param
  # Actual branch radius and measured obliquity drive a small juvenile
  # aperture with circular/elliptical growth; no generic fixed collar.
  ob=max(.25,float(self.childtangent@self.B.normal));target=self.BR*ratio*np.asarray([min(2.,1/np.sqrt(ob)),1.]);scale=np.minimum(1.,target/self.semiaxes);need(np.all(scale>0.),'strict monotone host material mapping')
  y=x.copy();uv=self.B.center[None,:]+(self.hostuv-self.B.center[None,:])*scale[None,:];y[self.hostids]=self.B.patch(uv).astype('<f4')
  # Place the first new shaft at the actual current material surface
  # rather than at the centre of a mature socket. All descendants retain
  # their exact intrinsic woody shape and require later actor transfer.
  targetcenter=self.B.Q+self.B.normal*self.BR*normalOffset+self.childtangent*self.BR*axialOffset
  shift=targetcenter-self.childcenter;y[self.rigid]=(x[self.rigid].astype(float)+shift).astype('<f4')
  B=FagusSurfaceBridge(self.L,self.k,y);delta=B.E-B.B;normal=B.normal
  # True shared saddle between two measured tissue surfaces, with
  # restrained tangent curvature and no independent ring/cuff.
  tangent=delta-normal[None,:]*(delta@normal)[:,None];travel=np.linalg.norm(delta,axis=1)
  C0=B.B+curvature*tangent+normal[None,:]*(.025*B.R);C1=B.E-B.child*travel[:,None]*curvature
  for j,r in enumerate(B.rows):
   z=(j+1)/3.;w=1-z;y[r]=(w**3*B.B+3*w*w*z*C0+3*w*z*z*C1+z**3*B.E).astype('<f4')
  metrics={'actualShrunkHostApertureSemiaxesM':(self.semiaxes*scale).tolist(),'actualHostMaterialScale':scale.tolist(),'actualSubtreeShiftWorldM':shift.tolist(),'actualTransitionRadiusToShaftRatio':max(float(np.linalg.norm(y[r].astype(float)-y[r].astype(float).mean(0),axis=1).mean()/B.R) for r in B.rows),'actualFirstShaftRadiusM':B.R}
  return y,metrics
def search(x,L,tree,G,k,frame):
 from root_collar_fairing import exact_sat
 B=JuvenileSocket(x,L,tree,k);T=G.T;TF=G.TF;act=(G.start[TF]<=frame)&(G.end[TF]>frame);loc=np.flatnonzero(np.isin(T,B.local).any(1)&act);need(len(loc)>0,'actual local affected active host and branch triangles')
 params=list(itertools.product((1.35,1.65,2.05,2.6,3.2),(-.15,.20,.55),(.5,1.0,1.6),(.20,.36)))
 # all source local candidate geometry changes are derived from the real
 # aperture; conservative near selection includes every possible shifted
 # branch descendant triangle and actual original local host neighborhood.
 maxshift=float(np.linalg.norm(B.B.Q-B.childcenter))+B.BR*3.;alltri=x[T].astype(float);lo=alltri.min(1);hi=alltri.max(1);m=max(maxshift,float(np.max(B.semiaxes)))+1e-6;near=np.unique(np.r_[loc,np.flatnonzero(act&((lo<=hi[loc].max(0)+2*m)&(hi>=lo[loc].min(0)-2*m)).all(1))])
 def pairs(y):
  A=y[T[loc]].astype(float);C=y[T[near]].astype(float);al=A.min(1);ah=A.max(1);cl=C.min(1);ch=C.max(1);out=set()
  for i in range(0,len(loc),48):
   u,v=np.nonzero(((al[i:i+48,None]<=ch[None]+1e-9)&(ah[i:i+48,None]>=cl[None]-1e-9)).all(2));ii=loc[u+i];jj=near[v];keep=~np.any(T[ii,:,None]==T[jj,None,:],axis=(1,2));u,v,ii,jj=u[keep],v[keep],ii[keep],jj[keep];yes=exact_sat(A[u+i],C[v]);out.update(tuple(sorted((int(a),int(b)))) for a,b in zip(ii[yes],jj[yes]))
  return out
 old=pairs(x);oldRatio=max(float(np.linalg.norm(x[r].astype(float)-x[r].astype(float).mean(0),axis=1).mean()/B.BR) for r in B.B.rows)
 best=None;hist={};valid=0
 for p in params:
  y,m=B.make(x,p);got=pairs(y);nh=len(got-old);hist[nh]=hist.get(nh,0)+1
  if nh:continue
  valid+=1;rank=(len(got),m['actualTransitionRadiusToShaftRatio'],float(np.linalg.norm(m['actualSubtreeShiftWorldM'])))
  if best is None or rank<best[0]:best=(rank,p,m,F(y),sorted(old-got))
 r={'branch':k,'frame':frame,'actualOriginalHostApertureSemiaxesM':B.semiaxes.tolist(),'actualOriginalFirstShaftRadiusM':B.BR,'actualOriginalTransitionToFirstShaftRatio':oldRatio,'actualOriginalLocalContacts':len(old),'actualTrials':len(params),'actualNoNewLocalTrialCount':valid,'actualNewPairCountHistogram':{str(k):v for k,v in sorted(hist.items())},'actualSelectedParameters':list(best[1]) if best else None,'actualSelectedMetrics':best[2] if best else None,'actualSelectedGeometrySHA256':best[3] if best else None,'actualSelectedLocalContacts':best[0][0] if best else None,'actualRemovedPairs':best[4] if best else None,'actualMovedHostMaterialVertexIDs':B.hostids.tolist(),'actualSubtreeVertexCount':len(B.subtree)}
 print('ACTUAL_FAGUS_JUVENILE_APERTURE_SEARCH',k,frame,oldRatio,len(old),valid,r['actualSelectedMetrics'],flush=True);return r
def main():
 tick=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh source diagnostic')
 from build_root_clear_near_groundcover_source_v3 import model
 base,faces,terrain,grade,parent,*_=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None));need(H(parent)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2','actual original four-sector source')
 import cambial_wood as cw
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);org=cw.org('copper-beech',sp,tree)
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'));from root_collar_fairing import RootCollarGeometry
 G=RootCollarGeometry(tree,L,faces);T=G.T;p4=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V4-CANDIDATE.json';need(H(p4)=='45136eb5b9eaf26983469c263163035e3ff96ee04fa3ace59f923f7195726b56','actual exact V4 source');q=J(p4);expected={r['frame']:r['new'] for r in q['newShapeKeyHashes']}
 diag=HERE/'COPPER-FAGUS-JUVENILE-BRANCH-EMERGENCE-DIAGNOSTIC-V1.json';need(H(diag)=='8c219df61031e8ec32c312a8793d4feae29a30beb610edcf1f956ed5a16d2249','actual huge juvenile aperture diagnosis')
 bad=np.unique(T[np.asarray(q['actualV1V2ConflictTriangleIDs'],int)].ravel());protect=np.unique(T[np.isin(T,bad).any(1)].ravel());v4=FagusLowerBoleCollar(tree,L,org,base,cw,protect)
 selected=[(k,L.sockets[k]['switch']) for k in ('arm/01','arm/02','arm/03')];results=[]
 for k,fr in selected:
  x,_=v4.apply(base[fr],fr);need(F(x)==expected[fr],'actual exact source birth frame');results.append(search(x,L,tree,G,k,fr))
 out={'kind':'Actual juvenile Fagus source true small measured host aperture reparameterization and whole primary anchor seated outside bark; local birth-pose contact search only, actor/whole-world/chronological proof not yet performed; native and optics pending','actualV4SourceProofSHA256':H(p4),'actualJuvenileRootCauseDiagnosticSHA256':H(diag),'actualBirthPoseSearchRows':results,'actualFullWorldAndActorReplayRequired':True,'held':any(r['actualSelectedParameters'] is None for r in results),'nativeStarted':False,'wallSeconds':round(time.monotonic()-tick,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),not out['held'],flush=True)
if __name__=='__main__':main()
