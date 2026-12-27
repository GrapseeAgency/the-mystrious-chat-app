#!/usr/bin/env python3
"""Full halfdate local host/branch emergence source contact and grade audit for V12.
Actual changed stem grid and first shaft/collar triangles vs all possible other
active triangles, true source route controls and age clock. Global crown contacts,
actor fields and native remain separate mandatory gates.
"""
import argparse,hashlib,json,sys,time,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from copper_fagus_juvenile_aperture_age_source_v12_2 import FagusJuvenileAge
from copper_fagus_true_juvenile_aperture_search_v11 import JuvenileSocket
from copper_beech_lower_bole_collar_source_v4_candidate import FagusLowerBoleCollar,interp
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 tick=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','age-proof','birth-proof','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--age-sha',required=True);p.add_argument('--birth-sha',required=True);a=p.parse_args();need(not a.out.exists() and H(a.age_proof)==a.age_sha and H(a.birth_proof)==a.birth_sha,'exact actual V12 source and birth proof')
 proof=J(a.age_proof);birth=J(a.birth_proof);need(proof['actualV11BirthSourceSHA256']==a.birth_sha and proof['actualAllOriginalRootAndBasalStemCoordinatesExact'],'actual exact V12 source custody')
 from build_root_clear_near_groundcover_source_v3 import model
 base,faces,terrain,grade,parent,*_=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None));need(H(parent)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2','actual original four-sector source')
 import cambial_wood as cw
 from host_wind_routes import HostWindRoutes,wind_offsets,route_residual
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);org=cw.org('copper-beech',sp,tree)
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'));from root_collar_fairing import RootCollarGeometry,exact_sat
 G=RootCollarGeometry(tree,L,faces);T=G.T;TF=G.TF;p4=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V4-CANDIDATE.json';need(H(p4)==proof['actualV4ParentSourceSHA256'],'actual exact V4 source');q=J(p4);expected={r['frame']:r['new'] for r in q['newShapeKeyHashes']}
 bad=np.unique(T[np.asarray(q['actualV1V2ConflictTriangleIDs'],int)].ravel());protect=np.unique(T[np.isin(T,bad).any(1)].ravel());v4=FagusLowerBoleCollar(tree,L,org,base,cw,protect);old={}
 for fr,x in base.items():
  y,_=v4.apply(x,fr);need(F(y)==expected[fr],'actual prior source key');old[fr]=y
 del base
 shape=FagusJuvenileAge(L,tree,list(old),birth,J(HERE/'COPPER-FAGUS-JUVENILE-APERTURE-AGE-SOURCE-V12-1.json'));new={};co={};cn={};exp={r['frame']:r for r in proof['actualNewAgeSourceKeys']}
 src=a.root/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src';pol=J(src/'TRUE-HOST-WIND-MOTION-POLICY.json');routes=HostWindRoutes(tree,L,meta,pol['actualWindRiskAxes']);route=routes.wood_route;need(F(route)==pol['exactWoodRouteFieldSHA256'],'actual exact original wind route IDs')
 for fr,x in old.items():
  y,r,ch=shape.apply(x,fr);need(F(x)==exp[fr]['old'] and F(y)==exp[fr]['new'],'actual V12 age pose exact');new[fr]=y;st=cw.roots_at(tree,fr);co[fr]=routes.control(x,st);cn[fr]=routes.control(y,st);need(F(co[fr])==exp[fr]['actualOriginalWindControlSHA256'] and F(cn[fr])==exp[fr]['actualNewWindControlSHA256'],'actual exact original and corrected route control poses')
 local=np.unique(np.concatenate([JuvenileSocket(old[birthr['frame']],L,tree,k).local for k,birthr in shape.by.items()]));allLoc=np.flatnonzero(np.isin(T,local).any(1));dates=list(old)
 def pairs(f0,f1):
  lo=np.minimum(np.minimum(old[f0],old[f1]),np.minimum(new[f0],new[f1])).astype(float);hi=np.maximum(np.maximum(old[f0],old[f1]),np.maximum(new[f0],new[f1])).astype(float)
  lift=np.clip(hi[:,2]/21.6,0,1)**1.52;young=(1.-np.clip((f0-36.)/55.,0.,1.))*np.clip(hi[:,2]/.34,0,1)**1.64;w=np.column_stack((lift*.204+young*.0068,lift*.072+young*.0034,lift*.008));w+=(route!=0)[:,None]*np.asarray((.43,.16,.017));w+=2e-6;lo-=w;hi+=w
  TL=lo[T].min(1);TH=hi[T].max(1);act=(G.start[TF]<=f1)&(G.end[TF]>f0-1e-6);loc=allLoc[act[allLoc]]
  if not len(loc):return np.empty((0,2),int)
  near=np.flatnonzero(act&((TL<=TH[loc].max(0))&(TH>=TL[loc].min(0))).all(1));out=[]
  for i in range(0,len(loc),48):
   u,v=np.nonzero(((TL[loc[i:i+48],None]<=TH[near][None])&(TH[loc[i:i+48],None]>=TL[near][None])).all(2));aa=loc[u+i];bb=near[v];keep=~np.any(T[aa,:,None]==T[bb,None,:],axis=(1,2));out.extend(np.sort(np.stack((aa[keep],bb[keep]),1),axis=1).tolist())
  return np.unique(np.asarray(out,int).reshape(-1,2),axis=0)
 def contact(a,b,act):
  lo=a.min(1);hi=a.max(1);cl=b.min(1);ch=b.max(1);u=np.flatnonzero(act&((lo<=ch+1e-9)&(hi>=cl-1e-9)).all(1));out=np.zeros(len(a),bool)
  if len(u):out[u]=exact_sat(a[u].astype(float),b[u].astype(float))
  return out
 def wind(x,f,ids,controls):return (x+(wind_offsets(x,f)+route_residual(interp(controls,f),f)[route[ids].astype(int)])).astype('<f4')
 intervals=[(f,g) for f,g in zip(dates[:-1],dates[1:]) if exp[f]['actualChangedVertices'] or exp[g]['actualChangedVertices']]
 records=[]
 for f0,f1 in intervals:
  pp=pairs(f0,f1);need(len(pp)>0,'actual nonempty local source contact pair roster')
  ids=np.unique(np.r_[T[pp.ravel()].ravel(),local]);AA=np.searchsorted(ids,T[pp[:,0]]);BB=np.searchsorted(ids,T[pp[:,1]]);li=np.searchsorted(ids,local);st=(G.start[TF[pp[:,0]]],G.start[TF[pp[:,1]]]);en=(G.end[TF[pp[:,0]]],G.end[TF[pp[:,1]]]);counts=np.zeros(4,np.int64);bad=[]
  for f in np.arange(f0,f1+.001,.5):
   act=(st[0]<=f)&(st[1]<=f)&(en[0]>f)&(en[1]>f);xo=interp(old,f,ids);xn=interp(new,f,ids);ro=contact(xo[AA],xo[BB],act);rn=contact(xn[AA],xn[BB],act);wo=wind(xo,f,ids,co);wn=wind(xn,f,ids,cn);ow=contact(wo[AA],wo[BB],act);nw=contact(wn[AA],wn[BB],act);counts+=np.asarray([ro.sum(),rn.sum(),ow.sum(),nw.sum()])
   oldgrade=xo[li,2]-grade(xo[li,0],xo[li,1]);newgrade=xn[li,2]-grade(xn[li,0],xn[li,1]);oldwg=wo[li,2]-grade(wo[li,0],wo[li,1]);newwg=wn[li,2]-grade(wn[li,0],wn[li,1]);rg=int(np.count_nonzero((oldgrade>=0)!=(newgrade>=0)));wg=int(np.count_nonzero((oldwg>=0)!=(newwg>=0)));br=pp[rn&~ro];bw=pp[nw&~ow]
   if len(br) or len(bw) or rg or wg:bad.append({'frame':float(f),'new_rest_pairs':br.tolist(),'new_wind_pairs':bw.tolist(),'new_rest_grade_sign_changes':rg,'new_wind_grade_sign_changes':wg})
  row={'interval':[f0,f1],'actualHalfFrameSamples':round((f1-f0)*2)+1,'actualSweptPotentialPairs':len(pp),'actualOldNewRestWindContactCounts':counts.tolist(),'actualIssues':bad};records.append(row);print('FAGUS_V12_AGE_LOCAL_CONTACT',f0,f1,len(pp),len(bad),counts.tolist(),flush=True)
  if bad:break
 ok=len(records)==len(intervals) and all(not r['actualIssues'] for r in records)
 out={'kind':'Actual V12 juvenile branch host and first-shaft full affected local halfdate contact and grade source audit. Global crown collision and actor/optics still separate gates','actualAgeSourceSHA256':H(a.age_proof),'actualBirthSourceSHA256':H(a.birth_proof),'actualLocalVertexCount':len(local),'actualLocalTriangleCount':len(allLoc),'actualAllAffectedLocalHalfDatesPassed':ok,'actualLocalHalfFrameSamples':sum(r['actualHalfFrameSamples'] for r in records),'actualIntervalRecords':records,'held':not ok,'nativeStarted':False,'wallSeconds':round(time.monotonic()-tick,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),ok,flush=True)
if __name__=='__main__':main()
