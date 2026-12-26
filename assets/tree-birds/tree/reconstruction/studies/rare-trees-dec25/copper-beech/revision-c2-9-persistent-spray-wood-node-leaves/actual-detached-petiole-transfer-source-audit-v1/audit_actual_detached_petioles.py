#!/usr/bin/env python3
"""Actual parent stored native adult/young spray and detached leaf source
station/clock correspondence. Identify true petiole transfer discontinuity.
No native launch, frame edit, camera change or scene write.
"""
from pathlib import Path
import hashlib,json,mmap,struct,sys,math
from collections import defaultdict,Counter
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;P=D.parent/'revision-c2-8-1-true-host-wind-agefill-lineage-fix';sys.path.insert(0,str(D/'src'))
from spray_shedding import COUNTS,LOWERS,live_blades
from persistent_spray_wood import ease

def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
E=P/'native-true-host-wind-stock-v6-1/EXPECTED-TRUE-HOST-WIND-NATIVE-STOCK.json';assert H(E)=='5096d5fce6cb99441269d18db431e93bb185570ac4b1b9c5e6fc1ec2da0c7041';e=J(E)
raw=P/'sanitized-v1'/str(e['nativeFileStem']+'.portable.blend');assert H(raw)=='0162c2225f0207a3bea4a7bac96f62f80fb9b6666e3dc3e1ab5beca190c2b3d2'
S=J(D/'src/PERSISTENT-ANNUAL-SPRAY-EXPECTATIONS.json');donors=S['actualOriginalFourDonors']
paired={'young detached leaf':'young spray',**{'falling leaf '+str(k):'adult spray '+str(k) for k in range(4)}}
lookup=defaultdict(list);got={};allgroups=set(paired)|set(paired.values())
for g in allgroups:
 n=e['expectedOrgansByGroup'][g]
 for k,h in e['sourceScalarAttributeHashes'][g].items():lookup[n*4,h].append((g,k))
 for f,h in e['actualExpectedSourceMeasuredStationPoseHashes'][g].items():lookup[n*12,h].append((g,'pose:'+f))
 if g in paired:lookup[n*12,e['sourceAllDetachedGroupReleaseAndGradeHashes'][g]['correctedFrozenSourceAnchorFloat32SHA256']].append((g,'frozen'))
with raw.open('rb') as h:
 with mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as m:
  pos=12;size={n for n,h in lookup}
  while pos+24<=len(m):
   code,n,ptr,sd,nr=struct.unpack_from('<4sIQii',m,pos);p=pos+24;end=p+n;assert end<=len(m)
   if code==b'DATA' and n in size:
    v=m[p:end];k=(n,hashlib.sha256(v).hexdigest())
    if k in lookup:
     x=np.frombuffer(v,dtype='<f4').copy()
     for q in lookup[k]:
      if q in got:assert np.array_equal(got[q],x)
      else:got[q]=x
   if code==b'ENDB':assert n==0 and end==len(m);break
   pos=end
assert set(got)==set(q for v in lookup.values() for q in v)

def attached_time_interp(g,ix,dates):
 keys=sorted(map(int,e['actualExpectedSourceMeasuredStationPoseHashes'][g]));out=np.empty((len(ix),3),dtype='f8');row=got[g,'pose:'+str(keys[-1])].reshape(-1,3)
 j=np.minimum(len(keys)-1,np.maximum(0,np.searchsorted(keys,dates,side='right')-1))
 for k in np.unique(j):
  mask=j==k;f=keys[k];p=got[g,'pose:'+str(f)].reshape(-1,3);srcidx=ix[mask]
  if k==len(keys)-1:out[mask]=p[srcidx];continue
  nx=keys[k+1];n=got[g,'pose:'+str(nx)].reshape(-1,3);t=(dates[mask].astype('f8')-f)/(nx-f);out[mask]=(1.-t[:,None])*p[srcidx]+t[:,None]*n[srcidx]
 return out.astype('<f4')

def inverse_ease_area(a):
 lo=0.;hi=1.
 for _ in range(64):
  mid=(lo+hi)*.5
  if (mid*mid*(3.-2.*mid))**2<a:lo=mid
  else:hi=mid
 return (lo+hi)*.5
ratios=np.array([inverse_ease_area(x) for x in LOWERS[:-1]]+[0.],dtype='f8')
report=[];summary=Counter();all_separation=[];all_gap=[];all_release=[]
author=J(P/'deliver'/str(e['nativeFileStem']+'.author.json'));info={v['group']:v for v in author['organAssets']}
for fall,src in paired.items():
 p=got[src,'pose:282'].reshape(-1,3);q=got[fall,'pose:282'].reshape(-1,3);po=got[src,'Support axis ordinal'];qo=got[fall,'Support axis ordinal'];m={(int(o),p[i].tobytes()):i for i,o in enumerate(po)};assert len(m)==len(p)
 ar=np.array([m[int(o),q[j].tobytes()] for j,o in enumerate(qo)],dtype='i8');assert len(set(map(int,ar)))==len(ar)
 # Exact actual source same lower-level physical twig seat; no inferred nearest neighbor.
 assert np.array_equal(p[ar],q) and np.array_equal(po[ar],qo)
 rb=got[fall,'Start frame'];rd=got[fall,'Release frame'];re=got[fall,'Exit frame'];a=got[src,'Start frame'][ar];z=got[src,'Exit frame'][ar];c=got[src,'Senescence span'][ar];open0=got[src,'Open span'][ar];sc=got[src,'Specimen scale'][ar]
 frozen=got[fall,'frozen'].reshape(-1,3);exact_node=attached_time_interp(src,ar,rd);err=np.linalg.norm(exact_node.astype('f8')-frozen.astype('f8'),axis=1)
 # Old actual native physical host frozen release position on same source
 # organ base, not the leaf's individual local nonzero petiole offset.
 assert np.max(err)<5e-5,(fall,float(np.max(err)))
 key=1 if src=='young spray' else int(src[-1]);piv=np.asarray(donors[str(key)]['pureSourceExpectedOriginalLerpPivots'],dtype='f8');pv=np.linalg.norm(piv,axis=1);lives=live_blades(key)
 removed=[sorted(set(lives[i])-set(lives[i+1])) for i in range(len(lives)-1)]+[list(lives[-1])];assert sorted(sum(removed,[]))==list(range(10))
 events=z.astype('f8')[:,None]-c.astype('f8')[:,None]*ratios[None,:];dt=events-rd.astype('f8')[:,None];near=np.argmin(np.abs(dt),axis=1);delay0=dt[np.arange(len(rd)),near];selected=np.array([min(removed[int(i)],key=lambda j:pv[j]) for i in near],dtype=int)
 # Lower bound: choose nearest-to-host original blade of the closest real
 # abscission cohort. Actual old detached anchor is at the host base while
 # its corresponding physical blade root is this positive radial distance.
 release_scale=sc.astype('f8')*ease((events[np.arange(len(rd)),near]-a)/open0)
 gap=release_scale*pv[selected];expect_no_attached_at_release=np.count_nonzero(rd>=z)
 for i in range(len(rd)):
  summary['originalDistinctRepresentativeFallRows']+=1
  summary['originalStartBeforeRelease']+=int(rb[i]<rd[i]);summary['originalDropAlreadyPastAllAttachedBladeExit']+=int(rd[i]>=z[i]);summary['originalReleaseNotWithinHalfFrameOfAnyRealBladeRemoval']+=int(abs(delay0[i])>.5);summary['originalReleaseNotWithinOneFrameOfAnyRealBladeRemoval']+=int(abs(delay0[i])>1.);summary['associatedActuatorNearestActualBladeNodeMoreThanOneCentimetreFromOldFrozenBase']+=int(gap[i]>.01)
 all_separation.extend(gap.tolist());all_gap.extend(np.abs(delay0).tolist());all_release.extend((rd-z).tolist())
 report.append({'originalDetachedGroup':fall,'actualCorrespondingOriginalAnnualSprayGroup':src,'actualOneToOneExactSameNativePhysicalHostAndStoredPointRows':len(ar),'originalActualSeparateDetachedDonorPolygonCount':info[fall]['faces'],'originalAttachedSingleSprayBladePolygonCount':60,'actualOldFrozenHostReleaseAnchorVersusSameSourceSprayBaseMaxErrorM':float(err.max()),'actualOriginalRepresentativeBeforeReleaseCount':int(np.count_nonzero(rb<rd)),'actualOldRepresentativeReleaseAtOrAfterEntireAttachedGroupExitCount':int(expect_no_attached_at_release),'actualNearestOriginalAbscissionTimingAbsErrorFramesQuantiles':[float(x) for x in np.quantile(np.abs(delay0),[0,.25,.5,.75,.9,1])],'nearestOldActualBladeRootOffsetFromFrozenHostMQuantiles':[float(x) for x in np.quantile(gap,[0,.25,.5,.75,.9,1])],'oldActualRepresentativeSourceReleaseVsAttachedRowExitFrameQuantiles':[float(x) for x in np.quantile(rd-z,[0,.25,.5,.75,.9,1])],'actualDistinctRepresentativeRowToSameSprayRowIndexSHA256':hashlib.sha256(np.asarray(ar,dtype='<i4').tobytes()).hexdigest(),'actualSuggestedClosestExistingBladeLossEventIndexSHA256':hashlib.sha256(np.asarray(near,dtype='<i4').tobytes()).hexdigest(),'actualNearestBladeOriginalIDChoiceSHA256':hashlib.sha256(np.asarray(selected,dtype='<i4').tobytes()).hexdigest()})
 print(fall,len(ar),'actual old frozen host position residual',float(err.max()),'release gap median',float(np.median(np.abs(delay0))),'root gap median',float(np.median(gap)),flush=True)
r={'kind':'Exact parent saved native source old detached representative versus corresponding genuine original attached blade node and event; source diagnostic only','actualParentNeutralNativeRawSHA256':H(raw),'actualParentStoredNativePointDeckExpectationSHA256':H(E),'actualCurrentSealedPersistentSpraySourceManifestSHA256':H(D/'SOURCE-CHECKPOINT-C2-9.json'),'actualExistingDetachedRepresentativesSummary':dict(summary),'allActualOldRepresentativeClosestBladeRemovalAbsFrameGapQuantiles':[float(x) for x in np.quantile(all_gap,[0,.25,.5,.75,.9,1])],'allActualNearestPhysicalBladeRootOffsetMQuantiles':[float(x) for x in np.quantile(all_separation,[0,.25,.5,.75,.9,1])],'allOldReleaseVsOriginalAttachedRowExitFrameQuantiles':[float(x) for x in np.quantile(all_release,[0,.25,.5,.75,.9,1])],'groupActualNativeSourceEvidence':report,'nativeStarted':False,'limits':'This proves exact old frozen host position, old actual native source scalar fields and existing donor physical local geometry; not rendered motion or current C2.9 native author. Original falling actors were illustrative independent leaf geometry, not every attached blade. A next true exact handoff should retain existing representative row identities and original attached blade membership clocks, set only each represented detached leaf to its closest actual existing abscission event and exact own original leaf donor, pivot/root, source orientation and frozen routed wind, keep real flight duration/grade and test no duplicate or pop; no added leaf count. Requires separate source and native review.'}
out=Q/'ACTUAL-DETACHED-PETIOLE-TRANSFER-SOURCE-AUDIT.json'
with out.open('x') as h:json.dump(r,h,indent=2,sort_keys=True);h.write('\n')
print('RESULT',H(out),dict(summary),'median actual source physical leaf node gap',np.median(all_separation),'median closest actual event gap frames',np.median(all_gap),flush=True)
