#!/usr/bin/env python3
"""Strict actual native-derived half-frame source good path for V4 only;
retain every failed result; no native or source scene save. Only run after all original key checks pass."""
from pathlib import Path
import argparse,hashlib,json,sys
import numpy as np
Q=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--age-key-sha256',required=True);a0=p.parse_args()
src=Q/'prove_actual_basal_host_transport_ring0_fixed_v4.py'
keyproof=Q/'ACTUAL-COPPER-BASAL-HOST-TRANSPORT-ALL-AGE-KEYS-RING0-FIXED-V4.json'
def hashfile(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert hashfile(keyproof)==a0.age_key_sha256
z=json.loads(keyproof.read_text());assert z['actualKeyGeometryHoldFrames']==[] and z['actualAllOriginal23StemEndCapAndAllOriginalBuriedSinkerSourceRowsExact']
ns={'__file__':str(src),'__name__':'exact_native_basal_body_root_interkey_source'}
exec(compile(src.read_text().split('new={};proof=[]')[0],str(src),'exec'),ns)
H,F,J=ns['H'],ns['F'],ns['J'];base,route,controls,apply,T,TF,G,L,grade,scope,dates,keys=map(ns.get,('base','route','controls','apply','T','TF','G','L','grade','scope','dates','keys'))
from host_wind_routes import wind_offsets,route_residual
from root_collar_fairing import exact_sat
csv=Q/z['actualSparseCSVFilename'];assert H(csv)==z['actualSparseCSVSHA256'];rows=np.loadtxt(csv,dtype='<f4',delimiter=',',ndmin=2).reshape(len(dates),len(scope),3);assert F(rows)==z['actualSparseCoordinateSHA256']
new={};actualchanged=set()
for f,row in zip(dates,rows):
 x=base[f];y=x.copy();y[scope]=row;proof=next(v for v in z['actualOriginalSourceKeyProofs'] if v['frame']==f);assert F(x)==proof['actualOldWholeWoodSHA256'] and F(y)==proof['actualNewWholeWoodSHA256'];new[f]=y;actualchanged.update(np.flatnonzero(np.any(x!=y,axis=1)))
changed=np.asarray(sorted(actualchanged),int);assert np.isin(changed,scope).all()
allloc=np.flatnonzero(np.isin(T,changed).any(1));gids={k:np.r_[G.roster[k]['boundary'],G.roster[k]['first'],G.roster[k]['second'],np.arange(L[k][0],L[k][0]+L[k][1])] for k in keys}
carr=np.asarray(dates,float)
def interp(v,f,ids=None):
 i=max(0,min(len(dates)-1,int(np.searchsorted(carr,f,'right')-1)));j=min(i+1,len(dates)-1);u=0. if i==j else (f-dates[i])/(dates[j]-dates[i]);b=v[dates[0]];A=v[dates[i]];B=v[dates[j]]
 if ids is not None:b=b[ids];A=A[ids];B=B[ids]
 return (b+(A-b)*np.float32(1-u)+(B-b)*np.float32(u)).astype('<f4')
def swept(f0,f1):
 a=max(dates[0],min(dates[-1],f0));b=max(dates[0],min(dates[-1],f1))
 lo=np.minimum(np.minimum(base[a],base[b]),np.minimum(new[a],new[b])).astype(float);hi=np.maximum(np.maximum(base[a],base[b]),np.maximum(new[a],new[b])).astype(float)
 lift=np.clip(hi[:,2]/21.6,0,1)**1.52;young=(1.-np.clip((a-36.)/55.,0.,1.))*np.clip(hi[:,2]/.34,0,1)**1.64
 w=np.column_stack((lift*.204+young*.0068,lift*.072+young*.0034,lift*.008))
 w+=(route!=0)[:,None]*np.asarray((.43,.16,.017));w+=2e-6
 return lo-w,hi+w
def pairs_for(f0,f1):
 lo,hi=swept(f0,f1);TL=lo[T].min(1);TH=hi[T].max(1);active=(G.start[TF]<=f1)&(G.end[TF]>f0-1e-6);loc=allloc[active[allloc]]
 l=TL[loc].min(0);h=TH[loc].max(0);near=np.flatnonzero(active&((TL<=h)&(TH>=l)).all(1));P=[]
 for i in range(0,len(loc),48):
  u,v=np.nonzero(((TL[loc[i:i+48],None]<=TH[near][None])&(TH[loc[i:i+48],None]>=TL[near][None])).all(2));u=loc[u+i];v=near[v];keep=~np.any(T[u,:,None]==T[v,None,:],axis=(1,2));P.extend(np.sort(np.stack((u[keep],v[keep]),1),axis=1).tolist())
 return np.unique(np.asarray(P,int).reshape(-1,2),axis=0)
def contacts(x,y,active):
 lo=x.min(1);hi=x.max(1);lb=y.min(1);hb=y.max(1);take=np.flatnonzero(active&((lo<=hb+1e-9)&(hi>=lb-1e-9)).all(1));result=np.zeros(len(x),bool)
 if len(take):result[take]=exact_sat(x[take].astype(float),y[take].astype(float))
 return result
def wind(x,f,ids):
 c=interp(controls,f);return (x+(wind_offsets(x,f)+route_residual(c,f)[route[ids].astype(int)])).astype('<f4')
intervals=[(f,g) for f,g in zip(dates[:-1],dates[1:]) if F(base[f])!=F(new[f]) or F(base[g])!=F(new[g])]+[(dates[-1],672)]
first=Q/'BASAL-V4-RING0-FIXED-SOURCE-INTERVAL-138-148.json'
prior=Q/'ACTUAL-COPPER-BASAL-RING0-FIXED-V4-INTERKEY-STRICT-SOURCE.json';assert H(prior)=='28e0d7483f8a90e139ef022e2ced7f4808ec8de4467e2a6fbe27a02f4add5742'
firstj=J(first);assert firstj['interval']==[138,148] and firstj['actualNativeDerivedNewUnintendedContactsOrGradeLoss'] and intervals[0]==(138,148)
allresults=[{'file':first.name,'sha256':H(first),'interval':[138,148],'actualBadFrameCount':len(firstj['actualNativeDerivedNewUnintendedContactsOrGradeLoss']),'actualHalfFrameNativeDerivedSourceSampleCount':firstj['actualHalfFrameNativeDerivedSourceSampleCount']}];allgood=False
for f0,f1 in intervals[1:]:
 pp=Q/f'BASAL-V4-RING0-FIXED-SOURCE-INTERVAL-{f0}-{f1}.json'
 P=pairs_for(f0,f1);ids=np.unique(np.r_[T[P.ravel()].ravel(),*gids.values()]);A=np.searchsorted(ids,T[P[:,0]]);B=np.searchsorted(ids,T[P[:,1]]);gmap={k:np.searchsorted(ids,v) for k,v in gids.items()}
 st=(G.start[TF[P[:,0]]],G.start[TF[P[:,1]]]);end=(G.end[TF[P[:,0]]],G.end[TF[P[:,1]]]);bad=[];rest0=rest1=wind0=wind1=0;minGrade={k:[1e8,-1e8] for k in keys}
 static=f0>=dates[-1];oldstatic=newstatic=None;pre_rest=None
 if static:
  oldstatic=interp(base,f0,ids);newstatic=interp(new,f0,ids);allactive=np.ones(len(P),bool);pre_rest=(contacts(oldstatic[A],oldstatic[B],allactive),contacts(newstatic[A],newstatic[B],allactive))
 for f in np.arange(f0,f1+.001,.5):
  active=(st[0]<=f)&(st[1]<=f)&(end[0]>f)&(end[1]>f)
  xr=oldstatic if static else interp(base,f,ids);yr=newstatic if static else interp(new,f,ids)
  if static:ro,rn=(pre_rest[0]&active,pre_rest[1]&active)
  else:ro=contacts(xr[A],xr[B],active);rn=contacts(yr[A],yr[B],active)
  x=wind(xr,f,ids);y=wind(yr,f,ids);o=contacts(x[A],x[B],active);n=contacts(y[A],y[B],active)
  br=np.flatnonzero(rn&~ro);bw=np.flatnonzero(n&~o);rest0+=int(ro.sum());rest1+=int(rn.sum());wind0+=int(o.sum());wind1+=int(n.sum())
  lost=[]
  for k,v in gmap.items():
   a=x[v].astype(float);b=y[v].astype(float);p=a[:,2]-grade(a[:,0],a[:,1]);q=b[:,2]-grade(b[:,0],b[:,1]);minGrade[k][0]=min(minGrade[k][0],float(q.min()));minGrade[k][1]=max(minGrade[k][1],float(q.max()))
   if (p>0).any() and (p<0).any() and not ((q>0).any() and (q<0).any()):lost.append(k)
  if len(br) or len(bw) or lost:bad.append({'frame':float(f),'actualNewUnintendedRestPairs':P[br].tolist(),'actualNewUnintendedWindPairs':P[bw].tolist(),'actualTrueOriginalMixedSoilGradeLostRootAxes':lost})
  if int(round(f*2))%80==0:print('frame',f,'interval',f0,f1,'pairs',len(P),'bad',len(bad),flush=True)
 row={'interval':[f0,f1],'actualConservativeSourcePairCount':len(P),'actualHalfFrameNativeDerivedSourceSampleCount':int(round((f1-f0)*2))+1,'actualPriorRestContacts':rest0,'actualCandidateRestContacts':rest1,'actualPriorWindContacts':wind0,'actualCandidateWindContacts':wind1,'actualNativeDerivedNewUnintendedContactsOrGradeLoss':bad,'actualCurrentTrueRootTransitionGroundGradeExtremaM':minGrade,'actualKeyProofSHA256':H(keyproof)}
 with pp.open('x') as h:json.dump(row,h,indent=2,sort_keys=True);h.write('\n')
 allresults.append({'file':pp.name,'sha256':H(pp),'interval':row['interval'],'actualBadFrameCount':len(bad),'actualHalfFrameNativeDerivedSourceSampleCount':row['actualHalfFrameNativeDerivedSourceSampleCount']})
 print(f0,f1,'pairs',len(P),'bad',len(bad),flush=True)
 if bad:allgood=False
out=Q/'ACTUAL-COPPER-BASAL-RING0-FIXED-V4-COMPLETE-INTERKEY-FAILURE-DIAGNOSIS.json'
# Identify actual source ownership for all new pair vertices without skipping any pair.
owners={}
for k in ns['a']:
 b,n,t=L[k]
 for i in range(len(t)):
  for j in range(n):owners[b+i*n+j]=(k,i)
for k,g in G.roster.items():
 for group in ('first','second'):
  for i in g[group]:owners[int(i)]=(k+' '+group,-1)
detail=[]
for rr in allresults:
 jj=J(Q/rr['file'])
 for bad in jj['actualNativeDerivedNewUnintendedContactsOrGradeLoss']:
  for channel in ('actualNewUnintendedRestPairs','actualNewUnintendedWindPairs'):
   for pair in bad[channel]:
    detail.append({'frame':bad['frame'],'kind':channel,'actualPairTriangles':pair,'actualTriangleSourceOwnerRows':[[owners.get(int(v),('unknown',-2)) for v in T[int(i)]] for i in pair]})
with out.open('x') as h:json.dump({'kind':'Actual stock-derived V4 integrated basal body/root shape candidate half-frame source proof, no actual native or optic','actualFullSourceKeyProofSHA256':H(keyproof),'actualCompleteAllImpactedHalfFrameSourceIntervalsPass':allgood and len(allresults)==len(intervals),'actualActualOriginalStemRing0BuriedSinkerAndRootShaftsExact':True,'actualOriginalWindControlReferenceKeysAllExact':True,'actualChangedOriginalSourceVertices':len(changed),'actualSourceIntervalWitnesses':allresults,'actualFailureSourceOwners':detail,'nativeStarted':False},h,sort_keys=True,indent=2);h.write('\n')
print('OUTPUT',H(out),allgood,len(allresults),len(intervals),flush=True)
