#!/usr/bin/env python3
"""One low-priority exact source pass for actual C312 root observation and separate C3.3 correction."""
from pathlib import Path
import hashlib,json,sys,math,random,copy
import numpy as np
D=Path(__file__).resolve().parents[1];P=D.parent/'revision-c3-2-living-shoot-tip';A=D.parent/'revision-c3-1-2-seated-growth'
N='Rising-Sun-Redbud-Cambial-Rootplate-C3-1-2-Seated-Growth'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(a):return hashlib.sha256(np.asarray(a,dtype='<f4').tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def J(p):return json.loads(p.read_text())
mp=P/'SOURCE-CHECKPOINT-C3-2.json';need(H(mp)=='c67b693807a9391416b7cde166dc43f6bc4b7d6c2eb67b8dc08fc984b01a6482','exact C3.2 source')
need(all(H(P/n)==v['sha256'] for n,v in J(mp)['files'].items()),'all prior C3.2 bytes preserved')
for n in ('cambial_wood.py','plant_model.py','apical_growth.py','bark_age_fields.py','fast_exact_author.py','botanical_primitives.py','offline_blender_child.py'):need(H(D/'src'/n)==H(P/'src'/n),'prior original geometry/biology/leaf row source '+n)
png=A/'proof-native-c312'/(N+'.compact.f0282.root.png');proof=A/'proof-native-c312'/(N+'.compact.f0282.root.json')
need(H(png)=='f019e2dc974aad920824855e8e0138fc393124f3a034dba39769089a8ce9109e' and H(proof)=='d854ed582fb18192003422ad6f4c5b5ec7e58553d7568b17d63351b26e7074e3','actual observed matched native root optical evidence')
r=J(proof);need(r['actualRendered'] and r['renderedFrame']==282 and r['shot']=='root' and r['pngSHA256']==H(png),'actual C312 render identity')
auth=A/'deliver'/(N+'.author.json');need(H(auth)=='688c58eac89d6958be11d6120c4382e54a48b461f68dcbb6a3942ea41c8a12e2','actual prior exact author camera')
rp=J(auth)['model']['rootPlateCameraSourceWitness'];eye=np.array(rp['eye']);aim=np.array(rp['aim']);lens=rp['lensMM']
def unit(v):return np.asarray(v,float)/max(1e-12,np.linalg.norm(v))
fw=unit(aim-eye);rt=unit(np.cross(fw,(0,0,1)));up=np.cross(rt,fw)
def project(p):
 q=p-eye;z=float(q@fw)
 return (.5+float(q@rt)*lens/(13.5*z),.5+float(q@up)*lens/(24.*z),z) if z>0 else (float('nan'),float('nan'),z)
sys.path.insert(0,str(D/'src'))
import cambial_wood as C
from fast_exact_author import prepare_point_decks
from late_leaf_fall import apply_height_aware_fall,TARGET_GROUPS
from bark_axis_texture import bark_axis_coordinates,ATTR
sp,a=C.grow_tree('rising-sun-redbud');g=C.org('rising-sun-redbud',sp,a);dates=C.wood_frames(a);need(sum(map(len,g.values()))==23290,'same actual prior C312 and C32 additive group roster')
# Compute only affected point decks, exact original source operation
# and all existing age dates. No native, no whole adult canopy recomputation.
rows={k:copy.deepcopy(g[k]) for k in TARGET_GROUPS};old=copy.deepcopy(rows)
cache={};states={f:C.roots_at(a,f,cache) for f in dates};del cache
decks=prepare_point_decks(a,rows,dates,states)
notes=apply_height_aware_fall('rising-sun-redbud',rows,decks,dates)
need(all({k:v for k,v in x.items() if k not in ('fall','drift')}=={k:v for k,v in y.items() if k not in ('fall','drift')} for name in rows for x,y in zip(rows[name],old[name])),'original owner, node, birth/drop/end/scale unchanged')
need(all(5.<=x['newFall']<=x['oldFall'] for x in notes),'late flight duration bounded and height-related')
def ground(x,y):return C.ground_grade('rising-sun-redbud',float(x),float(y))
F0=282.;sec=F0/24.
# True old donor L from the original existing deterministic leaf anatomy.
rng=random.Random(87394);L=rng.uniform(.109,.142)
# Leaf animation in this source evaluation follows actual authored NG
# location math, including stored frozen release anchor and position wind.
def wind(pos):
 x,y,z=pos;lift=max(0.,min(1.,z/sp['H']))**1.52;sw=math.sin(sec*1.79+x*.73-z*.38);yy=math.sin(sec*3.73+y*1.12)
 return np.array((lift*(sw*.071+yy*.022),lift*(sw*.029+yy*.014),lift*yy*.008))
def one(group,i,row):
 start,stop=row['birth'],row['end'];birthscale,close=C.phenology_spans(group,row)
 scale=row['scale']*float(C.smooth((F0-start)/birthscale))*float(C.smooth((stop-F0)/close))
 if not start<F0<stop or scale<=1e-5:return None
 p=np.asarray(decks[group][-1][i],np.float32).astype(float)
 drop=row['drop'];q=max(0.,min(1.,(F0-drop)/row['fall']))
 if F0<drop:origin=p+wind(p);stage='attached'
 else:
  anchor=C.settled_release_anchor([v[i] for v in decks[group]],dates,drop).astype(np.float32).astype(float)
  landing=C.settled_leaf_ground('rising-sun-redbud',anchor,row,0.)[0]
  dx,dy,gz=np.asarray(landing,np.float32).astype(float);mod=q*(1.-q)*.42;flutter=math.sin(sec*5.16+row['flutter'])
  origin=anchor+np.array((dx*q+flutter*mod,dy*q,(gz-anchor[2])*q**1.63))+wind(p)*(1.-q)
  stage='landed' if q>=1 else 'flight'
 x,y,z=origin;h=float(z-ground(x,y));px,py,pz=project(origin)
 visible=pz>0 and 0<=px<=1 and 0<=py<=1
 shrink=.18+.04*math.sin(row['flutter']);dry=float(C.smooth((F0-drop-row['fall'])/16.));dim=L*scale*(1.-shrink*dry)
 return {'group':group,'sourceOwnerAxis':row['owner'],'sourceOwnerLevel':a[row['owner']]['level'],'sourceStationIndex':i,'stage':stage,'physicalModeledLaminaLengthM':dim,'centerWorldM':origin.tolist(),'centerAboveGradeM':h,'sourceProjectionNDC':[px,py],'centerInRootPortrait':visible,'rootProjectedLaminaApproxPixels':dim*lens*360/(13.5*pz) if pz>0 else 0.}
def selected(source,include_leader=False):
 z=[]
 for name,rr in source.items():
  if not include_leader and name=='leader juvenile leaf':continue
  for i,row in enumerate(rr):
   s=one(name,i,row)
   if s:z.append(s)
 return z
def summary(z):
 out={}
 for stage in ('attached','flight','landed'):
  q=[r for r in z if r['stage']==stage];v=[r for r in q if r['centerInRootPortrait']]
  h=[r['centerAboveGradeM'] for r in v];length=[r['physicalModeledLaminaLengthM'] for r in v]
  out[stage]={'totalSourceVisibleRowCount':len(q),'centersInActualRootCameraSourceProjection':len(v),'projectedSourceCenterHeightMRange':[min(h),max(h)] if h else [],'projectedCentersAbove0p05M':sum(x>.05 for x in h),'projectedCentersAbove0p30M':sum(x>.30 for x in h),'projectedCentresLaminaLengthMMax':max(length,default=0.),'projectedCentresLaminaLengthMP50':float(np.median(length)) if length else 0.}
 return out
v0=selected(old);v1=selected(rows);before=summary(v0);after=summary(v1);both=summary(selected(rows,True))
need(before['flight']['totalSourceVisibleRowCount']==2266 and before['landed']['totalSourceVisibleRowCount']==3702,'older actual C312 source stage census matches')
need(after['flight']['centersInActualRootCameraSourceProjection']<before['flight']['centersInActualRootCameraSourceProjection'],'no measured actual source root-projected airborne reduction')
need(after['flight']['totalSourceVisibleRowCount']<before['flight']['totalSourceVisibleRowCount']*.6,'late leaf flight not materially improved')
need(max(abs(x['centerAboveGradeM']-.004) for x in v1 if x['stage']=='landed')<.0011,'sampled source landed center near actual 3–5 mm grade')
print('REAL_ROOT_SOURCE_DIAGNOSIS',json.dumps({'before':before,'after':after,'notes':len(notes)},sort_keys=True),flush=True)
faces,meta,Lay=C.wood_geom(a);xyz=C.wood_at(a,Lay,282,states[282],{})
baseproof=D.parent/'revision-c3-1-1-exact-fast-author/proof/C3-1-1-EXACT-FAST-SOURCE-CHECK.json';need(H(baseproof)=='76a109b720b9de0fb010dfff12f422d0bf88dc4dff72a0c5d7f00256e9ad9cfa','exact original mature wood pose source witness')
orig=next(x for x in J(baseproof)['woodPoseStoredFloat32Witnesses'] if x['frame']==282);need(F(xyz)==orig['storedFloat32SHA256'],'same exact old mature wood arrays')
coords,wit=bark_axis_coordinates(a,Lay,xyz);need(coords.shape==(99506,3) and len(wit)==191,'all native point coordinates and actual shared collars')
# Shared collar field interpolation verified after float32 storage against
# actual source host boundary and same child first ring. No new geometry.
errs=[];long=[]
for k,sock in Lay.sockets.items():
 b,n,t=Lay[k];h=np.asarray(sock['boundary'],int);m=len(h);u=np.arange(m,dtype=float)*n/m;ii=np.floor(u).astype(int);aa=u-ii
 child=coords[b+ii].astype(float)*(1.-aa[:,None])+coords[b+(ii+1)%n].astype(float)*aa[:,None];host=coords[h].astype(float)
 for w,rings in zip((1./3.,2./3.),sock['transitionRings']):
  r0=coords[np.asarray(rings,int)].astype(float);errs.extend(np.linalg.norm(r0-(host*(1.-w)+child*w),axis=1))
for k,(b,n,t) in Lay.items():
 tube=coords[b:b+n*len(t)].reshape(len(t),n,3)
 dz=np.diff(tube[:,:,2].mean(axis=1));need(float(dz.min())>=-1e-6,'local axial grain backwards')
 long.append(float(tube[-1,:,2].mean()-tube[0,:,2].mean()))
need(max(errs)<2e-6,'actual source local bark continuity at true shared collars')
px=360*lens/(13.5*rp['cameraDistanceM'])
out={'schema':'Redbud source flight and bark correction linked to actual C312 root native image','parentC32SourceManifestSHA256':H(mp),'actualC312RootPNG_SHA256':H(png),'actualC312RootReceiptSHA256':H(proof),'actualRootArtObservation':'Directly viewed C312 f282: joined wood and some exposed base, broad smooth bark, upright/airborne-looking leaves and dense litter in foreground. No per-pixel actual owner claim.','actualPriorNativeSettings':{'frame':282,'shot':'root','camera':r['camera'],'resolution':r['resolution'],'samples':r['samples'],'pngSHA256':r['pngSHA256']},'actualEarlierSourceBeforeFlightCorrectionWithoutNewC32Tissue':before,'actualPairedSourceAfterFlightCorrectionWithoutNewC32Tissue':after,'afterWithNewC32LeaderTissue':both,'sourceLeafGroupsChanged':len(notes),'sourcePhysics':'Same leaf size, owner/seat, release time, end, root and camera; only editorial descent duration/XY drift response to actual release height, original direction/bias, correct existing frozen release and grade. No invented deletion or artificial root clearing.','oldSourceDonorLaminaLengthMBeforeStationScale':L,'sourceActualMorphologicalDimensionsPreserved':True,'actualBeforeRootProjectionExamples':sorted((q for q in v0 if q['stage']=='flight' and q['centerInRootPortrait']),key=lambda x:x['centerAboveGradeM'],reverse=True)[:10],'actualAfterRootProjectionExamples':sorted((q for q in v1 if q['stage']=='flight' and q['centerInRootPortrait']),key=lambda x:x['centerAboveGradeM'],reverse=True)[:10],'matureWoodPoseSHA256':F(xyz),'localBarkAttribute':ATTR,'localBarkCoordinateRawFloat32SHA256':F(coords),'localBarkVertexCount':len(coords),'sharedGraftTransitionCount':len(wit),'sharedGraftTextureFieldMaxInterpolationRoundingM':max(errs),'allLocalCoordinateAxialSegmentsMonotonic':True,'projectedPixelPerMeterAtActualRootCameraDistance':px,'sourceMaturePlateNominalLengthM':.05,'sourceMaturePlateNominalWidthM':1/74.,'sourceMaturePlateNominalWidthPixelsAtCameraDistance':px/74.,'sourceMaturePlateNominalLengthPixelsAtCameraDistance':px*.05,'sourceMatureAddedBumpDistanceTimesStrengthMM':.0024*.27*1000.,'sourceBarkMeaning':'Only locally oriented color and submillimetre bump shader texture on age-gated old Cercis bark, true collar coordinate interpolation, not geometric cuts, literal measured specimen histology, or invented deep fissure.','oldSourceNativeAndImageUntouched':True,'nativeExecuted':False,'sourceOnly':True,'limits':'Projected source row centres are computed from previous native source with exact frozen source anchor/grade and authored motion math, not optical per-pixel segmentation, native instance matrix or occlusion. New actual renderer and actual close root/season test still required. Ground leaf blade shape might partly intersect rendered terrain; base target proof alone does not guarantee all pixels. Bark microtexture appearance not yet rendered.'}
p=D/'proof/GROUNDED-FALL-BARK-SOURCE-CHECK.json'
with p.open('x') as f:json.dump(out,f,sort_keys=True,indent=2);f.write('\n')
print('GROUNDED_FALL_BARK_PASS',H(p),flush=True)
