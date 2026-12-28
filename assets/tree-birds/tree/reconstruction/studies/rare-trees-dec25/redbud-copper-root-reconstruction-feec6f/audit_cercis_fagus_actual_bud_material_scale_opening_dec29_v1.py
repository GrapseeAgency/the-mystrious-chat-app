#!/usr/bin/env python3
"""Actual locally-qualified winter bud scale donors, true root-fixed closed
→open source shapes. Strict exact both fans at mid and full opening over
actual donor body and peer scales; original closed strict result remains
immutable. Analytic full relative linear morph orientation only, not all
continuous strict contacts or native actor timing/optics.
"""
import argparse,ast,json,collections
from pathlib import Path
from math import sin,cos,pi
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from audit_cercis_fagus_actual_bud_material_scales_dec29_v1 import Vec,CASES,lin
from cercis_fagus_actual_bud_material_scales_dec29_v1 import make,BODY,BODY_FACES
from cercis_fagus_actual_bud_material_scale_opening_dec29_v1 import opened
from audit_cercis_original_pea_corolla_morph_projected_geometry_dec28_v2_1 import min_area
HERE=Path(__file__).resolve().parent

def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=CASES);p.add_argument('out',type=Path);a=p.parse_args();rev,sha,bee=CASES[a.species];B=HERE.parent/a.species/rev/'src';S=B/'species_anatomy.py';P=B/'botanical_primitives.py';pn=HERE/('COPPER-ACTUAL-BUD-MATERIAL-SCALES-V1-DEC29.json' if bee else 'REDBUD-ACTUAL-BUD-MATERIAL-SCALES-V1-DEC29.json');pin=HERE/'CERCIS-FAGUS-SECOND-FLUSH-SOURCE-PINS-DEC29-V1.json';m=json.loads(pin.read_text())[a.species];oldscan=HERE/'screen_redbud_cogrowth_selected_active_wood_contacts_v1_2_1_serialization.py';sat=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(not a.out.exists() and H(S)==sha and H(P)==m[str(P.relative_to(HERE.parent))] and H(pin)=='321909c717dd03abbf311a62db152951a7bddf95416a202edca99a0deb160ff3' and H(pn)==('564e11b902a7062f23fa5fd64ce5097fc8495288327e618a252a7f08e939bd4b' if bee else '535c4d029ef67fa5891749e5439a251ed4e19bd9f7ea828d6baed0abd9deac35') and H(oldscan)=='450f8966bba935ce1b0ec28bb54d4e8fdbeb5b6079e963bcf141fc50aa67afe0' and H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','actual exact old source and qualified closed donor')
 cl=next(q for q in ast.parse(P.read_text()).body if isinstance(q,ast.ClassDef) and q.name=='Soup');cl.body=[q for q in cl.body if isinstance(q,ast.FunctionDef) and q.name in ('__init__','pt','face','tube','ellipsoid')];cl.body.extend(ast.parse('def object(self,*a,**k):return self').body);fn=next(q for q in ast.parse(S.read_text()).body if isinstance(q,ast.FunctionDef) and q.name=='bud');env={'Vector':Vec,'sin':sin,'cos':cos,'pi':pi,'lin':lin};exec(compile(ast.Module(body=[cl,fn],type_ignores=[]),str(S),'exec'),env);o=env['bud'](None,bee,None);A=np.asarray(o.v,float);old=[tuple(P) for P in o.faces];V,faces,rows=make(A,old,bee);prior=json.loads(pn.read_text());need(not prior['held'] and F(V,'<f8')==prior['actualNewBudXYZSHA256'] and rows==prior['actualScaleRows'],'exact closed donor source qualified');Y,metric=opened(V,rows);owner=np.full(len(faces),-1,int);roots=set()
 for r,m0 in zip(rows,metric):
  l,h=r['actualNewFaceRange'];owner[l:h]=r['scale'];v0,v1=r['actualNewVertexRange'];n=(v1-v0)//2;roots.update(v0+i for i,x in enumerate(r['actualMaterialRows']) if x['actualLowerLiftM']<1e-10);need(np.array_equal(Y[m0['actualRootVertexIDsFixed']],V[m0['actualRootVertexIDsFixed']]),'actual root material fixed')
 pairscan=onlyfn(oldscan,'pairscan');exact=onlyfn(sat,'exact_sat');results=[]
 for fan in (0,1):
  T=[];labels=[];loc=[]
  for i,P0 in enumerate(faces):
   Q=P0 if fan==0 else P0[1:]+P0[:1]
   for j in range(1,len(Q)-1):
    if i>=BODY_FACES:loc.append(len(T))
    T.append((Q[0],Q[j],Q[j+1]));labels.append((i,j-1,int(owner[i])))
  T=np.asarray(T,int);loc=np.asarray(loc,int);area=min_area(V[T[loc]],Y[T[loc]]);orientation=np.flatnonzero(area<=1e-18);poses=[]
  for f in (.5,1.):
   Z=(1-f)*V+f*Y;hit,broad=pairscan(T,np.ones(len(T),bool),loc,Z,exact);held=[];support=[]
   for i,j in hit:
    x,y=labels[i],labels[j]
    if min(x[2],y[2])<0:
     k=j if x[2]<0 else i
     if roots.intersection(T[k].tolist()):support.append((x,y));continue
    held.append((x,y))
   counts=collections.Counter('body-other' if min(x[0][2],x[1][2])<0 else 'self' if x[0][2]==x[1][2] else 'peer-scale' for x in held);poses.append({'relativeOpening':f,'actualRootSupportContacts':len(support),'actualHeldContactPairs':held,'actualHeldByKind':dict(counts),'actualBroadphaseCount':broad})
  results.append({'fan':fan,'actualAnalyticRelativeLinearProjectedMinimumAreaM2':float(area.min()),'actualAnalyticOrientationHolds':[labels[loc[i]] for i in orientation],'actualPoseRows':poses});print('ACTUAL_BUD_OPENING_SOURCE',a.species,fan,len(orientation),[len(x['actualHeldContactPairs']) for x in poses],flush=True)
 out={'kind':'Actual original body/qualified protective scale root-fixed material opening source, existing actor chronology separate; no native','species':a.species,'actualQualifiedClosedSourceSHA256':H(pn),'actualOriginalClosedXYZSHA256':F(V,'<f8'),'actualOpenedXYZSHA256':F(Y,'<f8'),'actualOriginalBodyExact':True,'actualScaleRootPhysicalRows':metric,'actualAnalyticAndStrictSourceRows':results,'held':any(x['actualAnalyticOrientationHolds'] or any(y['actualHeldContactPairs'] for y in x['actualPoseRows']) for x in results),'nativeStarted':False,'actualContinuousStrictAndWholeHostSeasonOpticsPending':True};a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('ACTUAL_BUD_OPENING_RECEIPT',a.species,H(a.out),out['held'],flush=True)
if __name__=='__main__':main()
