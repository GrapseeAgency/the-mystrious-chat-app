#!/usr/bin/env python3
"""Actual two-age original active source face/vertex identity check for
distinct new local material patch. Earlier snapshots exclude exact original
future branch bridge face IDs; verify unchanged old parent/child source
row nonactivation. No synthetic age or full continuous geometry claim.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,need
HERE=Path(__file__).resolve().parent
CASES={'rising-sun-redbud':(82,'abf450e99935c39fd10853e5daf1cf465152721534427125b00915088b205880','126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678','7c23ad3c798d062fdd88354424b89f39d1d88b13ad05bac41fa34763aef517b3','REDBUD-F166-NEW-DISTAL-LOCAL-MATERIAL-SKIN-TOPOLOGY-V1-DEC29.json','61d8ace6fc638a2b9e05b0f1ede15e667e886057740ff8c36d34ed64e4614b49'),
'copper-beech':(111,'1024c5d6832baaef1ac7715fc29f551e4d2edc4f6c5f8fcd92297c7f0a3f1544','7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943','9b1ee6bd2d42896464cb6146ae6c604d9f60301fb02f35014fe39d06ed4147bc','COPPER-F166-NEW-DISTAL-LOCAL-MATERIAL-SKIN-TOPOLOGY-V1-DEC29.json','421ce15c35f942fd8280061544ec7ada2d883b44a2ab4bef77af9cc17172b263')}
def main():
 p=argparse.ArgumentParser();p.add_argument('before',type=Path);p.add_argument('receipt',type=Path);p.add_argument('later',type=Path);p.add_argument('out',type=Path);a=p.parse_args();q=json.loads(a.receipt.read_text());sp=q['species'];f0,bh,rh,lh,tfile,th=CASES[sp];t=HERE/tfile
 need(not a.out.exists() and H(a.before)==bh and H(a.receipt)==rh and H(a.later)==lh and H(t)==th,'actual exact two ages and candidate source topology')
 z=json.loads(t.read_text());r=z['actualCorrection'];owner=r['actualOwner'];switch=r['actualOriginalBirth'];known=next(v for v in q['originalBranchesAndMaterialApertureRows'] if v['owner']==owner);need(known['originalSwitch']==switch and f0<switch<=166,'exact original source branch clock')
 with np.load(a.before,allow_pickle=False) as before:
  oldfaces=before['original_active_face_ids' if sp=='rising-sun-redbud' else 'source_active_face_ids'];oldverts=before['original_active_polygon_vertices' if sp=='rising-sun-redbud' else 'source_original_polygon_vertices']
 with np.load(a.later,allow_pickle=False) as later:
  newfaces=later['source_active_face_ids'];newverts=later['source_original_polygon_vertices']
 bridge=np.asarray([v[0] for v in z['actualRewiredOriginalFaceIDs']],int);child=np.asarray(r['actualOriginalChildRows'],int)
 need(np.isin(bridge,newfaces).all() and not np.isin(bridge,oldfaces).any(),'exact original future bridge inactive in earlier source')
 # Child shaft can have stored dormant rows but no actual earlier visible
 # face may use them. Parent earlier rows may or may not already be active.
 need(np.isin(child,newverts).any() and not np.isin(child,oldverts).any(),'original child shaft active only after birth in actual source snapshots')
 parent=r['actualOldOuterBoundaryIDs'];oldpart=int(np.isin(parent,np.unique(oldverts)).sum());newpart=int(np.isin(parent,np.unique(newverts)).sum());need(newpart==len(parent),'all actual old parent material visible at later source')
 report={'kind':'Actual two-age source identity gate for new local branch skin activation; original bridge/shaft visibility exact, no continuous geometry proof','species':sp,'actualEarlierSourceFrame':f0,'actualLaterSourceFrame':166,'actualOriginalBranchSwitch':switch,'actualOriginalFutureBridgeFaceIDs':bridge.tolist(),'actualEarlierBridgeFacesActive':0,'actualLaterBridgeFacesActive':len(bridge),'actualEarlierChildShaftVertexRowsActive':0,'actualLaterChildShaftVertexRowsActive':int(np.isin(child,np.unique(newverts)).sum()),'actualEarlierOuterParentRowsActive':oldpart,'actualLaterOuterParentRowsActive':newpart,'actualNewSkinFaceCount':len(z['actualNewSkinFaces']),'actualNewSkinInheritsBridgeClockSourceHelperPrepared':True,'actualBridgeEndClockMaterialClosurePending':True,'actualStrictAndContinuousGeometryPending':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('LOCAL_SKIN_ORIGINAL_CLOCK',sp,H(a.out),switch,len(bridge),oldpart)
if __name__=='__main__':main()
