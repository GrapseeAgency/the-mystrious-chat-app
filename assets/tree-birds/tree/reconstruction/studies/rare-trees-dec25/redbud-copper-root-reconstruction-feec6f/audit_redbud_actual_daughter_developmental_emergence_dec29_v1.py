"""Actual Redbud capped distal daughter branch emergence stages. Measured
nearest source triangle signed distance, both fans, and the actual measured
interface boundary. No synthetic branch growth and no invented aperture.
Nearest-face sign is a local surface diagnostic, not a watertight-solid or
continuous development certification."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_actual_later_daughter_material_junction_cut_source_dec29_v1 import tris
from audit_cercis_fagus_actual_f166_leaf_root_seat_support_dec29_v1 import closest
def main():
 p=argparse.ArgumentParser()
 for key in ('receipt','bundle','young','cut','out'):p.add_argument(key,type=Path)
 a=p.parse_args()
 pins=('cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a','f612bd858134e1571d3870831cc935b639ec53aad7e9a25dba01f7f0c3ca4259','126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678','838d885cda4f31545ba2ec863029df0092614ae1e3787a9d574d9fbb89ce3cd1')
 need(not a.out.exists() and tuple(H(p) for p in (a.receipt,a.bundle,a.young,a.cut))==pins,'same actual source age atlas and measured interfaces')
 q=json.loads(a.receipt.read_text());y=json.loads(a.young.read_text());c=json.loads(a.cut.read_text())
 r=next(x for x in y['originalBranchesAndMaterialApertureRows'] if x['owner']==q['target']);first=r['originalFirstShaftIDs'];host=set(range(first[0],first[0]+42))|set(r['originalBoundaryIDs'])|set(np.asarray(r['originalTransitionIDs']).ravel().tolist())
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'exact all source arrays')
 ids=d['original_ids'];rows=[]
 for f in (193,282,506):
  P=d[f'raw_{f}'].astype(float);fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces=[flat[l:r].tolist() for l,r in zip(off[:-1],off[1:])];lookup={int(v):j for j,v in enumerate(fi)}
  for k in q['actualOriginalDaughters']:
   j=q['actualOriginalJunctionSchemaByAxis'][k];cap=j['actualOriginalBaseCapFaceID']
   if cap not in lookup:continue
   base=min(faces[lookup[cap]]);child=set(range(base,base+30));need(set(faces[lookup[cap]])==set(range(base,base+6)),'same ring topology')
   active=sorted(child&set(flat.tolist()));Z=P[np.searchsorted(ids,active)];real_ids=np.asarray(active);baseP=P[np.searchsorted(ids,np.arange(base,base+6))];center=baseP.mean(0);radius=np.linalg.norm(baseP-center,axis=1)
   hostchecks=[]
   for fan in (0,1):
    A,AL=tris(P,ids,faces,fi,host,fan);N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]
    vals=[]
    for v in np.r_[center[None,:],Z]:
     C=np.asarray([closest(v,t) for t in A]);i=int(np.argmin(np.linalg.norm(C-v,axis=1)));dist=float(np.linalg.norm(C[i]-v));signed=float((v-C[i])@N[i]);vals.append((dist,signed,AL[i],C[i].tolist()))
    matching=next(x for x in c['actualRows'] if x['actualDaughter']==k and x['actualSourceFrame']==f and x['fan']==fan)
    # Base and tip source positions kept verbatim, no inferred velocities.
    byring=[]
    for ir in range(5):
     index=np.flatnonzero((real_ids>=base+6*ir)&(real_ids<base+6*(ir+1)))
     if not len(index):continue
     sv=np.asarray([vals[i+1][1] for i in index]);byring.append({'originalRingIndex':ir,'originalIDs':real_ids[index].tolist(),'actualMinMaxLocalNormalDistanceM':[float(sv.min()),float(sv.max())],'actualExactOriginalXYZ':Z[index].tolist()})
    hostchecks.append({'fan':fan,'nearestBaseCenterLocalNormalDistanceM':vals[0][1],'nearestBaseCenterDistanceM':vals[0][0],'nearestBaseCenterActualParentFacet':vals[0][2], 'nearestBaseCenterActualParentXYZ':vals[0][3], 'actualSourceRings':byring,'actualMeasuredInterfaceClosed':matching['closedSingleMeasuredInterface'],'actualMeasuredInterfaceSegmentCount':len(matching['actualMaterialIntersectionSegments'])})
   rows.append({'actualOriginalDaughter':k,'actualOriginalFrame':f,'actualOriginalBirth':j['actualOriginalAxisBirth'],'actualOriginalBaseCapFaceID':cap,'actualOriginalBaseCenterXYZ':center.tolist(),'actualOriginalBaseRadiusMinMaxM':[float(radius.min()),float(radius.max())],'actualOriginalActorRecordsUnchanged':len([v for v in q['actualAgeRows'][str(f)]['actualAttachedOriginalActors'] if v['originalRow']['owner']==k]),'actualOriginalSourceChecks':hostchecks})
 out={'kind':'Actual Redbud early-to-late capped daughter signed local source emergence and measured material cut, no invented geometry, growth interpolations or whole crown acceptance','pins':pins,'actualRows':rows,'actualSourceExactUnchanged':True,'wholeLifecycleAccepted':False,'nativeStarted':False,'priorStrictAndLateLeafHoldsUnchanged':True};a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(H(a.out),[(r['actualOriginalDaughter'],r['actualOriginalFrame'],[(v['nearestBaseCenterLocalNormalDistanceM'],v['actualMeasuredInterfaceClosed']) for v in r['actualOriginalSourceChecks']]) for r in rows])
if __name__=='__main__':main()
