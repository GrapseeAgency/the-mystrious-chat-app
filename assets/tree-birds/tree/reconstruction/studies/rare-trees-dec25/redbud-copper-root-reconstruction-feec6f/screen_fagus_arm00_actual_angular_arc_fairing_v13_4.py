#!/usr/bin/env python3
"""Distinct Fagus ten-point remaining angular-arc source screen after actual V13.2 negative. Exact old
f111 accepted source key retained; f117 ring-only candidate; all 13 original
halfdates across the recorded failed interval, swept local pair envelope,
rest/wind/grade strict original-no-new. No branch seat/shaft/host changes,
no full-life scans or native. Previous V13 source negative retained."""
import argparse,hashlib,json,sys,time,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from fagus_arm00_living_saddle_transition_v13_2 import Arm00LivingSaddle
from fagus_arm00_actual_angular_arc_fairing_v13_4 import Arm00ArcFairing
from copper_fagus_juvenile_aperture_age_source_v12_2 import FagusJuvenileAge
from copper_beech_lower_bole_collar_source_v4_candidate import interp
PARAMS=[(1.,0.,0.,0.),(1.,1.,0.,0.),(1.,.5,1.,.5),(1.,1.,1.,1.),(.80,1.,1.,1.),(.65,1.,1.,1.),(.85,.5,.5,.5),(1.,0.,1.,1.),(1.,1.,.5,0.),(.85,1.,0.,.5)]
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 t=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists() and np.__version__=='1.24.3','actual exact fresh local source audit')
 neg=HERE/'COPPER-FAGUS-ARM00-AGE-DEPENDENT-CAMBIAL-BRIDGE-V13-LOCAL-PROOF.json';n=HERE/'COPPER-FAGUS-JUVENILE-AGE-LOCAL-CONTACT-V12-2.json';owner=HERE/'COPPER-FAGUS-JUVENILE-V12-2-HELD-INTERSTAGE-OWNER-DIAGNOSTIC-V1.json';agep=HERE/'COPPER-FAGUS-JUVENILE-APERTURE-AGE-SOURCE-V12-2.json';birthp=HERE/'COPPER-FAGUS-TRUE-JUVENILE-APERTURE-FIVE-ACCEPTED-BIRTH-SUBSET-V11-2.json';prevp=HERE/'COPPER-FAGUS-JUVENILE-APERTURE-AGE-SOURCE-V12-1.json'
 pins={neg:'97d1b54103e87b25888a88eec824a4c647ddcf8fc5b34369a8a7938166f4a560',n:'e81f798bb430aab0b75d7af9dfea7b4b51778103eed50d5ac90999eb7b0eb71f',owner:'d690cbffca695309191ce0429d6b87a270f9617c4bf596709863e20e5b9bd9bc',agep:'3a85234714ff960a41b57447357e7c01b244093947a42d27edee4cd66689f0c9',birthp:'13de166844005d72b6af2de5b23e42833dcfe2ae541ea686227b9abb5552d325',prevp:'1ed141d923598dc6379cde8540203824967d2280def5bf1bcec8d2f450035f65'}
 arcdiag=HERE/'COPPER-FAGUS-ARM00-V13-2-REMAINING-LOCAL-ARC-DIAGNOSTIC.json';neg2=HERE/'COPPER-FAGUS-ARM00-LIVING-SADDLE-TRANSITION-V13-2-LOCAL-PROOF.json';need(H(arcdiag)=='e63f5ecab109ebce936fc0bd9fc35aad81b0673cf6ab10547e3b49f34c8059a4' and H(neg2)=='34f78ea077cb9db04054a7e7dd51e6eafa00eeec858f14518d72f289c2b92c6d' and J(neg2)['held'],'actual previous exact residual saddle hold and remaining ten-point arc diagnosis')
 need(all(H(k)==v for k,v in pins.items()) and J(neg)['held'] and J(n)['held'] and J(owner)['actualOwnerPairCounts']=={'arm/00 vs arm/00':25,'arm/00 vs arm/00+stem':8},'exact both previous source negatives and actual arm00 owner')
 age=J(agep);birth=J(birthp);exp={r['frame']:r for r in age['actualNewAgeSourceKeys']}
 from build_root_clear_near_groundcover_source_v3 import model
 base,faces,terrain,grade,parent,*_=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None));need(H(parent)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2','actual original root source')
 import cambial_wood as cw
 from host_wind_routes import HostWindRoutes,wind_offsets,route_residual
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);v4=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V4-CANDIDATE.json';need(H(v4)==age['actualV4ParentSourceSHA256'],'exact old source V4')
 old={};prior={};shape=FagusJuvenileAge(L,tree,list(base),birth,J(prevp));v4keys={r['frame']:r['new'] for r in J(v4)['newShapeKeyHashes']}
 for f in (1,111,117):
  x=base[f];need(F(x)==exp[f]['old']==v4keys[f],'exact actual V4 early source key');y,_,_=shape.apply(x,f);need(F(y)==exp[f]['new'],'exact prior held age body');old[f]=x;prior[f]=y
 del base
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'));from root_collar_fairing import exact_sat
 # Only actual two transition-ring vertices; original established shaft
 # and host, including the other four accepted birth scopes, stay prior.
 B=Arm00LivingSaddle(L,prior[111]);scope=B.scope;outside=np.ones(len(old[1]),bool);outside[scope]=False
 best=min(J(neg2)['actualCandidateResults'],key=lambda r:r['actualRank']);need(best['parameters']==J(arcdiag)['actualBestExistingHeldParameters']==[1.,0.,0.,0.],'exact actual best previous held real saddle')
 saddle,measurement=B.apply(prior[117],best['parameters']);need(F(saddle)==best['actualCandidateFrame117SHA256'],'actual exact previous best held f117 source')
 C=Arm00ArcFairing(L,saddle);need(C.scope.tolist()==J(arcdiag)['actualRemainingTwoRingVertexIDs'],'actual exact ten remaining prior triangle source points')
 arcother=np.ones(len(old[1]),bool);arcother[C.scope]=False;cand=[]
 for param in PARAMS:
  y,m=C.apply(saddle,param);need(np.array_equal(y[outside],prior[117][outside]) and np.array_equal(y[arcother],saddle[arcother]),'only ten actual local arc points differ from best previous held source');cand.append({'param':param,'deck':{1:prior[1],111:prior[111],117:y},'measure':m,'samples':[]})
 # Single original topology fan, one conservative swept interval; not a
 # full-tree/date shape scan. Only pairs touching these 2 rings evaluated.
 T=[];TF=[]
 for i,r in enumerate(faces):
  v=r[:-1]
  for j in range(1,len(v)-1):T.append((v[0],v[j],v[j+1]));TF.append(i)
 T=np.asarray(T,int);TF=np.asarray(TF,int);st=np.asarray(L.face_start)[TF];en=np.asarray(L.face_end)[TF];act=(st<=117)&(en>110.999999);loc=np.flatnonzero(np.isin(T,scope).any(1)&act)
 known=J(owner);need(set(map(int,known['actualTriangleMetadata']))<=set(loc),'all prior recorded failed triangles touch actual arm00 rings')
 pol=J(a.root/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src/TRUE-HOST-WIND-MOTION-POLICY.json');routes=HostWindRoutes(tree,L,meta,pol['actualWindRiskAxes']);route=routes.wood_route;need(F(route)==pol['exactWoodRouteFieldSHA256'],'exact original source wind route IDs')
 def ctrl(deck):return {f:routes.control(x,cw.roots_at(tree,f)) for f,x in deck.items()}
 co=ctrl(old);cp=ctrl(prior)
 for f in old:need(F(co[f])==exp[f]['actualOriginalWindControlSHA256'] and F(cp[f])==exp[f]['actualNewWindControlSHA256'],'actual exact original prior source wind controls')
 bestdeck={1:prior[1],111:prior[111],117:saddle};need(all(np.array_equal(ctrl(bestdeck)[f],cp[f]) for f in cp),'actual best prior saddle wind source unchanged')
 for c in cand:
  cc=ctrl(c['deck']);need(all(np.array_equal(cc[f],cp[f]) for f in cp),'actual unchanged original owner wind controls')
 lo=np.minimum.reduce([old[111],old[117],prior[111],prior[117]]).astype(float);hi=np.maximum.reduce([old[111],old[117],prior[111],prior[117]]).astype(float)
 for c in [*cand,{'deck':bestdeck}]:
  q=c['deck'][117][scope].astype(float);lo[scope]=np.minimum(lo[scope],q);hi[scope]=np.maximum(hi[scope],q)
 lift=np.clip(hi[:,2]/21.6,0,1)**1.52;young=(1.-np.clip((111.-36.)/55.,0.,1.))*np.clip(hi[:,2]/.34,0,1)**1.64;w=np.column_stack((lift*.204+young*.0068,lift*.072+young*.0034,lift*.008));w+=(route!=0)[:,None]*np.asarray((.43,.16,.017));w+=2e-6;lo-=w;hi+=w
 TL=lo[T].min(1);TH=hi[T].max(1);near=np.flatnonzero(act&((TL<=TH[loc].max(0))&(TH>=TL[loc].min(0))).all(1));pairs=[]
 for i in range(0,len(loc),32):
  u,v=np.nonzero(((TL[loc[i:i+32],None]<=TH[near][None])&(TH[loc[i:i+32],None]>=TL[near][None])).all(2));a0=loc[u+i];b0=near[v];q=~np.any(T[a0,:,None]==T[b0,None,:],axis=(1,2));pairs.extend(np.sort(np.stack((a0[q],b0[q]),1),1).tolist())
 pp=np.unique(np.asarray(pairs,int).reshape(-1,2),axis=0);need(len(pp)>0,'actual bounded all possible local nonadjacent pair roster');ids=np.unique(np.r_[T[pp.ravel()].ravel(),scope]);AA=np.searchsorted(ids,T[pp[:,0]]);BB=np.searchsorted(ids,T[pp[:,1]]);ss=np.searchsorted(ids,scope)
 Pknown=set(tuple(q) for q in known['actualPairs']);need(Pknown<=set(map(tuple,pp)),'actual complete previous failed source pair roster conservatively contained')
 def test(x,active):
  a=x[AA];b=x[BB];aa=a.min(1);ab=a.max(1);ba=b.min(1);bb=b.max(1);idx=np.flatnonzero(active&((aa<=bb+1e-9)&(ab>=ba-1e-9)).all(1));hit=np.zeros(len(a),bool)
  if len(idx):hit[idx]=exact_sat(a[idx].astype(float),b[idx].astype(float))
  return hit
 def wind(x,f,controls):
  return (x+(wind_offsets(x,f)+route_residual(interp(controls,f),f)[route[ids].astype(int)])).astype('<f4')
 priorissues={r['frame']:r for r in J(n)['actualIntervalRecords'][-1]['actualIssues']};bestissues={r['frame']:r for r in best['actualSamples']}
 for f in np.arange(111.,117.001,.5):
  active=(st[pp[:,0]]<=f)&(st[pp[:,1]]<=f)&(en[pp[:,0]]>f)&(en[pp[:,1]]>f);xo=interp(old,f,ids);xp=interp(prior,f,ids);wo=wind(xo,f,co);wp=wind(xp,f,cp);r0=test(xo,active);w0=test(wo,active);rp=test(xp,active);ww=test(wp,active)
  e=priorissues.get(f,{'new_rest_pairs':[],'new_wind_pairs':[]})
  need(set(map(tuple,pp[rp&~r0]))==set(map(tuple,e['new_rest_pairs'])) and set(map(tuple,pp[ww&~w0]))==set(map(tuple,e['new_wind_pairs'])),'actual strict previous 13 halfdate source new pair set exactly replayed f'+str(f))
  xb=interp(bestdeck,f,ids);wb=wind(xb,f,cp);rb=test(xb,active);bw=test(wb,active);br=bestissues[float(f)];need(set(map(tuple,pp[rb&~r0]))==set(map(tuple,br['actualNewRestPairs'])) and set(map(tuple,pp[bw&~w0]))==set(map(tuple,br['actualNewWindPairs'])),'actual prior V13.2 best residual pair sets exact f'+str(f))
  g0=xo[ss,2]-grade(xo[ss,0],xo[ss,1]);gw0=wo[ss,2]-grade(wo[ss,0],wo[ss,1])
  for c in cand:
   xn=interp(c['deck'],f,ids);wn=wind(xn,f,cp);r=test(xn,active);w=test(wn,active);gn=xn[ss,2]-grade(xn[ss,0],xn[ss,1]);gwn=wn[ss,2]-grade(wn[ss,0],wn[ss,1]);rn=pp[r&~r0];nw=pp[w&~w0]
   c['samples'].append({'frame':float(f),'actualOldRestWindContactCounts':[int(r0.sum()),int(w0.sum())],'actualHeldRestWindContactCounts':[int(rp.sum()),int(ww.sum())],'actualCandidateRestWindContactCounts':[int(r.sum()),int(w.sum())],'actualNewRestPairs':rn.tolist(),'actualNewWindPairs':nw.tolist(),'actualGradeSignChanges':[int(np.count_nonzero((g0>=0)!=(gn>=0))),int(np.count_nonzero((gw0>=0)!=(gwn>=0)))]})
  print('FAGUS_ARM00_ACTUAL_ARC_LOCAL',float(f),len(pp),[len(c['samples'][-1]['actualNewRestPairs']) for c in cand],flush=True)
 result=[];valid=[]
 for c in cand:
  ssamp=c['samples'];issues=sum(len(q['actualNewRestPairs'])+len(q['actualNewWindPairs'])+sum(q['actualGradeSignChanges']) for q in ssamp);rank=[issues,sum(sum(q['actualCandidateRestWindContactCounts']) for q in ssamp),c['measure']['actualMaximumLocalArcMotionM']]
  d={'parameters':list(c['param']),'actualRank':rank,'actualIssueCount':issues,'actualCandidateAngularArcMeasurement':c['measure'],'actualCandidateFrame117SHA256':F(c['deck'][117]),'actualCandidateFrame117TransitionCoordinatesSHA256':F(c['deck'][117][scope]),'actualSamples':ssamp};result.append(d)
  if issues==0 and c['measure']['actualAllCandidateArcOrderForward']:valid.append(d)
 selected=min(valid,key=lambda r:r['actualRank']) if valid else None
 out={'kind':'Actual bounded Fagus arm00 remaining ten-point angular arc source contact screen, exact all 13 previous failed interval rest/wind source sets independently reproduced; full future age/actor/native still pending','actualPreviousV13NegativeSourceSHA256':H(neg),'actualPreviousV13_2NegativeSourceSHA256':H(neg2),'actualRemainingArcDiagnosisSHA256':H(arcdiag),'actualBestPreviousHeldSaddleSHA256':F(saddle),'actualTenOriginalArcVertexIDs':C.scope.tolist(),'actualPriorV13_2BestPairSetsExact':True,'actualPreviousV12_2NegativeSourceSHA256':H(n),'actualOwnerDiagnosisSHA256':H(owner),'actualV12_2AgeSourceSHA256':H(agep),'actualPreviousAcceptedFrame111GeometrySHA256':F(prior[111]),'actualPreviousHeldFrame117GeometrySHA256':F(prior[117]),'actualOriginalFullFrame111Exact':True,'actualAllOtherOriginalOwnerGeometryAndRootExact':True,'actualAllOriginalWindSourceControlExact':True,'actualTransitionVertexIDs':scope.tolist(),'actualTransitionLocalTriangleCount':len(loc),'actualOriginalPotentialSweptLocalPairCount':len(pp),'actualHalfdateSamples':13,'actualAllPriorNegativeNewPairSetsReproduced':True,'actualCandidateResults':result,'actualValidNoNewLocalCandidateCount':len(valid),'actualSelected':selected,'actualFullFutureChronologyAndActorProofPending':True,'held':selected is None,'nativeStarted':False,'wallSeconds':round(time.monotonic()-t,3)}
 a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(H(a.out),len(valid),selected['parameters'] if selected else None,flush=True)
if __name__=='__main__':main()
