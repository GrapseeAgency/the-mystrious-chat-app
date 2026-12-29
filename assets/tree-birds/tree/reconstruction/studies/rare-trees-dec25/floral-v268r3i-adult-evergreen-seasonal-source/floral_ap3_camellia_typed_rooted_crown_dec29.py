"""Compose independently readback-qualified exact typed f188 sources,
without invoking any nested constructors or previous timed-out path."""
import numpy as np
from floral_ap3_camellia_typed_lossless_source_pack_dec29 import load,raw64
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
GROUPS=('rooted14','parent100','parent163','parent193')
def source():
 data={g:load(g)for g in GROUPS}
 for g,(x,r)in data.items():assert fhash(x['patch'])==r['patch_faces_sha256']
 root,r=data['rooted14'];base=data['parent100'][0]['base_world'];H=data['parent100'][0]['base_faces'];n=len(base);oldF=root['faces'];oldset=set(oldF);W=root['world'].copy();F=list(oldF);groups={'rooted14':dict(patch=list(root['patch']),removed=[x for x in H if x not in oldset],actors=root['actors'])};allremoved=set(groups['rooted14']['removed']);names=set(root['actors'])
 for g in GROUPS[1:]:
  x,r=data[g];assert np.array_equal(base,x['base_world'])and fhash(H)==fhash(x['base_faces'])and np.array_equal(x['world'][:n],base);rm=[H[i]for i in sorted(x['removed'])];rms=set(rm);assert not allremoved&rms,('actual material overlap',g,len(allremoved&rms));assert rms<=set(F);assert all(np.array_equal(W[list(f)],base[list(f)])for f in rm);used={i for f in x['patch']for i in f if i<n};assert all(np.array_equal(W[i],base[i])for i in used)
  assert not names&set(x['actors']);names|=set(x['actors']);allremoved|=rms
  shift=len(W)-n;Y=np.concatenate((W,x['world'][n:]));G=[tuple(i if i<n else i+shift for i in f)for f in x['patch']];K=[f for f in F if f not in rms]+G;assert np.array_equal(Y[:len(W)],W)and all(set(z['patch'])<=set(K)for z in groups.values())
  groups[g]=dict(patch=G,removed=rm,actors=x['actors']);W,F=Y,K
 assert len(names)==114 and all(set(v['patch'])<=set(F)for v in groups.values())
 meta=dict(actual_group_source_receipts={g:dict(pack_sha256=r['pack_sha256'],coordinate_float64_sha256=r['coordinate_float64_sha256'],world_sha256=r['world_sha256'],faces_sha256=r['faces_sha256'],original_actor_count=len(x['actors']))for g,(x,r)in data.items()},actual_original_common_core_float64_sha256=raw64(base),actual_material_face_removals={g:len(x['removed'])for g,x in groups.items()},actual_actor_count=len(names),actual_candidate_world_float64_sha256=raw64(W))
 return W,F,groups,meta,base
