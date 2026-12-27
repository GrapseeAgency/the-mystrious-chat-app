#!/usr/bin/env python3
"""Measured Fagus major primary-anchor source diagnostic; rigid whole mature subtree shifts
preserve intrinsic woody material geometry, but require all actual actor-seat transfers,
full world chronology/wind/grade and native proof before any author.
"""
import argparse,hashlib,json,sys,time,types,itertools
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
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
def descendants(tree,k):
 d={k}
 while True:
  y={n for n,r in tree.items() if r.get('host') in d}
  if y<=d:return sorted(d)
  d.update(y)
def search(x,L,tree,G,k):
 from root_collar_fairing import exact_sat
 B=FagusSurfaceBridge(L,k,x);b,n,t=L[k];rootset=descendants(tree,k);need(all(not tree[i]['root'] for i in rootset),'only actual aerial branch descendants, original ground/uprooted axes excluded')
 subtree=np.unique(np.concatenate([np.r_[np.arange(L[i][0],L[i][0]+L[i][1]*len(L[i][2])),*(np.asarray(r,int) for r in L.sockets[i]['transitionRings'])] if i in L.sockets else np.arange(L[i][0],L[i][0]+L[i][1]*len(L[i][2])) for i in rootset]));scope=np.setdiff1d(subtree,B.scope);need(not set(scope)&set(L.sockets[k]['boundary']),'original stem material aperture fixed')
 before=x[scope].copy();collar=x[B.scope].copy();d=unit(B.child.mean(0));back=max(0.,-float(((B.E-B.B)@d).min()));need(back>.2,'actual measured backward axial host/shaft chord')
 local=np.r_[B.scope,np.arange(b,b+n*4)];T=G.T;TF=G.TF;active=(G.start[TF]<=282)&(G.end[TF]>282);loc=np.flatnonzero(active&np.isin(T,local).any(1));need(len(loc)>0,'actual local proximal triangle roster')
 # Conservative source near roster over all candidate local and moving descendant coordinates.
 lim=back*1.2+2e-6;alltri=x[T].astype(float);lo=alltri.min(1);hi=alltri.max(1);mins=lo[loc].min(0)-2*lim;maxs=hi[loc].max(0)+2*lim;near=np.unique(np.r_[loc,np.flatnonzero(active&((lo<=maxs)&(hi>=mins)).all(1))])
 def contacts():
  A=x[T[loc]].astype(float);C=x[T[near]].astype(float);al=A.min(1);ah=A.max(1);cl=C.min(1);ch=C.max(1);found=set()
  for i in range(0,len(loc),48):
   u,v=np.nonzero(((al[i:i+48,None]<=ch[None]+1e-9)&(ah[i:i+48,None]>=cl[None]-1e-9)).all(2));ii=loc[u+i];jj=near[v];keep=~np.any(T[ii,:,None]==T[jj,None,:],axis=(1,2));u,v,ii,jj=u[keep],v[keep],ii[keep],jj[keep];yes=exact_sat(A[u+i],C[v]);found.update(tuple(sorted((int(m),int(n)))) for m,n in zip(ii[yes],jj[yes]))
  return found
 original=contacts();best=(len(original),0.,None,None,original);hist={};valid=0
 for mix,amount,blend in itertools.product((0.,.25,.5,.75,1.),(.2,.35,.5,.7,.9,1.1),(0.,.3,.6)):
  shift=unit((1-mix)*B.normal+mix*d)*back*amount
  x[scope]=(before.astype(float)+shift).astype('<f4')
  for j,r in enumerate(B.rows):x[r]=(collar.reshape(2,-1,3)[j].astype(float)+shift*((j+1)/3.)).astype('<f4')
  if blend:
   Q=FagusSurfaceBridge(L,k,x);x[B.scope]=Q.make((1.2,1.,.025,0.,blend))
  got=contacts();hist[len(got)]=hist.get(len(got),0)+1
  if not(got-original):
   valid+=1;rank=(len(got),float(np.linalg.norm(shift)))
   if rank<best[:2]:best=(*rank,(mix,amount,blend),x[B.scope].copy(),got)
  x[scope]=before;x[B.scope]=collar
 count,mag,par,coll,got=best
 selected_shift=None
 if par is not None:
  mix,amount,blend=par;shift=unit((1-mix)*B.normal+mix*d)*back*amount
  x[scope]=(before.astype(float)+shift).astype('<f4');x[B.scope]=coll;need(contacts()==got,'actual selected local search pair replay');selected_shift=shift.tolist()
 rec={'branch':k,'actualMeasuredOriginalBackwardAxialChordM':back,'actualBranchDescendants':rootset,'actualMovedSubtreeVertexCount':len(scope) if par is not None else 0,'actualLocalTriangleCount':len(loc),'actualNearTriangleCount':len(near),'actualTrials':sum(hist.values()),'actualNoNewLocalTrialCount':valid,'actualOriginalLocalContacts':len(original),'actualSelectedLocalContacts':len(got),'actualRemovedPairs':sorted(original-got),'actualContactHistogram':{str(k):v for k,v in sorted(hist.items())},'actualSelectedParameters':list(par) if par else None,'actualSelectedShiftWorldM':selected_shift,'actualCrownAndActorTransferStillRequired':par is not None}
 print('ACTUAL_FAGUS_WHOLE_PRIMARY_ANCHOR_SEARCH',k,len(original),len(got),sum(hist.values()),valid,selected_shift,flush=True);return rec
def main():
 tick=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh source diagnostic')
 from build_root_clear_near_groundcover_source_v3 import model
 base,faces,terrain,grade,parent,*_=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None));need(H(parent)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2','exact original four-sector root source')
 import cambial_wood as cw
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);org=cw.org('copper-beech',sp,tree)
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'));from root_collar_fairing import RootCollarGeometry
 G=RootCollarGeometry(tree,L,faces);T=G.T;p4=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V4-CANDIDATE.json';need(H(p4)=='45136eb5b9eaf26983469c263163035e3ff96ee04fa3ace59f923f7195726b56','actual V4 source');q=J(p4)
 pp=HERE/'COPPER-FAGUS-AERIAL-COLLAR-LOCAL-CONTACT-SOURCE-V9-SUBSET-CANDIDATE.json';need(H(pp)=='bae1ed86f41156385598d77305e879e8d33e495316e29ba218238342a3fbfe88','actual complete V9 source');v9=J(pp)
 sd=HERE/'COPPER-FAGUS-COLLAR-SADDLE-GEOMETRY-DIAGNOSTIC-V1.json';need(H(sd)=='3e86727404a13022ee3830863643a4c4b5178db092228862a914df3cca619bcd','actual measured saddle cause')
 searchp=HERE/'COPPER-FAGUS-AERIAL-COLLAR-LOCAL-CONTACT-SEARCH-V6-1.json';need(H(searchp)==v9['actualMatureSearchSourceProofSHA256'],'actual mature source selected steps')
 bad=np.unique(T[np.asarray(q['actualV1V2ConflictTriangleIDs'],int)].ravel());protect=np.unique(T[np.isin(T,bad).any(1)].ravel());shape=FagusLowerBoleCollar(tree,L,org,base,cw,protect);mature,_=shape.apply(base[282],282);need(F(mature)==v9['newShapeKeyHashes'][-1]['old'],'actual V4 mature')
 z=FagusCollarContactRemoval(L,J(searchp),{282:mature},{213049,213069});mature,_=z.apply(mature,282);need(F(mature)==v9['newShapeKeyHashes'][-1]['new'],'actual V9 mature');old=mature.copy();del base
 rows=[search(mature,L,tree,G,k) for k in ('arm/01','arm/02','arm/03')]
 for k,r in tree.items():
  if r['root'] or k=='stem':
   b,n,t=L[k];need(np.array_equal(old[b:b+n*len(t)],mature[b:b+n*len(t)]),'original stem and all root axes fixed')
 out={'kind':'Actual Fagus major whole-primary-anchor mature local anatomical search; full-world collision, living actor transfers, route controls and lifecycle proof required before author. No native/optics','actualPriorV9SourceSHA256':H(pp),'actualSaddleDiagnosticSHA256':H(sd),'actualOriginalGeometrySHA256':F(old),'actualCandidateMatureGeometrySHA256':F(mature),'actualLocalContactsRemoved':sum(r['actualOriginalLocalContacts']-r['actualSelectedLocalContacts'] for r in rows),'actualOriginalRootAndStemAxesExact':True,'actualBranchSearchRows':rows,'actualFullWorldAndActorReplayRequired':True,'held':all(r['actualSelectedParameters'] is None for r in rows),'nativeStarted':False,'wallSeconds':round(time.monotonic()-tick,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),out['actualLocalContactsRemoved'],flush=True)
if __name__=='__main__':main()
