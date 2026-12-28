#!/usr/bin/env python3
"""Exact original C2.9 root/central-host local source recovery at f18/f28.
Only original stem/roots/required ancestor rows are evaluated; original
axis enumeration, actual growth clocks, terrain triangles, both diagonal
fans and old predicates remain intact. Reproduce the incomplete prior
chronology's 16 held half-date poses and retain exact row/face IDs and NPZ
for subsequent genuine local grade or contact correction. No native.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
HERE=Path(__file__).resolve().parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
F=lambda a,d='<f4':hashlib.sha256(np.asarray(a,dtype=d).tobytes()).hexdigest()
PINS={
'audit_copper_fagus_juvenile_root_descent_cold_factory_dec28_v1.py':'8c4d24614ba1596357d50988b55ff08c8906cc40c98467d1064c977a81514b60',
'copper_fagus_juvenile_root_descent_reconstruction_dec28_v1.py':'ffcb729f259e52c571af6e077a853664908df0cc55dc2daaa6535451bb712fd4',
'copper_fagus_juvenile_root_descent_cold_bridge_dec28_v2.py':'4ed31f0482bab7e1eb4dfb83b2c99884048c0669b3350396477b0f04ffb2d0b3',
'copper_fagus_cold_root_only_original_index_kernel_dec28_v1.py':'5de66475a2ab75dd376a20276a1455ff15f8c702b5164428623e3e3c9243a4b5',
'COPPER-FAGUS-JUVENILE-ROOT-DESCENT-COLD-BRIDGE-DEC28-V2.json':'83fe61089ad27d4b6bbc464c411f30adb137f77810977b8985067a6be7eb50f5',
'COPPER-FAGUS-JUVENILE-ROOT-DESCENT-COLD-CHRONOLOGY-DEC28-V3-PARTIAL-HOLD.json':'8161de7c645f0f9003d50fbc0f4ca14159a95e81013a7a8285a278ec354c804c'}
def need(c,s):
 if not c:raise RuntimeError(s)
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path);p.add_argument('--permit',required=True);a=p.parse_args()
 need(a.permit=='ROOT_COORDINATED_COPPER_F18_F28_COMPACT_SOURCE_ONLY','root source lane coordination required')
 npz=a.out.with_suffix('.npz')
 need(a.out.is_absolute() and not a.out.exists() and not npz.exists(),'new absolute paths only')
 for k,h in PINS.items():need(H(HERE/k)==h,'exact saved source pin mismatch '+k)
 prior=json.loads((HERE/'COPPER-FAGUS-JUVENILE-ROOT-DESCENT-COLD-CHRONOLOGY-DEC28-V3-PARTIAL-HOLD.json').read_text())
 need(prior['exit']==124 and 'SPAN 18 28 held 16' in prior['actualOutputKnown'],'exact earlier incomplete hold required')
 w=json.loads((HERE/'COPPER-FAGUS-JUVENILE-ROOT-DESCENT-COLD-BRIDGE-DEC28-V2.json').read_text())['actualStableWeights']
 # Reuse exact pinned original terrain and factory setup only. Its original
 # heavy full-geometry loop is never imported/executed.
 P=HERE/'audit_copper_fagus_juvenile_root_descent_cold_factory_dec28_v1.py';src=P.read_text();env={'__file__':str(P),'__name__':'source_setup'}
 exec(compile(src[:src.index('records=[];held=[]')],str(P),'exec'),env)
 cw,g,L,faces,meta,grade,roots=(env[k] for k in ('cw','g','L','faces','meta','grade','roots'))
 from copper_fagus_cold_root_only_original_index_kernel_dec28_v1 import prepare
 from copper_fagus_juvenile_root_descent_cold_bridge_dec28_v2 import apply_weights
 from copper_fagus_juvenile_root_descent_reconstruction_dec28_v1 import shaft_ids
 fn,sub,C,ids,remap=prepare(cw,g,L)
 need(L.vertex_count==221272 and len(faces)==205257,'exact original C2.9 full topology')
 deck={};changed=[];keyrecords=[]
 for f in (18,28):
  x=fn(f);y,moves=apply_weights(sub,C,x,grade,f,w);delta=np.any(x!=y,axis=1);changed.append(delta);deck[f]=(x,y)
  # Prior actual full-source process stdout persisted both counts exactly.
  need(int(delta.sum())==6636,'compact original V2 changed count mismatch at '+str(f))
  need(np.array_equal(x[:,:2],y[:,:2]),'source XY changed')
  for k in roots:need(np.array_equal(x[C.sockets[k]['boundary']],y[C.sockets[k]['boundary']]),'original stem aperture changed')
  keyrecords.append({'frame':f,'originalSHA256':F(x),'candidateSHA256':F(y),'changedOriginalRows':int(delta.sum()),'actualRootDepthM':{m.axis:m.depth_m for m in moves}})
  print('COMPACT_ROOT_KEY',f,len(ids),int(delta.sum()),flush=True)
 mask=np.zeros(L.vertex_count,bool);mask[ids]=np.any(changed,axis=0)
 fans=[[],[]];faceid=[[],[]];start=[[],[]];end=[[],[]]
 for i,p0 in enumerate(faces):
  vertices=tuple(p0[:-1])
  if not mask[list(vertices)].any():continue
  need((remap[list(vertices)]>=0).all(),'actual changed root touches unavailable original neighbour')
  for d,v in enumerate((vertices,vertices[1:]+vertices[:1])):
   for j in range(1,len(v)-1):
    fans[d].append((v[0],v[j],v[j+1]));faceid[d].append(i);start[d].append(L.face_start[i]);end[d].append(L.face_end[i])
 fans=np.asarray(fans,int);faceid=np.asarray(faceid,int);start=np.asarray(start,float);end=np.asarray(end,float);local=remap[fans]
 capids={k:shaft_ids(L,k)[-1] for k in roots};caps={k:remap[v] for k,v in capids.items()}
 apertures={k:remap[L.sockets[k]['boundary']] for k in roots}
 X0,Y0=deck[18];X1,Y1=deck[28];records=[];held=[]
 # Match original failed chronology: f28 belongs to the next span.
 for f in np.arange(18.,28.5,.5):
  t=float((f-18.)/10.);x=((1-t)*X0+t*X1).astype('<f4');y=((1-t)*Y0+t*Y1).astype('<f4')
  need(np.array_equal(x[:,:2],y[:,:2]) and all(np.array_equal(x[v],y[v]) for v in apertures.values()),'source aperture or XY changed')
  badcap={};gradeRows={};faults=[]
  for k,ix in caps.items():
   q=y[ix];heights=q[:,2].astype(float)-grade(q[:,0],q[:,1]);gradeRows[k]={'maxCapHeightM':float(heights.max()),'originalWorstCapVertexID':int(capids[k][int(heights.argmax())])}
   if heights.max()>2e-7:badcap[k]=float(heights.max())
  for d,v in enumerate(local):
   sel=np.flatnonzero((start[d]<=f)&(f<end[d]));pp=x[v[sel]].astype(float);qq=y[v[sel]].astype(float)
   pn=np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0]);qn=np.cross(qq[:,1]-qq[:,0],qq[:,2]-qq[:,0]);pl=np.linalg.norm(pn,axis=1);ql=np.linalg.norm(qn,axis=1);ok=pl>1e-14
   dot=np.sum(pn[ok]*qn[ok],axis=1)/np.maximum(1e-30,pl[ok]*ql[ok]);ratio=ql[ok]/pl[ok];bad=(dot<=0)|(ratio<=0)
   for j,dd,rr in zip(sel[ok][bad],dot[bad],ratio[bad]):
    ii=fans[d,j];faults.append({'fan':d,'originalFaceID':int(faceid[d,j]),'originalVertexIDs':ii.tolist(),'actualOriginalOwners':sorted({str(meta[k][0]) for k in ii}),'normalDot':float(dd),'areaRatio':float(rr)})
  q={'frame':float(f),'originalCapGrade':gradeRows,'badCapGrade':badcap,'orientationFaults':faults};records.append(q)
  if badcap or faults:held.append(q)
 # Save raw endpoint arrays and topology first, guaranteeing a reusable
 # exact compact source even if a later diagnostic has to stop.
 names=sorted(roots);nr=np.asarray([len(capids[k]) for k in names],int);off=np.r_[0,np.cumsum(nr)].astype('<i8')
 np.savez_compressed(npz,original_source_ids=ids.astype('<i8'),original_raw_f18=X0,original_raw_f28=X1,original_v2_f18=Y0,original_v2_f28=Y1,original_fan_vertex_ids=fans.astype('<i8'),original_fan_face_ids=faceid.astype('<i8'),original_fan_start=start,original_fan_end=end,original_cap_row_offsets=off,original_cap_vertex_ids=np.concatenate([capids[k] for k in names]).astype('<i8'),original_root_names=np.asarray(names),original_aperture_vertex_ids=np.concatenate([np.asarray(L.sockets[k]['boundary'],int) for k in roots]))
 held_original=[q for q in held if q['frame']<28.]
 report={'kind':'Exact pinned C2.9 source root/central-host subset f18/f28, actual compact held halfdate source; no full/native replay','pins':PINS,'actualFullSourceRows':L.vertex_count,'actualRootHostRows':len(ids),'uncomputedAerialRows':L.vertex_count-len(ids),'actualOriginalIndexSHA256':F(ids,'<i8'),'actualRootHostAxes':list(sub),'actualEndpointSource':keyrecords,'actualChangedOriginalFanRowsPerDiagonal':[len(q) for q in fans],'actualOriginalCapRootNames':names,'actualHalfDates':records,'actualHeldOriginalSpanCount':len(held_original),'actualPrior16HoldCountMatches':len(held_original)==16,'actualHeldOriginalSpan':held_original,'actualF28EndpointSeparate':records[-1],'actualNPZBytes':npz.stat().st_size,'actualNPZSHA256':H(npz),'fullOriginalRowParityPending':True,'actualWholeTreeSweptContactsNotChecked':True,'nativeStarted':False,'visualAcceptance':False,'held':True}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n');print('COPPER_ACTUAL_COMPACT_HELD',H(a.out),len(held_original),flush=True)
if __name__=='__main__':main()
