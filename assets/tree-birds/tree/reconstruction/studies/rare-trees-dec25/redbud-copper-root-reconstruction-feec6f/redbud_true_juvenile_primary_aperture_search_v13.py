#!/usr/bin/env python3
"""Actual Cercis canadensis Redbud newborn primary branch source aperture search.
Uses actual species-specific measured 1.7–2.0mm shoot radii, actual host/shaft
ratio and high normal direction dot, true aperture host surface reparameterization.
Strict no-new local source birth pairs; full life/actor/native optics pending.
"""
import argparse,hashlib,json,sys,time,types,itertools
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from copper_fagus_true_juvenile_aperture_search_v11 import JuvenileSocket
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def search(x,L,tree,G,k,frame,source,org):
 from root_collar_fairing import exact_sat
 B=JuvenileSocket(x,L,tree,k);need(abs(B.BR-source['actualFirstShaftRadiusM'])<1e-10 and source['actualFirstShaftDirectionNormalDot']>.9,'actual Redbud measured newborn shoot dimensions and outward angle')
 T=G.T;TF=G.TF;act=(G.start[TF]<=frame)&(G.end[TF]>frame);loc=np.flatnonzero(np.isin(T,B.local).any(1)&act)
 maxshift=float(np.linalg.norm(B.B.Q-B.childcenter))+B.BR*3.;tri=x[T].astype(float);lo=tri.min(1);hi=tri.max(1);lim=max(maxshift,float(np.max(B.semiaxes)))+1e-6;near=np.unique(np.r_[loc,np.flatnonzero(act&((lo<=hi[loc].max(0)+2*lim)&(hi>=lo[loc].min(0)-2*lim)).all(1))])
 def pairs(y):
  A=y[T[loc]].astype(float);C=y[T[near]].astype(float);al=A.min(1);ah=A.max(1);cl=C.min(1);ch=C.max(1);out=set()
  for i in range(0,len(loc),48):
   u,v=np.nonzero(((al[i:i+48,None]<=ch[None]+1e-9)&(ah[i:i+48,None]>=cl[None]-1e-9)).all(2));ii=loc[u+i];jj=near[v];keep=~np.any(T[ii,:,None]==T[jj,None,:],axis=(1,2));u,v,ii,jj=u[keep],v[keep],ii[keep],jj[keep];yes=exact_sat(A[u+i],C[v]);out.update(tuple(sorted((int(a),int(b)))) for a,b in zip(ii[yes],jj[yes]))
  return out
 old=pairs(x);best=None;hist={};valid=0
 # Actual Redbud primary shoots are almost normal to host surface (dot
 # .96–.99), so near-circular smaller aperture and restrained root offset.
 ratios=(1.2,1.45,1.7,2.05,2.5);offsets=(.20,.45,.7);axial=(.45,.85,1.25);curve=(.20,.34)
 for param in itertools.product(ratios,offsets,axial,curve):
  y,m=B.make(x,param);got=pairs(y);nn=len(got-old);hist[nn]=hist.get(nn,0)+1
  if nn:continue
  valid+=1;rank=(len(got),m['actualTransitionRadiusToShaftRatio'],float(np.linalg.norm(m['actualSubtreeShiftWorldM'])))
  if best is None or rank<best[0]:best=(rank,param,m,F(y),sorted(old-got))
 owner=[float(r['birth']) for rows in org.values() for r in rows if r['owner']==k]
 row={'branch':k,'frame':frame,'actualOriginalGeometrySHA256':F(x),'actualOriginalHostRadiusM':source['actualHostRadiusM'],'actualOriginalFirstShaftRadiusM':B.BR,'actualOriginalTransitionShaftRatio':source['actualTransitionShaftRadiusRatio'],'actualOriginalLocalContacts':len(old),'actualCandidateTrialCount':sum(hist.values()),'actualNoNewLocalCandidateCount':valid,'actualNewPairCountHistogram':{str(k):v for k,v in sorted(hist.items())},'actualOwnerEarliestBirth':min(owner) if owner else None,'actualSelectedParameters':list(best[1]) if best else None,'actualSelectedMetrics':best[2] if best else None,'actualSelectedGeometrySHA256':best[3] if best else None,'actualRemovedLocalPairs':best[4] if best else None,'actualSelectedLocalContacts':best[0][0] if best else None}
 print('ACTUAL_REDBUD_NEWBORN_PRIMARY_APERTURE',k,frame,source['actualTransitionShaftRadiusRatio'],len(old),valid,row['actualSelectedMetrics'],flush=True);return row
def main():
 tick=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','wood-csv','diag','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--diag-sha',required=True);a=p.parse_args();need(not a.out.exists() and H(a.diag)==a.diag_sha,'exact actual Redbud juvenile root cause');
 diag=J(a.diag);from build_root_clear_near_groundcover_source_v3 import model
 base,faces,terrain,grade,parent,*_=model(types.SimpleNamespace(root=a.root,species='rising-sun-redbud',raw=a.raw,wood_csv=a.wood_csv));need(H(parent)=='f953fe352be45be531d6922503fd6ab644c90cd5be8ad106c91168482aaad449','actual exact four-buttress source')
 import cambial_wood as cw
 from root_collar_fairing import RootCollarGeometry
 sp,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);org=cw.org('rising-sun-redbud',sp,tree);G=RootCollarGeometry(tree,L,faces)
 p10=HERE/'REDBUD-PHYSICAL-BARK-RELIEF-SOURCE-V10-COLLAR-CANDIDATE.json';pr=HERE/'REDBUD-ROOT03-CREST-TAPER-SOURCE-V3-CANDIDATE.json';need(H(p10)==diag['actualV10SourceProofSHA256'] and H(pr)==diag['actualRoot03TaperProofSHA256'],'actual exact earlier V10/root03 source gates')
 e0={r['frame']:r['new'] for r in J(p10)['newShapeKeyHashes']};e1={r['frame']:r['new'] for r in J(pr)['newShapeKeyHashes']};rows=[]
 for k in ('arm/00','arm/01','arm/02','arm/03'):
  frame=L.sockets[k]['switch'];x=base[frame];need(F(x)==e0[frame]==e1[frame],'actual exact early source geometry unchanged by later V10/root03 mature source');r=[z for z in diag['actualPrimaryBirthMatureMeasurements'] if z['branch']==k and z['frame']==frame][0];rows.append(search(x,L,tree,G,k,frame,r,org))
 out={'kind':'Actual Redbud source tiny newborn primary aperture shape birth trials using measured native-derived species-specific shoot dimensions, actual local no-new gate, chronology/global/actor/native optics not yet accepted','actualMeasuredRedbudGeometryDiagnosticSHA256':H(a.diag),'actualOriginalFourButtressSourceSHA256':H(parent),'actualBirthSearchRows':rows,'actualFullLifecycleAndActorProofRequired':True,'held':any(r['actualSelectedParameters'] is None for r in rows),'nativeStarted':False,'wallSeconds':round(time.monotonic()-tick,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),not out['held'],flush=True)
if __name__=='__main__':main()
