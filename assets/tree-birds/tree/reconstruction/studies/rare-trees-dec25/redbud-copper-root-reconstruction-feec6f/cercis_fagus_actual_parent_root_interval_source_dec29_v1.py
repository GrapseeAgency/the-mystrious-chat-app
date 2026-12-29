"""Derive a finite common material-inside interval from actual full local
ancestor tube intersections for each literal original child base ray.
Previous one-internode extension overshot the ancestor and stays held.
No arbitrary extension-length retry, no mutation, no native."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_actual_later_daughter_material_junction_cut_source_dec29_v1 import tris
from copper_actual_later_daughter02_measured_proximal_support_dec29_v1 import ray
PINS={'rising-sun-redbud':('cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a','f612bd858134e1571d3870831cc935b639ec53aad7e9a25dba01f7f0c3ca4259','126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678','48f09002c2507f4adc6ac7d1896c694a52e6382bbe33993a8029855e9b3ea558'),'copper-beech':('3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5','7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943','280d7e3073b7d021f75d89f82fef5c155b0a31f73473ae5a1db9df3bca746ee3')}
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=PINS)
 for k in ('receipt','bundle','young','prior','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(x) for x in (a.receipt,a.bundle,a.young,a.prior))==PINS[a.species],'exact source and first-internode overshoot hold')
 q=json.loads(a.receipt.read_text());y=json.loads(a.young.read_text());old=json.loads(a.prior.read_text());need(all(x['held'] for x in old['actualRows']),'prior all long extension held')
 r=next(x for x in y['originalBranchesAndMaterialApertureRows'] if x['owner']==q['target']);host=q['target'].rsplit('/',1)[0];hr=next(x for x in y['originalBranchesAndMaterialApertureRows'] if x['owner']==host);b=hr['originalFirstShaftIDs'][0];n=len(hr['originalFirstShaftIDs']);bd=np.asarray(r['originalBoundaryIDs']);I=(bd-b)//n;js=range(11,16) if a.species=='rising-sun-redbud' else range(4,10);js=list(js)
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_ids'];need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'exact all original source arrays')
 out=[]
 for prev in old['actualRows']:
  f=prev['actualFrame'];P=d[f'raw_{f}'].astype(float);fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces=[flat[l:h].tolist() for l,h in zip(off[:-1],off[1:])];scope=set(range(b,b+len(next(x for x in q['actualAgeRows'][str(f)]['actualBranchStationGeometry'] if x['owner']==host)['actualMaterialStationCenters'])*n));Q=[]
  for i in range(int(I.min()),int(I.max())):
   for j in js[:-1]:Q.append([b+i*n+j%n,b+i*n+(j+1)%n,b+(i+1)*n+(j+1)%n,b+(i+1)*n+j%n])
  O=np.asarray(prev['actualOriginalFirstRingWorldXYZ']);D=-np.asarray(prev['actualOriginalFirstInternodeDisplacement']);D/=np.linalg.norm(D);rows=[];intervals=[]
  for fan in (0,1):
   A=[];L=[]
   for k,v in enumerate(Q):
    z=v[fan:]+v[:fan]
    for j in (1,2):t=[z[0],z[j],z[j+1]];A.append(P[np.searchsorted(ids,t)]);L.append(['actual omitted original patch',k,j-1,t])
   M,ML=tris(P,ids,faces,fi,scope,fan);A=np.r_[np.asarray(A),M];L += [['actual original ancestor',k,j,t] for k,j,t in ML]
   N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]
   allrows=[]
   for i,origin in enumerate(np.r_[O,O.mean(0)[None,:]]):
    data=[]
    for j,T in enumerate(A):
     # Signed full line: backward ray plus inverse ray.
     for s in (-1,1):
      hit=ray(origin,s*D,T)
      if hit is None:continue
      t,point,w=hit;nd=float(N[j]@D)
      if abs(nd)<1e-8:continue
      data.append((s*t,nd,L[j],point.tolist(),list(w)))
    data.sort(key=lambda x:x[0]);groups=[]
    for row in data:
     if groups and abs(groups[-1][0][0]-row[0])<1e-8:groups[-1].append(row)
     else:groups.append([row])
    valid=[];cross=[];held=False
    for g in groups:
     sense={np.sign(x[1]) for x in g}
     if len(sense)!=1:held=True;continue
     cross.append((float(np.mean([x[0] for x in g])),int(next(iter(sense)))))
    # Every inside segment requires measured entrance then exit; no
    # assumption about open-ended line outside reconstructed parent.
    for (t,s),(u,v) in zip(cross,cross[1:]):
     if s==-1 and v==1 and u>max(t,0):valid.append([max(0,t),u])
    if len(valid)!=1:held=True
    if not held:intervals.append(valid[0])
    allrows.append({'actualOriginalRingIndexOrCenter':i,'actualSignedMaterialRayCrossings':cross,'actualInsideIntervalsM':valid,'actualHitRecords':data,'held':held})
   rows.append({'fan':fan,'actualRays':allrows})
  feasible=len(intervals)==14 and max(x[0] for x in intervals)<min(x[1] for x in intervals)
  lo=max(x[0] for x in intervals) if intervals else None;hi=min(x[1] for x in intervals) if intervals else None
  out.append({'actualFrame':f,'actualAllFourteenRayIntervals':rows,'actualCommonInsideIntervalM':[lo,hi],'actualCommonFeasible':bool(feasible),'actualMidpointDerivedProximalLengthM':(lo+hi)*.5 if feasible else None,'actualLongOvershootOriginalLengthM':prev['actualProposedProximalLengthM'],'actualPriorLongExtensionStillHeld':True})
 result={'kind':'Actual full local ancestor ray material interval, both fans, all original six base ring vertices and center. Source diagnostic only; candidate not authored, geometry and all old holds unchanged.','species':a.species,'pins':PINS[a.species],'actualRows':out};a.out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(H(a.out),[(r['actualFrame'],r['actualCommonFeasible'],r['actualCommonInsideIntervalM']) for r in out])
if __name__=='__main__':main()
