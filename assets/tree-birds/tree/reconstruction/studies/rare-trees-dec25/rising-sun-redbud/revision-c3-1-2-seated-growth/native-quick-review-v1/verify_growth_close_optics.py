#!/usr/bin/env python3
"""Pure source geometry and existing real optical evidence; no bpy/renderer."""
from pathlib import Path
import hashlib,json,bisect,sys,math
import numpy as np
D=Path(__file__).resolve().parents[1]
OUT=Path(__file__).resolve().parent
BASE=D.parent.parent
SOURCE='221027dcecb1b61b9c55dfdb9f4d3aa94764434727017d7df6a525b37c83f20b'
PROOF='369a0c946faac16c8ca1d1a6169bcc9d32ea9a8cea9ed4ec9327715edf62ea72'
def require(b,m):
 if not b:raise RuntimeError(m)
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def hf(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
require(D.name=='revision-c3-1-2-seated-growth' and D.parent.name=='rising-sun-redbud','exact Redbud candidate')
man=D/'SOURCE-CHECKPOINT-C3-1-2.json';p=D/'proof/SEATED-GROWTH-SOURCE-CHECK.json'
require(H(man)==SOURCE and H(p)==PROOF,'source and paired growth proof exact')
m=J(man);require(all(H(D/n)==v['sha256'] and (D/n).stat().st_size==v['bytes'] for n,v in m['files'].items()),'candidate immutable closure')
proof=J(p)
P=D.parent/'revision-c3-1-1-exact-fast-author/proof/C3-1-1-EXACT-FAST-SOURCE-CHECK.json'
require(H(P)=='76a109b720b9de0fb010dfff12f422d0bf88dc4dff72a0c5d7f00256e9ad9cfa','previous exact recorded shape deck')
old={x['frame']:x['storedFloat32SHA256'] for x in J(P)['woodPoseStoredFloat32Witnesses']}
new={x['frame']:x['storedFloat32SHA256'] for x in proof['addedBirthKeySourceGeometryProof']}
keyhash=old|new
sys.path.insert(0,str(D/'src'))
import cambial_wood as C
s,a=C.grow_tree('rising-sun-redbud');faces,meta,L=C.wood_geom(a)
require((len(a),len(meta),len(faces),len(L.sockets))==(2112,99506,93591,191),'actual model roster')
keys=C.wood_frames(a);require(tuple(sorted(keyhash))==keys,'full source wood shape date pins')
face_start=np.array(L.face_start);face_end=np.array(L.face_end)
cache={};states={};kin={};poses={}
def pose(f):
 if f not in poses:
  states[f]=C.roots_at(a,f,cache)
  q=C.wood_at(a,L,f,states[f],kin);require(hf(q)==keyhash[f],'actual recomputed stored exact wood pose f'+str(f))
  poses[f]=q
 return poses[f]
def deck_at(f):
 j=bisect.bisect_right(keys,f)-1;lo=keys[j];hi=keys[min(j+1,len(keys)-1)]
 x=pose(lo).astype(float)
 if lo!=f and hi!=lo:
  w=(f-lo)/(hi-lo);x=x*(1-w)+pose(hi).astype(float)*w
 return x
def unit(x):return np.asarray(x,float)/max(1e-12,np.linalg.norm(x))
def project(pts,eye,aim,lens):
 fw=unit(aim-eye);rt=unit(np.cross(fw,(0,0,1)));up=np.cross(rt,fw);q=pts-eye;z=q@fw
 require(float(z.min())>0,'forward camera projection')
 x=.5+(q@rt)*lens/(13.5*z);y=.5+(q@up)*lens/(24.*z)
 return [float(x.min()),float(x.max()),float(y.min()),float(y.max())]
def fit(q,aim,dir,lens=51.):
 q=np.asarray(q,float);r=max(.012,float(np.linalg.norm(q-aim,axis=1).max()));dist=max(.032,2.5*r*lens/13.5)
 for _ in range(18):
  eye=aim+unit(dir)*dist;b=project(q,eye,aim,lens)
  if b[0]>.06 and b[1]<.94 and b[2]>.07 and b[3]<.93:
   return {'eyeM':eye.tolist(),'aimM':aim.tolist(),'distanceM':dist,'lensMM':lens,'sensorFit':'VERTICAL','sensorHeightMM':24.,'clipStartM':.005,'apertureFstop':10.,'sourceWitnessNDC':b,'notActualPixels':True}
  dist*=1.08
 raise RuntimeError('temporary physical source camera does not fit')
def ring_range(k):
 b,n,t=L[k];return b,n,t,np.arange(b,b+n*len(t)).reshape(len(t),n)
branches=[]
expected={x['axis']:x for x in proof['actualModeledStoredDeckFirstArcComparison']['primaryBranchWitnesses']}
for k in ('arm/08','arm/09'):
 b,n,t,ix=ring_range(k);host=a[k]['host'];hb,hn,ht,hix=ring_range(host);f=L.axis_birth[k]
 require(f==expected[k]['firstVisibleFrame'] and f in keys,'exact added physical growth event')
 cut=deck_at(f);st=states[f];axis=cut[ix].mean(axis=1);localR=float(C.radius_from(st,a,host,a[k]['seat']))
 # Use actual collar and nearby host shaft, not only a tip in empty sky.
 aim=axis[0]+(axis[-1]-axis[0])*.65
 hostcent=cut[hix].mean(axis=1);nearest=int(np.argmin(np.linalg.norm(hostcent-axis[0],axis=1)))
 hselect=hix[max(0,nearest-1):min(len(hix),nearest+2)].ravel()
 selected=[];rows=[]
 for qf in (f-1,f,f+1):
  q=deck_at(qf);active=(face_start<=qf)&(qf<face_end);used=np.zeros(len(meta),bool)
  for i in np.flatnonzero(active):used[np.asarray(faces[i][:-1],int)]=True
  childids=ix.ravel();ids=np.r_[hselect[used[hselect]],childids[used[childids]]];selected.extend(q[ids])
  centers=q[ix].mean(axis=1);arc=float(np.linalg.norm(np.diff(centers,axis=0),axis=1).sum())
  if qf==f:require(abs(arc-expected[k]['newStoredDeckFirstArcM'])<1e-11,'exact onset arc matched previous proof')
  if qf<f:require(not np.any(used[childids]),'pre-birth child source face visible')
  else:require(np.any(used[childids]),'real child source face inactive at birth')
  rows.append({'frame':qf,'hostGeometryActive':bool(np.any(used[hselect])),'activeChildRingVertices':int(used[childids].sum()),'actualModeledStoredDeckArcM':arc,'childRingCentersM':centers[[0,-1]].tolist(),'activeWholeWoodFaces':int(active.sum()),'exactKeyFrame':qf in keys})
 hdir=C.tangents(a[host]['path'],a[k]['seat']);cdir=C.tangents(a[k]['path'],0.)
 side=unit(np.cross(hdir,cdir))
 if np.linalg.norm(side)<.1:side=unit(np.cross(cdir,(0,0,1)))
 if np.dot(side,(.59,-.84,.3))<0:side=-side
 view=fit(selected,aim,unit(side+np.array((0,0,.16))))
 branches.append({'axis':k,'hostAxis':host,'sourceNominalHostSeat':a[k]['seat'],'sourceFirstFaceFrame':f,'hostRadiusMAtBirth':localR,'sourceSharedIndexedSocket':k in L.sockets,'nativeWoodRingVertexStart':b,'nativeWoodRingCount':len(t),'nativeWoodRingSides':n,'nativeHostWitnessVertexIndices':hselect.tolist(),'priorStoredDeckFirstArcM':expected[k]['oldStoredDeckFirstArcM'],'newStoredDeckFirstArcM':expected[k]['newStoredDeckFirstArcM'],'threeDateCameraFixed':view,'sourceDates':rows,'limitation':'Projection of pre-wind source mesh active vertices; not occlusion or native pixels. Branch cap/host union and actual motion must be inspected on stock reopen and actual separately authorized fixed-camera proof.'})
 print('GROWTH_CAMERA_SOURCE_OK',k,flush=True)
# Age-specific optics link to existing exact root data; roots/wood poses are preserved.
oldroot=D.parent/'revision-c3-grounded-litter/portable-preparation-v1/JUVENILE-ROOT-SOURCE-OPTICS.json'
require(H(oldroot)=='7ab6fbf9d34029141a2840a5dab6d02f72cdcb33825a9e6ff1703904563b0213','prior exact juvenile physical optics')
root=J(oldroot);base=[]
for f in (18,132):
 wood=pose(f);st=states[f];bb,nn,tt,ix=ring_range('stem')
 tube=wood[ix].astype(float);cent=tube.mean(axis=1);tip=tube[-1];tipR=float(np.max(np.linalg.norm(tip-cent[-1],axis=1)))
 prior=next(x for x in root['frames'] if x['frame']==f);require(abs(prior['activeStemRadiusM']-st.base['stem'])<1e-12,'unchanged real stem scale')
 # A separate temporary physical tip close is useful only after the
 # actual whole sapling and base; it never alters the lifecycle camera.
 # Include last several rings at a scale large enough to see a terminal
 # tissue structure if the actual native renderer has one.
 tipq=tube[-6:].reshape(-1,3);aim=tipq.mean(axis=0);direction=unit(np.asarray((.59,-.84,.35)))
 view=fit(tipq,aim,direction)
 base.append({'frame':f,'shootHeightM':prior['shootHeightM'],'stemBaseRadiusM':st.base['stem'],'sourceTipRadiusM':float(C.radius_from(st,a,'stem',st.reach['stem'])),'sourceStoredCapRingMaxRadiusM':tipR,'sourceRootCameraOriginalUnchanged':prior['juvenileCloseOpticsCandidate'],'temporaryTipCameraOnlyIfNeeded':view,'rootSourceWitnessNotPixels':True})
# Actual historical image evidence is verified against its real native
# per-frame receipt; no preview copy or image resaving.
review=[]
for slug,index,note in [
 ('rising-sun-redbud',8,'Flat-cut post apex visible behind foreground angular grass; early leaves low and mostly obscured.'),
 ('rising-sun-redbud',65,'Developing crown asymmetrical but center leader looks cut and newly emerged laterals project steeply; background tree competes.'),
 ('rising-sun-redbud',234,'Real gold/green canopy and rooted trunk; foliage clumps and old ground/grass read stylized.'),
 ('rising-sun-redbud',280,'Real autumn canopy and detached leaves; ground simplification remains.'),
 ('rising-sun-redbud',325,'Same woody silhouette visible in rest; fallen leaf halo looks regular, not photoreal.'),
 ('copper-beech',8,'Smooth gray vertical flat-cut post, narrow early leaves lower on stem, dense angular foreground grass.'),
 ('copper-beech',25,'Still a long almost bare cut apex with very few small attached early leaves; not a convincing natural seedling.'),
 ('copper-beech',234,'Mature burgundy foliage on gray trunk but airy discrete tiers and visible competing landscape trees; genuine earlier accepted stylized candidate.')
]:
 r=BASE/slug/'revision-b2/film-21s-b2/frames'/f'native-{index:04}.json'
 img=r.with_suffix('.png');j=J(r);require(j['actualNativeRender'] and H(img)==j['sanitizedPNG_SHA256'] and index==j['index'],'actual prior native image/receipt mismatch')
 review.append({'species':slug,'sourceEdition':'revision-b2','productionIndex':index,'sourceFrame':j['sourceFrame'],'imageRelativeToRareTrees':str(img.relative_to(BASE)),'imageSHA256':H(img),'sourceNativeSHA256':j['sourceSHA256'],'receiptSHA256':H(r),'directVisualObservation':note})
rootPNG=BASE/'rising-sun-redbud/revision-c2-rootplate/proof-native-c2/Rising-Sun-Redbud-Cambial-Rootplate-C2.compact.f0282.root.png'
require(H(rootPNG)=='eb91a6d38737be061303dc3176b6cf44d40b686cbc9c72384419c4849336e644','earlier actual root artwork')
review.append({'species':'rising-sun-redbud','sourceEdition':'revision-c2-rootplate','sourceFrame':282,'imageRelativeToRareTrees':str(rootPNG.relative_to(BASE)),'imageSHA256':H(rootPNG),'directVisualObservation':'Visible shared low trunk/fork but rounded lower branch knob, smooth matte plastic-looking bark and broad raised tan litter. Subsequent C3 source addresses collar and land height; no updated C3 native image yet.'})
res={'schema':'Redbud exact source-linked native quick review optics, historical actual art evidence only','sourceManifestSHA256':SOURCE,'sourceGrowthProofSHA256':PROOF,'sourcePoseKeyHashesVerified':{str(f):hf(q) for f,q in sorted(poses.items())},'currentSourceOnly':True,'currentNativeLaunched':False,'priorNativeArtDirectlyReviewed':review,'actualSourceAgePhysicalOptics':base,'actualSourceFixedGrowthPair':branches,'actualNativeSuggestedMinimumAfterExactReopen':['f18 whole same lifecycle camera: tapered live apex and real-scale leaves/ground','f282 root same original mature close camera: previous C2 exact visual comparator','f18 temporary root original proven physical camera only if whole still cannot read contact','f205 temporary arm/08 fixed camera (optional f204/f206 separately only): true onset','f132 whole same lifecycle and optional physical-scale base','f282 original fork; seasonal 347/470/560/651 if accepted before final native film'],'unchangedNativeShotQuality':'Original exact 360x640 RGB8 CPU 16spp OIDN; temporary camera uses physical source coordinates only, never saved; 2 CPU 2.5GiB original guard / fresh outputs / one explicit root slot at time. New helper must bind actual author master+neutral compact+independent root proof before render. Do not run original beauty probe at unsupported frames or change its sealed file.','remainingLimits':'No current images or clip; cannot infer visually resolved tip, collar, buried root, taxon realism or foliage from source math. Historical B2 images are not new C312/C221 results. All source/view witnesses do not include actual native wind or optical occlusion.'}
dst=OUT/'QUICK-GROWTH-OPTICS-AND-PRIOR-ART.json'
with dst.open('x') as h:json.dump(res,h,sort_keys=True,indent=2);h.write('\n')
print('REVIEW_SOURCE_ONLY',H(dst),flush=True)
