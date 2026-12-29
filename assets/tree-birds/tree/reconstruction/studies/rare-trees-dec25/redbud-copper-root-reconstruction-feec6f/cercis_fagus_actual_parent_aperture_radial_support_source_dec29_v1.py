"""Measure the true parent material seat using actual original ancestor
shaft stations and the current branch first-ring positions. Unlike old
rigid-shift or outer-hole squeeze, no living shaft/leaf/outer parent
vertex moves. Reconstruct only the omitted ancestor material patch
facets geometrically from exact existing raw station positions, and
measure inward rays from each literal branch ring along its true axis.
This is a source anatomical input, not a welded aperture or contact PASS.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from copper_actual_later_daughter02_measured_proximal_support_dec29_v1 import ray
PINS={'rising-sun-redbud':('cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a','f612bd858134e1571d3870831cc935b639ec53aad7e9a25dba01f7f0c3ca4259','126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678','50fbde930d53399792d452e1d3f285f9f28c86579c774737d0c9fbdc17ddc1ba'),'copper-beech':('3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5','7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943','fefa0ce240579e659d7e142ccaeb7df0613ba1eff1485c40ef9fab619f185503')}
def unit(x):
 n=np.linalg.norm(x);need(n>0,'actual nonzero source tangent');return x/n
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=PINS);p.add_argument('receipt',type=Path);p.add_argument('bundle',type=Path);p.add_argument('young',type=Path);p.add_argument('prior',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 need(not a.out.exists() and tuple(H(x) for x in (a.receipt,a.bundle,a.young,a.prior))==PINS[a.species],'exact source branch atlas and diagnosed existing folds')
 q=json.loads(a.receipt.read_text());y=json.loads(a.young.read_text());z=json.loads(a.prior.read_text());recs={r['owner']:r for r in y['originalBranchesAndMaterialApertureRows']};k=q['target'];host=k.rsplit('/',1)[0];r=recs[k];h=recs[host]
 bd=np.asarray(r['originalBoundaryIDs']);tr=np.asarray(r['originalTransitionIDs']);shaft=np.asarray(r['originalFirstShaftIDs']);b=h['originalFirstShaftIDs'][0];n=len(h['originalFirstShaftIDs']);I=np.asarray([(v-b)//n for v in bd]);J=np.asarray([(v-b)%n for v in bd]);js=list(range(11,16)) if a.species=='rising-sun-redbud' else list(range(4,10));need(set(J)=={x%n for x in js},'actual parent material chart bounds')
 with np.load(a.bundle,allow_pickle=False) as g:d={key:g[key] for key in g.files}
 need(q['actualArraySHA256']=={key:F(v,v.dtype.str) for key,v in d.items()},'exact all original atlas arrays');ids=d['original_ids'];rows=[]
 for f in (193,282,506):
  P=d[f'raw_{f}'].astype(float);fi=d[f'face_ids_{f}'];offset=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces=[tuple(flat[l:r]) for l,r in zip(offset[:-1],offset[1:])];active={tuple(sorted(v)) for v in faces}
  def get(i):
   j=np.searchsorted(ids,i);need(np.array_equal(ids[j],i),'actual original ancestor/material patch source vertices');return P[j]
  outer=get(bd);trans=get(tr.ravel()).reshape(2,len(bd),3);first=get(shaft);second=get(shaft+len(shaft));A=unit(second.mean(0)-first.mean(0));radius=float(np.linalg.norm(first-first.mean(0),axis=1).mean())
  # Actual inherited parent material grid facet corners; present and
  # omitted quads classified explicitly, not inferred fake branch.
  quads=[];qxyz=[];omitted=[]
  for i in range(int(I.min()),int(I.max())):
   for j in js[:-1]:
    v=[b+i*n+j%n,b+i*n+(j+1)%n,b+(i+1)*n+(j+1)%n,b+(i+1)*n+j%n];quads.append(v);qxyz.append(get(v));omitted.append(tuple(sorted(v)) not in active)
  need(all(omitted),'actual historical giant material aperture patch omitted at current age')
  Q=np.asarray(qxyz);checks=[];normalspan=np.ptp(outer,axis=0)
  for fan in (0,1):
   tris=[];labels=[]
   for v,t in zip(quads,Q):
    vi=v[fan:]+v[:fan];T=np.r_[t[fan:],t[:fan]]
    for j in (1,2):tris.append(T[[0,j,j+1]]);labels.append([vi[0],vi[j],vi[j+1]])
   hitrows=[]
   # Rays choose finite source facet with smallest positive backwards
   # distance, not nearest arbitrary host facet. Also record forward
   # case if original nominal first ring is already inside true parent.
   for i,o in enumerate(np.r_[first,first.mean(0)[None,:]]):
    back=[(t,j) for j,T in enumerate(tris) if (t:=ray(o,-A,T)) is not None];forward=[(t,j) for j,T in enumerate(tris) if (t:=ray(o,A,T)) is not None]
    B=min(back,key=lambda x:x[0][0]) if back else None;F0=min(forward,key=lambda x:x[0][0]) if forward else None
    def rec(hit):
     if hit is None:return None
     (dist,point,w),j=hit;return {'actualAncestorFacetIDs':labels[j],'actualDistanceM':dist,'actualHitXYZ':point.tolist(),'actualMaterialBarycentric':list(w)}
    hitrows.append({'actualOriginalRingID':int(shaft[i]) if i<len(shaft) else 'center','actualOriginalPosition':o.tolist(),'actualInwardRay':rec(B),'actualForwardRay':rec(F0)})
   good=all(x['actualInwardRay'] is not None for x in hitrows)
   checks.append({'fan':fan,'actualReinstatedParentMaterialFacets':labels,'actualOriginalShaftInwardRayAllSeven':good,'actualRayRows':hitrows})
  prior=[x for x in z['actualRows'] if x['actualFrame']==f]
  # Source boundaries and both transition rings measured; no edit.
  rows.append({'actualFrame':f,'actualTargetOwner':k,'actualAncestorOwner':host,'actualOriginalBoundaryIDs':bd.tolist(),'actualOriginalOuterSourceSpanXYZM':normalspan.tolist(),'actualOriginalFirstShaftRingIDs':shaft.tolist(),'actualOriginalFirstShaftMeanRadiusM':radius,'actualOriginalFirstShaftTangent':A.tolist(),'actualOriginalTransitionIDs':tr.tolist(),'actualOriginalOuterBoundaryWorldXYZ':outer.tolist(),'actualOriginalTransitionWorldXYZ':trans.tolist(),'actualOriginalFirstShaftWorldXYZ':first.tolist(),'actualOriginalOmittedAncestorQuads':quads,'actualOriginalOmittedAncestorQuadWorldXYZ':Q.tolist(),'actualStrictPriorParentWitnessRows':sum(len(x['actualRows']) for x in prior),'actualChecks':checks,'actualAllSevenRaySupportFeasibleBothFans':all(x['actualOriginalShaftInwardRayAllSeven'] for x in checks),'actualSourcePositionsUnchanged':True})
 out={'kind':'True parent material aperture radial support source diagnosis, exact original ancestor grid restored only as virtual witness. No source mutation, no new mesh or strict qualification.','species':a.species,'pins':PINS[a.species],'actualRows':rows,'priorAllStrictAperturesHeld':True,'nativeStarted':False};a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(H(a.out),[(r['actualFrame'],r['actualAllSevenRaySupportFeasibleBothFans'],[[x['actualInwardRay'] is not None for x in v['actualRayRows']] for v in r['actualChecks']]) for r in rows])
if __name__=='__main__':main()
