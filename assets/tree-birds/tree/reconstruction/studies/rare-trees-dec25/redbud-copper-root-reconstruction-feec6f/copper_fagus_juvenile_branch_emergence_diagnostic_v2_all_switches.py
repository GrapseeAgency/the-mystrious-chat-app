#!/usr/bin/env python3
"""Actual stored source geometry juvenile Fagus primary emergence and woody silhouette diagnostic;
no native Blender and no source geometry modifications."""
import argparse,hashlib,json,sys,types,math
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from copper_beech_lower_bole_collar_source_v4_candidate import FagusLowerBoleCollar,interp
from copper_fagus_aerial_collar_surface_search_v5 import FagusSurfaceBridge
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def unit(q):return q/max(float(np.linalg.norm(q)),1e-16)
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 p=argparse.ArgumentParser()
 for n in ('root','raw','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh measured juvenile source diagnostic')
 from build_root_clear_near_groundcover_source_v3 import model
 base,faces,terrain,grade,source,*_=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None));need(H(source)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2','exact four-sector source')
 import cambial_wood as cw
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);org=cw.org('copper-beech',sp,tree)
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'));from root_collar_fairing import RootCollarGeometry
 G=RootCollarGeometry(tree,L,faces);T=G.T;P=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V4-CANDIDATE.json';need(H(P)=='45136eb5b9eaf26983469c263163035e3ff96ee04fa3ace59f923f7195726b56','actual exact V4 source');q=json.loads(P.read_text());expected={r['frame']:r['new'] for r in q['newShapeKeyHashes']}
 bad=np.unique(T[np.asarray(q['actualV1V2ConflictTriangleIDs'],int)].ravel());protect=np.unique(T[np.isin(T,bad).any(1)].ravel());v4=FagusLowerBoleCollar(tree,L,org,base,cw,protect)
 primary=sorted(k for k,r in tree.items() if not r['root'] and r['host']=='stem' and k in L.sockets);owner={k:sorted((g,i,float(r['birth']),float(r['seat'])) for g,rr in org.items() for i,r in enumerate(rr) if r['owner']==k) for k in primary}
 rows=[];sil=[];bs,ns,ts=L['stem'];deck={}
 for fr,x in base.items():
  y,_=v4.apply(x,fr);need(F(y)==expected[fr],'exact V4 source pose f'+str(fr));deck[fr]=y
 dates=sorted(set(base)|{L.sockets[k]['switch'] for k in primary}|{int(min(f for _,_,f,_ in owner[k])) for k in primary if owner[k]})
 for fr in dates:
  if fr>282:continue
  y=interp(deck,fr);st=y[bs:bs+ns*len(ts)].astype(float).reshape(-1,ns,3);sc=st.mean(1);sr=np.linalg.norm(st-sc[:,None],axis=2).mean(1);act=[]
  for k,r in tree.items():
   if r['root'] or L.axis_birth[k]>fr:continue
   b,n,t=L[k];act.append(y[b:b+n*len(t)])
  qx=np.concatenate(act).astype(float);ax=np.arange(12)*np.pi/12.;proj=qx[:,:2]@np.stack((np.cos(ax),np.sin(ax)),1).T
  sil.append({'frame':fr,'actualLivingAerialAxisCount':len(act),'actualWoodMinMaxZ':[float(qx[:,2].min()),float(qx[:,2].max())],'actualMaximumProjectedHorizontalWidthM':float(np.ptp(proj,axis=0).max()),'actualMedianProjectedHorizontalWidthM':float(np.median(np.ptp(proj,axis=0))),'actualStemBasePhysicalRadiusM':float(sr[0]),'actualStemTipPhysicalRadiusM':float(sr[-1]),'actualStemCenterlineLengthM':float(np.linalg.norm(np.diff(sc,axis=0),axis=1).sum())})
  for k in primary:
   s=L.sockets[k]
   if fr<s['switch']:continue
   b,n,t=L[k];B=FagusSurfaceBridge(L,k,y);rr=y[b:b+n*len(t)].astype(float).reshape(-1,n,3);c=rr.mean(1);rs=np.linalg.norm(rr-c[:,None],axis=2).mean(1);length=float(np.linalg.norm(np.diff(c,axis=0),axis=1).sum());host_ring=int(np.clip(round(B.center[0]),0,len(sr)-1));hostR=sr[host_ring];d=unit(B.child.mean(0));ch=(B.E-B.B)@d;radials=[]
   for ri in B.rows:
    qq=y[ri].astype(float);v=qq-qq.mean(0);radials.append(float(np.linalg.norm(v,axis=1).mean()))
   # Actual first shaft center relative to measured host patch outward normal.
   outward=float((c[0]-B.Q)@B.normal)
   live=[(g,i,f,u) for g,i,f,u in owner[k] if f<=fr]
   rows.append({'frame':fr,'branch':k,'actualSwitch':s['switch'],'actualBranchSourceBirth':tree[k]['birth'],'actualHostRing':host_ring,'actualHostLocalRadiusM':float(hostR),'actualFirstShaftRadiusM':float(rs[0]),'actualFirstShaftToHostRadiusRatio':float(rs[0]/max(hostR,1e-12)),'actualBranchCenterlineLengthM':length,'actualBranchSlendernessLengthOverDiameter':float(length/max(2*rs[0],1e-12)),'actualFirstShaftCenterNormalOffsetM':outward,'actualBackwardChordCount':int((ch<0).sum()),'actualMinimumAxialChordM':float(ch.min()),'actualTransitionMeanRadiiM':radials,'actualTransitionToFirstShaftDiameterRatioMax':float(max(radials)/max(rs[0],1e-12)),'actualOriginalOwnerActorEarliestBirth':min((f for _,_,f,_ in owner[k]),default=None),'actualOwnerOriginallyBornActorCount':len(live)})
 out={'kind':'Actual Copper Fagus all 15 primary switch and first actor dates, exact source V4 stored shape deck interpolation, no native or optical acceptance','actualV4SourceSHA256':H(P),'actualPrimaryBranchSourceRoster':[{'branch':k,'physicalBirth':L.sockets[k]['switch'],'sourceBirth':tree[k]['birth'],'hostSeat':tree[k]['seat'],'actualActorEarliestBirth':min((f for _,_,f,_ in owner[k]),default=None)} for k in primary],'actualAgePrimaryBranchMeasurements':rows,'actualAerialWoodySilhouetteMeasurements':sil,'nativeStarted':False}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),len(rows),len(sil),flush=True)
if __name__=='__main__':main()
