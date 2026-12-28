#!/usr/bin/env python3
"""Use actual f166 compact original source only. Measure the actual native
material polygon edge incidence and physical junction radial winding in both
fans. No source correction chosen until this real anatomy is available.
No full factory reconstruction, no native, no prior gate changes.
"""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args();q=json.loads(a.receipt.read_text())
 need(not a.out.exists() and q['frame']==166 and q['species'] in ('rising-sun-redbud','copper-beech') and H(a.npz)==q['bundleSHA256'],'actual exact f166 source needed')
 with np.load(a.npz,allow_pickle=False) as d:
  ids=d['original_row_ids'];xyz=d['source_xyz'];faceids=d['source_active_face_ids'];off=d['source_polygon_offsets'];flat=d['source_original_polygon_vertices']
 need(hashlib.sha256(ids.astype('<i8').tobytes()).hexdigest()==q['originalRowIDsSHA256'] and hashlib.sha256(xyz.astype('<f4').tobytes()).hexdigest()==q['originalSourceXYZSHA256'],'actual coordinate/id digest exact')
 lookup={int(i):j for j,i in enumerate(ids)}
 # Map polygon membership once, not all dormant or non-junction geometry.
 vertex_faces={}
 for i,(lo,hi) in enumerate(zip(off[:-1],off[1:])):
  for v in flat[lo:hi]:vertex_faces.setdefault(int(v),[]).append(i)
 rows=[]
 for s in q['originalBranchesAndMaterialApertureRows']:
  if not s['currentlySwitched']:continue
  rings=[np.array(s['originalBoundaryIDs'],int),*map(lambda x:np.asarray(x,int),s['originalTransitionIDs']),np.asarray(s['originalFirstShaftIDs'],int)]
  need(len(rings)==4 and len(set(np.concatenate(rings).tolist()))==sum(map(len,rings)),'actual distinct source ring identities')
  role={int(i):r for r,ring in enumerate(rings) for i in ring}
  g=[xyz[[lookup[int(i)] for i in ring]].astype(float) for ring in rings];centers=np.array([x.mean(0) for x in g]);indices=set()
  for v in role:indices.update(vertex_faces.get(v,()))
  sections=[]
  for r0,r1 in ((0,1),(1,2),(2,3)):
   checked=[];fail=[]
   for i in sorted(indices):
    poly=flat[off[i]:off[i+1]];rs={role.get(int(i),-1) for i in poly}
    if rs!={r0,r1}:continue
    for fan in (0,1):
     v=poly if fan==0 else np.roll(poly,-1)
     for k in range(1,len(v)-1):
      t=v[[0,k,k+1]];X=xyz[[lookup[int(i)] for i in t]].astype(float);n=np.cross(X[1]-X[0],X[2]-X[0]);d=np.mean([X[j]-centers[role[int(i)]] for j,i in enumerate(t)],axis=0);area=float(np.linalg.norm(n)*.5);den=2*area*np.linalg.norm(d);dot=float(n@d/den) if den>1e-20 else None
      checked.append((area,dot))
      if dot is None or dot<=0:fail.append({'originalFace':int(faceids[i]),'fan':fan,'triangle':k-1,'vertexIDs':t.tolist(),'radialDot':dot,'areaM2':area})
   sections.append({'ringPair':[r0,r1],'actualTriangles':len(checked),'minimumAreaM2':min((x[0] for x in checked),default=None),'minimumRadialDot':min((x[1] for x in checked if x[1] is not None),default=None),'intrinsicHoldRows':fail})
  spans=[float(np.mean(np.linalg.norm(x-c,axis=1))) for x,c in zip(g,centers)]
  rows.append({'owner':s['owner'],'originalSwitch':s['originalSwitch'],'actualCurrentSourceAgeFrames':166-s['originalSwitch'],'actualRingMeanRadiusesM':spans,'actualRingCenterDistancesM':np.linalg.norm(np.diff(centers,axis=0),axis=1).tolist(),'apertureToShaftMajorSpanRatio':max(s['actualApertureFullSpanM'])/(2*spans[-1]) if spans[-1]>0 else None,'actualMaterialSections':sections})
 report={'kind':'Actual f166 physical material junction anatomy, no geometry replacement or new acceptance','species':q['species'],'sourceReceiptSHA256':H(a.receipt),'sourceBundleSHA256':H(a.npz),'actualOriginalActiveWoodFaceCount':len(faceids),'actualSwitchedJunctionRows':rows,'intrinsicHoldsTotal':sum(len(s['intrinsicHoldRows']) for r in rows for s in r['actualMaterialSections']),'originalHoldComparatorUnchanged':True,'noNative':True}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('F166_MATERIAL_ANATOMY',q['species'],H(a.out),len(rows),report['intrinsicHoldsTotal'])
if __name__=='__main__':main()
