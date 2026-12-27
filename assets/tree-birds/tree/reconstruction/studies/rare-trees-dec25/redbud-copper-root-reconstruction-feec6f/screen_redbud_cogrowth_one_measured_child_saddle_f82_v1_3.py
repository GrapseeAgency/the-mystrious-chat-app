#!/usr/bin/env python3
"""One selected actual child saddle source search on f82. Exact original
active nonadjacent contact identities, old native saved parent, substantive
co-growth source and owner classification. Targeted original child
subtree only; no broad chronology or native, no contact exceptions."""
import argparse,collections,hashlib,json,sys,tempfile,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from audit_redbud_new_tip_actual_saved_host_donor_v1 import H,F,J,need
from recompute_reconstructed_redbud_leaf_transfer import unpack
from build_root_clear_near_groundcover_source_v3 import read_keys
from redbud_juvenile_primary_co_growth_material_subtree_v1_2_monotone_age import CoGrowth
from redbud_cogrowth_measured_aerial_saddle_v1_3 import Saddle
from screen_redbud_cogrowth_selected_active_wood_contacts_v1_2_1_serialization import pairscan
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','master','stock','candidate','classification','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--child',choices=('arm/00/00','arm/00/01','arm/00/02','arm/00/03','arm/01/00','arm/01/01'),required=True);a=p.parse_args()
 need(np.__version__=='1.24.3' and a.out.is_absolute() and not a.out.exists() and H(a.master)=='d3217ad69e63b518bd982677120245dc3b717d0bae446c86ba2dbc8dab0a79b5' and H(a.stock)=='67727814670c1d0477a54ae18ad6d73fd7905d9f2fefe064eac32417de011fb5' and H(a.candidate)=='5b4544f678556ac9e889c1b8680200134ff95f441457ce03a51d4b005e28282c' and H(a.classification)=='91fa0af34482d6ebb68fd84cb5f0a93ec6a91b2bd8ff45e399106b27c90f06d1','actual exact original source, co-growth candidate and precise new contact triangle classification')
 st=J(a.stock);q=J(a.candidate);cl=J(a.classification);need(not q['held'] and cl['held'],'actual successful arithmetic candidate with actual held source contacts')
 f=82;exp=next(r for r in q['actualTwoDateSourceArithmetic'] if r['frame']==f)
 with tempfile.TemporaryDirectory(prefix='actual-redbud-one-child-saddle-',dir=a.out.parent) as tmp:
  raw=Path(tmp)/'actual.raw.blend';rh,rs=unpack(a.master,raw);need(rh=='0eadb7f5bf2ea730129180346178e433df356bad7f54b9ef69995ab96be6ae75','actual original saved raw source')
  x=read_keys(raw,{str(f):st['wood']['coordinates'][str(f)]},99506)[f]
 S=a.root/'rising-sun-redbud';src=S/'revision-c3-9-true-root-collar-continuity/src';mats=S/'revision-c3-9-true-root-collar-continuity/actual-f282-native-primary-junction-audit-v1'
 sys.path.insert(0,str(src));sys.path.insert(0,str(mats));import cambial_wood as cw;from primary_attachment_material import material_seat,ring;from root_collar_fairing import RootCollarGeometry,exact_sat
 _,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);G=RootCollarGeometry(tree,L,faces);shape=CoGrowth(tree,L,meta,cw,material_seat,ring);y0,_,_=shape.apply(x,f);need(F(x)==exp['actualOriginalGeometrySHA256'] and F(y0)==exp['actualCandidateGeometrySHA256'],'exact original held f82 new arithmetic source')
 saddle=Saddle(tree,L,faces,shape,G,ring);k=a.child;ids=np.concatenate([shape.ids[z] for z in shape.desc[k]]);T=G.T;TF=G.TF;active=(G.start[TF]<=f)&(G.end[TF]>f);loc=np.flatnonzero(np.isin(T,ids).any(1));old,b0=pairscan(T,active,loc,x,exact_sat);current,b1=pairscan(T,active,loc,y0,exact_sat);base={tuple(z) for z in old};prev={tuple(z) for z in current}-base
 actual=[r for r in cl['actualOriginalIntroducedPairExactTriangleRows'] if any(z['owner']==k for z in (r['a'],r['b']))]
 need(actual and prev and all(tuple(r['triangleIDs']) in prev for r in actual),'actual named source held owner pair identities replay exactly')
 owner=np.asarray([meta[int(z[0])][0] for z in T],object);trids=set(np.r_[L.sockets[k]['transitionRings'][0],L.sockets[k]['transitionRings'][1]])
 policies=((.23,.24,0.,.004),(.17,.19,.25,.004),(.34,.24,.25,.004),(.22,.31,.45,.004),(.29,.31,.70,.004))
 trials=[];best=None;beststat=None
 for params in policies:
  try:
   y,r=saddle.apply_child(x,y0,k,f,*params);new,b2=pairscan(T,active,loc,y,exact_sat);introduced=sorted({tuple(z) for z in new}-base);newpairs=[(int(i),int(j)) for i,j in introduced]
   tr=sum(any(v in trids for v in T[i]) or any(v in trids for v in T[j]) for i,j in newpairs)
   oc=collections.Counter(tuple(sorted((str(owner[i]),str(owner[j])))) for i,j in newpairs)
   r.update({'actualNewLocalSourceContactCount':len(newpairs),'actualNewTransitionTouchingCount':int(tr),'actualNewOwnerPairCounts':[[list(k0),v] for k0,v in oc.most_common()],'actualNewContactPairIDs':newpairs,'actualNewGeometrySHA256':F(y),'actualCandidateLocalBroadphasePairs':b2,'actualSelectedLocalEligibility':len(newpairs)==0})
   trials.append(r)
   if beststat is None or len(newpairs)<beststat['actualNewLocalSourceContactCount']:beststat=r;best=y
   print('ACTUAL_SOURCE_CHILD_SADDLE_TRIAL',k,params,len(newpairs),tr,flush=True)
   if not newpairs:break
  except (RuntimeError,ValueError,AssertionError) as e:
   trials.append({'actualPolicy':list(params),'specificHeldSourceFailure':str(e)});print('HELD_SOURCE_CHILD_SADDLE',k,params,str(e),flush=True)
 q0={'kind':'Actual one-child f82 measured genuine shared aperture/shaft saddle local candidate screen against exact original old contact identities, no exemptions. All other prior held co-growth child bodies unchanged. Even a local pass needs subsequent whole actual selected and chronology contact/actor/native proof.','actualParentOriginalSHA256':H(a.master),'actualSourceCandidateSHA256':H(a.candidate),'actualContactTriangleClassificationSHA256':H(a.classification),'actualSelectedChild':k,'actualSelectedOriginalAffectedActiveTriangles':int(np.count_nonzero(active[loc])),'actualOriginalLocalPhysicalContacts':len(old),'actualPriorCoGrowthLocalPhysicalContacts':len(current),'actualPriorIntroducedLocalPairCount':len(prev),'actualOldNewBroadphasePairCount':[b0,b1],'actualNamedOriginalPairRowsConfirmed':len(actual),'actualAllTrialRows':trials,'actualBestLocalCandidate':beststat,'actualBestLocalCandidateSHA256':F(best) if best is not None else None,'held':beststat is None or not beststat['actualSelectedLocalEligibility'],'nativeStarted':False,'actualGlobalContactAndChronologyPending':True,'artAccepted':False,'wallSeconds':round(time.monotonic()-t,3)}
 a.out.write_text(json.dumps(q0,sort_keys=True,indent=2)+'\n');print(H(a.out),q0['held'],beststat['actualNewLocalSourceContactCount'] if beststat else None,flush=True)
if __name__=='__main__':main()
