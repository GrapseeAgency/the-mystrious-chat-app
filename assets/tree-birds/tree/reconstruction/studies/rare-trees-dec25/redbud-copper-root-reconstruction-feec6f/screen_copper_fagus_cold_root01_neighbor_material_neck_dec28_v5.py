#!/usr/bin/env python3
"""Only exact original cached source f18/f28. Same strict root01 vs full
finite active central-host original topology at same three poses/two fans.
All original 21 half-date cap-grade and changed fan orientations retained.
No factory/native replay; one measured neighboring neck correction."""
from pathlib import Path
import argparse,json
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from screen_copper_fagus_cold_root01_central_host_strict_cached_dec28_v1 import polygons,triangles
from copper_fagus_cold_root01_proximal_descent_arclength_dec28_v4 import proximal_descent
from copper_fagus_cold_root01_neighbor_material_neck_dec28_v5 import neighboring_material_neck
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 need(not a.out.exists(),'new receipt')
 prior=HERE/'COPPER-COLD-ROOT01-CENTRAL-HOST-STRICT-CACHED-DEC28-V1.json';v4=HERE/'COPPER-COLD-ROOT01-PROXIMAL-DESCENT-ARCLENGTH-V4-DEC28.json';oldscan=HERE/'screen_redbud_cogrowth_selected_active_wood_contacts_v1_2_1_serialization.py';sat=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py'
 need(H(a.npz)=='2dd3f6d074163e2e1cf62afdfee2b18cd063b256e37f1573779051275c957bc4' and H(prior)=='aa2db019c4f1bcdb0fa274d9f4b521f0ac5231bac2ef56363725219d6ff2cfde' and H(v4)=='7d640872949628b67a6bf0b2f2b0d1abe01d860c8b792fbda8925b9096302343' and H(oldscan)=='450f8966bba935ce1b0ec28bb54d4e8fdbeb5b6079e963bcf141fc50aa67afe0' and H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','exact source/witness pins')
 pairscan=onlyfn(oldscan,'pairscan');exact_sat=onlyfn(sat,'exact_sat')
 with np.load(a.npz,allow_pickle=False) as d:
  ids=d['original_source_ids'];X0=d['original_raw_f18'];X1=d['original_raw_f28'];Y0=d['original_v2_f18'];Y1=d['original_v2_f28'];fans=d['original_fan_vertex_ids'];faceid=d['original_fan_face_ids'];starts=d['original_fan_start'];ends=d['original_fan_end'];ap=d['original_aperture_vertex_ids'];caps=d['original_cap_vertex_ids']
 Z0,_=proximal_descent(X0,Y0,ids);Z1,_=proximal_descent(X1,Y1,ids);need([F(Z0,'<f4'),F(Z1,'<f4')]==json.loads(v4.read_text())['actualEndpointGeometrySHA256'],'exact actual V4')
 poly=polygons(ap,ids);ix=np.full(221272,-1,int);ix[ids]=np.arange(len(ids));W0,record=neighboring_material_neck(X0,Z0,ids,ap,poly);W1=Z1
 rows=[];held=[];local=ix[fans]
 for f in np.arange(18.,28.5,.5):
  t=(f-18.)/10.;x=((1-t)*X0+t*X1).astype('<f4');z=((1-t)*Z0+t*Z1).astype('<f4');w=((1-t)*W0+t*W1).astype('<f4')
  need(np.array_equal(z[ix[caps]],w[ix[caps]]) and np.array_equal(z[ix[ap]],w[ix[ap]]) and np.array_equal(x[:,:2],w[:,:2]),'actual source grade/aperture/XY changed')
  faults=[];nd=1.;ar=1.;total=0
  for d in (0,1):
   sel=np.flatnonzero((starts[d]<=f)&(f<ends[d]));P=x[local[d,sel]].astype(float);Q=w[local[d,sel]].astype(float);pn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);qn=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);pl=np.linalg.norm(pn,axis=1);ql=np.linalg.norm(qn,axis=1);ok=pl>1e-14;dot=np.sum(pn[ok]*qn[ok],axis=1)/np.maximum(1e-30,pl[ok]*ql[ok]);ratio=ql[ok]/pl[ok];bad=(dot<=0)|(ratio<=0)
   total+=len(sel);nd=min(nd,float(dot.min()));ar=min(ar,float(ratio.min()))
   for j,dd,rr in zip(sel[ok][bad],dot[bad],ratio[bad]):faults.append({'fan':d,'originalFaceID':int(faceid[d,j]),'originalVertexIDs':fans[d,j].tolist(),'normalDot':float(dd),'areaRatio':float(rr)})
  r={'frame':float(f),'originalTriangleCount':total,'actualMinNormalDot':nd,'actualMinAreaRatio':ar,'actualOrientationFaults':faults,'allCapGradeExactV4':True};rows.append(r)
  if faults:held.append(r)
 print('COPPER_NEIGHBOR_ORIENTATION',len(held),flush=True)
 q=json.loads(prior.read_text());rootscope=set(range(6768,7584))|set(range(212780,212824));contacts=[]
 for d in (0,1):
  T,identity=triangles(poly,d);L=ix[T];loc=np.flatnonzero(np.isin(T,list(rootscope)).any(1))
  for f in (18.,27.5,28.):
   t=(f-18.)/10.;x=((1-t)*X0+t*X1).astype('<f4');z=((1-t)*Z0+t*Z1).astype('<f4');w=((1-t)*W0+t*W1).astype('<f4')
   active=(starts[d]<=f)&(f<ends[d]);roster={(k,*v):i for i,((k,j),v) in enumerate(zip(identity,T.tolist()))}
   need({(int(k),*map(int,v)) for k,v in zip(faceid[d,active],fans[d,active])}.issubset(roster),'exact active original cached topology')
   def scan(g):
    h,b=pairscan(L,np.ones(len(L),bool),loc,g,exact_sat);return {tuple(sorted((identity[i],identity[j]))) for i,j in h},int(b)
   orig,b0=scan(x);p4,b1=scan(z);p5,b2=scan(w);pairs=lambda s:[[list(a),list(b)] for a,b in sorted(s)]
   old=next(r for r in q['actualRecords'] if r['frame']==f and r['fan']==d);need(pairs(p4-orig)==old['v4NewVersusOriginal'],'actual exact previous V4 three pairs')
   contacts.append({'frame':f,'fan':d,'actualOriginalContactCount':len(orig),'actualBroadphase':[b0,b1,b2],'actualV4NewVersusOriginal':pairs(p4-orig),'actualV5NewVersusOriginal':pairs(p5-orig),'actualV5NewVersusV4':pairs(p5-p4)})
   print('COPPER_NEIGHBOR_STRICT',f,d,len(p5-orig),flush=True)
 report={'kind':'Actual original cached source measured adjoining root material neck correction','npzSHA256':H(a.npz),'priorStrictReceiptSHA256':H(prior),'sourceSHA256':H(HERE/'copper_fagus_cold_root01_neighbor_material_neck_dec28_v5.py'),'actualMaterialCorrection':record,'actualCorrectedGeometrySHA256':[F(W0,'<f4'),F(W1,'<f4')],'actualOrientationAndGradeHalfdates':rows,'actualHeldOrientationDates':len(held),'actualStrictContactRows':contacts,'actualNewStrictPairTotal':sum(len(r['actualV5NewVersusOriginal']) for r in contacts),'held':bool(held) or any(r['actualV5NewVersusOriginal'] for r in contacts),'wholeChronologyNotChecked':True,'nativeStarted':False,'visualAcceptance':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('COPPER_NEIGHBOR_RECEIPT',H(a.out),report['held'],flush=True)
if __name__=='__main__':main()
