#!/usr/bin/env python3
"""Measured source saddle angular correspondence diagnostic, no mesh modification."""
import argparse,hashlib,json,sys,types,math
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from copper_beech_lower_bole_collar_source_v4_candidate import FagusLowerBoleCollar
from copper_fagus_aerial_collar_surface_search_v5 import FagusSurfaceBridge
def H(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def unit(q):return q/max(float(np.linalg.norm(q)),1e-16)
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 p=argparse.ArgumentParser()
 for n in ('root','raw','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh source diagnostic')
 from build_root_clear_near_groundcover_source_v3 import model
 deck,faces,terrain,grade,source,*_=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None))
 need(H(source)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2','exact root source')
 import cambial_wood as cw
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);org=cw.org('copper-beech',sp,tree)
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'))
 from root_collar_fairing import RootCollarGeometry
 G=RootCollarGeometry(tree,L,faces);T=G.T;P=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V4-CANDIDATE.json';need(H(P)=='45136eb5b9eaf26983469c263163035e3ff96ee04fa3ace59f923f7195726b56','exact V4 actual source');q=json.loads(P.read_text())
 bad=np.unique(T[np.asarray(q['actualV1V2ConflictTriangleIDs'],int)].ravel());protect=np.unique(T[np.isin(T,bad).any(1)].ravel());v4=FagusLowerBoleCollar(tree,L,org,deck,cw,protect);expected={r['frame']:r['new'] for r in q['newShapeKeyHashes']}
 records=[]
 for f in (138,148,226,254,282):
  x,w=v4.apply(deck[f],f);need(F(x)==expected[f],'actual V4 exact shape '+str(f))
  for k in ('arm/01','arm/02','arm/03'):
   b,n,t=L[k];B=FagusSurfaceBridge(L,k,x);c=B.E.mean(0);d=unit(B.child.mean(0));u=unit(B.E[0]-c-d*((B.E[0]-c)@d));v=unit(np.cross(d,u))
   def angular(r):
    y=r-r.mean(0);az=np.arctan2(y@v,y@u);step=(np.roll(az,-1)-az+np.pi)%(2*np.pi)-np.pi
    return az,step
   rings=[B.B,*B.old,B.E];rows=[]
   shaft_az,_=angular(B.E)
   for j,r in enumerate(rings):
    az,step=angular(r);offset=(az-shaft_az+np.pi)%(2*np.pi)-np.pi
    rows.append({'surface':['actualHostApertureBoundary','actualTransition1','actualTransition2','actualBranchFirstShaft'][j],'perimeterMeanRadiusM':float(np.linalg.norm(r-r.mean(0),axis=1).mean()),'projectedAngularWindingTurns':float(step.sum()/(2*np.pi)),'projectedNegativeStepCount':int((step<0).sum()),'projectedPositiveStepCount':int((step>0).sum()),'projectedMaximumAbsoluteAngularStepDeg':float(np.max(abs(step))*180/np.pi),'angularCorrespondenceRmsDeg':float(np.sqrt(np.mean(offset**2))*180/np.pi)})
   # Actual host/shaft chord direction versus shaft growth direction. A
   # negative axial dot flags a local shoulder segment that doubles back.
   chord=B.E-B.B;ax=chord@d
   records.append({'frame':f,'branch':k,'actualGeometrySHA256':F(x),'actualShaftRadiusM':B.R,'actualShaftVersusHostPatchNormalDot':float(d@B.normal),'actualHostToShaftBackwardAxialChordCount':int((ax<0).sum()),'actualHostToShaftAxialChordMinimumM':float(ax.min()),'actualHostToShaftAxialChordMaximumM':float(ax.max()),'actualRings':rows})
 out={'kind':'Actual Fagus V4 source saddle boundary/transition/shaft angular correspondence and local fold diagnostic at 5 exact age shape keys; projected winding is geometric context, not collision proof or native optics; source unmodified','actualV4SourceSHA256':H(P),'actualRecords':records,'nativeStarted':False}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),len(records),flush=True)
if __name__=='__main__':main()
