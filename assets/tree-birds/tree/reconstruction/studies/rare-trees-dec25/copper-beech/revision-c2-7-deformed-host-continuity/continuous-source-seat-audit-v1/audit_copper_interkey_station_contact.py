#!/usr/bin/env python3
"""Read-only source audit of actual linear interpolated old-organ point keys
at additional physical wood keys, before native wind. No bpy or source save.
At exact wood-only dates the wood pose is a stored source value. Earlier
organ groups still interpolate 16 old source dates against 23 wood dates.
Conservative distance to ALL actual assigned parent tube segment boxes
proves disconnected source bases without inventing a radius/nearest tree.
"""
from pathlib import Path
import hashlib,json,sys,math
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent
sys.path.insert(0,str(D/'src'))
import cambial_wood as C
from true_host_seats import TrueHostSeats
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise AssertionError(m)
def S(x):
 t=max(0.,min(1.,float(x)));return t*t*(3-2*t)
ep=D/'native-deformed-host-stock-v5/EXPECTED-DEFORMED-HOST-NATIVE-STOCK.json'
need(H(ep)=='aa19089d89f50c71d0815bbda8b74c5547e4f4abe7f8aba43b90e0d84d3552df','exact C2.7 independent source expectation')
E=J(ep);mp=D/E['sourceManifestName'];m=J(mp);pol=J(D/'src/DISTAL-HOST-SEAT-POLICY.json')
need(H(mp)==E['sourceManifestSHA256'] and all(H(D/n)==v['sha256'] and (D/n).stat().st_size==v['bytes'] for n,v in m['files'].items()),'exact complete sealed C2.7 source')
need(H(D/'src/DISTAL-HOST-SEAT-POLICY.json')==E['policySHA256'],'exact prior source seat and collision policy')
sp,a=C.grow_tree('copper-beech');faces,meta,L=C.wood_geom(a);M=TrueHostSeats(a,L,meta);del faces,meta
rows=C.org('copper-beech',sp,a);names,span,early,owner,seat,normal=M.organ_plan(rows);new=set(pol['selectedStrictDetachedAxes'])
wooddates=tuple(C.wood_frames(a));old=tuple(sorted(int(f) for f in E['actualExpectedSourceMeasuredStationPoseHashes']['young spray']))
extra=sorted(set(wooddates)-set(old))
need(len(extra)==7 and extra==[96,111,117,129,138,148,169],'actual earlier organ-only coarse deck/wood fine key difference')
groups=[g for g in names if early[g] and tuple(sorted(map(int,E['actualExpectedSourceMeasuredStationPoseHashes'][g])))==old]
# Actual source indexed input group rows, retained physical station owner
# IDs and all old donor sizes/clocks. Filter genuinely active on tree, not
# already flying or fallen; require non-negligible source open scale.
data={};cache={};rot=None;rposes={}
def pose(f):
 global rot
 if f in cache:return cache[f]
 st=C.roots_at(a,f);rposes[f]=st;raw=C.wood_at(a,L,f,st);need(F(raw)==pol['exactPriorWoodPoseHashes'][str(f)],'exact old stored wood pose')
 x,_=M.wood_pose(raw,st,pol['measuredSeatPolicy'],new,pol['collisionDeflectionPolicy']);need(F(x)==pol['exactCorrectedWoodPoseHashes'][str(f)],'exact current corrected stored wood pose')
 if rot is None:rot=M.rotations.copy()
 else:need(np.array_equal(rot,M.rotations),'source invariant physical branch rigid orientation policy')
 cache[f]=x
 return x
def seats(f,g,stored):
 x=pose(f);sl=span[g];v=M.station_points(x,rposes[f],owner[sl],seat[sl],normal[sl]);v=np.asarray(v,dtype='<f4')
 if stored:need(F(v)==E['actualExpectedSourceMeasuredStationPoseHashes'][g][str(f)],'actual pinned C2.7 original organ source coordinates '+g)
 return v
def boxdist(points,owners,x):
 # All true ring-pair sweep boxes on the assigned physical original
 # branch only, including currently hidden ring geometry. If even this
 # superset has distance>0, source point cannot touch this host.
 d=np.empty(len(points),float)
 for i in np.unique(owners):
  z=np.flatnonzero(owners==i);b,n,t=M.base[i],M.side[i],M.nring[i];tube=x[b:b+n*t].reshape(t,n,3).astype(float)
  lo=np.minimum(tube[:-1].min(1),tube[1:].min(1));hi=np.maximum(tube[:-1].max(1),tube[1:].max(1))
  v=points[z,None,:].astype(float);gap=np.maximum(np.maximum(lo[None]-v,v-hi[None]),0.)
  d[z]=np.min(np.linalg.norm(gap,axis=2),axis=1)
 return d
allr=[]
for f in extra:
 i=np.searchsorted(old,f);a0,b0=old[i-1],old[i];w=(f-a0)/(b0-a0);x=pose(f);detail=[]
 for g in groups:
  rr=rows[g];sl=span[g];sourceactive=[]
  for j,q in enumerate(rr):
   op,sn=C.phenology_spans(g,q);scale=q['scale']*S((f-q['birth'])/op)*S((q['end']-f)/sn)
   if q['birth']<=f<min(q['drop'],q['end']) and scale>1e-5:sourceactive.append(j)
  if not sourceactive:continue
  idx=np.asarray(sourceactive,int);own=owner[sl][idx];A=seats(a0,g,True)[idx];B=seats(b0,g,True)[idx]
  actual=((1.-w)*A.astype(float)+w*B.astype(float)).astype('<f4')
  wanted=seats(f,g,False)[idx];dist=np.linalg.norm(actual.astype(float)-wanted.astype(float),axis=1)
  db=boxdist(actual,own,x);wb=boxdist(wanted,own,x)
  need(np.max(wb)<1e-5,'new independently measured physical source seat should be inside actual host box')
  strict=np.flatnonzero(db>1e-5);bad=[]
  for j in np.argsort(db[strict])[-12:][::-1]:
   k=int(strict[j]);q=rr[idx[k]];bad.append({'originalGroupRow':int(idx[k]),'actualOriginalHostAxis':q['owner'],'sourceSeat':float(q['seat']),'sourceBirthFrame':float(q['birth']),'sourceReleaseFrame':float(q['drop']),'oldLinearInterpolatedBaseToAllAssignedTubeBoxLowerBoundM':float(db[k]),'oldActualLinearInterpolatedToPhysicalSeatErrorM':float(dist[k]),'newIndependentMeasuredSeatBoxDistanceM':float(wb[k])})
  detail.append({'group':g,'actualActiveAttachedNonTinyOriginalRows':len(idx),'rigorouslyDisconnectedInterpolatedGroupBaseRows':len(strict),'maxBoxLowerBoundM':float(db.max()),'medianOriginalLinearToMeasuredSeatErrorM':float(np.median(dist)),'maxOriginalLinearToMeasuredSeatErrorM':float(dist.max()),'maxIndependentPhysicalMeasuredSeatBoxDistanceM':float(wb.max()),'worstSourceRows':bad})
 record={'woodOnlyKey':f,'oldActualOrganBracket':[a0,b0],'actualOldOrganLinearWeight':float(w),'allActualWoodSourceFloat32SHA256':F(x),'originalAttachedRowsChecked':sum(v['actualActiveAttachedNonTinyOriginalRows'] for v in detail),'actualStrictDetachedBaseRowCount':sum(v['rigorouslyDisconnectedInterpolatedGroupBaseRows'] for v in detail),'maxProvenBoxGapM':max([v['maxBoxLowerBoundM'] for v in detail],default=0.),'groups':detail}
 allr.append(record);print('wood-only date',f,'checked',record['originalAttachedRowsChecked'],'strict detached',record['actualStrictDetachedBaseRowCount'],'max gap',record['maxProvenBoxGapM'],flush=True)
r={'kind':'Actual exact author-source linear interpolation contact audit only (not native or pixels)','species':'copper-beech','sourceManifestSHA256':E['sourceManifestSHA256'],'sourceExpectationSHA256':H(ep),'exactCorrectedKeyPoseDataReadback':True,'originalCoarseFixedOrganKeyDates':list(old),'originalWoodKeyDates':list(wooddates),'keyOnlyMismatchDates':extra,'sourceActiveEarlyCoarseGroups':groups,'allActualStrictDisconnectedSourceRowDateOccurrences':sum(v['actualStrictDetachedBaseRowCount'] for v in allr),'allActuallyActiveSourceRowDateOccurrences':sum(v['originalAttachedRowsChecked'] for v in allr),'allDates':allr,'doesNotClaimNativeEvaluationOrRenderedPixels':True,'boundsMethod':'Linear stored source coordinate interpolation at exact wood-only stored dates, excluding air/land and near-zero source open scale. Conservative ring-pair envelope of all actual assigned host tube rings, including hidden rings. Positive Euclidean distance to every source ring-pair box strictly proves station base outside full assigned tube envelope; does not by itself prove entire native donor tissue is disconnected, nor claim other source point contacts.'}
p=Q/'COPPER-ACTUAL-SOURCE-INTERKEY-STATION-CONTACT.json'
with p.open('x') as h:json.dump(r,h,indent=2,sort_keys=True);h.write('\n')
print('RESULT',r['allActuallyActiveSourceRowDateOccurrences'],r['allActualStrictDisconnectedSourceRowDateOccurrences'],H(p),p.stat().st_size,flush=True)
