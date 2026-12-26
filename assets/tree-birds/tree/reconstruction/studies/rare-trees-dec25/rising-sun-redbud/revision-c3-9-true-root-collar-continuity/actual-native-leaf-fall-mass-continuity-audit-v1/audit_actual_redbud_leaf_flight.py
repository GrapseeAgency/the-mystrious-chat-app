#!/usr/bin/env python3
"""Actual C3.9 native source old leaf size/flight/exit scalar audit.
No bpy, geometry author, edits, or native launch. Exact native raw bytes,
actual old source geometry-node size/flight formula; no rendered claim.
"""
from pathlib import Path
import hashlib,json,mmap,struct
from collections import defaultdict,Counter
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent

def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
E=D/'native-true-root-stock-v6/EXPECTED-TRUE-ROOT-NATIVE-STOCK.json';assert H(E)=='aaa3a02150fe6b404da1862f86c5458c4fd6dbecc6abcdc16242a08ee7618e48';e=J(E)
p=D/'sanitized-v1'/str(e['nativeFileStem']+'.portable.blend');assert H(p)=='4e6c928fae3ebedbfd0aca5444241862cd1de6ddb3037966ad0611a649ee7e73'
stock=D/'proof-native-true-root'/str(e['nativeFileStem']+'.compact.inspect.json');assert H(stock)=='dce8ca3aa1c476b5b6b09c8357f3de723ab2bbc13cd7e283b42d4b5176c1d0f7';gs={k for k in e['sourceAllDetachedGroupReleaseAndGradeHashes'] if 'leaf' in k or k=='young heart'}
lookup=defaultdict(list);got={}
for g in gs:
 n=e['expectedOrgansByGroup'][g]
 for k in ('Start frame','Exit frame','Release frame','Flight length','Open span','Senescence span','Specimen scale','Wind and phyllotaxis phase'):
  lookup[n*4,e['sourceScalarAttributeHashes'][g][k]].append((g,k))
with p.open('rb') as f:
 with mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
  pos=12;wanted={n for n,h in lookup}
  while pos+24<=len(m):
   code,n,ptr,sd,nr=struct.unpack_from('<4sIQii',m,pos);a=pos+24;b=a+n;assert b<=len(m)
   if code==b'DATA' and n in wanted:
    x=m[a:b];k=(n,hashlib.sha256(x).hexdigest())
    if k in lookup:
     q=np.frombuffer(x,dtype='<f4').copy()
     for g in lookup[k]:
      if g in got:assert np.array_equal(got[g],q)
      else:got[g]=q
   if code==b'ENDB':assert n==0 and b==len(m);break
   pos=b
assert set(got)==set(k for v in lookup.values() for k in v)
source=D/'src/build_species.py';s=source.read_text();assert "sz=self.m('MULTIPLY',self.named('Specimen scale'),self.m('MULTIPLY',onset,demise))" in s and "settle=self.ease(self.ratio(self.f,self.m('ADD',drop,self.m('MULTIPLY',fall,.72)),self.m('MULTIPLY',fall,.28)))" in s and "thin=self.m('MULTIPLY',sz,self.m('SUBTRACT',1.,self.m('MULTIPLY',.74,settle)))" in s

def ease(x):t=np.clip(x,0.,1.);return t*t*(3.-2.*t)
def qtile(x):return [float(v) for v in np.quantile(x,[0,.1,.25,.5,.75,.9,1])]
rows=[];all_loss=[];all_h=[];summary=Counter()
for g in sorted(gs):
 v={k:got[g,k] for k in ('Start frame','Exit frame','Release frame','Flight length','Open span','Senescence span','Specimen scale','Wind and phyllotaxis phase')};active=(v['Release frame']<672);assert active.any()
 b,e0,drop,flight,op,close,sc,phi=(v[k][active] for k in ('Start frame','Exit frame','Release frame','Flight length','Open span','Senescence span','Specimen scale','Wind and phyllotaxis phase'))
 on0=ease((drop-b)/op);on1=ease((drop+flight-b)/op);dem0=ease((e0-drop)/close);dem1=ease((e0-drop-flight)/close);s0=sc*on0*dem0;s1=sc*on1*dem1;groundlife=e0-drop-flight
 old_attached_visible=(drop>b-.01)&(drop<e0)&(s0>1e-5);actual_fall_ratio=np.divide(s1,s0,out=np.zeros_like(s0),where=s0>1e-6);loss=1-actual_fall_ratio
 # Source old horizontal scale at landing still has dry contraction zero;
 # thin z-scale already 26% at landing and starts at 72% flight. This is
 # geometric dimension change, not merely seasonal pigment or curl shape.
 count0=int(np.count_nonzero(groundlife<0));count1=int(np.count_nonzero(groundlife<1))
 summary['actualOriginalFallingLeafActorRows']+=len(b);summary['actualOriginallyInvisibleAtRelease']+=int(np.count_nonzero(~old_attached_visible));summary['actualOriginalEndsBeforeCompletingOwnFlight']+=count0;summary['actualOriginalHasLessThanOneGroundedFrame']+=count1;summary['actualShrinksHorizontalMoreThan20PercentBeforeGround']+=int(np.count_nonzero(loss>.2));summary['actualShrinksHorizontalMoreThan50PercentBeforeGround']+=int(np.count_nonzero(loss>.5));summary['actualFullNominalHorizontalAtReleaseAlreadyBelow80Percent']+=int(np.count_nonzero((on0*dem0)<.8))
 all_loss.extend(loss.tolist());all_h.extend(groundlife.tolist());rows.append({'group':g,'actualOriginalFallingRows':len(b),'actualOriginalFlightFrameQuantiles':qtile(flight),'actualOriginalLifetimeAfterLandingFrameQuantiles':qtile(groundlife),'actualOriginalEndedBeforeLanding':count0,'actualOriginalLessThanOneGroundedFrame':count1,'actualOriginalHorizontalScaleAtReleaseNormalizedQuantiles':qtile(on0*dem0),'actualOriginalHorizontalScaleChangeReleaseToLandingFractionQuantiles':qtile(loss),'actualOriginalHorizontalPreGroundShrinkOver20Percent':int(np.count_nonzero(loss>.2)),'actualOriginalHorizontalPreGroundShrinkOver50Percent':int(np.count_nonzero(loss>.5))})
 print(g,len(b),'life',float(np.min(groundlife)),'shrink median',float(np.median(loss)),flush=True)
r={'kind':'Actual current C3.9 stored native scalar + exact authored geometry node size formula audit, not optical or evaluated native motion','actualOriginalCurrentNeutralNativeRawSHA256':H(p),'actualCurrentNativeStockSHA256':H(stock),'actualSourceNativeScalarExpectationSHA256':H(E),'actualSourceNativeGeometryNodeFormulaSHA256':H(source),'actualAllOriginalFallingLeafSourceActorSummary':dict(summary),'actualAllOriginalLeafLossBeforeGroundFractionQuantiles':qtile(np.asarray(all_loss)),'actualAllOriginalGroundedSourceLifetimeFrameQuantiles':qtile(np.asarray(all_h)),'actualSourceOldVerticalShapeScaleAtFlightEndRelativeToOldHorizontal':.26,'actualSourceOldVerticalShapeContractionStartsAtFlightFraction':.72,'allActualStoredSourceGroupRows':rows,'nativeStarted':False,'limit':'Actual saved native scalar fields and source graph size math; not native evaluated or optical. Genuine leaf geometrical shrinking in air is distinct from natural leaf curl/rotation. Preserve original attached donor geometry, owner, all old source clocks, drift and flight. A possible separate correction is keep actual release dimensions through flight, place same real blade against actual original soil mesh and fade/settle only after actual contact; only adjust originally impossible grounded lifetimes if present and independently measured. Do not change living-season attached geometry.'}
q=Q/'ACTUAL-C39-NATIVE-LEAF-FALL-MASS-CONTINUITY-AUDIT.json'
with q.open('x') as h:json.dump(r,h,indent=2,sort_keys=True);h.write('\n')
print('RESULT',H(q),dict(summary),r['actualAllOriginalLeafLossBeforeGroundFractionQuantiles'])
