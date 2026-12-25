#!/usr/bin/env python3
"""Independent exact source age/material review; never imports bpy."""
import ast,hashlib,json,math,sys,time
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parents[1]
S={
 'revision-c2-2-juvenile-bark':('copper-beech','revision-c2-1-rootplate-phenology','SOURCE-CHECKPOINT-C2-1.json','ecd2c6554ddeba08f8cb6642b2e48fe68105d6a655f957df0c9d00bde5045552',(5048,221272,205257,323,23)),
 'revision-c3-1-juvenile-bark':('rising-sun-redbud','revision-c3-grounded-litter','SOURCE-CHECKPOINT-C3.json','a9d25933a3fdddec2d7bb473d3d15e9d8a53b36970225f1783fb42d91af4ac4c',(2112,99506,93591,191,23))}
slug,old,man,expected,counts=S[D.name];P=D.parent/old
sys.path.insert(0,str(D/'src'))
import cambial_wood as C
from bark_age_fields import bark_age_fields,maturity_weight,FIELDS
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(b,m):
 if not b:raise RuntimeError(m)
def functions(p):
 return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(p.read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
need(D.parent.name==slug and H(P/man)==expected,'exact preserved source parent')
m=json.loads((P/man).read_text())
need(all(H(P/k)==v['sha256'] for k,v in m['files'].items()),'parent source drift')
pins=json.loads((D/'EXECUTION-PINS.json').read_text());need(all(H(D/k)==v for k,v in pins.items()),'candidate source pins mismatch')
for n in ('cambial_wood.py','plant_model.py','botanical_primitives.py','offline_blender_child.py','verify_cambial.py'):
 need((D/'src'/n).read_bytes()==(P/'src'/n).read_bytes(),'unapproved geometry/donor/child change')
oldfn=functions(P/'src/species_anatomy.py');newfn=functions(D/'src/species_anatomy.py')
need(set(newfn)==set(oldfn)|{'age_aware_bark'} and all(oldfn[k]==newfn[k] for k in oldfn),'old material or leaf/flower donor geometry source changed')
t=(D/'src/build_species.py').read_text()
need("wood.data.polygons.foreach_set('material_index',[int(face[-1]>=3) for face in faces])" in t and 'age_aware_bark(a.species,0),age_aware_bark(a.species,1)' in t and 'zip(BARK_FIELDS,(bark_start,bark_span,bark_root))' in t,'native source integration missing')
new=(D/'src/species_anatomy.py').read_text();need("for f,v in ((1,1.),(282,282.),(672,282.)):" in new and "q.interpolation='LINEAR'" in new and "math0('MULTIPLY',v,old)" in new and "math0('SUBTRACT',1.,old)" in new,'exact local age texture/shader integration missing')
s,a=C.grow_tree(slug);faces,meta,L=C.wood_geom(a)
need((len(a),len(meta),len(faces),len(L.sockets),len(C.wood_frames(a)))==counts,'exact previous structural roster changed')
b,d,r=bark_age_fields(slug,a,L,meta);N=len(meta)
need(b.shape==d.shape==r.shape==(N,) and np.isfinite(b).all() and np.isfinite(d).all() and np.isfinite(r).all(),'every native point field must be initialized')
repeat=bark_age_fields(slug,a,L,meta);need(all(np.array_equal(x,y) for x,y in zip((b,d,r),repeat)),'exact deterministic age field repeat')
# Each ordinary tube station date comes from actual modeled reach; verify
# bounds and first threshold for all normalized ring seats, not one sample.
axis_witness=0;radial_stations=0
for k,x in a.items():
 base,side,tt=L[k];st=b[base:base+side*len(tt)].reshape(len(tt),side);sp=d[base:base+side*len(tt)].reshape(len(tt),side);root=r[base:base+side*len(tt)].reshape(len(tt),side)
 lag=(24. if slug=='copper-beech' else 28.) if x['level']<3 or x['root'] else 14.
 need(np.all(st==st[:,0,None]) and np.all(sp==sp[:,0,None]) and np.all(root==float(x['root'])),'regular station field roster mismatch')
 date=np.rint(st[:,0]-lag).astype(int)
 need(np.all(date>=L.axis_birth[k]) and np.all(np.diff(date)>=0) and np.all(date<=282),'source station emergence order invalid')
 for date0,u in zip(date,tt):
  need(C.reach(x,int(date0))+1e-9>=u,'station start before actual nominal reach')
  if date0>L.axis_birth[k]:need(C.reach(x,int(date0)-1)+1e-9<u,'station earlier crossing omitted')
  radial_stations+=1
 axis_witness+=1
# Two actual welded collar transition rings blend precise parent boundary
# and first child ring. No material seam from an arbitrary face tag.
nc=0
for k,sock in L.sockets.items():
 base,side,_=L[k];host=np.asarray(sock['boundary'],int);M=len(host);u=np.arange(M,dtype=float)*side/M;ii=np.floor(u).astype(int);aa=u-ii
 for w,ring in zip((1./3.,2./3.),sock['transitionRings']):
  for v in (b,d,r):
   child=v[base+ii]*(1.-aa)+v[base+(ii+1)%side]*aa
   expected0=((1.-w)*v[host]+w*child).astype(np.float32)
   need(np.array_equal(v[ring],expected0),'exact shared collar age/root field interpolation mismatch')
  nc+=1
start=np.asarray(L.face_start);end=np.asarray(L.face_end)
base,side,tt=L['stem'];stem_base=np.arange(base,base+side);stem_tip=np.arange(base+(len(tt)-1)*side,base+len(tt)*side)
# Source proof counts per visible topology and age: actual saved face
# activation intervals, not rendered visibility or shader pixel counts.
dates=(1,18,38,58,95,132,193,226,282,290,365,470,548,583,651,672);states=[];prior=None;mature=None
for f in dates:
 w=maturity_weight(f,b,d)
 need(np.isfinite(w).all() and w.min()>=0 and w.max()<=1,'finite bounded smooth age weights')
 if prior is not None:need(np.all(w+1e-7>=prior),'age weight went backward')
 prior=w
 active=np.zeros(N,np.bool_);fi=np.flatnonzero((start<=f)&(f<end))
 for j in fi:active[np.asarray(faces[j][:-1],int)]=True
 v=w[active]
 if f in (1,18):need(np.all(v==0.),'earliest living wood still has nonzero old surface weight')
 if f==282:
  mature=w.copy();need(np.all(w[stem_base]==1.) and np.all(w[stem_tip]==0.),'mature established base or latest apical tissue age incorrect')
 if f>282:need(np.array_equal(w,mature),'season frames must not artificially age fixed wood')
 states.append({'frame':f,'activePointCount':int(active.sum()),'oldMaterialSlotFaces':sum(int(faces[k][-1]<3) for k in fi),'activePureYoungPoints':int(np.sum(v==0.)),'activeTransitionPoints':int(np.sum((v>0.)&(v<1.))),'activeOriginalFinishPoints':int(np.sum(v==1.)),'stemBaseOldFinishWeight':float(w[stem_base].mean()),'stemTipOldFinishWeight':float(w[stem_tip].mean()),'meanActiveOldFinishWeight':float(v.mean())})
parent_opt=P/'portable-preparation-v1/JUVENILE-ROOT-SOURCE-OPTICS.json'
# Parent actual source optical review is the evidence for these intended
# temporary close camera ranges; no full-tree visual acceptance asserted.
pose=json.loads(parent_opt.read_text())
report={'schema':'Local exterior bark maturation source check','species':slug,'parentSourceManifestSHA256':H(P/man),'sourceOnly':True,'nativeExecuted':False,'parentJuvenileSourceOpticsSHA256':H(parent_opt),'unchangedStructureSources':True,'unchangedOldBarkAndAllOrganDonorFunctions':True,'actualSourceModelCounts':{'axes':counts[0],'vertices':counts[1],'polygons':counts[2],'sharedGrafts':counts[3],'woodPoseCount':counts[4]},'barkFieldCount':len(b),'attributeNames':list(FIELDS),'fieldRawFloat32SHA256':{name:hashlib.sha256(v.astype('<f4',copy=False).tobytes()).hexdigest() for name,v in zip(FIELDS,(b,d,r))},'exactRepeat':True,'everyAxisAndRingNominalSeatVerified':{'axes':axis_witness,'rings':radial_stations,'sharedTransitionRings':nc},'startRange':[float(b.min()),float(b.max())],'windowRange':[float(d.min()),float(d.max())],'rootTissueRange':[float(r.min()),float(r.max())],'states':states,'pureSourceAllSeasonAgeWeightsIdenticalToMature282':True,'allOldMaterialSlotYoungAtF1F18':True,'newJuvenileBumpDistanceM':.00018 if slug=='copper-beech' else .00022,'newJuvenileBumpStrengthMax':.105 if slug=='copper-beech' else .13,'maxNewJuvenileNormalTextureDistanceTimesStrengthMM':(.00018*.105 if slug=='copper-beech' else .00022*.13)*1000,'oldMatureMaterialBranchUnchanged':True,'actualJuvenileSourceCloseDistancesM':{str(x['frame']):x['juvenileCloseOpticsCandidate']['distanceM'] for x in pose['frames']},'limits':'Actual pure-source field, clock, geometry roster and old shader code identity. No literal bark/inner phloem anatomy, color-pixel match, native node execution, Blender evaluated attribute propagation or rendered optical acceptance claim. Color/window are species-guided artistic calibration on editorial age clock.'}
print(json.dumps(report,sort_keys=True,indent=2))
