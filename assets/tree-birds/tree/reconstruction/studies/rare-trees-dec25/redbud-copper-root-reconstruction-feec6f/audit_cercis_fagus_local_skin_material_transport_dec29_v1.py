#!/usr/bin/env python3
"""Exact source stationary material transport across actual cached parent
coordinates. Redbud actual earlier dormant parent rows available; skin
hidden before original birth. Copper earlier parent rows absent, explicitly
hold genuine two-age transport; never invent a dormant geometry.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_local_skin_material_transport_dec29_v1 import material_rows,transport
from cercis_fagus_local_skin_exact_parent_facet_tessellation_dec29_v1 import build as redbud_build
from cercis_fagus_local_skin_exact_parent_facet_tessellation_dec29_v2 import build as copper_build
HERE=Path(__file__).resolve().parent
CASES={'rising-sun-redbud':(82,'abf450e99935c39fd10853e5daf1cf465152721534427125b00915088b205880','126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678','7c23ad3c798d062fdd88354424b89f39d1d88b13ad05bac41fa34763aef517b3','REDBUD-F166-LOCAL-MATERIAL-SKIN-ATTRIBUTE-MAP-V1-DEC29.json','7614b8e82856c5b292276918c3518e4f6665b3f220a714ee9476934bcfcc2cfd','RISING-SUN-REDBUD-F166-LOCAL-SKIN-EXACT-PARENT-FACET-V1-DEC29.json','29bbf479e51439a506a9ba880ba7577ead34ae85894cf0f4af8a004afcd76890'),
'copper-beech':(111,'1024c5d6832baaef1ac7715fc29f551e4d2edc4f6c5f8fcd92297c7f0a3f1544','7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943','9b1ee6bd2d42896464cb6146ae6c604d9f60301fb02f35014fe39d06ed4147bc','COPPER-F166-LOCAL-MATERIAL-SKIN-ATTRIBUTE-MAP-V1-DEC29.json','028473b2ac24865f0d1c6d7d58c7e9dbd432d392b9ed581f879f47fbca967abc','COPPER-BEECH-F166-LOCAL-SKIN-EXACT-PARENT-FACET-V2-DEC29.json','338c89dc719314c053334911efe492d620e8eed5d8e99da4d4e0c61053d827a9')}
def main():
 p=argparse.ArgumentParser();p.add_argument('before',type=Path);p.add_argument('receipt',type=Path);p.add_argument('later',type=Path);p.add_argument('out',type=Path);a=p.parse_args();q=json.loads(a.receipt.read_text());sp=q['species'];oldframe,oldsha,rh,bh,m,mh,t,th=CASES[sp]
 need(not a.out.exists() and H(a.before)==oldsha and H(a.receipt)==rh and H(a.later)==bh and H(HERE/m)==mh and H(HERE/t)==th,'exact actual original source and material map')
 oldmap=json.loads((HERE/m).read_text());prior=json.loads((HERE/t).read_text());vid,tri,w=material_rows(oldmap,prior)
 with np.load(a.before,allow_pickle=False) as d:i0=d['original_source_ids' if sp=='rising-sun-redbud' else 'original_row_ids'];x0=d['original_raw_xyz' if sp=='rising-sun-redbud' else 'source_xyz']
 with np.load(a.later,allow_pickle=False) as d:i1=d['original_row_ids'];x1=d['source_xyz'];off=d['source_polygon_offsets'];flat=d['source_original_polygon_vertices']
 records={r['owner']:r for r in q['originalBranchesAndMaterialApertureRows']};faces=[tuple(flat[l:r].tolist()) for l,r in zip(off[:-1],off[1:])];builder=redbud_build if sp=='rising-sun-redbud' else copper_build;Y,V,*_=builder(sp,x1,i1,faces,records)
 need(F(V,'<f4')==prior['actualNewXYZSHA256'],'actual source candidate exact reproduction')
 P1=transport(i1,x1,tri,w);err1=float(np.max(np.linalg.norm(P1-V.astype(float),axis=1)));required=np.unique(tri);missing=required[~np.isin(required,i0)]
 evidence={'kind':'Fixed actual original material station affine transport; no continuous branch morphology or native acceptance','species':sp,'actualPreviousSourceFrame':oldframe,'actualLaterSourceFrame':166,'originalMaterialIDs':required.tolist(),'actualRequiredMaterialIDsMissingEarlier':missing.tolist(),'actualAppendedSkinVertexCount':len(vid),'actualF166ReconstructedSkinMaxErrorM':err1,'actualF166Float32ExactRows':int(np.all(P1.astype('<f4')==V,axis=1).sum()),'actualPriorFacetHeld':prior['actualHeld'],'actualSkinClockSwitch':prior['actualCorrection']['actualOriginalSourceBranchClock'],'actualEarlierSkinVisibility':False,'actualSourceBodyMaterialWeightsPreserved':True,'actualCoGrowthBeyondF166AndStrictPending':True,'nativeStarted':False,'artAccepted':False}
 if len(missing)==0:
  P0=transport(i0,x0,tri,w);A=x0[np.searchsorted(i0,tri)].astype(float);B=x1[np.searchsorted(i1,tri)].astype(float);err=[]
  for f in np.linspace(0,1,101):
   X=np.sum(((1-f)*A+f*B)*w[:,:,None],axis=1);Y=(1-f)*P0+f*P1;err.append(float(np.max(np.linalg.norm(X-Y,axis=1))))
  evidence.update(actualTwoEndpointMaterialTransportAvailable=True,actualFullLinearInterpolationAffineErrorM=max(err),actualEarlierDormantSkinXYZSHA256=F(P0,'<f4'),actualLaterRawSourceSkinXYZSHA256=F(P1,'<f4'))
 else:evidence.update(actualTwoEndpointMaterialTransportAvailable=False,heldReason='earlier original parent material rows absent; no reconstructed dormant geometry')
 a.out.write_text(json.dumps(evidence,sort_keys=True,indent=2)+'\n');print('F166_FIXED_MATERIAL_TRANSPORT',sp,H(a.out),err1,len(missing),evidence.get('actualFullLinearInterpolationAffineErrorM'))
if __name__=='__main__':main()
