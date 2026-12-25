#!/usr/bin/env python3
"""Exact source-only close optics witness, never native Blender or pixels."""
import hashlib,json,math,sys
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'src'))
import cambial_wood as C
S={
 'revision-c2-1-rootplate-phenology':('copper-beech','SOURCE-CHECKPOINT-C2-1.json','ecd2c6554ddeba08f8cb6642b2e48fe68105d6a655f957df0c9d00bde5045552','proof/C2-ROOTPLATE-SOURCE-CHECK.json'),
 'revision-c3-grounded-litter':('rising-sun-redbud','SOURCE-CHECKPOINT-C3.json','a9d25933a3fdddec2d7bb473d3d15e9d8a53b36970225f1783fb42d91af4ac4c','proof/C3-STRUCTURE-AND-LITTER-SOURCE-CHECK.json')}
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(ok,m):
 if not ok:raise RuntimeError(m)
def project(pts,eye,aim,lens=39.):
 eye=np.asarray(eye,float);aim=np.asarray(aim,float);forward=C.unit(aim-eye);right=C.unit(np.cross(forward,(0,0,1)));up=np.cross(right,forward);q=pts-eye;z=q@forward
 need(np.min(z)>0.,'point behind close camera')
 xx=.5+(q@right)*lens/(13.5*z);yy=.5+(q@up)*lens/(24.*z)
 return [float(xx.min()),float(xx.max()),float(yy.min()),float(yy.max())]
def frame_fit(pts,r):
 rad=max(float(np.max(np.linalg.norm(pts[:,:2],axis=1))),1.75*r)
 aim=np.array((0.,0.,max(.002,r*.64)));direction=C.unit(np.asarray((.59,-.84,.68)));dist=max(.04,2.4*rad*39./13.5)
 for _ in range(18):
  eye=aim+direction*dist;b=project(pts,eye,aim)
  if b[0]>.08 and b[1]<.92 and b[2]>.09 and b[3]<.92:return {'eye':eye.tolist(),'aim':aim.tolist(),'lensMM':39.,'distanceM':float(dist),'rootAndBaseSourceWitnessNDC':b,'sourceWitnessWidthPixels360':360*(b[1]-b[0]),'sourceWitnessHeightPixels640':640*(b[3]-b[2]),'clipStartM':.005,'note':'Proposed temporary proof camera only. Existing scene camera/animation unchanged.'}
  dist*=1.08
 raise RuntimeError('source juvenile root portrait fit unavailable')
slug,man,hash0,proof=S[D.name];need(D.parent.name==slug and H(D/man)==hash0,'exact sealed candidate')
m=json.loads((D/man).read_text())
need(all(H(D/n)==v['sha256'] for n,v in m['files'].items()),'candidate source pins changed')
old=json.loads((D/proof).read_text());model=old.get('completeC3SourceGeometryProof',old);mature=model['rootPlateCameraSourceWitness'];s,a=C.grow_tree(slug);faces,meta,L=C.wood_geom(a)
start=np.asarray(L.face_start);end=np.asarray(L.face_end);keydates=set(C.wood_frames(a));done=[]
for f in (1,18,132):
 need(f in keydates,'require actual keyed age')
 geo=C.wood_at(a,L,f);st=C.roots_at(a,f);R=float(st.base['stem']);active=np.zeros(len(meta),np.bool_)
 for ix in np.flatnonzero((start<=f)&(f<end)):active[np.asarray(faces[ix][:-1],int)]=True
 witness=[];rootpts=[];members=[];height=float(C.absolute_point(a,'stem',1,f)[2])
 i,n,t=L['stem'];ids=np.arange(i,i+n*len(t));q=geo[ids][active[ids]]
 stempts=np.asarray([v for v in q if v[2]>=C.ground_grade(slug,float(v[0]),float(v[1]))-.0015 and v[2]<=max(R*3,.008)],float)
 need(len(stempts)>4,'no visible active stem base source point');witness.extend(stempts)
 for k,x in a.items():
  if not x['root'] or L.axis_birth[k]>f:continue
  i,n,t=L[k];ids=np.arange(i,i+n*len(t));q=geo[ids][active[ids]]
  selected=[v for v in q if float(v[2])>=C.ground_grade(slug,float(v[0]),float(v[1]))-.001 and math.hypot(float(v[0]),float(v[1]))>=R*.65]
  if selected:
   selected=np.asarray(selected,float);witness.extend(selected);rootpts.extend(selected)
   members.append({'axis':k,'class':x['c1_root_class'],'activeAboveGradeOutsideBasalWitnessCount':len(selected),'radialMaxM':float(np.max(np.linalg.norm(selected[:,:2],axis=1)))})
 # No hidden pre-emergence faces or posed vertex caches counted.
 pts=np.asarray(witness,float);root=np.asarray(rootpts,float);need(np.isfinite(pts).all(),'finite source witness')
 mb=project(pts,mature['eye'],mature['aim'])
 proposal=frame_fit(pts,R)
 maturity=min(1.,max(0.,(f-38)/190.));amplitude=(.008 if slug=='copper-beech' else .022)*maturity
 # Pure geometric source radial bound. The procedural shader's normal
 # relief is not real internal anatomy and does not physically change silhouette.
 done.append({'frame':f,'actualKeyedSourcePose':True,'activeStemRadiusM':R,'shootHeightM':height,'visibleSourceRootAxesOutsideBasalPlate':members,'visibleSourceRootVertices':len(rootpts),'stemBaseWitnessVertices':len(stempts),'matureCloseCameraNDC':mb,'matureCloseCameraWitnessWidthPixels360':360*(mb[1]-mb[0]),'matureCloseCameraWitnessHeightPixels640':640*(mb[3]-mb[2]),'juvenileCloseOpticsCandidate':proposal,'localizedBarkGeometricRidgeAmplitudeFactor':amplitude,'maxStemBaseGeometricRidgeEnvelopeMM':1000*R*amplitude*1.38,'limits':'Source active vertices and projection, not actual visibility, occlusion, light or native render. At tiny age do not invent mature exposed roots.'})
print(json.dumps({'species':slug,'sealedSourceManifestSHA256':hash0,'frames':done,'existingMatureCamera':{'eye':mature['eye'],'aim':mature['aim'],'lensMM':mature['lensMM'],'distanceM':mature['cameraDistanceM']},'actualSourceBarkAssignment':'wood face material_index is selected by axis level (old bark for stem/main/secondary/root) rather than cambial age; geometric micro ridge amplitude is zero through f38 and increases with measured age. No actual separate inner bark/phloem cross section is modeled; exterior procedural bark and real shared-index cambial geometry are distinct. Young stem can retain too-old surface pigment/bump and requires an actual juvenile close proof before further changes.','gradeAndMatureCameraUnchanged':True,'nativeStarted':False,'sourceOnly':True,'notRenderedPixels':True,'reviewScope':'Only after exact stock reopen and separately approved one-shot, use actual evaluated source root+base geometry for this age-specific temporary camera. No crop, no edited scene/source, no fake enlarged roots; early roots may remain properly buried or occulted by grass.'},sort_keys=True,indent=2))
