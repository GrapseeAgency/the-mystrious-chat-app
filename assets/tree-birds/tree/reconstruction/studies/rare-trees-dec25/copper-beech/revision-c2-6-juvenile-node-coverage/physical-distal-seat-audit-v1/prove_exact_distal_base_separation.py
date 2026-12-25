#!/usr/bin/env python3
"""Exact source polygon AABB lower bounds, not a proxy-only joint diagnosis.
Frames are actual earlier native-stored-coordinate SHA-matched source poses.
"""
from pathlib import Path
import hashlib,json,sys
from collections import defaultdict
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;slug=D.parent.name;bee=slug=='copper-beech'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def need(c,m):
 if not c:raise AssertionError(m)
p=Q/'ACTUAL-SOURCE-DISTAL-SEAT-CENSUS.json';j=json.loads(p.read_text())
m=D/('SOURCE-CHECKPOINT-C2-6.json' if bee else 'SOURCE-CHECKPOINT-C3-7.json');need(h(m)==j['sourceManifestSHA256'],'exact prior source and actual proxy evidence')
sys.path.insert(0,str(D/'src'));import cambial_wood as C
sp,a=C.grow_tree(slug);faces,meta,L=C.wood_geom(a);owners=[x[0] for x in meta]
def bbox_dist(lo1,hi1,lo2,hi2):
 # lower bound of Euclidean distance for any points in two closed axis-aligned boxes.
 x=np.maximum(0.,np.maximum(lo1-hi2,lo2-hi1));return np.sqrt(np.sum(x*x,axis=-1))
result=[]
for w in j['dates']:
 f=w['frame'];xyz=C.wood_at(a,L,f);need(F(xyz)==w['exactPreviouslyEstablishedNativeStoredPoseFloat32SHA256'],'same exact old native-matched source coordinates')
 keys=list(dict.fromkeys(x['axis'] for x in w['largestRadiusFlaggedPotentialSeatWitnesses']+w['largestBaseClearanceProxyWitnesses'] if x['baseRingAllOutsideOuterRingProxy']))
 need(all(k not in L.sockets and a[k]['host'] is not None for k in keys),'actual assigned old unwelded child source axes')
 names=set(keys)|{a[k]['host'] for k in keys};loops=defaultdict(list)
 for i,face in enumerate(faces):
  if not L.face_start[i]<=f<L.face_end[i]:continue
  ids=np.asarray(face[:-1],int);ks=set(owners[n] for n in ids)&names
  if ks:
   coords=xyz[ids].astype(float);lo=coords.min(axis=0);hi=coords.max(axis=0)
   for k in ks:loops[k].append((i,ids,lo,hi))
 st=C.roots_at(a,f);out=[]
 for k in keys:
  host=a[k]['host'];b,n,t=L[k];b0,n0,t0=L[host];vr=xyz[b0:b0+n0*len(t0)].reshape(len(t0),n0,3).astype(float);centre=vr.mean(axis=1)
  child=xyz[b:b+n*len(t)].reshape(len(t),n,3).astype(float);childcentre=child[0].mean(axis=0)
  hseat=min(a[k]['seat'],st.reach[host]);param=C.mapped(np.asarray(t0),st.reach[host]);hostactual=np.array([np.interp(hseat,param,centre[:,i]) for i in range(3)])
  # This directly compares actual source deformed parent centerline to
  # the child's original analytic parent seat. It is causal evidence,
  # not a claim of exact contact on a curved host surface.
  hostanalytic=np.asarray(st[host])+C.sample(a[host]['path'],hseat)-a[host]['path'][0]
  ht=loops[host];ct=loops[k];need(ht and ct,'actual active source polygon sets')
  hlo=np.asarray([x[2] for x in ht]);hhi=np.asarray([x[3] for x in ht]);clo=np.asarray([x[2] for x in ct]);chi=np.asarray([x[3] for x in ct])
  # Host includes any polygon that owns any vertex of the host, including
  # actual transition boundary and mixed host/parent collars. The child
  # includes its full active physical polygon set. Conservative boxes,
  # no assumed fan triangulation, no false positive gap if boxes overlap.
  allgap=bbox_dist(clo[:,None,:],chi[:,None,:],hlo[None,:,:],hhi[None,:,:]);ma=np.unravel_index(np.argmin(allgap),allgap.shape);closest=float(allgap[ma])
  basecap=set(range(b,b+n));basefaces=[x for x in ct if set(x[1])<=basecap];need(len(basefaces)==1,'actual unwelded child real separate proximal cap')
  cap=basefaces[0];capgap=bbox_dist(cap[2][None,:],cap[3][None,:],hlo,hhi);ci=int(np.argmin(capgap))
  globalgap=float(bbox_dist(clo.min(axis=0),chi.max(axis=0),hlo.min(axis=0),hhi.max(axis=0)))
  capglobal=float(bbox_dist(cap[2],cap[3],hlo.min(axis=0),hhi.max(axis=0)))
  # Positive face-box lower bound rigorously implies no intersection of
  # any stored source polygons in these actual assigned host and child
  # surface sets (including quads), independent of triangulation. Positive
  # whole-box gap additionally rules out one surface embedded in the other.
  out.append({'axis':k,'assignedParent':host,'level':a[k]['level'],'actualNativeMatchedSourceFrame':f,'actualUnweldedProximalCapFaceIndex':cap[0],'actualParentActivePolygonCount':len(ht),'actualChildActivePolygonCount':len(ct),'sourceFullChildToAssignedHostFaceAABBMinimumLowerBoundM':closest,'sourceFullChildAndAssignedHostGlobalAABBSeparationLowerBoundM':globalgap,'sourceProximalCapToAssignedParentFaceAABBLowerBoundM':float(capgap[ci]),'sourceProximalCapOutsideAssignedParentGlobalAABBLowerBoundM':capglobal,'actualVerifiedNoSourcePolygonSurfaceContact':closest>0.,'actualVerifiedChildAndParentEntireBoundsDisjoint':globalgap>0.,'minimumLowerBoundWitnessChildFaceIndex':ct[ma[0]][0],'minimumLowerBoundWitnessParentFaceIndex':ht[ma[1]][0],'proximalCapNearestLowerBoundParentFaceIndex':ht[ci][0],'actualCentrelineAtAssignedSeatM':hostactual.tolist(),'originalAnalyticAssignedHostSeatM':hostanalytic.tolist(),'actualOldChildBaseCentreM':childcentre.tolist(),'actualParentShiftFromAnalyticSeatM':float(np.linalg.norm(hostactual-hostanalytic)),'actualChildRootOffsetFromAnalyticSeatM':float(np.linalg.norm(childcentre-hostanalytic)),'actualChildRootOffsetFromDeformedHostCentreM':float(np.linalg.norm(childcentre-hostactual))})
 out.sort(key=lambda v:v['sourceFullChildToAssignedHostFaceAABBMinimumLowerBoundM'],reverse=True)
 result.append({'frame':f,'previousActualNativeMatchedSourceCoordinateSHA256':F(xyz),'auditedActualUnweldedProxyWitnessCount':len(out),'exactNonzeroSurfaceSeparationWitnessCount':sum(x['actualVerifiedNoSourcePolygonSurfaceContact'] for x in out),'exactEntireBoundsDisjointWitnessCount':sum(x['actualVerifiedChildAndParentEntireBoundsDisjoint'] for x in out),'sourceWitnesses':out})
 print(slug,f,'checked',len(out),'strict surface-separation',result[-1]['exactNonzeroSurfaceSeparationWitnessCount'],'entire bounds disjoint',result[-1]['exactEntireBoundsDisjointWitnessCount'],'strongest',[(x['axis'],round(x['sourceFullChildToAssignedHostFaceAABBMinimumLowerBoundM'],5)) for x in out[:3]],flush=True)
 del xyz,loops
z={'kind':'Actual existing native-matched source geometry exact conservative polygon separation evidence, no Blender launch or model mutation','species':slug,'sourceManifestSHA256':h(m),'priorActualSourceDistalProxyCensusSHA256':h(p),'dates':result,'proofMethod':'Full active stored source faces associated with assigned host (including mixed transition faces) and child. Positive minimum AABB-to-AABB distance over all polygon pairs is rigorous lower bound for surface separation, independent of native triangulation. Positive whole-object bounds separation additionally rules out embedding within the assigned host. This cannot prove the child does not touch a different neighboring branch.','geometryCauseEvidence':'Actual parent tube is displaced by authored curved collar, but old child rooted center remains close to old analytic (pre-deformation) host seat. Compare each actual source centerline with old analytic seat. Corrective work must propagate true deformed host seats to descendants AND their attached organs/flight anchors, preserving biological identity, original dimensions, growth clocks and other accepted geometry.','limits':['Only selected strongest/largest previously flagged proxies are exact-confirmed; no claim all proxy flagged axes are detached. No actual native pixel proof or revised geometry yet.','Local actual source coordinates are byte-identical to previous native stored pose expectation; F632 visual and runtime evaluations remain unperformed.']}
with (Q/'EXACT-SOURCE-DISTAL-BASE-SEPARATION.json').open('x') as f:json.dump(z,f,indent=2,sort_keys=True);f.write('\n')
print('receipt',h(Q/'EXACT-SOURCE-DISTAL-BASE-SEPARATION.json'))
