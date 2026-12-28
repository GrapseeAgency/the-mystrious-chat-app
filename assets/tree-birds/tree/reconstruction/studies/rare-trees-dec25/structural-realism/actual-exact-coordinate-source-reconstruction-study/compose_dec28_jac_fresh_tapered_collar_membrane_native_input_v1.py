"""Compose qualified fresh thinner buried collar and curved cotyledon
source into same-camera native input; preserve prior geometry/custody
exactly where unaffected, no native invocation or visual acceptance."""
import json,sys
from pathlib import Path
import numpy as np
from compose_dec28_jac_f15_fresh_native_specimen_input_v2 import D,need,sha,hd,faces,faces2tris,terrain,proj,smooth,K,pairs
def main(out):
 B=D/'dec28-jac-fresh-cotyledon-native-source-input-v1'
 M=D/'dec28-jac-fresh-cotyledon-membrane-microrelief-source-v1'
 b=need(B/'fresh-jac-cotyledon-native-source-input.npz','30b4f3a58446601c9157ec7563a132562b15b6b1699be3b2ebd540d945b46aad')
 br=need(B/'fresh-jac-cotyledon-native-source-input-receipt.json','289e1a45df69b8e07e65a57d38c9a4339ba35b6b79558465f64b9c94cd08a462')
 m=need(M/'fresh-jac-cotyledon-membrane-microrelief-source.npz','de368c7b2e999abdde3104b20d087cbc4a73876f34d0f657d78ea17dfa3fbafd')
 mr=need(M/'fresh-jac-cotyledon-membrane-microrelief-source-receipt.json','527af047d5a16bc24fd6140cda7db8aa2137bc82acc12901906c6060822f4a5e')
 J=json.loads(br.read_bytes());R=json.loads(mr.read_bytes());assert R['actual_new_source_pass']and not R['actual_held']
 Z=dict(np.load(b,allow_pickle=False));N=dict(np.load(m,allow_pickle=False))
 for k,v in Z.items():assert hd(v)==J['source_array_members'][k]['sha256']
 for k,v in N.items():assert hd(v)==R['actual_source_array_hashes'][k]
 change={'fresh_rooted_stem_world','fresh_rooted_stem_triangles','fresh_organ_2_world','fresh_organ_3_world'}
 for k,v in N.items():
  if k in Z and k not in change:assert np.array_equal(v,Z[k]),k
 Z.update(N)
 ground=Z['ground_f15_world'].astype('f8');gt=[faces2tris(faces(Z['original_ground_corners'],Z['original_ground_offsets']),i)for i in(0,1)]
 root=Z['fresh_rooted_stem_world'].astype('f8');rt=root[Z['fresh_rooted_stem_triangles']];above=root[:,2]-np.maximum(*[terrain(root[:,:2],ground,t)for t in gt])
 ref=J['source_young_cortex_reference_min_actual_material_exit_m'];Z['fresh_young_cortex_mask']=smooth(above/(2*ref)).astype('f4')
 Q={};exec(compile(K.read_bytes(),K.name,'exec'),Q);cp=[]
 for t in gt:
  tri=ground[t];_,hit=pairs(rt,tri,Q)
  for ai,bi in hit:cp.extend(Q['contact_points'](rt[ai],tri[bi]).tolist())
 cp=np.asarray(cp);assert len(cp)>0
 leaves=[Z[f'fresh_organ_{i}_world'].astype('f8')for i in range(4)];plant=np.concatenate((root[above>0],cp,*leaves))
 C=J['source_diagnostic_camera'];uv=proj(plant,np.asarray(C['camera_matrix_world']),C['orthographic_scale_m']);assert np.all(uv.min(0)>0)and np.all(uv.max(0)<[384,682])
 shapes=[rt]+[V[Z[f'fresh_organ_{i}_triangles']]for i,V in enumerate(leaves)];V=Z['soil_aggregate_source_world'];F=Z['soil_aggregate_triangles'];off=Z['soil_aggregate_vertex_offsets'];nn=cc=0
 for v in Z['six_actual_roots_world']:
  for f in(0,1):shapes.append(v.astype('f8')[Q['indices'](3,11,f)])
 bounds=[(T.min((0,1)),T.max((0,1)))for T in shapes]
 for a,bx in zip(off[:-1],off[1:]):
  x=V[a:bx];T=F[np.all((F>=a)&(F<bx),axis=1)];lo=x.min(0);hi=x.max(0);assert len(T)>0
  for s,(sl,sh)in zip(shapes,bounds):
   if np.all(lo<=sh)&np.all(hi>=sl):
    nn+=1;n,k=pairs(V.astype('f8')[T],s,Q);cc+=n;assert not len(k)
 assert not out.exists();out.mkdir();ar=out/'fresh-jac-tapered-collar-membrane-native-source-input.npz';np.savez_compressed(ar,**Z)
 J.update(scope='Fresh Jac Fig4G source-only same-camera composition: actual narrowed below-grade collar, curved membranous cotyledons, prior 180 physical soil aggregates and old actor custody. No historical chronology/nativity or optical acceptance.',source_hashes={**J['source_hashes'],**R['source_hashes'],**{str(p.relative_to(D)):sha(p)for p in(b,br,m,mr)}},actual_fresh_source_stage_archive_sha256=sha(m),actual_fresh_plant_habitat_AABB_candidate_count=nn,actual_fresh_plant_habitat_contact_narrow_pair_count=cc,actual_fresh_plant_habitat_contacts=0,actual_source_ground_contact_witnesses=len(cp),actual_source_plant_height_with_true_ground_intersection_m=float(np.ptp(plant[:,2])),actual_fresh_source_full_plant_pixel_bounds=[uv.min(0).tolist(),uv.max(0).tolist()],source_array_sha256=sha(ar),source_array_bytes=ar.stat().st_size,source_array_members={k:dict(shape=list(x.shape),sha256=hd(x))for k,x in Z.items()})
 rec=out/'fresh-jac-tapered-collar-membrane-native-source-input-receipt.json';rec.write_text(json.dumps(J,indent=2)+'\n');print(sha(rec),sha(ar),nn,cc,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
