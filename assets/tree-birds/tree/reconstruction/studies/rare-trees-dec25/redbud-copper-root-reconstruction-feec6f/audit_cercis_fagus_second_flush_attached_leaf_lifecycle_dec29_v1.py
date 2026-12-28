#!/usr/bin/env python3
"""Actual original later-growth cohort rows from guarded f166 extraction,
complete attached source age interval (not detached landing). All original
clock identities exact, f166 source prior folds match, analytic entire
relative shape interval projected body area positive. No host/peer
collision assertion at new ages and no native."""
import argparse,json,math
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_second_flush_attached_leaf_lifecycle_dec29_v1 import weights,physical,timing,lin
from audit_cercis_original_pea_corolla_morph_projected_geometry_dec28_v2_1 import min_area
HERE=Path(__file__).resolve().parent
CASES={'rising-sun-redbud':('126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678','fb0f5e2d8f84ff4cbc11008f07e8d76c041d08279b3be8c87b72e63c506de891',232),
'copper-beech':('7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943','8dc65aa12382370f460bcf25cf281c55c7339a14a3dd6b919fc41c19c6f8fb65',269)}
def main():
 p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);p.add_argument('actor_payload',type=Path);p.add_argument('out',type=Path);a=p.parse_args();q=json.loads(a.receipt.read_text());species=q['species'];rh,bh,count=CASES[species]
 need(not a.out.exists() and H(a.receipt)==rh and H(a.actor_payload)==bh,'exact original source and prior actual stage payload')
 with np.load(a.actor_payload,allow_pickle=False) as d:R={k:d[k] for k in d.files}
 T=[];off=R['donor_offsets'];flat=R['donor_faces']
 for j in np.flatnonzero(R['donor_material_tissue']=='blade'):
  v=flat[off[j]:off[j+1]];need(len(v)==3,'actual explicit body triangle');T.append(v)
 T=np.asarray(T,int);O=R['donor_open'][T].astype(float);C=R['donor_fold'][T].astype(float)
 area=min_area(O,C);need(np.all(area>1e-18),'actual donor explicit body continuous shape orientation')
 prior={int(i):float(v) for i,v in zip(R['actor_receipt_index'],R['actor_fold'])};rows=[];total=0
 phase=lin('77934c' if species=='rising-sun-redbud' else '773647')
 for i,r in enumerate(q['actualAttachedLeafRows']):
  a0=r['originalRow']
  if r['originalScale']<=0 or a0['birth']<152:continue
  b,m,c,d=timing(a0,r['openSpan'],r['exitSpan']);need(b<m<=c<d and d<=a0['end'],'original later cohort distinct physical age windows')
  fs=np.unique(np.r_[np.arange(math.ceil(b*2)/2,d,.5),b,m,c,d,166.]);fs=fs[(fs>=b)&(fs<=d)];w=np.asarray([weights(r,float(f)) for f in fs])
  need(np.all((w>=-1e-12)&(w<=1+1e-12)) and np.all(np.diff(w[fs<=m,2])<=1e-12) and np.all(np.diff(w[fs>=c,2])>=-1e-12),'actual attached shape opens then curls monotonically')
  need(weights(r,b)==(1.,0.,1.) and weights(r,m)==(0.,0.,0.) and weights(r,c)==(0.,0.,0.) and weights(r,d)==(0.,1.,1.),'exact source clock endpoints')
  now=physical(r,species,166.,phase);need(abs(now['relativeFold']-prior[i])<1e-12 and abs(now['unchangedSourceScale']-r['originalScale'])<1e-12,'actual qualified f166 source stage unchanged')
  rec={'actor':[r['group'],r['index']],'originalReceiptIndex':i,'originalBirthOpenMatureCurlDropEnd':[b,r['openSpan'],m,c,d,a0['end']],'originalSourceScale':a0['scale'],'actualFoldF166':now['relativeFold'],'actualSampleCount':len(fs),'actualSourceFoldWeightsSHA256':F(w,'<f8'),'originalActorClockAndSeatUnchanged':True};rows.append(rec);total+=len(fs)
 need(len(rows)==count,'exact later positive original actor subset')
 report={'kind':'Actual later source cohort attached growth and senescence shape/pigment chronology source, not native animation; old first stage unchanged','species':species,'originalF166ReceiptSHA256':rh,'actualF166ActorPayloadSHA256':bh,'actualAllLaterPositiveSourceActors':len(rows),'actualAllAttachedSampleCount':total,'actualBodyTriangleCount':len(T),'actualFullRelativeBodyMorphMinProjectedAreaM2':float(area.min()),'actualF166StageWeightsAndScaleExact':True,'actualSourceRows':rows,'physicalClockEndpointsPreserved':True,'actualDetachedLandingAndNativeContactPending':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n');print('SECOND_FLUSH_ATTACHED_LIFECYCLE',species,H(a.out),len(rows),total,float(area.min()))
if __name__=='__main__':main()
