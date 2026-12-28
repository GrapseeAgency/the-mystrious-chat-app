#!/usr/bin/env python3
"""Exact one-actor local donor material override for f166 source payload.
No modification of original shared donor or actor matrices. A native author
must explicitly read override row before allocating the actor mesh; this
source sidecar is not a native scene, and float32 native contacts are not yet
qualified. Original geometry/clocks/materials and prior negative intact.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from redbud_f166_terminal_leaf98_host_measured_petiole_dec29_v1 import make
HERE=Path(__file__).resolve().parent

def main():
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('raw_receipt',type=Path);p.add_argument('out',type=Path);a=p.parse_args();bundle=a.out.with_suffix('.npz');prior=HERE/'REDBUD-F166-TERMINAL-LEAF98-HOST-MEASURED-PETIOLE-V1-DEC29.json';held=HERE/'REDBUD-F166-TERMINAL-CAP-ACTUAL-LEAF-JOINT-CONTACTS-V1-DEC29.json';src=HERE/'redbud_f166_terminal_leaf98_host_measured_petiole_dec29_v1.py';need(not a.out.exists() and not bundle.exists() and H(a.source)=='eb559887cf083f82b5b9131b0ef7202791711df398cfc73e6e2138fb5913fe32' and H(a.raw_receipt)=='126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678' and H(prior)=='1514637c216f644f25a81a6f86ed8e05b728308e17ffc96dc06b51ecefd02f8b' and H(held)=='3e53045fd90eff7c5d64ffdeb827c1d0c5044fa2509600b57bbdf77c5dcbac0e' and H(src)=='6ed664bbf4314c1f855956b85c0cc5da540754fee7a96d41252b0e1afad75790','exact locally qualified actual source and held baseline')
 q=json.loads(a.raw_receipt.read_text());r=json.loads(prior.read_text());need(not r['held'],'actual local strict source result')
 with np.load(a.source,allow_pickle=False) as d:v={k:d[k] for k in d.files}
 i=58;actor=q['actualAttachedLeafRows'][int(v['actor_receipt_index'][i])]['originalRow'];P,phys=make(v,q,actor,json.loads(held.read_text()));need(F(P,'<f8')==r['actualUniqueActorOverrideSHA256'] and phys==r['actualPhysicalPetioleExtension'],'actual exact unique source geometry and measured physics');vals={'actual_actor_payload_index':np.array([i],dtype='<i8'),'actual_actor_local_override_xyz':np.asarray(P,dtype='<f8'),'actual_original_actor_matrix':v['actor_matrix'][i].copy(),'actual_original_donor_offsets':v['donor_offsets'].copy(),'actual_original_donor_faces':v['donor_faces'].copy(),'actual_original_donor_material_tissue':v['donor_material_tissue'].copy(),'actual_original_donor_body_tint':v['donor_body_tint'].copy()};np.savez_compressed(bundle,**vals);out={'kind':'Actual qualified f166 leaf98 isolated donor source override, explicitly not native; original base payload unaltered','actualIntegratedTerminalMaterialBundleSHA256':H(a.source),'actualLocalSourceQualificationSHA256':H(prior),'actualPreservedPriorContactHoldSHA256':H(held),'actualOverrideBundleSHA256':H(bundle),'actualOverrideBundleBytes':bundle.stat().st_size,'actualArraySHA256':{k:F(v0,v0.dtype.str) for k,v0 in vals.items()},'actualActorPayloadIndex':i,'actualOriginalSourceActorGroupAndIndex':[str(v['actor_group'][i]),int(v['actor_original_group_index'][i])],'actualOriginalSharedMeshIndex':int(v['actor_exact_morph_mesh_index'][i]),'actualOverrideVertexCount':len(P),'actualLocal64BitToNative32MaxErrorM':float(np.linalg.norm(P-P.astype('<f4').astype(float),axis=1).max()*v['actor_clocks_birth_open_exit_drop_end_scale_reach_seat'][i,5]),'requiresDistinctNativeActorOverrideBeforeAllocation':True,'float32NativeContactNotVerified':True,'nativeStarted':False};a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('REDBUD_F166_ACTUAL_TERMINAL_LEAF_OVERRIDE',H(a.out),H(bundle),flush=True)
if __name__=='__main__':main()
