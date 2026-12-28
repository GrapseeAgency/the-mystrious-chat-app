#!/usr/bin/env python3
"""Exact ordinary Git-source Redbud C3.9 factory test of protected aperture
interval primary shortening; no prior corrected native input claimed.
"""
import sys,json,hashlib,math
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent; R=HERE.parent
B=R/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'; M=B.parent/'actual-f282-native-primary-junction-audit-v1'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();F=lambda x:hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
PINS={'cambial_wood.py':'78ee28a7f3f4419933693d9e919f396cf5277a9d5473ec297ee340f162684b38','plant_model.py':'a946771981e1dab924cdad04fc0969a81bce80a3234692e66e3047a4bb2056e3','apical_growth.py':'acef106c6b35e322754a8da2d14c2747bb9ef17792c1db36548dbb841bbeb08c','season_handoff.py':'98ef93a1fba0f090b97e29ef96bf9dd7913213443679a641af859204b0d900f5','juvenile_node_coverage.py':'484ddf3450f9f168099e371d2418e3fa247c5704df6b0c6dc15ab63e1b74c54f','fruit_node_continuity.py':'9a7527136735c84751e52e8446cdff1c58e4d990760b7ddf89e06653ab522c5c','root_collar_fairing.py':'5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4'}
for p,h in PINS.items():assert H(B/p)==h,p
assert H(M/'primary_attachment_material.py')=='76c5756a0b4044f911028dcd75f93301277064398dc94f9f4960c78e400d28e6'
sys.path.insert(0,str(B));sys.path.insert(0,str(M));import cambial_wood as cw
from primary_attachment_material import material_seat,ring
from redbud_cold_juvenile_cogrowth_aperture_preserving_v2_dec28 import apply_wood
from redbud_juvenile_primary_co_growth_material_subtree_v1_2_monotone_age import CoGrowth
_,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);shape=CoGrowth(tree,L,meta,cw,material_seat,ring)
def physical_apertures(x,y,records):
    out=[]
    for r in records:
        if 'actualFreeApertureIntervalCapacityM' not in r:continue
        p=r['owner'];b,n,t=L[p];ix=np.arange(b,b+n*len(t)).reshape(-1,n);cx=x[ix].astype(float).mean(1);cy=y[ix].astype(float).mean(1)
        for q in r['sourceApertureRoster']:
            a,e=q['sourceBoundaryRingMin'],q['sourceBoundaryRingMax'];p0=np.linalg.norm(np.diff(cx[a:e+1],axis=0),axis=1).sum();p1=np.linalg.norm(np.diff(cy[a:e+1],axis=0),axis=1).sum();s=L.sockets[q['owner']];bd=np.asarray(s['boundary'],int)
            O=x[bd].astype(float);N=y[bd].astype(float);A=O-O.mean(0);D=N-N.mean(0);u,sv,vt=np.linalg.svd(A.T@D);rot=vt.T@u.T
            if np.linalg.det(rot)<0:vt[-1]*=-1;rot=vt.T@u.T
            residual=float(np.sqrt(np.mean(np.sum((A@rot.T-D)**2,axis=1))))
            out.append({'owner':q['owner'],'axialSpanRatio':float(p1/p0) if p0>1e-12 else None,'actualBestRigidApertureFitResidualM':residual})
    return out
rows=[];held=[]
for f in (82,106):
    x=cw.wood_at(tree,L,f)
    try:
        y,rec,child=apply_wood(tree,L,meta,cw,x,f,material_seat,ring);prior,pre,_=shape.apply(x,f)
        base=physical_apertures(x,prior,rec);new=physical_apertures(x,y,rec)
        paired=[{'owner':n['owner'],'previousCompressionSpanRatio':b['axialSpanRatio'],'protectedSpanRatio':n['axialSpanRatio'],'previousFitErrorM':b['actualBestRigidApertureFitResidualM'],'protectedFitErrorM':n['actualBestRigidApertureFitResidualM']} for b,n in zip(base,new) if b['owner']==n['owner'] and L.sockets[n['owner']]['switch']<=f]
        rows.append({'frame':f,'originalFactorySHA256':F(x),'previousSourceStrategySHA256':F(prior),'newSourceSHA256':F(y),'actualPrimarySourceRecords':rec,'actualChildTransportRecords':child,'activeApertureComparisons':paired,'actualOriginalRootAndStemExact':True,'changedRows':int(np.count_nonzero(np.any(x!=y,axis=1)))})
        print('COLD_FACTORY_DATE',f,[(r['owner'],r['originalArcM'],r['candidateArcM']) for r in rec],flush=True)
        print('ACTIVE_APERTURE_COUNT',len(paired),flush=True)
    except Exception as e:
        held.append({'frame':f,'reason':str(e)});print('COLD_SOURCE_HELD',f,str(e),flush=True)
report={'kind':'Actual original Git C3.9 factory source arithmetic comparison. Distinct from missing corrected native geometry; no current native or contact claim.','factorySourceSHA256':PINS,'candidateSourceSHA256':H(HERE/'redbud_cold_juvenile_cogrowth_aperture_preserving_v2_dec28.py'),'actualFactoryVertices':L.vertex_count,'actualFactoryFaces':len(faces),'rows':rows,'held':held,'nativeStarted':False,'fullSweptClearance':False,'artAccepted':False}
p=Path(sys.argv[1]);assert not p.exists();p.write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n');print('REDBUD_COLD_SOURCE_OUT',H(p),flush=True)
