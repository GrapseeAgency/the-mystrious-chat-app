#!/usr/bin/env python3
"""Narrow actual Fagus arm00 root-cause screen: current prior rejected key
deck at six exact local dates, original local host/transition/first shaft
only (not full tree chronology). Replays actual held pairs and tests six
species-specific age/seat policies. Original five birth support scopes and
all other branch geometry exact; full actor/global/age proof separate.
"""
import argparse,hashlib,json,sys,time,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from fagus_arm00_age_dependent_cambial_bridge_v13 import Arm00AgeBridge
from copper_fagus_juvenile_aperture_age_source_v12_2 import FagusJuvenileAge
from copper_beech_lower_bole_collar_source_v4_candidate import interp
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
PARAMS=[(.85,.85,.55,.10),(.85,1.15,.55,.10),(1.,.85,.70,.10),(1.,1.15,.70,.16),(.65,1.15,.55,.05),(1.,1.35,.85,.08)]
DATES=(106.,111.,112.5,114.5,117.,129.)
def main():
 t=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists() and np.__version__=='1.24.3','actual exact source runtime and fresh bounded output')
 n=HERE/'COPPER-FAGUS-JUVENILE-AGE-LOCAL-CONTACT-V12-2.json';dd=HERE/'COPPER-FAGUS-JUVENILE-V12-2-HELD-INTERSTAGE-OWNER-DIAGNOSTIC-V1.json';ap=HERE/'COPPER-FAGUS-JUVENILE-APERTURE-AGE-SOURCE-V12-2.json';bp=HERE/'COPPER-FAGUS-TRUE-JUVENILE-APERTURE-FIVE-ACCEPTED-BIRTH-SUBSET-V11-2.json';pa=HERE/'COPPER-FAGUS-JUVENILE-APERTURE-AGE-SOURCE-V12-1.json'
 pins={n:'e81f798bb430aab0b75d7af9dfea7b4b51778103eed50d5ac90999eb7b0eb71f',dd:'d690cbffca695309191ce0429d6b87a270f9617c4bf596709863e20e5b9bd9bc',ap:'3a85234714ff960a41b57447357e7c01b244093947a42d27edee4cd66689f0c9',bp:'13de166844005d72b6af2de5b23e42833dcfe2ae541ea686227b9abb5552d325',pa:'1ed141d923598dc6379cde8540203824967d2280def5bf1bcec8d2f450035f65'}
 need(all(H(k)==v for k,v in pins.items()) and J(n)['held'] and J(dd)['actualOwnerPairCounts']=={'arm/00 vs arm/00':25,'arm/00 vs arm/00+stem':8},'actual strict negative and mapped arm00 ownership')
 age=J(ap);birth=J(bp);exp={r['frame']:r for r in age['actualNewAgeSourceKeys']};v4=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V4-CANDIDATE.json';need(H(v4)==age['actualV4ParentSourceSHA256'],'actual exact prior V4 source')
 from build_root_clear_near_groundcover_source_v3 import model
 base,faces,terrain,grade,parent,*_=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None));need(H(parent)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2','actual original exact four sector root source')
 import cambial_wood as cw
 from host_wind_routes import HostWindRoutes,wind_offsets,route_residual
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree)
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'));from root_collar_fairing import exact_sat
 # Original V4 mature editor is identically zero before f226. Do not run
 # its expensive mature actor scan: verify actual source early hash instead.
 old={};prior={};full=FagusJuvenileAge(L,tree,list(base),birth,J(pa));v4keys={r['frame']:r['new'] for r in J(v4)['newShapeKeyHashes']}
 for f in (1,96,106,111,117,129):
  x=base[f];need(F(x)==v4keys[f]==exp[f]['old'],'actual source exact V4 early body f'+str(f));y,_,_=full.apply(x,f);need(F(y)==exp[f]['new'],'actual held V12.2 exact original combined age key f'+str(f));old[f]=x;prior[f]=y
 del base
 weight={f:full.weights['arm/00',f] for f in old};B=Arm00AgeBridge(L,tree,old[96],prior[96],weight)
 # All five indexed branch scopes were disjoint for original source births.
 # Any previously accepted other four branch owner point stays exact.
 from copper_fagus_true_juvenile_aperture_search_v11 import JuvenileSocket
 other=set()
 for k in ('arm/01','arm/02','arm/03','arm/04'):
  other.update(map(int,JuvenileSocket(old[129],L,tree,k).scope))
 need(not set(map(int,B.scope))&other,'actual other four source branch owner scopes disjoint')
 # Exact original root source triangle fan. No geometry date scan; only
 # actual arm00 local skin face roster is narrow-tested.
 tris=[];tf=[]
 for i,r in enumerate(faces):
  v=r[:-1]
  for j in range(1,len(v)-1):tris.append((v[0],v[j],v[j+1]));tf.append(i)
 T=np.asarray(tris,int);TF=np.asarray(tf,int);start=np.asarray(L.face_start)[TF];end=np.asarray(L.face_end)[TF];locall=np.flatnonzero(np.isin(T,B.local).any(1));known=J(dd);need(set(int(i) for i in known['actualTriangleMetadata'])<=set(locall),'actual all recorded failed local triangles in narrow scope')
 pol=J(a.root/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src/TRUE-HOST-WIND-MOTION-POLICY.json');routes=HostWindRoutes(tree,L,meta,pol['actualWindRiskAxes']);route=routes.wood_route;need(F(route)==pol['exactWoodRouteFieldSHA256'],'actual original wind route IDs')
 def controls(deck):
  return {f:routes.control(x,cw.roots_at(tree,f)) for f,x in deck.items()}
 co=controls(old);cp=controls(prior)
 for f in old:need(F(co[f])==exp[f]['actualOriginalWindControlSHA256'] and F(cp[f])==exp[f]['actualNewWindControlSHA256'],'actual exact saved source controls f'+str(f))
 candidate=[]
 for param in PARAMS:
  deck={};measure=[]
  for f,x in old.items():
   y,m=B.apply(x,prior[f],f,param);deck[f]=y
   if m:measure.append(m)
  candidate.append({'param':param,'deck':deck,'measure':measure,'controls':controls(deck),'samples':[]})
 # Each sample builds one actual local AABB union containing all candidates,
 # then verifies exact SAT only for nonadjacent active local pairs. Near
 # roster conservatively includes changed arm00 subtrees and wind bounds.
 previssues={r['frame']:r for r in J(n)['actualIntervalRecords'][-1]['actualIssues']}
 def pairs_for(x,loc,near):
  AA=x[T[loc]].astype(float);BB=x[T[near]].astype(float);al=AA.min(1);ah=AA.max(1);bl=BB.min(1);bh=BB.max(1);found=set()
  for i in range(0,len(loc),32):
   u,v=np.nonzero(((al[i:i+32,None]<=bh[None]+1e-9)&(ah[i:i+32,None]>=bl[None]-1e-9)).all(2));ii=loc[u+i];jj=near[v];q=~np.any(T[ii,:,None]==T[jj,None,:],axis=(1,2));u,v,ii,jj=u[q],v[q],ii[q],jj[q]
   if len(u):
    yes=exact_sat(AA[u+i],BB[v]);found.update(tuple(sorted((int(a),int(b)))) for a,b in zip(ii[yes],jj[yes]))
  return found
 def wind(x,f,ctrl):
  return (x+(wind_offsets(x,f)+route_residual(interp(ctrl,f),f)[route.astype(int)])).astype('<f4')
 for f in DATES:
  xo=interp(old,f);xp=interp(prior,f);xn=[interp(c['deck'],f) for c in candidate];active=(start<=f)&(end>f);loc=locall[active[locall]]
  ids=np.unique(T[loc].ravel());wo=wind(xo,f,co);wp=wind(xp,f,cp);wn=[wind(x,f,c['controls']) for x,c in zip(xn,candidate)]
  allposes=[xo,xp,wo,wp,*xn,*wn];lo=np.stack([x[ids].min(0) for x in allposes]).min(0);hi=np.stack([x[ids].max(0) for x in allposes]).max(0)
  # Exact current pose triangle AABB union across the bounded source
  # candidates. Full tree vertices are never SAT tested, only local near.
  # Source prior triangles expanded by complete actual candidate point
  # displacement, so new candidates need not rescan the full tree AABB.
  # Exact old/prior rest/wind union plus conservative movement bound.
  move=np.maximum.reduce([np.max(abs(x-xp),axis=0) for x in xn]+[np.max(abs(z-wp),axis=0) for z in wn]).astype(float)+2e-6
  near=np.unique(np.r_[loc,*[np.flatnonzero(active&((x[T].min(1)<=hi+move)&(x[T].max(1)>=lo-move)).all(1)) for x in (xo,xp,wo,wp)]])
  oldr=pairs_for(xo,loc,near);oldw=pairs_for(wo,loc,near);pr=pairs_for(xp,loc,near);pw=pairs_for(wp,loc,near);badp=(pr-oldr,pw-oldw)
  if f in previssues:
   e=previssues[f];need(set(map(tuple,e['new_rest_pairs']))<=badp[0] and set(map(tuple,e['new_wind_pairs']))<=badp[1],'actual original held source pairs reproduced at exact targeted date '+str(f))
  rg0=xo[ids,2]-grade(xo[ids,0],xo[ids,1]);wg0=wo[ids,2]-grade(wo[ids,0],wo[ids,1])
  for c,x,z in zip(candidate,xn,wn):
   r=pairs_for(x,loc,near);w=pairs_for(z,loc,near);rn=r-oldr;wnn=w-oldw;rg=x[ids,2]-grade(x[ids,0],x[ids,1]);wg=z[ids,2]-grade(z[ids,0],z[ids,1]);changes=[int(np.count_nonzero((rg0>=0)!=(rg>=0))),int(np.count_nonzero((wg0>=0)!=(wg>=0)))]
   c['samples'].append({'frame':f,'actualLocalTriangleCount':len(loc),'actualConservativeNearTriangleCount':len(near),'actualOldRestWindContacts':[len(oldr),len(oldw)],'actualPriorHeldRestWindContacts':[len(pr),len(pw)],'actualPriorNewPairCounts':[len(badp[0]),len(badp[1])],'actualCandidateLocalRestWindContacts':[len(r),len(w)],'actualNewRestPairs':sorted(rn),'actualNewWindPairs':sorted(wnn),'actualGradeSignChangeCounts':changes})
  print('FAGUS_ARM00_NARROW_SOURCE',f,len(loc),len(near),[len(q['samples'][-1]['actualNewRestPairs']) for q in candidate],flush=True)
 results=[];valid=[]
 for c in candidate:
  rr=c['samples'];mm=c['measure'];nn=sum(len(r['actualNewRestPairs'])+len(r['actualNewWindPairs'])+sum(r['actualGradeSignChangeCounts']) for r in rr);rank=[nn,sum(sum(r['actualCandidateLocalRestWindContacts']) for r in rr),max(x['actualSubtreeShiftM'] for x in mm)]
  item={'parameters':list(c['param']),'actualTargetedNewIssueCount':nn,'actualRank':rank,'actualKeyMeasurements':mm,'actualTargetedLocalSamples':rr,'actualSourceKeyHashes':[{'frame':f,'old':F(old[f]),'previousHeld':F(prior[f]),'candidate':F(c['deck'][f])} for f in old]}
  results.append(item)
  if nn==0:valid.append(item)
 selected=min(valid,key=lambda r:r['actualRank']) if valid else None
 out={'kind':'Distinct actual Fagus arm00 age-directed local measured collar source candidate screen; six exact dates / six restrained source policies, original other four branch owner scope and selected f96 exact; whole chronology, global and actor/native optics pending','actualPriorNegativeSourceSHA256':H(n),'actualPriorOwnerDiagnosisSHA256':H(dd),'actualOriginalV12_2SourceSHA256':H(ap),'actualSelectedBirthProofSHA256':H(bp),'actualOriginalRootAndOtherBranchOwnerGeometryExact':True,'actualOriginalArm00BirthSourceExact':all(r['actualSourceKeyHashes'][1]['previousHeld']==r['actualSourceKeyHashes'][1]['candidate'] for r in results),'actualAllRecordedHeldSamplesInNarrowScope':True,'actualExaminedExactLocalDates':list(DATES),'actualCandidateResults':results,'actualSelected':selected,'actualValidNoNewTargetedCandidateCount':len(valid),'actualFullChronologyAndActorProofPending':True,'held':selected is None,'nativeStarted':False,'wallSeconds':round(time.monotonic()-t,3)}
 a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(H(a.out),len(valid),selected['parameters'] if selected else None,flush=True)
if __name__=='__main__':main()
