#!/usr/bin/env python3
"""Measured mature Fagus primary cambial-anchor correction with distributed
proximal centerline fade and exact child aperture inherited movement.
Preserves most crown position; strict no-new proximal and previously failed
228 actual cross-primary pair screens. Full global and actor chronology remain.
"""
import argparse,hashlib,json,sys,time,types,itertools
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from copper_fagus_whole_primary_anchor_search_v10_1 import descendants
from copper_fagus_aerial_collar_surface_search_v5 import FagusSurfaceBridge
from copper_fagus_aerial_collar_local_contact_source_v9_subset import FagusCollarContactRemoval
from copper_beech_lower_bole_collar_source_v4_candidate import FagusLowerBoleCollar
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def unit(v):return v/max(float(np.linalg.norm(v)),1e-15)
def ease(q):q=np.clip(q,0.,1.);return q*q*(3.-2.*q)
def subtree_scope(L,tree,k):
 return np.unique(np.concatenate([np.r_[np.arange(L[i][0],L[i][0]+L[i][1]*len(L[i][2])),*(np.asarray(r,int) for r in L.sockets[i]['transitionRings'])] if i in L.sockets else np.arange(L[i][0],L[i][0]+L[i][1]*len(L[i][2])) for i in descendants(tree,k)]))
class DistributedPrimary:
 def __init__(self,x,L,tree,cw,row):
  self.L=L;self.tree=tree;self.cw=cw;self.k=k=row['branch'];self.row=row;self.B=FagusSurfaceBridge(L,k,x);b,n,t=L[k];self.b=b;self.n=n;self.t=np.asarray(t);self.ring=np.arange(b,b+n*len(t)).reshape(-1,n)
  centers=x[self.ring].astype(float).mean(1);self.arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(centers,axis=0),axis=1))];need(self.arc[-1]>self.arc[3]>0.,'actual measured proximal and full primary axis arcs')
  mix,amount,blend=row['actualSelectedParameters'];d=unit(self.B.child.mean(0));back=max(0.,-float(((self.B.E-self.B.B)@d).min()));self.shift=unit((1-mix)*self.B.normal+mix*d)*back*amount;need(np.array_equal(self.shift,np.asarray(row['actualSelectedShiftWorldM'])),'actual prior mature local selected anchor shift exact')
  self.blend=blend;self.children=sorted(k0 for k0,r in tree.items() if r['host']==k and not r['root']);self.childscope={k0:subtree_scope(L,tree,k0) for k0 in self.children};self.scope=np.unique(np.r_[self.B.scope,self.ring.ravel(),*[v for v in self.childscope.values()]]);self.local=np.unique(np.r_[self.B.scope,self.ring[:4].ravel()])
 def make(self,x,length_fraction):
  plateau=self.arc[3];end=plateau+length_fraction*(self.arc[-1]-plateau);w=1.-ease((self.arc-plateau)/max(end-plateau,1e-9));shift=self.shift
  y=x.copy();y[self.ring]=(x[self.ring].astype(float)+w[:,None,None]*shift[None,None,:]).astype('<f4')
  # Actual immediate descendant receives the interpolated host material
  # displacement, not the full scaffold correction. Welded child boundary
  # uses same indexed moved parent points; its transition rings blend exact
  # parent vertex displacement into the child's coherent subtree movement.
  childrows=[]
  for k in self.children:
   r=self.tree[k];u=float(r['seat']);j=int(np.clip(np.searchsorted(self.t,u,'right')-1,0,len(self.t)-2));tau=float(np.clip((u-self.t[j])/max(self.t[j+1]-self.t[j],1e-15),0,1));childshift=shift*((1-tau)*w[j]+tau*w[j+1]);scope=self.childscope[k]
   if np.any(childshift):
    y[scope]=(x[scope].astype(float)+childshift).astype('<f4')
    if k in self.L.sockets:
     sock=self.L.sockets[k];boundary=np.asarray(sock['boundary'],int);bd=y[boundary].astype(float)-x[boundary].astype(float)
     for i,ring in enumerate(sock['transitionRings']):
      s=(i+1)/3.;y[ring]=(x[ring].astype(float)+(1-s)*bd+s*childshift).astype('<f4')
   childrows.append({'child':k,'actualParentRingBracket':[j,j+1],'actualParentSeat':u,'actualInheritedShiftM':float(np.linalg.norm(childshift))})
  # Same measured mature local successful primary root correction, now
  # only proximal shaft has full shift and the rest of the crown fades.
  prev=x[self.B.scope].copy()
  for j,r in enumerate(self.B.rows):y[r]=(prev.reshape(2,-1,3)[j].astype(float)+shift*((j+1)/3.)).astype('<f4')
  if self.blend:
   p=FagusSurfaceBridge(self.L,self.k,y);y[p.scope]=p.make((1.2,1.,.025,0.,self.blend))
  return y,{'actualFadeEndArcM':float(end),'actualPrimaryArcM':float(self.arc[-1]),'actualFullShiftProximalArcM':float(plateau),'actualChildInheritedShifts':childrows}
def main():
 tick=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh source candidate diagnostic')
 from build_root_clear_near_groundcover_source_v3 import model
 base,faces,terrain,grade,parent,*_=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None));need(H(parent)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2','actual original root source')
 import cambial_wood as cw
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);org=cw.org('copper-beech',sp,tree)
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'));from root_collar_fairing import RootCollarGeometry,exact_sat
 G=RootCollarGeometry(tree,L,faces);T=G.T;TF=G.TF;p4=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V4-CANDIDATE.json';need(H(p4)=='45136eb5b9eaf26983469c263163035e3ff96ee04fa3ace59f923f7195726b56','actual exact V4 source');q=J(p4)
 v9=HERE/'COPPER-FAGUS-AERIAL-COLLAR-LOCAL-CONTACT-SOURCE-V9-SUBSET-CANDIDATE.json';need(H(v9)=='bae1ed86f41156385598d77305e879e8d33e495316e29ba218238342a3fbfe88','actual exact V9 source');r=J(v9);ps=HERE/'COPPER-FAGUS-AERIAL-COLLAR-LOCAL-CONTACT-SEARCH-V6-1.json';need(H(ps)==r['actualMatureSearchSourceProofSHA256'],'actual V9 local source')
 p10=HERE/'COPPER-FAGUS-WHOLE-PRIMARY-ANCHOR-SEARCH-V10-1.json';need(H(p10)=='df6586728584f8d8cd961ec48e8dbdb2c733a0ca030a94b5188e8fe538cb509c','actual prior local contact zero source');z=J(p10)
 h=HERE/'COPPER-FAGUS-WHOLE-PRIMARY-ANCHOR-GLOBAL-STATIC-V10-2.json';need(H(h)=='f8f13bffe8bd99401a41c69b554375063916307b4bc3436ae43b003035878687','actual prior global contact hold');held=J(h);failed0=np.asarray(held['actualGlobalMatureRest']['actualNewPairs'],int);need(len(failed0)==228,'actual exact prior cross-primary new pair roster')
 second=HERE/'COPPER-FAGUS-MATURE-DISTRIBUTED-PRIMARY-GLOBAL-STATIC-V13-1.json';need(H(second)=='a301dcbc1aad9ee3de40bc8425de55abf405dd946c87ac2d0db5ecf3fcdc5303','actual second distributed source global new-contact hold');hh=J(second);failed1=np.asarray(hh['actualGlobalMatureRest']['actualNewPairs'],int);need(hh['held'] and len(failed1)==74,'actual measured distinct 74 globally new V13 pairs')
 failed=np.unique(np.r_[failed0,failed1],axis=0);need(len(failed)==302,'actual exact combined prior global failed pairs')
 bad=np.unique(T[np.asarray(q['actualV1V2ConflictTriangleIDs'],int)].ravel());protect=np.unique(T[np.isin(T,bad).any(1)].ravel());v4=FagusLowerBoleCollar(tree,L,org,base,cw,protect);old,_=v4.apply(base[282],282);need(F(old)==r['newShapeKeyHashes'][-1]['old'],'actual V4 mature');v=FagusCollarContactRemoval(L,J(ps),{282:old},{213049,213069});old,_=v.apply(old,282);need(F(old)==z['actualOriginalGeometrySHA256'],'actual V9 mature source');del base
 shapes=[DistributedPrimary(old,L,tree,cw,p) for p in z['actualBranchSearchRows']];active=(G.start[TF]<=282)&(G.end[TF]>282);local=np.unique(np.concatenate([s.local for s in shapes]));loc=np.flatnonzero(active&np.isin(T,local).any(1));alltri=old[T].astype(float);lo=alltri.min(1);hi=alltri.max(1);lim=max(np.linalg.norm(s.shift) for s in shapes)+2e-6;near=np.unique(np.r_[loc,np.flatnonzero(active&((lo<=hi[loc].max(0)+2*lim)&(hi>=lo[loc].min(0)-2*lim)).all(1))])
 # Exact local nonadjacent contact roster, plus all actual prior failed
 # cross-primary pairs. Candidate must satisfy both; full global pending.
 def local_contact(x):
  A=x[T[loc]].astype(float);C=x[T[near]].astype(float);al=A.min(1);ah=A.max(1);cl=C.min(1);ch=C.max(1);got=set()
  for i in range(0,len(loc),48):
   u,v=np.nonzero(((al[i:i+48,None]<=ch[None]+1e-9)&(ah[i:i+48,None]>=cl[None]-1e-9)).all(2));ii=loc[u+i];jj=near[v];keep=~np.any(T[ii,:,None]==T[jj,None,:],axis=(1,2));u,v,ii,jj=u[keep],v[keep],ii[keep],jj[keep];yes=exact_sat(A[u+i],C[v]);got.update(tuple(sorted((int(a),int(b)))) for a,b in zip(ii[yes],jj[yes]))
  return got
 def prior_failed(x):return exact_sat(x[T[failed[:,0]]].astype(float),x[T[failed[:,1]]].astype(float))
 baseline=local_contact(old);need(not prior_failed(old).any(),'actual prior failed pair roster originally contact-free')
 best=None;negative=None;valid=0;hist={}
 ownerdiag=HERE/'COPPER-FAGUS-V13-GLOBAL-NEW-PAIR-OWNER-DIAGNOSTIC.json';need(H(ownerdiag)=='2012447acb2354f8940f491daa0dcc050a3ca7de80bbc034106110c2e0168815','actual V13 owner-cause source diagnosis');od=J(ownerdiag);need(od['actualPrimaryGroupHistogram']=={'arm/02':50,'arm/02 | arm/04':24},'actual all 74 new pairs arm02 related')
 arm2=shapes[1];need(arm2.k=='arm/02','actual target primary axis');child=L.sockets['arm/02/00'];boundary=np.asarray(child['boundary'],int);prot=np.unique(np.r_[boundary,T[np.isin(T,boundary).any(1)].ravel()]);parentprot=np.intersect1d(prot,arm2.ring.ravel());first=int(np.min((parentprot-arm2.b)//arm2.n));need(first>=4,'actual first child fan after full shifted local proximal rings');plateau=float(arm2.arc[3]);limit=float(arm2.arc[first]);frac=(limit-plateau)/(arm2.arc[-1]-plateau);need(frac>0.,'actual free source arc before first child fan')
 targeted=sorted(set([float(frac*m) for m in (.45,.65,.85,1.)]+[.10,.12,.16,.20,.32]))
 for f in [(0.12,z,0.12) for z in targeted]:
  x=old.copy();metrics=[]
  for shape,zf in zip(shapes,f):
   x,m=shape.make(x,zf);metrics.append(m)
  c0=old[arm2.ring].astype(float).mean(1);c1=x[arm2.ring].astype(float).mean(1);forward=bool(np.all(np.sum(np.diff(c0,axis=0)*np.diff(c1,axis=0),axis=1)>0.));childfan=bool(np.array_equal(old[parentprot],x[parentprot]));got=local_contact(x);extra=got-baseline;known=prior_failed(x);bend=max(np.linalg.norm(shape.shift)/(zf*(shape.arc[-1]-shape.arc[3])) for shape,zf in zip(shapes,f));score=(len(extra)+int(known.sum()),len(got),float(bend),sum(f));hist[score[0]]=hist.get(score[0],0)+1
  record=(score,f,metrics,F(x),sorted(extra),failed[known].tolist(),sorted(baseline-got))
  if negative is None or score<negative[0]:negative=record
  if not extra and not known.any() and forward and childfan:
   valid+=1
   if best is None or score<best[0]:best=record
  print('FAGUS_DISTRIBUTED_CENTRAL_ANCHOR',f,len(extra),int(known.sum()),len(got),flush=True)
 def row(z):
  if z is None:return None
  score,f,ms,h,extra,known,removed=z
  return {'actualScore':list(score),'actualDistributedFadeFractions':list(f),'actualBranchGeometryMetrics':ms,'actualCandidateGeometrySHA256':h,'actualNewLocalContacts':extra,'actualKnownPriorGlobalFailedPairsRetained':known,'actualRemovedLocalContacts':removed}
 out={'kind':'Actual Fagus mature V13.3 targeted arm02 proximal fade before real first child aperture/fan, other primary anchors exact prior selected: actual proximal local and all previously observed global failed pair screen, new global/actor chronology still pending, no native/optics','actualV10LocalSourceSHA256':H(p10),'actualV10GlobalHoldSHA256':H(h),'actualV13GlobalHoldSHA256':H(second),'actualV13OwnerCauseSHA256':H(ownerdiag),'actualTargetFirstChildProtectedParentRing':first,'actualFadeMaximumBeforeExactChildFanFraction':float(frac),'actualSelectedRequiresExactFirstChildFanAndForwardAxis':True,'actualParentV9SourceSHA256':H(v9),'actualOriginalGeometrySHA256':F(old),'actualOriginalLocalContacts':len(baseline),'actualPriorFailedPairsScreened':len(failed),'actualCandidateCount':sum(hist.values()),'actualValidCandidateCount':valid,'actualCandidateHistogram':{str(k):v for k,v in sorted(hist.items())},'actualSelected':row(best),'actualBestNegative':row(negative),'held':best is None,'nativeStarted':False,'wallSeconds':round(time.monotonic()-tick,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),not out['held'],flush=True)
if __name__=='__main__':main()
