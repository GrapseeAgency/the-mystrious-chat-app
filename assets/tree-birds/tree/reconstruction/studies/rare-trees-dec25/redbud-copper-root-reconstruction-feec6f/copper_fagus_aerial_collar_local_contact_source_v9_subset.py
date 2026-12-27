#!/usr/bin/env python3
"""Full actual Fagus contact-removing primary branch collar source from
mature measured small local contact removal search. Actual true host aperture and child shaft,
all root and actor owner axes remain exact. Native source/optics pending.
Maturity rate based on real branch shaft radius, no generic date switch.
"""
import argparse,hashlib,json,sys,time,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from copper_beech_lower_bole_collar_source_v4_candidate import FagusLowerBoleCollar,interp
from copper_fagus_aerial_collar_surface_search_v5 import FagusSurfaceBridge
from copper_fagus_aerial_collar_local_contact_search_v6 import tangential_basis
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def ease(x):
 x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
class FagusCollarContactRemoval:
 def __init__(self,L,search,deck,allowed):
  self.L=L;self.search={r['branch']:r for r in search['actualBranchSearchResults'] if r['actualChangedTransitionVertexCount']>0};need(self.search,'actual mature local contact reduction found')
  self.mapping={};selected=[]
  for k,r in self.search.items():
   p=FagusSurfaceBridge(L,k,deck[282]);old=deck[282][p.scope];new=np.asarray(r['actualMatureNewCoordinates'],dtype='<f4');delta=np.asarray(r['actualMatureDeltaVectorInLocalBasis'],dtype=float);need(F(old)==r['actualOldTransitionGeometrySHA256'] and F(new)==r['actualNewTransitionGeometrySHA256'] and len(new)==len(p.scope) and p.scope.tolist()==r['actualSourceTransitionVertexIDs'] and abs(p.R-r['actualChildShaftRadiusM'])<1e-12,'actual exact measured local mature source correction')
   active=np.flatnonzero(np.any(old!=new,axis=1));need(len(active)==r['actualChangedTransitionVertexCount'],'actual exact selected local changed tissue roster')
   need(np.max(abs((new.astype(float)-old.astype(float))-delta@tangential_basis(p).T))<1e-10,'actual mature local physical displacement recovered from measured real basis')
   active=np.asarray([i for i in active if int(p.scope[i]) in allowed],int)
   selected.extend(p.scope[active].tolist());self.mapping[k]=(active,p.scope[active],new[active],delta[active])
  self.scope=np.asarray(sorted(set(selected)),int);self.outside=np.ones(len(deck[282]),bool);self.outside[self.scope]=False
 def apply(self,x,fr):
  y=x.copy();weights={}
  for k,r in self.search.items():
   b,n,t=self.L[k];shaft=x[b:b+n].astype(float);radius=float(np.linalg.norm(shaft-shaft.mean(0),axis=1).mean());relative=float(radius/r['actualChildShaftRadiusM']);w=float(ease((relative-.35)/.65))*float(ease((fr-226.)/(282.-226.)));weights[k]=w
   if w<=0:continue
   active,ids,mature,delta=self.mapping[k]
   if fr==282:y[ids]=mature;continue
   p=FagusSurfaceBridge(self.L,k,y);disp=(delta@tangential_basis(p).T)*min(1.,relative)*w;y[ids]=(y[ids].astype(float)+disp).astype('<f4')
  need(np.array_equal(x[self.outside],y[self.outside]),'all actual original four-sector root, all host/child shaft owner geometry and other source exact')
  return y,weights
def main():
 start=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','search','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--search-sha',required=True);a=p.parse_args();need(not a.out.exists() and H(a.search)==a.search_sha,'exact actual mature measured candidate and fresh full source proof')
 search=J(a.search);need(search['actualMatureContactsRemoved']>0 and not search['held'] and search['actualAllOriginalRootHostShaftOwnerGeometryExact'] and not search['nativeStarted'],'actual measured mature improvement required')
 held=HERE/'COPPER-FAGUS-AERIAL-COLLAR-LOCAL-CONTACT-SOURCE-V6-1-CANDIDATE.json';need(H(held)=='da023076ef8a4defe68c0a87578a70a66b3b3063696a28137785f5af28368e74','actual early-age source V6.1 hold retained');f=J(held);need(f['held'] and not f['actualAllAffectedRestWindAndGradeClear'] and f['actualContactIntervalWitnesses'][-1]['interval']==[138,148] and len(f['actualContactIntervalWitnesses'][-1]['newContactOrGradeIssues'])==4,'actual diagnosed early immature geometry contacts requiring late physical correction')
 from build_root_clear_near_groundcover_source_v3 import model,read_keys
 base,faces,terrain,grade,proof,*_=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None));need(H(proof)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2','actual original four-sector Fagus root proof')
 import cambial_wood as cw
 from host_wind_routes import HostWindRoutes,wind_offsets,route_residual
 src=a.root/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src';sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'));from root_collar_fairing import RootCollarGeometry,exact_sat
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);org=cw.org('copper-beech',sp,tree);G=RootCollarGeometry(tree,L,faces);T=G.T;TF=G.TF
 p4=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V4-CANDIDATE.json';need(H(p4)==search['actualParentV4SourceProofSHA256']=='45136eb5b9eaf26983469c263163035e3ff96ee04fa3ace59f923f7195726b56','actual earlier full proven Fagus V4 source');q4=J(p4);need(q4['actualAllAffectedRestWindGradeAndContactClear'] and not q4['held'],'actual previous V4 source gate')
 bad=np.unique(T[np.asarray(q4['actualV1V2ConflictTriangleIDs'],int)].ravel());protect=np.unique(T[np.isin(T,bad).any(1)].ravel());v4=FagusLowerBoleCollar(tree,L,org,base,cw,protect);old={};expected={r['frame']:r['new'] for r in q4['newShapeKeyHashes']}
 for f,x in base.items():
  y,w=v4.apply(x,f);need(F(y)==expected[f],'actual exact previous V4 physical key '+str(f));old[f]=y
 del base
 hold2=HERE/'COPPER-FAGUS-AERIAL-COLLAR-LOCAL-CONTACT-SOURCE-V6-2-LATE-CANDIDATE.json';need(H(hold2)=='8b3e1f6d81199348d33101ce91bb50b26c5339610d9ceb37d761e8c3f3369eb9','exact actual late-motion negative hold');q2=J(hold2);need(q2['held'] and not q2['actualAllAffectedRestWindAndGradeClear'],'actual late motion held');
 hold8=HERE/'COPPER-FAGUS-AERIAL-COLLAR-LOCAL-CONTACT-SOURCE-V8-SUBSET-CANDIDATE.json';need(H(hold8)=='c1ad439f2d9f735c6c40c65954616d391837699263a37639cb10726fe2e4a7c8','exact actual V8 later-stage negative hold');q8=J(hold8);need(q8['held'] and len(q8['actualContactIntervalWitnesses'][0]['newContactOrGradeIssues'])==0 and len(q8['actualContactIntervalWitnesses'][1]['newContactOrGradeIssues'])==8,'actual exact V8 later-stage diagnosis');
 conflict_faces=set(i for interval in q2['actualContactIntervalWitnesses']+q8['actualContactIntervalWitnesses'] for row in interval['newContactOrGradeIssues'] for pair in row['new_rest_pairs']+row['new_wind_pairs'] for i in pair);conflict_vertices=set(map(int,T[list(conflict_faces)].ravel()))
 selected_steps=[];allowed=set()
 for r in search['actualBranchSearchResults']:
  for st in r['actualAcceptedSteps']:
   v=set(st['actualMovedVertexIDs']);keep=not (v&conflict_vertices)
   selected_steps.append({'branch':r['branch'],'iteration':st['iteration'],'vertices':sorted(v),'actualLateConflictVertices':sorted(v&conflict_vertices),'candidateRetained':keep})
   if keep:allowed.update(v)
 print('ACTUAL_DIAGNOSED_LATE_CONFLICT_STEP_SUBSET',selected_steps,flush=True)
 if not allowed:
  a.out.write_text(json.dumps({'kind':'Actual Fagus V9 conflict-independent subset held: no mature correction step avoids all measured late-source new contact triangle vertices','actualLatePreviousHoldSHA256':H(hold2),'actualV8LaterStageHoldSHA256':H(hold8),'actualSubsetSteps':selected_steps,'actualAllAffectedRestWindAndGradeClear':False,'held':True,'nativeStarted':False},sort_keys=True,indent=2)+'\n');return
 shape=FagusCollarContactRemoval(L,search,old,allowed);wpol=J(src/'TRUE-HOST-WIND-MOTION-POLICY.json');routes=HostWindRoutes(tree,L,meta,wpol['actualWindRiskAxes']);route=routes.wood_route;need(F(route)==wpol['exactWoodRouteFieldSHA256'],'actual original Copper full routing field')
 controls=read_keys(a.raw,wpol['exactControlPoseHashes'],114);need(all(F(q)==wpol['exactControlPoseHashes'][str(f)] for f,q in controls.items()),'all actual original stored wind source controls')
 ctrl=set()
 for k in routes.targets:
  for j in (k,tree[k]['host']):
   b,n,t=L[j];ctrl.update(range(b,b+n*len(t)))
 axis=np.concatenate([np.arange(b,b+n*len(t)) for k,(b,n,t) in L.items()]);need(not set(map(int,shape.scope))&set(map(int,axis)) and not set(map(int,shape.scope))&ctrl and np.all(route[shape.scope]==0.),'all original actual actor/host/child owner axes, root and control-owner source exact')
 new={};keys=[];changed=set()
 for f,x in old.items():
  y,w=shape.apply(x,f);ii=np.flatnonzero(np.any(x!=y,axis=1));changed.update(map(int,ii));keys.append({'frame':f,'old':F(x),'new':F(y),'actualChangedRows':len(ii),'actualMeasuredBranchMaturityWeights':w});new[f]=y
 ch=np.asarray(sorted(changed),int);need(len(ch)>0 and set(map(int,ch))<=allowed,'actual source motion only conflict-independent chosen mature steps, all owner rings/root unaffected')
 print('ACTUAL_FAGUS_SURFACE_REMOVAL_SOURCE_KEYS',len(ch),F(new[282]),flush=True)
 allLoc=np.flatnonzero(np.isin(T,ch).any(1));dates=list(old)
 def pairs(f0,f1):
  d0=min(dates[-1],f0);d1=min(dates[-1],f1);lo=np.minimum(np.minimum(old[d0],old[d1]),np.minimum(new[d0],new[d1])).astype(float);hi=np.maximum(np.maximum(old[d0],old[d1]),np.maximum(new[d0],new[d1])).astype(float)
  lift=np.clip(hi[:,2]/21.6,0,1)**1.52;young=(1.-np.clip((d0-36.)/55.,0.,1.))*np.clip(hi[:,2]/.34,0,1)**1.64;w=np.column_stack((lift*.204+young*.0068,lift*.072+young*.0034,lift*.008));w+=(route!=0)[:,None]*np.asarray((.43,.16,.017));w+=2e-6;lo-=w;hi+=w
  TL=lo[T].min(1);TH=hi[T].max(1);active=(G.start[TF]<=f1)&(G.end[TF]>f0-1e-6);loc=allLoc[active[allLoc]]
  lower=TL[loc].min(0);upper=TH[loc].max(0);near=np.flatnonzero(active&((TL<=upper)&(TH>=lower)).all(1));answer=[]
  for i in range(0,len(loc),48):
   u,v=np.nonzero(((TL[loc[i:i+48],None]<=TH[near][None])&(TH[loc[i:i+48],None]>=TL[near][None])).all(2));u=loc[u+i];v=near[v];keep=~np.any(T[u,:,None]==T[v,None,:],axis=(1,2));answer.extend(np.sort(np.stack((u[keep],v[keep]),1),axis=1).tolist())
  return np.unique(np.asarray(answer,int).reshape(-1,2),axis=0)
 def touching(x,y,active):
  lo=x.min(1);hi=x.max(1);lb=y.min(1);hb=y.max(1);take=np.flatnonzero(active&((lo<=hb+1e-9)&(hi>=lb-1e-9)).all(1));result=np.zeros(len(x),bool)
  if len(take):result[take]=exact_sat(x[take].astype(float),y[take].astype(float))
  return result
 def wind(x,frame,ids):return (x+(wind_offsets(x,frame)+route_residual(interp(controls,frame),frame)[route[ids].astype(int)])).astype('<f4')
 intervals=[(x,y) for x,y in zip(dates[:-1],dates[1:]) if F(old[x])!=F(new[x]) or F(old[y])!=F(new[y])]+[(282,672)]
 result=[]
 for f0,f1 in intervals:
  pp=pairs(f0,f1);ids=np.unique(np.r_[T[pp.ravel()].ravel(),ch]);A=np.searchsorted(ids,T[pp[:,0]]);B=np.searchsorted(ids,T[pp[:,1]]);ci=np.searchsorted(ids,ch);st=(G.start[TF[pp[:,0]]],G.start[TF[pp[:,1]]]);end=(G.end[TF[pp[:,0]],],G.end[TF[pp[:,1]],]);bad=[];counts=[0,0,0,0];static=f0>=dates[-1]
  if static:
   ox=interp(old,f0,ids);ny=interp(new,f0,ids);allact=np.ones(len(pp),bool);pre=(touching(ox[A],ox[B],allact),touching(ny[A],ny[B],allact))
  for fr in np.arange(f0,f1+.001,.5):
   active=(st[0]<=fr)&(st[1]<=fr)&(end[0]>fr)&(end[1]>fr)
   xr=ox if static else interp(old,fr,ids);yr=ny if static else interp(new,fr,ids);ro,rn=(pre[0]&active,pre[1]&active) if static else (touching(xr[A],xr[B],active),touching(yr[A],yr[B],active))
   x=wind(xr,fr,ids);y=wind(yr,fr,ids);ow=touching(x[A],x[B],active);nw=touching(y[A],y[B],active)
   counts=[u+int(v.sum()) for u,v in zip(counts,(ro,rn,ow,nw))];br=np.flatnonzero(rn&~ro);bw=np.flatnonzero(nw&~ow)
   oldgrade=x[ci,2]-grade(x[ci,0],x[ci,1]);newgrade=y[ci,2]-grade(y[ci,0],y[ci,1]);restold=xr[ci,2]-grade(xr[ci,0],xr[ci,1]);restnew=yr[ci,2]-grade(yr[ci,0],yr[ci,1]);gb=int(np.count_nonzero((oldgrade>=0)!=(newgrade>=0)));restgb=int(np.count_nonzero((restold>=0)!=(restnew>=0)))
   if len(br) or len(bw) or gb or restgb:bad.append({'frame':float(fr),'new_rest_pairs':pp[br].tolist(),'new_wind_pairs':pp[bw].tolist(),'wind_grade_sign_changes':gb,'rest_grade_sign_changes':restgb})
  result.append({'interval':[f0,f1],'actualSweptNonadjacentPairs':len(pp),'half_frames':int(round((f1-f0)*2))+1,'oldNewRestWindCounts':counts,'newContactOrGradeIssues':bad});print('FAGUS_SURFACE_CONTACT_REMOVAL_INTERVAL',f0,f1,len(pp),len(bad),flush=True)
  if bad:break
 complete=len(result)==len(intervals) and all(not x['newContactOrGradeIssues'] for x in result) and result[-1]['oldNewRestWindCounts'][1]<result[-1]['oldNewRestWindCounts'][0] and result[-1]['oldNewRestWindCounts'][3]<result[-1]['oldNewRestWindCounts'][2];delta=np.linalg.norm((new[282]-old[282])[ch].astype(float),axis=1)
 out={'kind':'Actual source Fagus V9 late conflict-independent measured physical collar step subset after exact V4, true branch host/shaft source surface-guided physical shape and measured branch maturity; no native or optical acceptance','actualParentV4SourceProofSHA256':H(p4),'actualPreservedEarlyJuvenileContactHoldSHA256':H(held),'actualLatePhysicalCorrectionStartSourceFrame':226,'actualLatePreviousHoldSHA256':H(hold2),'actualV8LaterStageHoldSHA256':H(hold8),'actualSubsetSteps':selected_steps,'actualOriginalEarlierJuvenileGeometryExact':True,'actualMatureSearchSourceProofSHA256':H(a.search),'actualMatureSearchOldContactReduction':search['actualMatureContactsRemoved'],'actualSelectedTransitionVerticesChanged':len(ch),'actualAllOriginalRootHostShaftOwnerAxesExact':True,'actualAllOriginalWindRouteControlCoordinatesExact':True,'actualAllOriginalActorMaterialOwnerGeometryExact':True,'actualOutsideGeometryExact':int(shape.outside.sum()),'newShapeKeyHashes':keys,'actualAllAffectedRestWindAndGradeClear':complete,'actualHalfFrameSamples':sum(r['half_frames'] for r in result),'actualContactIntervalWitnesses':result,'actualMatureSourceContactReductionCounts':result[-1]['oldNewRestWindCounts'] if complete else None,'held':not complete,'nativeStarted':False,'wallSeconds':round(time.monotonic()-start,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('ACTUAL_FAGUS_FULL_SURFACE_CONTACT_REMOVAL',H(a.out),complete,flush=True)
if __name__=='__main__':main()
