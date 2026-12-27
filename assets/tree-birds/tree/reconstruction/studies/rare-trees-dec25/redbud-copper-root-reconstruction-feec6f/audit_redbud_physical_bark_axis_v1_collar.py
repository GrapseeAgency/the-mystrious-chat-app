#!/usr/bin/env python3
"""Independent official bundled NumPy source recovery audit for the new
physical bark relief (not a native Blender invocation). Recompute all
35 exact shape key hashes and measured mature material coordinates."""
import argparse,hashlib,json,sys,time,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','wood-csv','proof','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--proof-sha',required=True);a=p.parse_args()
 need(not a.out.exists() and H(a.proof)==a.proof_sha and np.__version__=='1.24.3','actual exact passed source and official bundled NumPy')
 q=json.loads(a.proof.read_text());need(q['actualGeometryAllAffectedRestWindAndGradeClear'] and all(v==0 for v in q['actualChangedStemAndPrimaryAxisPointCounts'].values()) and not q['held'] and not q['nativeStarted'],'actual complete new physical source proof')
 from build_root_clear_near_groundcover_source_v3 import model
 from redbud_physical_bark_relief_source import PhysicalRelief
 old,faces,terrain,grade,source,*_=model(types.SimpleNamespace(root=a.root,species='rising-sun-redbud',raw=a.raw,wood_csv=a.wood_csv))
 need(H(source)==q['actualSourceParentProofSHA256'],'actual proven V3 parent geometry')
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/actual-f282-native-primary-junction-audit-v1'))
 import cambial_wood as cw
 from bark_axis_texture import bark_axis_coordinates
 sp,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);org=cw.org('rising-sun-redbud',sp,tree);shape=PhysicalRelief(tree,L,org,old);exp={v['frame']:v for v in q['newShapeKeyHashes']}
 allchanged=set();records=[];mature=None
 for f,x in old.items():
  y,_=shape.apply(x,f);r=exp[f];ii=np.flatnonzero(np.any(x!=y,axis=1));allchanged.update(map(int,ii));need(F(x)==r['old'] and F(y)==r['new'] and len(ii)==r['actualChangedRows'],'actual original/new geometry exact under bundled NumPy f'+str(f))
  records.append({'frame':f,'old':F(x),'new':F(y),'actualChangedRows':len(ii)})
  if f==282:mature=y
 need(len(allchanged)==q['actualUniqueChangedVertices'],'complete changed wood scope exact')
 # V1 is collar-transition-only: verify actual original axial ring
 # material vertex blocks on every axis of tree remain exact, so every
 # attached original actor ring geometry is unchanged.
 axis_ids=np.concatenate([np.arange(b,b+n*len(t)) for b,n,t in L.values()])
 need(not set(map(int,axis_ids))&allchanged,'all existing actor source ring axes untouched at every date')
 attr,w=bark_axis_coordinates(tree,L,mature);need(attr.shape==mature.shape and np.isfinite(attr).all() and len(w)==len(L.sockets),'actual complete mature measured material coordinates')
 out={'kind':'Independent official bundled NumPy physical bark source parity and mature axial field, no native Blender execution','actualPhysicalReliefSourceProofSHA256':H(a.proof),'actualParentSourceProofSHA256':H(source),'actualAllOriginal35KeyHashesExact':True,'actualSourceKeyRecords':records,'actualUniqueChangedVertices':len(allchanged),'actualMatureGeometrySHA256':F(mature),'actualMatureAxialFieldSHA256':F(attr),'actualAllOriginalActorAxisRingGeometryExact':True,'actualOriginalAxisRingVertices':len(axis_ids),'actualWoodPoints':len(attr),'actualSharedSocketCoordinateWitnesses':len(w),'numpy':np.__version__,'nativeStarted':False,'wallSeconds':round(time.monotonic()-t,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('ACTUAL_PHYSICAL_RELIEF_OFFICIAL_NUMPY_FIELD',H(a.out),flush=True)
if __name__=='__main__':main()
