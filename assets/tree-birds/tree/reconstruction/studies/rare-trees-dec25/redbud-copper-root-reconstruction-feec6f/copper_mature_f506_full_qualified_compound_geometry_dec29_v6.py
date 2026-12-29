"""Root-owned full mature numerical source composition. Original source
all active faces and attached organ identities remain unchanged outside
the exact qualified local repair. Apply only the f506 local compound's
retired original face IDs and append actual source-derived triangles.
Check full ORIGINAL remaining wood, not just local atlas, with the
same strict predicate and conservative spatial tree. No native.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2 import sweep
LOCAL='2a9b3e239ffe04d8818e5567d6d6b031738a1e00775f8011762e097c1e01c932'
PROOF='2a9b3e239ffe04d8818e5567d6d6b031738a1e00775f8011762e097c1e01c932'
EXTRACT='0a0a0c42e0da7edd76566169eac9e89be1ba9ffbe134053f9e300669a6416c52'
CHILD='63e25c14f0835853ace9b90cfcb572d5776be8ff832d9e39fb41cdde803b92e1'
def main():
 p=argparse.ArgumentParser()
 for k in ('raw_dir','topology','proof','out'):p.add_argument(k,type=Path)
 p.add_argument('--permit',required=True);a=p.parse_args();bout=a.out.with_suffix('.npz')
 need(a.permit=='ROOT_COORDINATED_COPPER_MATURE_F506_FULL_STEM_UPSTREAM_TRIPLE_DISTAL_COMPOUND_SOURCE_ONLY' and not a.out.exists() and not bout.exists() and H(a.topology)==LOCAL and H(a.proof)==PROOF,'exact local source and distinct full source composition')
 gr=a.raw_dir/'guard.json';rc=a.raw_dir/'receipt.json';bb=a.raw_dir/'receipt.npz';g=json.loads(gr.read_text());q=json.loads(rc.read_text())
 need(g['result']=='success' and g['actualSourceReceiptSHA256']==H(rc) and g['actualSourceBundleSHA256']==H(bb) and g['sourceExtractorSHA256']==EXTRACT and g['offlineChildSHA256']==CHILD and q['frame']==506 and q['actualQualifiedLocalCompoundProofSHA256']=='0f900875e505a874a201fd54be6c7d6c8a1e75d4efcae25e6b944db599a1eb7d' and q['bundleSHA256']==H(bb),'actual full original mature source guarded custody')
 local=json.loads(a.topology.read_text());pr=json.loads(a.proof.read_text());proof=next(x for x in pr['actualRows'] if x['frame']==506 and x['fan']==0);r=next(x for x in local['actualRows'] if x['frame']==506 and x['fan']==0)
 need(not proof['held'] and not proof['actualStrictSelfPairs'] and not proof['actualStrictExternalPairs'] and not r['actualBadOrientedEdges'] and not r['actualUnpairedSeamEdges'],'actual locally qualified mature repair')
 need(all(not x['held'] and not x['actualStrictSelfPairs'] and not x['actualStrictExternalPairs'] for x in pr['actualRows'] if x['frame']==506),'both actual mature local triangulations qualified')
 with np.load(bb,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_row_ids'];P=d['source_xyz'];fi=d['source_active_face_ids'];off=d['source_polygon_offsets'];flat=d['source_original_polygon_vertices'];need(F(P,'<f4')==q['originalSourceXYZSHA256'] and F(ids,'<i8')==q['originalRowIDsSHA256'],'exact full original mature source fields')
 # Original mature root/branch source guard: old first segment of
 # stem arm00 retired in derivative only. The original level1 ring
 # material station parameter is exactly linspace(0,1,29) and mature
 # reach ==1, so all actual attached actors require station>1/28.
 D=Path(__file__).resolve().parent;src=D.parent/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src/cambial_wood.py';need(H(src)=='dbfef2c55b099894153bebb5cfe76841e896520ecd16c6bb5749ec11d3970a2d' and "return np.linspace(0,1,29 if x['level']==1" in src.read_text(),'exact original arm00 level1 material ring source')
 arm=[v for v in q['actualAttachedOrganRows'] if v['originalRow']['owner']=='arm/00'];need(all(v['actualOwnerReach']==1. and v['originalRow']['seat']>1/28 for v in arm),'physical original mature actor support not on retired first interval; actual hold if any')
 daughter=[v for v in q['originalBranchesAndMaterialApertureRows'] if v['owner'].startswith('arm/00/') and v['owner'].count('/')==2];need(len(daughter)==8 and all(min((np.asarray(v['originalBoundaryIDs'])-10848)//22)>=5 for v in daughter),'actual original all eight direct daughter boundary material stations retained')
 W=np.asarray(r['actualLocalXYZFloat32'],dtype='<f4');T=np.asarray(r['actualLocalTriangles'],dtype='<i4');tok=r['actualLocalVertexTokens'];L=r['actualLocalOriginalSourceLabels'];need(F(W,'<f4')==r['actualLocalXYZFloat32SHA256'] and F(T,'<i4')==r['actualLocalTrianglesSHA256'] and proof==r,'actual exact source patch qualified')
 original=[];app=[];map0=[]
 for i,k in enumerate(tok):
  if k.startswith('v:') and int(k[2:])>=0:
   n=int(k[2:]);j=int(np.searchsorted(ids,n));need(j<len(ids) and ids[j]==n and np.array_equal(P[j],W[i]),'literal original source vertex parity')
   map0.append(j);original.append(i)
  else:
   map0.append(len(P)+len(app));app.append(i)
 X=np.r_[P,W[app]];mapped=np.asarray(map0,dtype='<i8')[T];ret=set(r['actualRetiredOriginalFaceIDs']);need(ret.issubset(set(fi.tolist())),'all original exact local retired face IDs are active in full source')
 remain=[];fids=[];E=[];EL=[];EV=[]
 for i,face in enumerate(fi):
  if int(face) in ret:continue
  v=flat[off[i]:off[i+1]];ix=np.searchsorted(ids,v);need(np.array_equal(ids[ix],v),'exact full original polygon vertices')
  remain.append(ix.tolist());fids.append(int(face))
  for j in range(1,len(v)-1):
   t=[ix[0],ix[j],ix[j+1]];E.append(P[t]);EV.append([v[0],v[j],v[j+1]]);EL.append([int(face),j-1])
 E=np.asarray(E,dtype=float);EV=np.asarray(EV,dtype='<i8');A=W[T].astype(float);VI=np.asarray([int(k[2:]) if k.startswith('v:') and int(k[2:])>=0 else -1 for k in tok])[T]
 sat=Path(__file__).resolve().parent.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','exact original strict source predicate');exact=onlyfn(sat,'exact_sat')
 i,j,broad=sweep(A,E,VI,EV);hit=exact(A[i],E[j]);ext=[[int(u),EL[v],L[u],EV[v].tolist()] for u,v in zip(i[hit],j[hit])]
 # Full original retained faces and appended local source triangles.
 # No original material attribute is fabricated: source-face identity
 # and exact local geometry remain separately addressable for next
 # material sampling/native authoring only if full source strict passes.
 poly=remain+mapped.tolist();offset=np.r_[0,np.cumsum([len(x) for x in poly])].astype('<i8');fv=np.concatenate([np.asarray(x,dtype='<i8') for x in poly]);vals={'wood_xyz':X,'wood_offsets':offset,'wood_polygon_indices':fv,'retained_original_face_ids':np.asarray(fids,dtype='<i8'),'retired_original_face_ids':np.asarray(sorted(ret),dtype='<i8'),'original_row_ids':ids,'appended_source_patch_token':np.asarray([tok[i] for i in app],dtype='<U64'),'appended_local_triangle_source_labels':np.asarray([json.dumps(x,separators=(',',':')) for x in L],dtype='<U128'),'actor_seat_xyz':d['actor_seat_xyz']}
 need(np.array_equal(X[:len(P)],P),'all full original wood vertex positions retained')
 np.savez_compressed(bout,**vals)
 report={'kind':'Actual full mature original wood with exact qualified local compound geometry, strict against every remaining original full source face; full foliage and native/material transfer separate.','actualOriginalRawReceiptSHA256':H(rc),'actualOriginalRawBundleSHA256':H(bb),'actualRawGuardSHA256':H(gr),'actualLocalTopologySHA256':LOCAL,'actualLocalStrictProofSHA256':PROOF,'actualFullOriginalWoodRows':len(P),'actualFullOriginalFaceCount':len(fi),'actualRetiredOriginalFaceCount':len(ret),'actualNewPatchTriangleCount':len(T),'actualAppendedVertexCount':len(app),'actualFullNewSourceFaceCount':len(poly),'actualFullRemainingOriginalTriangulatedFaces':len(E),'actualBroadCandidatePairs':broad,'actualStrictNonincidentCandidatePairs':len(i),'actualStrictExternalPairs':ext,'held':bool(ext),'actualFullAttachedOrganRecordsUnchanged':q['actualAttachedOrganRows'],'actualStemArm00MatureActorSupportRows':arm,'actualStemArm00OriginalDaughterSupportRows':daughter,'actualMatureFirstIntervalOnlyRetired':True,'actualMaterialTransferPending':True,'actualFullOriginalRemainingWoodSelfContactPending':True,'actualFullAlternateFanExternalPending':True,'actualWholeFoliageAndReproductiveCollisionPending':True,'nativeStarted':False,'actualArraySHA256':{k:F(v,v.dtype.str) for k,v in vals.items()},'actualBundleSHA256':H(bout),'actualBundleBytes':bout.stat().st_size}
 a.out.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(H(a.out),H(bout),len(ext),len(poly),flush=True)
if __name__=='__main__':main()
