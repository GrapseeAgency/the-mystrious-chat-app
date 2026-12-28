#!/usr/bin/env python3
"""Integrate the independently locally-qualified original Redbud terminal
cap into the exact original f166 material payload, not the held branch
skin variant. Source-only: preserve all bark and stage clocks and update
only actual leaf98 physical host translation. No native or optical claims.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from redbud_actual_arm000401_terminal_cap_dec29_v1 import make,OWNER,TOTAL
HERE=Path(__file__).resolve().parent

def main():
 p=argparse.ArgumentParser();p.add_argument('raw_receipt',type=Path);p.add_argument('material_receipt',type=Path);p.add_argument('material_npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args();bundle=a.out.with_suffix('.npz');prior=HERE/'REDBUD-ACTUAL-ARM000401-TERMINAL-CAP-V1-DEC29.json';src=HERE/'redbud_actual_arm000401_terminal_cap_dec29_v1.py';need(not a.out.exists() and not bundle.exists() and H(a.raw_receipt)=='126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678' and H(a.material_receipt)=='012db614dd10e6a5521f72425da88549c06644c5fddde9f8e018d0e95153f336' and H(a.material_npz)=='e0f0ffce71c96669a085a2f525b7653e190844c5ced34d35c1a0e1b289a5026e' and H(prior)=='55664531c1783a48e585714b3644fc0dd68feb228fd327b7404f5ffc50d77137' and H(src)=='fe5e4ce88d19ebfce2642dbcada1c68d7f43e3eddd9d6c7ef2d8cab9882db7ef','exact original source/qualified raw terminal cap')
 d=json.loads(prior.read_text());need(not d['held'],'actual qualified finite source cap (not native acceptance)');r=d['actualRows'][0];need(r['frame']==166,'actual source frame');q=json.loads(a.raw_receipt.read_text());records={r0['owner']:r0 for r0 in q['originalBranchesAndMaterialApertureRows']};mr=json.loads(a.material_receipt.read_text());
 with np.load(a.material_npz,allow_pickle=False) as v:vals={k:v[k] for k in v.files}
 need(mr['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in vals.items()},'all original guarded material fields exact');old={k:v.copy() for k,v in vals.items()};ids=old['wood_original_ids'];X=old['wood_xyz'];fids=old['wood_face_ids'];faces=[tuple(old['wood_poly_vertices'][l:u].tolist()) for l,u in zip(old['wood_offsets'][:-1],old['wood_offsets'][1:])];cap=int(np.searchsorted(fids,32894));need(fids[cap]==32894,'exact original terminal material face ID');Y,V,new,metric=make(X,ids,faces,cap,records);need(F(Y,'<f4')==r['actualCorrectedOriginalSourceSHA256'] and F(V,'<f4')==r['actualNewCapPositionsSHA256'] and [list(P) for P in new]==r['actualNewCapFaces'],'actual locally qualified raw source exact')
 # New terminal material stations retain the corresponding real old
 # sector's bark age fields. The rounded point receives the arithmetic
 # mean of the same actual final ring, no independent age or pigment.
 ring=np.asarray(metric['actualOriginalTipRingIDs'],int);j=np.searchsorted(ids,ring);fields={}
 for k in ('bark_start','bark_span','bark_root','bark_current_axial'):
  Q=old[k][j];app=np.concatenate((Q,Q,np.mean(Q.astype(float),axis=0,keepdims=True).astype(Q.dtype)),axis=0);vals[k]=np.concatenate((old[k],app),axis=0);fields[k]={'actualOriginalRowsExact':bool(np.array_equal(vals[k][:len(old[k])],old[k])),'actualNewActualSectorRowsSHA256':F(app,app.dtype.str),'actualRange':[float(app.min()),float(app.max())]}
 # Keep original cap ID for first replacement face; append remaining
 # genuine faces with same original cap birth, end and material ID.
 faces[cap]=new[0];faces+=new[1:];n=len(new)-1;vals.update(wood_xyz=np.concatenate((Y,V)),wood_original_ids=np.r_[ids,np.arange(TOTAL,TOTAL+len(V))].astype('<i8'),wood_face_ids=np.r_[fids,np.arange(93591,93591+n)].astype('<i8'),wood_offsets=np.r_[0,np.cumsum([len(P) for P in faces])].astype('<i8'),wood_poly_vertices=np.concatenate([np.asarray(P,dtype='<i8') for P in faces]));
 for k in ('wood_material','wood_original_face_start','wood_original_face_end'):vals[k]=np.concatenate((old[k],np.full(n,old[k][cap],dtype=old[k].dtype)))
 # Actual eight original source actor identities: only one terminal
 # age-fill leaf changes its host translation; all original matrices
 # axes, source size, age/exit/drop/full clock and donors unchanged.
 A=old['actor_matrix'].copy();actorrows=[]
 for row in r['actualTrueF166ExistingLeafHostUpdates']:
  hit=np.flatnonzero((old['actor_group']==row['actualOriginalGroup'])&(old['actor_original_group_index']==row['actualOriginalIndex']));need(len(hit)==1,'exact existing original actor identity');i=int(hit[0]);need(np.array_equal(A[i,:3,3],row['actualOldHostSeat']),'cached original actor physical host exact');A[i,:3,3]=row['actualNewHostSeat'];actorrows.append({'originalGroup':row['actualOriginalGroup'],'originalGroupIndex':row['actualOriginalIndex'],'payloadRowIndex':i,'actualChangedHostDisplacementM':row['actualChangedHostDisplacementM']})
 vals['actor_matrix']=A;need(np.array_equal(A[:,:3,:3],old['actor_matrix'][:,:3,:3]) and np.array_equal(A[:,3,:],old['actor_matrix'][:,3,:]) and np.flatnonzero(np.any(A!=old['actor_matrix'],axis=(1,2))).tolist()==[x['payloadRowIndex'] for x in actorrows if x['actualChangedHostDisplacementM']>0],'only actual one actor translation changed')
 for k in old:
  if (k.startswith(('actor_','donor_','terrain_')) or k=='exact_unique_morph_weights') and k!='actor_matrix':need(np.array_equal(vals[k],old[k]),'preserve all unrelated source records '+k)
 np.savez_compressed(bundle,**vals);report={'kind':'Actual f166 source locally-qualified original terminal cap plus measured leaf host update integrated original raw material payload, held bridge excluded','actualOriginalMaterialBundleSHA256':H(a.material_npz),'actualOriginalCapSourceReceiptSHA256':H(prior),'actualNewBundleSHA256':H(bundle),'actualNewBundleBytes':bundle.stat().st_size,'actualArraySHA256':{k:F(v,v.dtype.str) for k,v in vals.items()},'actualOriginalCapFaceID':32894,'actualNewCapFaceCount':len(new),'actualNewCapVertexCount':len(V),'actualOriginalCapMaterialClock':[int(old['wood_material'][cap]),float(old['wood_original_face_start'][cap]),float(old['wood_original_face_end'][cap])],'actualOriginalBarkFieldProof':fields,'actualTrueActorHostSourceUpdates':actorrows,'actualUnrelatedOriginalActorDonorTerrainExact':True,'priorHeldBridgeNotApplied':True,'nativeStarted':False,'continuousMatureActorsNativeAndOpticsPending':True};a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('REDBUD_TERMINAL_CAP_MATERIAL_INTEGRATED',H(a.out),H(bundle))
if __name__=='__main__':main()
