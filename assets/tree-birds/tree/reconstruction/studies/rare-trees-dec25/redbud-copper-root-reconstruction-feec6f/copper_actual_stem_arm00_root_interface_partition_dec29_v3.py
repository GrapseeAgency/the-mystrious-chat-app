"""Actual qualified mature Copper distal02 buried cap root source: close
the exact measured ancestor/new-child interface using both material
charts, source-only. Old early/other species and distal interfaces
remain held. All original material source positions untouched."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_actual_measured_branch_interface_chart_dec29_v1 import loop,normal,unit
from cercis_fagus_actual_branch_aperture_material_partition_dec29_v1 import partition
PINS=('3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5','0b1f2d581a664de02d813ddb6331b265586c5bc0eae2a1e7f1347b8947c73341')
def convert(label,first):
 kind,j,l,v=label
 if kind=='original child shaft':return ('child',int(j),int(l),tuple(v))
 if kind=='original omitted ancestor material':return ('parent',-10000-int(j),int(l),tuple(v))
 if kind=='actual ancestor neighbor':return ('parent',int(j),int(l),tuple(v))
 need(kind=='new true root transition','actual qualified source label')
 return ('child',-1-int(j),int(l),tuple(-1-i if i<176 else first[i-176] for i in v))
def main():
 p=argparse.ArgumentParser()
 for k in ('receipt','bundle','qualified','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(x) for x in (a.receipt,a.bundle,a.qualified))==PINS,'exact actual qualified rooted source')
 q=json.loads(a.receipt.read_text());old=json.loads(a.qualified.read_text())
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_ids'];need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'exact original arrays')
 out=[]
 for r in old['actualRows']:
  f=r['actualFrame']
  if r['held']:
   out.append({'actualFrame':f,'held':True,'reason':'previous developmental contact hold; not promoted'});continue
  V0=d[f'raw_{f}'].astype(float);V={int(i):v for i,v in zip(ids,V0)};new=np.asarray(r['actualProposedTransportedRootWorldXYZ'][:-22]);first=r['actualOriginalFirstRingIDs'];need(np.array_equal(r['actualProposedTransportedRootWorldXYZ'][-22:],np.asarray([V[i] for i in first])),'actual original first ring exact');V.update({-1-i:v for i,v in enumerate(new)})
  for z in r['actualChecks']:
   fan=z['fan'];need(not z['held'],'exact qualified mature both fans');seam,order=loop(z['actualMaterialIntersectionGraph']);groups={};sidehold=[];seen={}
   graphEdges={tuple(sorted(e)) for e in z['actualMaterialIntersectionGraph']['actualEdges']}
   for seg in z['actualMeasuredMaterialSegments']:
    a0=convert(seg['actualAncestorFacet'],first);b0=convert(seg['actualChildFacet'],first);P=np.asarray([V[i] for i in a0[3]]);C=np.asarray([V[i] for i in b0[3]]);pn=normal(P);cn=normal(C);pair=[]
    for x in seg['actualEndpoints']:
     pt=np.asarray(x['actualXYZ']);dist=np.linalg.norm(seam-pt,axis=1);j=int(np.argmin(dist));need(dist[j]<1e-8,'actual seam vertex matched')
     ab=np.asarray(x['actualAncestorMaterialBarycentric']);bb=np.asarray(x['actualChildMaterialBarycentric']);need(np.linalg.norm(ab@P-pt)<1e-8 and np.linalg.norm(bb@C-pt)<1e-8,'both material chart positions exact');pair.append((j,tuple(ab),tuple(bb)))
    i,j=pair[0][0],pair[1][0];key=tuple(sorted((i,j)));need(key in graphEdges,'actual exact measured seam edge');seen[key]=True
    t=unit(seam[j]-seam[i]);ps=float(np.cross(pn,t)@cn);cs=float(np.cross(cn,t)@pn)
    if ps*cs>=0 or min(abs(ps),abs(cs))<1e-8:sidehold.append([i,j,ps,cs])
    groups.setdefault(a0,set()).add((i,j,pair[0][1],pair[1][1],ps>0));groups.setdefault(b0,set()).add((i,j,pair[0][2],pair[1][2],cs>0))
   need(set(seen)==graphEdges,'each measured real seam edge has both original/new material charts')
   parts=[partition([k[0],k[1],k[2]],list(k[3]),sorted(v)) for k,v in sorted(groups.items())];ec={}
   for p0 in parts:
    for reg in p0['actualChartRegions']:
     if reg['actualOutside']:
      for u,v in reg['actualSeamBoundaryEdges']:ec.setdefault(tuple(sorted((u,v))),[]).append([p0['actualOriginalSourceTriangle'][0],u,v])
   bad=[]
   for i,j in graphEdges:
    k=tuple(sorted((f's:{i}',f's:{j}')));v=ec.get(k,[])
    if len(v)!=2 or {p[0] for p in v}!={'parent','child'} or v[0][1:]!=v[1][1:][::-1]:bad.append([k,v])
   out.append({'actualFrame':f,'fan':fan,'held':bool(sidehold or bad or any(x['held'] for x in parts)),'actualSeamXYZ':seam.tolist(),'actualMeasurableSeamEdgeCount':len(graphEdges),'actualTransverseHolds':sidehold,'actualUnpairedSeamEdges':bad,'actualPartitions':parts,'actualOriginalSourceUnchanged':True})
 result={'kind':'Actual mature primary branch measured ancestor/exact curved new root material-chart partition. Source only, no completed whole local union or native.','actualPins':PINS,'actualRows':out,'priorEarlyCopperAndDistalHoldsUnchanged':True};a.out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(H(a.out),[(x['actualFrame'],x.get('fan'),x['held'],len(x.get('actualPartitions',[])),len(x.get('actualUnpairedSeamEdges',[]))) for x in out])
if __name__=='__main__':main()
