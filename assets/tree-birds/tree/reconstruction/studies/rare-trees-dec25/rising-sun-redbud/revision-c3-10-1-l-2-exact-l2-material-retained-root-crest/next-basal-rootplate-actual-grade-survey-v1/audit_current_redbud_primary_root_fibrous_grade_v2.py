#!/usr/bin/env python3
"""Actual C3101L2 f282 native viewed image: rooted body and literal
original root hierarchy, true unchanged terrain. Read only native source."""
from pathlib import Path
import json,struct,mmap,hashlib,sys,collections
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;B=D.parent
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
stock=next((D/'proof-native-exact-l2-root03-crest-v9').glob('*.json'));assert H(stock)=='a6f3244bf70019987bb6789673b5ad154cba1e7a0d3707f1cfeb1aee2440b8bc'
opt=next((D/'proof-native-matched-actual-l2-root03-f282-v1/after').glob('*.json'));assert H(opt)=='127e2927744a8c0bd8fbe66492ac7b40d99aae84cb5a916b3140b4f1eeb4060f' and H(opt.with_suffix('.png'))=='ebcab424b235a6115231b72ebc8b6c860a891d2c350bf281a4556f5777849df6'
raw=next((D/'sanitized-v1').glob('*.blend'));assert H(raw)=='584c4e677c59d8bb8dec4e2fb9a89e8c715f2611ef232b86dd21084d5dc4e608'
policy=B/'revision-c3-10-1-aperture-root-crest/src/ROOT03-EXPOSED-CREST-POLICY.json';assert H(policy)=='c3ee32fe930ec1a58ebaaf418dcc3bfaeff1be41041ac293e4049f39e06604d5';pol=J(policy);n=99506;want=pol['actualAll35NewSourcePoseSHA256']['282'];base=pol['actualAll35NewSourcePoseSHA256']['1'];poses={}
with raw.open('rb') as h,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as m:
 pos=12
 while pos+24<=len(m):
  c,length,_ptr,_sdna,_nr=struct.unpack_from('<4sIQii',m,pos);i=pos+24;j=i+length
  if c==b'DATA' and length==n*12:
   gs=hashlib.sha256(m[i:j]).hexdigest()
   if gs in (want,base):poses[gs]=np.frombuffer(m[i:j],dtype='<f4').reshape(n,3).copy()
  if c==b'ENDB':assert j==len(m);break
  pos=j
assert set(poses)=={want,base}
R=B/'revision-c3-9-true-root-collar-continuity';sys.path.insert(0,str(R/'src'))
import cambial_wood as C
from root_mapped_loft import RootMappedLoft
sp,axes=C.grow_tree('rising-sun-redbud');faces,meta,L=C.wood_geom(axes);assert len(meta)==n;G=RootMappedLoft(axes,L,faces)
newsource=B/'revision-c3-10-actual-leaf-flight-and-soil/src';sys.path.insert(0,str(newsource));from leaf_mass_contact import exact_terrain_grid,ActualPolarGround,h32,redbud_wind_offsets
p,fs,rad=exact_terrain_grid();exp=J(newsource/'ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json')['actualOriginalTrueNativeTerrainSource'];assert h32(p)==exp['actualOriginalNativeSoilPositionsSHA256'];grade=ActualPolarGround(p,fs,rad)
x=poses[want];base0=poses[base];v=(base0+(x-base0)).astype('<f4');v=(v+redbud_wind_offsets(v,282,float(sp["H"]))).astype('<f4')
b,n0,t=L['stem'];stem=v[b:b+n0*len(t)].astype(float).reshape(-1,n0,3);cent=stem.mean(1);z=cent[:,2]-cent[0,2];radii=np.linalg.norm(stem-cent[:,None,:],axis=2);root=[]
for k,u in axes.items():
 if not u.get('root'):continue
 b0,side,t0=L[k];tube=v[b0:b0+side*len(t0)].astype(float).reshape(-1,side,3);ce=tube.mean(1);r=np.linalg.norm(tube-ce[:,None,:],axis=2);gh=tube[:,:,2]-grade(tube[:,:,0],tube[:,:,1]);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ce,axis=0),axis=1))]
 above=gh.max(1)>0;segments=np.diff(arc);ex=float(np.sum(segments*(above[:-1].astype(float)+above[1:].astype(float))*.5));q={'axis':k,'class':u['c1_root_class'],'host':u['host'],'sourceBirth':u['birth'],'sourceFull':u['full'],'actualSourceCenterlineM':ce.tolist(),'actualMeanRadiusM':r.mean(1).tolist(),'actualRootStationTopGradeM':gh.max(1).tolist(),'actualRootStationBottomGradeM':gh.min(1).tolist(),'actualArcM':arc[-1],'actualLengthOfVisibleRootCrestApproxM':ex,'actualOriginalTerminalTopGradeM':float(gh[-1].max())}
 if k in G.roster:
  g=G.roster[k];bb=np.asarray(g['boundary']);q.update({'actualParentApertureVerticalSpanM':float(np.ptp(v[bb,2])),'actualFirstOriginalShaftMeanRadiusM':float(r[0].mean()),'actualFirstTwoRootTransitionSourceIndices':np.r_[g['first'],g['second']].tolist(),'actualOriginalHostApertureRingStationIndices':sorted(set((int(j)-b)//n0 for j in bb)) if u['host']=='stem' else None})
 root.append(q)
# Original parent support scope near ground and persistent primary source phase.
hist=B/'revision-c3-11-l-2-exact-stock-parent-primary-cambial/src/ACTUAL-C311-LOCAL-COMPACT-PER-DATE-FIXTURES.json';assert H(hist)=='f517180f1cdf9fb120da5a96d453d12fcb846303b9b207d7acd91ca4beb6a6ba';h=J(hist);fsp=hist.parent/h['actualPerDateSparseSourceCSV'];assert H(fsp)==h['actualPerDateSparseSourceCSVSHA256']
new=np.loadtxt(fsp,delimiter=',',ndmin=2);# layout is frame,index,x,y,z exact CSV 
assert new.shape[1]==5
moved=new[new[:,0]==282,1].astype(int);q0=np.arange(b,b+24*n0);over=np.intersect1d(moved,q0)
out={'kind':'Actual source readback of current f282 native optical and exact stock; Redbud root/body hierarchy and true unchanged soil. No native change or speculative new root.','actualPriorStockSHA256':H(stock),'actualPriorMatchedOpticSHA256':H(opt),'actualPriorMatchedPNGSHA256':H(opt.with_suffix('.png')),'actualNativeRawSourceSHA256':H(raw),'actualOriginalCurrentMatureStoredWoodSHA256':F(x),'actualNativeExactTerrainProofSHA256':h32(p),'actualStemStationProfileFirst24':[{'ring':i,'heightAboveOriginalBaseM':float(z[i]),'nativeMeanCrossSectionRadiusM':float(radii[i].mean()),'actualOriginalStemMaterialStation':float(t[i])} for i in range(24)],'actualOriginalAllRootClassCounts':dict(collections.Counter(r['class'] for r in root)),'actualOriginalRootArcProfiles':root,'actualC311OriginalChangedRowsInFirst24StemRings':over.tolist(),'actualC311SourceMatureChangedRows':len(moved),'nativeStarted':False}
pp=Q/'ACTUAL-CURRENT-REDBUD-ROOTPLATE-NATIVE-GRADE-HIERARCHY.json'
with pp.open('x') as f:json.dump(out,f,indent=2,sort_keys=True);f.write('\n')
print(H(pp),out['actualOriginalAllRootClassCounts'],flush=True)
for r in root:
 if r['class']=='primary':print(r['axis'],r.get('actualParentApertureVerticalSpanM'),r.get('actualFirstOriginalShaftMeanRadiusM'),r['actualLengthOfVisibleRootCrestApproxM'],r['actualArcM'],r['actualOriginalTerminalTopGradeM'],flush=True)
