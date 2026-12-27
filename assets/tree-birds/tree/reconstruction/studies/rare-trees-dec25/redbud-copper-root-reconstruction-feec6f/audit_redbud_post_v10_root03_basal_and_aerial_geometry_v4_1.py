#!/usr/bin/env python3
"""Actual Redbud post-V10/root03 proven source geometry diagnosis for native optic art gap.
Measured true terrain/root03 eligible crest, lower bole sector widths and real primary
branch aperture/shaft ratios; no native or optical acceptance."""
import argparse,hashlib,json,sys,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from redbud_physical_bark_relief_source_v10_collar_candidate import PhysicalRelief,interp
from redbud_root03_crest_taper_source_v3_candidate import Root03Taper
from copper_fagus_aerial_collar_surface_search_v5 import FagusSurfaceBridge
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def unit(q):return q/max(float(np.linalg.norm(q)),1e-16)
def main():
 p=argparse.ArgumentParser()
 for n in ('root','raw','wood-csv','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh Redbud measured source geometry diagnostic')
 from build_root_clear_near_groundcover_source_v3 import model
 base,faces,terrain,grade,parent,*_=model(types.SimpleNamespace(root=a.root,species='rising-sun-redbud',raw=a.raw,wood_csv=a.wood_csv));need(H(parent)=='f953fe352be45be531d6922503fd6ab644c90cd5be8ad106c91168482aaad449','actual exact four-buttress source')
 local=a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/actual-f282-native-primary-junction-audit-v1';need(H(local/'primary_attachment_material.py')=='76c5756a0b4044f911028dcd75f93301277064398dc94f9f4960c78e400d28e6','exact original surviving primary material seat source dependency');sys.path.insert(0,str(local))
 import cambial_wood as cw
 from root_collar_fairing import RootCollarGeometry
 sp,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);org=cw.org('rising-sun-redbud',sp,tree);G=RootCollarGeometry(tree,L,faces);T=G.T
 p10=HERE/'REDBUD-PHYSICAL-BARK-RELIEF-SOURCE-V10-COLLAR-CANDIDATE.json';need(H(p10)=='0dae6a148a2d722a1777c4f27a504d633b550b2886ac1deaac23658be7a784cd','actual full V10 source');q=J(p10);v=PhysicalRelief(tree,L,org,base,cw);old={};exp={r['frame']:r['new'] for r in q['newShapeKeyHashes']}
 for fr,x in base.items():
  y,_=v.apply(x,fr);need(F(y)==exp[fr],'actual exact V10 source');old[fr]=y
 del base
 pr=HERE/'REDBUD-ROOT03-CREST-TAPER-SOURCE-V3-CANDIDATE.json';need(H(pr)=='511f236d6ae15029c461cefa7f41b00c33e4da300cb793e2ec0bacfdf1a7af52','actual full root03 taper source');qr=J(pr);shape=Root03Taper(L,old,grade,T);new={};exp={r['frame']:r['new'] for r in qr['newShapeKeyHashes']}
 for fr,x in old.items():
  y,_=shape.apply(x,fr);need(F(y)==exp[fr],'actual exact root03 taper source');new[fr]=y
 del old
 mature=new[282];ids=shape.ids;r=mature[ids].astype(float);centers=r.mean(1);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(centers,axis=0),axis=1))];root=[]
 for j,v in enumerate(r):
  g=v[:,2]-grade(v[:,0],v[:,1]);side=shape.side(centers,j);w=(v-centers[j])@side;prot=np.isin(ids[j],shape.protected)
  root.append({'ring':j,'arcM':float(arc[j]),'actualFullLateralWidthM':float(np.ptp(w)),'actualAboveGradeVertexCount':int((g>0).sum()),'actualAboveGradeWidthM':float(np.ptp(w[g>0])) if (g>0).sum()>1 else 0.,'actualHighestGradeM':float(g.max()),'actualLowestGradeM':float(g.min()),'actualHighestVertexIndex':int(ids[j,np.argmax(g)]),'actualHighestVertexProtected':bool(prot[np.argmax(g)]),'actualProtectedAngularSlots':np.flatnonzero(prot).tolist(),'actualPerAngularPointGradeM':g.tolist()})
 bs,ns,ts=L['stem'];stem=mature[bs:bs+ns*len(ts)].astype(float).reshape(-1,ns,3);c=stem.mean(1);axes=np.arange(16)*np.pi/16.;d=np.stack((np.cos(axes),np.sin(axes),axes*0),1);bole=[]
 for j,r in enumerate(stem[:28]):
  radial=np.linalg.norm(r[:,:2]-c[j,:2],axis=1);w=np.ptp(r@d.T,axis=0);g=r[:,2]-grade(r[:,0],r[:,1])
  bole.append({'ring':j,'heightFromBaseM':float(c[j,2]-c[0,2]),'actualMeanRadiusM':float(radial.mean()),'actualMinimumRadiusM':float(radial.min()),'actualMaximumRadiusM':float(radial.max()),'actualProjectedWidthMinMaxM':[float(w.min()),float(w.max())],'actualVertexGradeMinMaxM':[float(g.min()),float(g.max())]})
 rootsectors=[]
 for k,rr in G.roster.items():
  q=mature[rr['boundary']].astype(float);v=mature[rr['shaft']].astype(float);rootsectors.append({'axis':k,'actualStemHostApertureHeightM':float(np.ptp(q[:,2])),'actualFirstRootShaftHeightM':float(np.ptp(v[:,2])),'actualRootCrestRayDirectionXY':unit(v.mean(0)-c[0])[:2].tolist()})
 primary=[]
 for k,r0 in tree.items():
  if r0['root'] or r0['host']!='stem' or k not in L.sockets:continue
  sw=L.sockets[k]['switch'];frames=sorted(set((sw,282)))
  for fr in frames:
   x=new[fr] if fr in new else interp(new,fr);B=FagusSurfaceBridge(L,k,x);b,n,t=L[k];tube=x[b:b+n*len(t)].astype(float).reshape(-1,n,3);cen=tube.mean(1);R=tube[0]-cen[0];shaft=float(np.linalg.norm(R,axis=1).mean());d=unit(B.child.mean(0));ch=(B.E-B.B)@d;rat=max(float(np.linalg.norm(x[ids0].astype(float)-x[ids0].astype(float).mean(0),axis=1).mean()/shaft) for ids0 in B.rows)
   st=x[bs:bs+ns*len(ts)].astype(float).reshape(-1,ns,3);hostring=int(round(B.center[0]));hr=float(np.linalg.norm(st[hostring]-st[hostring].mean(0),axis=1).mean())
   primary.append({'branch':k,'frame':fr,'actualPhysicalSwitch':sw,'actualFirstShaftRadiusM':shaft,'actualHostRadiusM':hr,'actualFirstShaftHostRadiusRatio':shaft/hr,'actualTransitionShaftRadiusRatio':rat,'actualBranchLengthM':float(np.linalg.norm(np.diff(cen,axis=0),axis=1).sum()),'actualBackwardChordCount':int((ch<0).sum()),'actualMinimumAxialChordM':float(ch.min()),'actualFirstShaftDirectionNormalDot':float(d@B.normal)})
 out={'kind':'Actual Redbud source measured lower bole/root crest and primary aerial geometry from exact post-V10/root03 proven numeric deck. No native or optical acceptance; intended further source correction','actualV10SourceProofSHA256':H(p10),'actualRoot03TaperProofSHA256':H(pr),'actualMatureGeometrySHA256':F(mature),'actualRoot03ShaftRings':root,'actualLowerBoleRings':bole,'actualRootSectorMeasurements':rootsectors,'actualPrimaryBirthMatureMeasurements':primary,'nativeStarted':False}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),len(root),len(bole),len(primary),flush=True)
if __name__=='__main__':main()
