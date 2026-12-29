"""Distinct actual qualified five tip full source overlay from prior
ordinary stored geometry, not replay of timed-out material generation.
All 714 actual source leaf envelopes disjoint from touched tip wood.
Corrected root/current grass/soil and original wood fields remain intact.
Source-only, separate ordinary and compact exact output; no native."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
D=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser()
 for k in ('compound','receipt','overlay','leafcheck','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and not a.out.with_suffix('.npz').exists() and tuple(H(v) for v in (a.compound,a.receipt,a.overlay,a.leafcheck))==('acdb7894f02c07a2dc58b87cc4f910e89da74ba7680103ecc215747343a89f12','a54581df4057648b4f0290e360cb50483b76c1050d76b26f1e2800a6fb2fd842','1453316c1eb25cd562de4f9520510536d619074d6588c4b3a92eaf4a1c1d2585','c501adfe5a818d37a87aeb8c5182b90ca8074cbbcac8b91d2951a360b2535598'),'literal coherent source and actual stored source tip overlay and 714 actor neighbourhood')
 with np.load(a.compound,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 q=json.loads(a.receipt.read_text());o=json.loads(a.overlay.read_text());c=json.loads(a.leafcheck.read_text());need(c['actualRootPhysicalChangesAndTipExtentDisjoint'] and c['actualAllActorCount']==714 and all(not x['actualPotentialFullOriginalAndNewLeafActors'] for x in c['actualRows']),'actual complete original and new leaf/wood root separation')
 prior={k:F(v,v.dtype.str) for k,v in d.items()};need(prior=={**q['actualOriginalArraySHA256'],**q['actualAddedArraySHA256']},'actual previous source unchanged')
 X=d['actual_root_corrected_wood_xyz'];Y=X.copy();ids=d['wood_original_ids'];ff=d['wood_face_ids'];faces=[np.asarray(f,dtype='<i8') for f in np.split(d['wood_poly_vertices'],d['wood_offsets'][1:-1])];V=[];I=[];NF=[];FI=[];material=[];starts=[];ends=[];fields={k:[] for k in ('bark_start','bark_span','bark_root')};changed=[]
 # Existing soil and rooted grass full physical source vertical upper bound
 zmax=max(d['actual_soil_xyz'][:,2].max(),d['actual_original_habitat_blade_xyz'][...,2].max());minz=999.
 for r in o['actualRows']:
  j=np.searchsorted(ids,r['actualOldTerminalVertexIDs']);need(np.array_equal(X[j],d['wood_xyz'][j]) and np.array_equal(ids[j],r['actualOldTerminalVertexIDs']),'prior actual root and other branch geometry exactly intact')
  Y[j]=r['actualCorrectedOldTerminalXYZ'];changed.extend(j.tolist());V.extend(r['actualNewVerticesXYZ']);I.extend(r['actualNewVertexIDs']);minz=min(minz,np.min(np.asarray(r['actualNewVerticesXYZ'])[:,2]),Y[j,2].min())
  k=int(np.searchsorted(ff,r['actualRemovedOldCapPolygonID']));need(ff[k]==r['actualRemovedOldCapPolygonID'] and np.array_equal([d['wood_material'][k],d['wood_original_face_start'][k],d['wood_original_face_end'][k]],r['actualSameCapMaterialAndClocks']),'actual old cap material clock')
  face0=r['actualNewCapPolygonVertices'];faces[k]=np.asarray(face0[0],dtype='<i8');n=len(face0)-1;NF.extend(face0[1:]);FI.extend(r['actualNewCapFaceIDs'][1:]);material.extend([d['wood_material'][k]]*n);starts.extend([d['wood_original_face_start'][k]]*n);ends.extend([d['wood_original_face_end'][k]]*n)
  for key in fields:fields[key].extend(r['actualNewMaterialFields'][key])
 need(minz>zmax and not np.intersect1d(changed,d['actual_root_changed_vertex_rows']).size,'actual high branch tip geometry clear all rooted grass/soil and original root refinement')
 keep=np.ones(len(X),bool);keep[changed]=False;need(np.array_equal(X[keep],Y[keep]),'all other original root/crown rows exact');V=np.asarray(V,dtype='<f4');need(len(V)==65 and len(changed)==30 and F(V,'<f4')==o['actualNewPositionsSHA256'],'actual five original terminal geometries')
 faces.extend(np.asarray(f,dtype='<i8') for f in NF)
 new={'wood_xyz':np.concatenate((Y,V)),'wood_original_ids':np.r_[ids,I].astype('<i8'),'wood_face_ids':np.r_[ff,FI].astype('<i8'),'wood_offsets':np.r_[0,np.cumsum([len(x) for x in faces])].astype('<i8'),'wood_poly_vertices':np.concatenate(faces),'wood_material':np.r_[d['wood_material'],material].astype('<i4'),'wood_original_face_start':np.r_[d['wood_original_face_start'],starts].astype('<i8'),'wood_original_face_end':np.r_[d['wood_original_face_end'],ends].astype('<i8')}
 for k,v in fields.items():new[k]=np.r_[d[k],v].astype('<f4')
 need(np.array_equal(np.searchsorted(new['wood_original_ids'],new['wood_poly_vertices'])<len(new['wood_original_ids']),np.ones(len(new['wood_poly_vertices']),bool)) and len(new['wood_face_ids'])==len(faces),'complete actual material face topology')
 d.update({'actual_tip_compound_'+k:v for k,v in new.items()});need(prior=={k:F(d[k],d[k].dtype.str) for k in prior},'all original canopy materials and source arrays unchanged')
 np.savez_compressed(a.out.with_suffix('.npz'),**d)
 out={'kind':'Actual Copper f166 five qualified terminal wood tips integrated into coherent rooted source via exact stored local source overlay, all714 actual leaf actor AABBs disjoint from tip envelope; original root/soil/habitat/clocks and source preserved. Prior timeout held. Current static native/full age held.','actualPreviousCompoundSHA256':H(a.compound),'actualStoredTipOverlaySHA256':H(a.overlay),'actual714LeafContactPreflightSHA256':H(a.leafcheck),'actualOriginalAllArraysSHA256':prior,'actualDerivedTipWoodArraySHA256':{k:F(v,v.dtype.str) for k,v in new.items()},'actual5ExistingTipRows':len(o['actualRows']),'actualOldTerminalPointCount':len(changed),'actualNewVertexCount':len(V),'actualNewCapFaceCount':len(NF)+5,'actualSourceTotalWoodVertexCount':len(new['wood_xyz']),'actualSourceTotalWoodFaceCount':len(faces),'actualMinimumTipHeightM':float(minz),'actualMaximumRootGrassSoilHeightM':float(zmax),'actualNewBundleSHA256':H(a.out.with_suffix('.npz')),'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),out['actualNewBundleSHA256'],len(V),len(NF)+5,len(faces))
if __name__=='__main__':main()
