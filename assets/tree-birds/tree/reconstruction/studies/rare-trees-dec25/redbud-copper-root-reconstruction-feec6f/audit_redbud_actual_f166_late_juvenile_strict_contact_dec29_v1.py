#!/usr/bin/env python3
"""Exact finite new-to-existing/current-new source contact screen. No other
actor motion. Both diagonal fans, same retained SAT; root tube contacts are
separate only when true original measured seat lies within root-ring radius
of that actual wood triangle. Otherwise held. This is not continuous proof.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_fagus_actual_f166_new_leaf_source_pose_dec29_v1 import *
HERE=Path(__file__).resolve().parent
def dist(P,T):
 a,b,c=T;v=b-a;w=c-a;u=P-a;N=np.cross(v,w);n=float(N@N)
 if n>0:
  Q=P-N*float((P-a)@N)/n;z=Q-a;vv=v@v;ww=w@w;vw=v@w;den=vv*ww-vw*vw
  if den>0:
   x=(ww*(v@z)-vw*(w@z))/den;y=(vv*(w@z)-vw*(v@z))/den
   if x>=0 and y>=0 and x+y<=1:return float(np.linalg.norm(P-Q))
 def edge(a,b):
  u=b-a;t=float(np.clip((P-a)@u/max(u@u,1e-30),0,1));return float(np.linalg.norm(P-a-t*u))
 return min(edge(a,b),edge(b,c),edge(c,a))
def main():
 p=argparse.ArgumentParser();p.add_argument('roster',type=Path);p.add_argument('bundle',type=Path);p.add_argument('override',type=Path);p.add_argument('out',type=Path);a=p.parse_args();need(not a.out.exists() and H(a.roster)=='3f50c6b504086bb90ba89a5d5cd032e121dc250c589834af9a37a028fcd5c1a2' and H(a.bundle)=='eb559887cf083f82b5b9131b0ef7202791711df398cfc73e6e2138fb5913fe32' and H(a.override)=='8cbae86ae52dccf0eb53308ab1bad877eb6bfbfb25eae1d83c678e4d0d5ded05','exact qualified source and finite broadphase')
 sat=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';sp=HERE/'audit_cercis_calyx_axis_actual_peer_contacts_dec29_v1.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4' and H(sp)=='910f64594ed21cd1b2a4ad41604075559c2df21fc3266fcb09017673363925c8','preserved SAT and scan');exact=onlyfn(sat,'exact_sat');scan=onlyfn(sp,'scan');scan.__globals__['need']=need
 q=json.loads(a.roster.read_text());rows=q['actualAppendCandidates']
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 with np.load(a.override,allow_pickle=False) as z:ov=z['actual_actor_local_override_xyz']
 X=d['wood_xyz'].astype(float);fids=d['wood_face_ids'];off=d['wood_offsets'];flat=d['wood_poly_vertices'];ids=d['wood_original_ids'];ix=np.searchsorted(ids,flat);need(np.array_equal(ids[ix],flat),'exact actual wood indices');lookup={int(v):i for i,v in enumerate(fids)};ot={i:world_existing(d,i,ov if i==58 else None) for i in sorted({i for r in rows for i in r['actualPotentialExistingActorRows']})};poses=[pose(r['actualSourceRow'],d['donor_open'],d['donor_fold']) for r in rows];need(all(F(P,'<f8')==r['actualWorldXYZSHA256'] for (P,M,w),r in zip(poses,rows)),'actual roster exact')
 rootids=set(range(662,667));res=[]
 for fan in (0,1):
  DT,DL=fan_triangles(d['donor_offsets'],d['donor_faces'],d['donor_material_tissue'],fan)
  for i,(r,(P,M,w)) in enumerate(zip(rows,poses)):
   A=P[DT];seat=M[:3,3];radius=max(np.linalg.norm(P[j]-seat) for j in rootids);WT=[];WL=[];qual=[];held=[];peer=[]
   for fid in r['actualPotentialWoodFaceIDs']:
    j=lookup[fid];z=ix[off[j]:off[j+1]].tolist();z=z[fan:]+z[:fan]
    for k in range(1,len(z)-1):WT.append(X[[z[0],z[k],z[k+1]]]);WL.append((fid,k-1))
   if WT:
    WT=np.asarray(WT);hit,n=scan(A,WT,exact)
    for u,v in sorted(hit):
     x=DL[u];y=WL[v];ds=dist(seat,WT[v]);row={'donor':[x[0],x[1],x[2]],'actualWood':[y[0],y[1]],'actualSeatDistanceM':ds}
     if x[2]=='petiole' and rootids.intersection(DT[u]) and ds<=radius+1e-9:qual.append(row)
     else:held.append(row)
   else:n=0
   for j in r['actualPotentialExistingActorRows']:
    hit,k=scan(A,ot[j][DT],exact);peer.append({'actualOldActorRow':j,'strictPairs':[[DL[u],DL[v]] for u,v in sorted(hit)],'broads':k})
   need(not r['actualPotentialEarlierNewActorGroupIndices'],'actual candidate-new broadphase originally empty')
   # Distinct nearest measured host contact evidence; no floating actor is qualified.
   nearest=min((dist(seat,t) for t in WT),default=float('inf'));res.append({'fan':fan,'newAppendGroupIndex':r['actualSourceRow']['newAppendGroupIndex'],'actualRootRingRadiusM':radius,'actualNearestMeasuredSeatFacetDistanceM':nearest if np.isfinite(nearest) else None,'actualRootRingSeatContactPairs':qual,'heldWoodPairs':held,'existingPeers':peer,'woodBroadphase':n,'qualified':bool(qual) and not held and not any(k['strictPairs'] for k in peer)})
 by={r['newAppendGroupIndex']:[] for r in res}
 for r in res:by[r['newAppendGroupIndex']].append(r)
 qualified=[i for i,v in by.items() if len(v)==2 and all(r['qualified'] for r in v)]
 out={'kind':'Actual finite new-leaf strict local old wood/source foliage both fans at f166; append-only candidate groups only; all missing intended root attachments and physical contact holds retained','actualRosterSHA256':H(a.roster),'actualRows':res,'actualQualifiedBothFansAppendIndices':qualified,'actualHeldBothFansAppendIndices':[i for i in by if i not in qualified],'continuousAcrossAgePending':True,'nativeStarted':False};a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),len(qualified),len(by)-len(qualified),flush=True)
if __name__=='__main__':main()
