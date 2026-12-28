#!/usr/bin/env python3
"""Distinct ordinary source delta readback for actual five locally-qualified
Copper Fagus juvenile tips. Does not rerun the timed-out full NPZ integration
writer, use its partial file, or claim complete binary material payload.
Only exact actual changed source rows, local source material inheritance and
original clocks are serialized in ordinary source JSON. No native launch.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from copper_f166_actual_juvenile_leaf_bearing_woody_tips_dec29_v1 import make,TOTAL
HERE=Path(__file__).resolve().parent

def main():
 p=argparse.ArgumentParser();p.add_argument('raw_receipt',type=Path);p.add_argument('material_receipt',type=Path);p.add_argument('material_npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args();prior=HERE/'COPPER-F166-ACTUAL-JUVENILE-LEAF-BEARING-WOODY-TIPS-V1-DEC29.json';hold=HERE/'COPPER-F166-ACTUAL-JUVENILE-WOODY-TIP-MATERIAL-INTEGRATED-V1-HOLD-DEC29.json';need(not a.out.exists() and H(a.raw_receipt)=='7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943' and H(a.material_receipt)=='7ae28ef179903b52461118bcac0d345f7d61bc7a872e483bda9a9496b8b57c94' and H(a.material_npz)=='00d328a75d66aa3e1008952eeda6425cbb75fb23164d23f5b39b5ed367505664' and H(prior)=='23fd1fc7f437387ddb4d3db08c054be24f39fbb0d618e341185d338626a65611' and H(hold)=='269f4fdd3764b8dc0e18c9525f1aec0801dcf5bf64d6b5414de2f017be068f47','exact actual material source and original qualification and timeout hold');q=json.loads(a.raw_receipt.read_text());r=json.loads(prior.read_text());base=json.loads(a.material_receipt.read_text());need(not r['held'] and json.loads(hold.read_text())['actualExit']==124,'original local qualified source and material writer hold')
 records={x['owner']:x for x in q['originalBranchesAndMaterialApertureRows']};keys=('wood_original_ids','wood_xyz','wood_face_ids','wood_offsets','wood_poly_vertices','wood_material','wood_original_face_start','wood_original_face_end','bark_start','bark_span','bark_root','actor_group','actor_original_group_index','actor_matrix')
 with np.load(a.material_npz,allow_pickle=False) as f:d={k:f[k] for k in keys}
 need(all(F(v,v.dtype.str)==base['actualArraySHA256'][k] for k,v in d.items()),'exact original guarded source fields read');ids=d['wood_original_ids'];X=d['wood_xyz'];ff=d['wood_face_ids'];faces=[tuple(d['wood_poly_vertices'][l:u].tolist()) for l,u in zip(d['wood_offsets'][:-1],d['wood_offsets'][1:])];Y,V,new,held=make(X,ids,faces,records,q['actualAttachedLeafRows']);need(F(Y,'<f4')==r['actualNewOriginalWoodSHA256'] and F(V,'<f4')==r['actualNewTerminalPositionsSHA256'] and held==r['actualNotYetAdmissibleTerminalSourceRows'],'actual source geometry exact, not previous writer output');rows=[];nextface=205257;selected=[]
 for x,old in zip(new,r['actualRows']):
  j=int(x['actualCapFaceLocalIndex']);need(ff[j]==old['actualOriginalCapFaceID'] and [list(P) for P in x['actualNewFaces']]==old['actualNewFaces'],'actual exact cap source identity');end=np.asarray(x['actualOriginalTerminalIDs'],int);newids=np.asarray(x['actualNewRows'],int);I=np.searchsorted(ids,end);need(np.array_equal(ids[I],end),'actual source material sector identity');selected.extend(end.tolist());fields={}
  for k in ('bark_start','bark_span','bark_root'):
   Q=d[k][I];A=np.concatenate((Q,Q,np.mean(Q.astype(float),axis=0,keepdims=True).astype(Q.dtype)));fields[k]=A.tolist()
  faceids=[int(ff[j]),*range(nextface,nextface+len(x['actualNewFaces'])-1)];nextface+=len(x['actualNewFaces'])-1;actors=[]
  for h in old['actualExistingLeafHostUpdates']:
   jj=np.flatnonzero((d['actor_group']==h['group'])&(d['actor_original_group_index']==h['index']));need(len(jj)==1 and np.array_equal(d['actor_matrix'][jj[0],:3,3],h['actualOldHostSeat']) and h['actualOldHostSeat']==h['actualNewHostSeat'],'actual original true hosts unchanged');actors.append({'index':int(jj[0]),'group':h['group'],'originalGroupIndex':h['index']})
  rows.append({'actualOwner':x['actualOwner'],'actualOldTerminalVertexIDs':end.tolist(),'actualCorrectedOldTerminalXYZ':Y[I].tolist(),'actualNewVertexIDs':newids.tolist(),'actualNewVerticesXYZ':V[newids-TOTAL].tolist(),'actualNewMaterialFields':fields,'actualRemovedOldCapPolygonID':int(ff[j]),'actualNewCapFaceIDs':faceids,'actualNewCapPolygonVertices':x['actualNewFaces'],'actualSameCapMaterialAndClocks':[int(d['wood_material'][j]),int(d['wood_original_face_start'][j]),int(d['wood_original_face_end'][j])],'actualOriginalLeafHostRowsRemainUnchanged':actors})
 need(len(rows)==5 and len(set(selected))==30 and np.array_equal(Y[~np.isin(ids,selected)],X[~np.isin(ids,selected)]),'actual original other source rows exact');out={'kind':'Actual ordinary source delta for 5 locally-qualified Copper woody tips, original raw material inheritance, not full source NPZ material integration or native acceptance','actualOriginalMaterialSourceSHA256':H(a.material_npz),'actualLocalGeometryQualificationSHA256':H(prior),'actualPreservedFullMaterialWriterTimeoutSHA256':H(hold),'actualOriginalMaterialSourceFieldPins':{k:base['actualArraySHA256'][k] for k in keys},'actualRows':rows,'actualNewOriginalWoodSHA256':F(Y,'<f4'),'actualNewPositionsSHA256':F(V,'<f4'),'actualOriginalActorRecordsAllUnchanged':True,'actualFullNPZWriterNotRetried':True,'actualFullMaterialBundleStillHeld':True,'nativeStarted':False,'wholeCrownAndAcrossAgeAndOpticsPending':True};a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('COPPER_ACTUAL_WOODY_TIP_ORDINARY_MATERIAL_OVERLAY',H(a.out),len(rows),flush=True)
if __name__=='__main__':main()
