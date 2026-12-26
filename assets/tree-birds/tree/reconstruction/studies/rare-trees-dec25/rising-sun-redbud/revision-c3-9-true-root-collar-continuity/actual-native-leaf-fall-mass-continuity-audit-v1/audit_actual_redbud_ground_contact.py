#!/usr/bin/env python3
"""Exact C3.9 native raw donor mesh, actual stored old fall/rest attrs,
shape curve handles and original terrain triangles. Source-math evaluation
of old landing and f282, not rendered pixels or native ray evaluation.
"""
from pathlib import Path
import json,hashlib,sys,collections
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;sys.path.insert(0,str(Q));sys.path.insert(0,str(D/'src'))
from read_actual_redbud_native_leaf_soil_geometry import read_native,H,RAW
from leaf_fold_clock import leaf_fold_keys
C=D.parents[1]/'copper-beech'/'revision-c2-10-actual-leaf-release-continuity';sys.path.append(str(C/'src'))
from detached_petiole_transfer import ActualPolarGround,rotations
assert H(C/'SOURCE-CHECKPOINT-C2-10.json')=='25b5305db58ac9d8b8e48a49557f371432589354512c43a0f58c96dc09577512'
def J(p):return json.loads(p.read_text())
E=D/'native-true-root-stock-v6/EXPECTED-TRUE-ROOT-NATIVE-STOCK.json';assert H(E)=='aaa3a02150fe6b404da1862f86c5458c4fd6dbecc6abcdc16242a08ee7618e48';e=J(E);stock=D/'proof-native-true-root'/str(e['nativeFileStem']+'.compact.inspect.json');assert H(stock)=='dce8ca3aa1c476b5b6b09c8357f3de723ab2bbc13cd7e283b42d4b5176c1d0f7'
gs={g:e['expectedOrgansByGroup'][g] for g in e['sourceAllDetachedGroupReleaseAndGradeHashes'] if 'leaf' in g or g=='young heart'};db={**{'adult '+str(i):leaf_fold_keys(False,i,'single') for i in range(4)},'nursery':leaf_fold_keys(False,1,'nursery')};lookup=collections.defaultdict(list)
for g,n in gs.items():
 for k,h in e['sourceScalarAttributeHashes'][g].items():lookup[n*4,h].append((g,k))
raw,custom,curves,donors=read_native(gs,lookup,db)
v=custom['terrain','position'];corn=custom['terrain','.corner_vert'];offset=custom['terrain','face offsets'];faces=[tuple(int(x) for x in corn[a:b]) for a,b in zip(offset[:-1],offset[1:])];radii=np.r_[np.linspace(.035,3.,55),np.geomspace(3.12,26.,26),np.geomspace(26.6,632.,36)]
soil=ActualPolarGround(v,faces,radii)
def h32(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def ease(x):t=np.clip(x,0.,1.);return t*t*(3.-2.*t)
def folds(curve,frame):
 fr=np.asarray(frame,dtype='f8');u=curve.astype('f8');keys=u[:,1,0];idx=np.clip(np.searchsorted(keys,fr,'right')-1,0,len(keys)-1);out=np.zeros(len(fr),dtype='f8')
 for j in np.unique(idx):
  mask=idx==j;x=fr[mask]
  if j==len(keys)-1:out[mask]=u[j,1,1];continue
  a,b,c,d=u[j,1,:2],u[j,2,:2],u[j+1,0,:2],u[j+1,1,:2]
  # Exact original AUTO_CLAMPED native handle coordinates, monotone X.
  assert a[0]<=b[0]<=c[0]<=d[0],(a,b,c,d)
  lo=np.zeros(len(x));hi=np.ones(len(x))
  for _ in range(42):
   t=(lo+hi)*.5;z=(1.-t)**3*a[0]+3.*(1.-t)**2*t*b[0]+3.*(1.-t)*t*t*c[0]+t**3*d[0];lo=np.where(z<x,t,lo);hi=np.where(z<x,hi,t)
  t=(lo+hi)*.5;out[mask]=(1.-t)**3*a[1]+3.*(1.-t)**2*t*b[1]+3.*(1.-t)*t*t*c[1]+t**3*d[1]
 return out

def eval_at(g,f,idx):
 n=len(idx);a={k:raw[g,k][idx] for k in ('Start frame','Exit frame','Release frame','Flight length','Open span','Senescence span','Specimen scale','Wind and phyllotaxis phase')};b,e0,drop,flight,op,close,sc,phase=(a[k] for k in ('Start frame','Exit frame','Release frame','Flight length','Open span','Senescence span','Specimen scale','Wind and phyllotaxis phase'))
 f=np.broadcast_to(np.asarray(f,dtype='f8'),(n,));sz=sc*ease((f-b)/op)*ease((e0-f)/close);settle=ease((f-(drop+.72*flight))/(.28*flight));dry=ease((f-drop-flight)/16.);shrink=.18+.04*np.sin(phase);h=sz*(1.-shrink*dry);z=sz*(1.-.74*settle)
 if g.startswith('adult leaf'):
  gi=int(g[-1]);key='Mature lamina donor '+str(gi+1)+' | distinct anatomy';fc=curves['adult '+str(gi)]
 elif g=='leader juvenile leaf':key='Upper leader true young lamina | same measured leaf anatomy';fc=curves['nursery']
 else:key='Nursery true leaf | anatomical veins and real petiole';fc=curves['nursery']
 basis,alt=donors[key];fold=folds(fc,f);rest=custom[g,'Natural ground resting attitude'][idx];grade_drift=custom[g,'Drift and true grade'][idx];anchor=custom[g,'Actual release attachment'][idx];r=rotations(rest);root=np.column_stack((anchor[:,:2].astype('f8')+grade_drift[:,:2].astype('f8'),grade_drift[:,2].astype('f8')))
 local=basis.astype('f8')[None,:,:]+(alt.astype('f8')-basis.astype('f8'))[None,:,:]*fold[:,None,None];local*=np.stack((h,h,z),1)[:,None,:];world=root[:,None,:]+np.einsum('nij,nvj->nvi',r,local);clear=np.min(world[:,:,2]-soil(world[:,:,0],world[:,:,1]),axis=1)
 return clear

summary=collections.Counter();m_all=[];m_282=[];per=[]
for g,n in sorted(gs.items()):
 for k in ('Actual release attachment','Drift and true grade'):
  h=e['sourceAllDetachedGroupReleaseAndGradeHashes'][g]['correctedFrozenSourceAnchorFloat32SHA256' if k.startswith('Actual') else 'correctedLandingGradeFloat32SHA256'];assert h32(custom[g,k])==h
 birth=raw[g,'Start frame'];end=raw[g,'Exit frame'];drop=raw[g,'Release frame'];flight=raw[g,'Flight length'];land=drop+flight
 a=np.flatnonzero((drop<672)&(land<end)&(land<=672));c=eval_at(g,land[a],a) if len(a) else np.zeros(0);m_all.extend(c.tolist())
 vis=(282>birth-.01)&(282<end)&(drop<672);on=np.count_nonzero(vis&(drop>282));air=np.count_nonzero(vis&(drop<=282)&(282<land));ii=np.flatnonzero(vis&(282>=land));cc=eval_at(g,282.,ii) if len(ii) else np.zeros(0);m_282.extend(cc.tolist())
 def q(x):return [float(y) for y in np.quantile(x,[0,.1,.5,.9,1])] if len(x) else []
 summary['actualOldStillVisibleAndLandWithinTimelineRows']+=len(a);summary['actualOldAtOwnContactMinVertexBelowSoilMoreThan1mm']+=int(np.count_nonzero(c<-.001));summary['actualOldAtOwnContactEntireLeafAboveSoilMoreThan1mm']+=int(np.count_nonzero(c>.001));summary['actualOldAtOwnContactEntireLeafAboveSoilMoreThan5mm']+=int(np.count_nonzero(c>.005));summary['actualOldAtF282AttachedLeaves']+=int(on);summary['actualOldAtF282AirborneLeaves']+=int(air);summary['actualOldAtF282LandedLeaves']+=len(ii);summary['actualOldAtF282LandedEntireLeafAboveSoilMoreThan1mm']+=int(np.count_nonzero(cc>.001));summary['actualOldAtF282LandedEntireLeafAboveSoilMoreThan5mm']+=int(np.count_nonzero(cc>.005));summary['actualOldAtF282LandedMinVertexBelowSoilMoreThan1mm']+=int(np.count_nonzero(cc<-.001))
 per.append({'originalExistingGroup':g,'actualVisibleAtOriginalLandingRows':len(a),'actualOldGroundMinimumVertexClearanceQuantilesM':q(c),'actualAtF282Attached':int(on),'actualAtF282Airborne':int(air),'actualAtF282Landed':len(ii),'actualAtF282LandedMinimumVertexClearanceQuantilesM':q(cc)})
 print(g,'actual old landing rows',len(a),'min/med/max',q(c),'f282 state',int(on),int(air),len(ii),flush=True)
r={'kind':'Actual exact original native C3.9 stored donor geometry and actual old physical flight/rest source evaluated against original terrain mesh triangle source; not actual native optical/ray claim','actualParentNeutralNativeRawSHA256':H(RAW),'actualParentPassedStockSHA256':H(stock),'actualNativeOldTerrainSourceVertexSHA256':h32(v),'actualNativeOldTerrainFaceOffsetSHA256':hashlib.sha256(offset.astype('<i4').tobytes()).hexdigest(),'actualNativeOldTerrainFaceCornerSHA256':hashlib.sha256(corn.astype('<i4').tobytes()).hexdigest(),'actualOldTerrainConvexDefaultTriangleNormalsDotMinimum':soil.minQuadDefaultTriangleNormalsDot,'actualOriginalSourceDonorBasisAltSHA256s':{name:[h32(a),h32(b)] for name,(a,b) in donors.items()},'actualOldNativeOriginalFoldCurveHandleCoordsSHA256':{k:h32(v) for k,v in curves.items()},'actualOldNativePhysicalSourceGroupSummary':dict(summary),'actualOldAllAtOriginalLandMinVertexClearanceQuantilesM':[float(x) for x in np.quantile(m_all,[0,.1,.5,.9,1])],'actualOldAllF282LandedMinVertexClearanceQuantilesM':[float(x) for x in np.quantile(m_282,[0,.1,.5,.9,1])],'actualGroupSourceRows':per,'nativeStarted':False,'limits':'Exact old stored native mesh/point field bytes and deterministic existing source formulas, conservative default non-degenerate convex triangle soil source. Actual current C3.9 native stock donor/root unchanged; no new native launch. Actual native evaluated fractional runtime and ray review still required. F282 airborne rows should not be mislabeled as floating landed litter.'}
p=Q/'ACTUAL-C39-OLD-NATIVE-SOIL-LEAF-SOURCE-CONTACT-AUDIT.json'
with p.open('x') as h:json.dump(r,h,indent=2,sort_keys=True);h.write('\n')
print('RESULT',H(p),dict(summary),r['actualOldAllAtOriginalLandMinVertexClearanceQuantilesM'],r['actualOldAllF282LandedMinVertexClearanceQuantilesM'])
