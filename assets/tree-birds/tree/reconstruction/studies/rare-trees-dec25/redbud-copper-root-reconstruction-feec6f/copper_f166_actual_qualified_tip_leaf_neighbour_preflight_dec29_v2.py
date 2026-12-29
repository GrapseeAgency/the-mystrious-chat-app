"""Distinct stored overlay + exact actual coherent canopy neighbour
preflight, never repeats original timed-out tip material writer. Real
5 local wood tips versus all 714 existing/new exact source leaf actors;
identify bounded true potential contact pairs before strict source.
No mutation or native."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
D=Path(__file__).resolve().parent
P=('acdb7894f02c07a2dc58b87cc4f910e89da74ba7680103ecc215747343a89f12','1453316c1eb25cd562de4f9520510536d619074d6588c4b3a92eaf4a1c1d2585')
def main():
 p=argparse.ArgumentParser()
 for k in ('source','overlay','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(v) for v in (a.source,a.overlay))==P,'exact prior source compound and independent material delta')
 with np.load(a.source,allow_pickle=False) as f:d={k:f[k] for k in f.files}
 q=json.loads(a.overlay.read_text());X=d['actual_root_corrected_wood_xyz'];ids=d['wood_original_ids'];V=d['wood_xyz'];newid=[];newv=[];changed=[];Y=X.copy()
 for r in q['actualRows']:
  i=np.searchsorted(ids,r['actualOldTerminalVertexIDs']);need(np.array_equal(ids[i],r['actualOldTerminalVertexIDs']) and np.array_equal(X[i],V[i]),'old tip geometry distinct from actual root refinement')
  Y[i]=r['actualCorrectedOldTerminalXYZ'];newid.extend(r['actualNewVertexIDs']);newv.extend(r['actualNewVerticesXYZ']);changed.extend(i.tolist())
 nids=np.r_[ids,np.asarray(newid,dtype='<i8')];Y=np.concatenate((Y,np.asarray(newv,dtype='<f4')))
 need(F(Y[len(X):],'<f4')==q['actualNewPositionsSHA256'],'exact stored closed new tip positions')
 oldlo=[];oldhi=[];O=d['donor_open'].astype(float);C=d['donor_fold'].astype(float);M=d['actor_matrix'];fw=d['actor_fold'];new=d['actual_new_actor_world_xyz']
 # Exact actual old source world pose per original actor. Only retain
 # full coordinates for potential overlap; exact new world already pinned.
 for j,k in enumerate(fw):
  U=(1-k)*O+k*C;W=U@M[j,:3,:3].T+M[j,:3,3];oldlo.append(W.min(0));oldhi.append(W.max(0))
 lo=np.r_[oldlo,new.min(1)].reshape(-1,3);hi=np.r_[oldhi,new.max(1)].reshape(-1,3);rows=[]
 off=d['wood_offsets'];flat=d['wood_poly_vertices'];fids=d['wood_face_ids']
 for r in q['actualRows']:
  oldid=r['actualOldTerminalVertexIDs'];J=np.searchsorted(ids,oldid);near=[]
  # All existing polygons touched by terminal ring move, actual replacement
  # terminal cap plus new closed material faces. Every possible leaf bbox
  # candidate is retained, not only known hosted leaf.
  hit=np.flatnonzero(np.isin(flat,oldid));faces=np.unique(np.searchsorted(off,hit,side='right')-1)
  for t in faces:
   if fids[t]!=r['actualRemovedOldCapPolygonID']:near.extend(flat[off[t]:off[t+1]].tolist())
  P0=np.unique(np.r_[near,np.concatenate(r['actualNewCapPolygonVertices'])]);idx=np.searchsorted(nids,P0);need(np.array_equal(nids[idx],P0),'real exact touched local tip topology')
  L=Y[idx].min(0);H0=Y[idx].max(0);Pmin=np.minimum(L,X[J].min(0));Pmax=np.maximum(H0,X[J].max(0));possible=np.flatnonzero(((lo<=Pmax+1e-9)&(hi>=Pmin-1e-9)).all(1))
  W=[]
  for j in possible:
   if j<623:
    k=fw[j];U=(1-k)*O+k*C;A=U@M[j,:3,:3].T+M[j,:3,3]
   else:A=new[j-623]
   W.append({'actualCombinedActorRow':int(j),'actualActorGroup':str(d['actor_group'][j]) if j<623 else 'juvenile node leaf','actualActorOriginalIndex':int(d['actor_original_group_index'][j]) if j<623 else int(d['actual_new_actor_original_group_index'][j-623]),'actualSourceWorldXYZSHA256':F(A,'<f8')})
  rows.append({'actualOwner':r['actualOwner'],'actualOriginalOldAndNewWoodEnvelopeM':[Pmin.tolist(),Pmax.tolist()],'actualPotentialFullOriginalAndNewLeafActors':W,'actualTipOriginalVertexIDs':oldid})
 o={'kind':'Actual five qualified original woody tip overlay distinct complete 714 original/new leaf spatial preflight, no full geometry writer rerun or native. Actual narrowed contact candidates require original strict both fans.','actualInputPins':P,'actualRows':rows,'actualAllActorCount':len(lo),'actualRootPhysicalChangesAndTipExtentDisjoint':bool(Y[changed,2].min()>X[d['actual_root_changed_vertex_rows'],2].max()),'nativeStarted':False}
 a.out.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n');print(H(a.out),[(r['actualOwner'],len(r['actualPotentialFullOriginalAndNewLeafActors'])) for r in rows])
if __name__=='__main__':main()
