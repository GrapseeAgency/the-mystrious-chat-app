"""Conservative continuous twig vs actual original grass and mineral quad/
polygon envelopes. Prior source soil proof did not cover decorative grass
and shallow pebbles; no combined acceptance if any unresolved."""
from pathlib import Path
import json,hashlib,sys
import numpy as np
from scipy.spatial.transform import Rotation
from verify_actual_silk_detached_twigs_ecological_grass_envelope_v1 import fans
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(out):
 assert not out.exists()
 pp=D/'actual-silk-low-branch-shedding-source-v3/actual-silk-low-branch-shedding-source-receipt-v3.json';op=D/'actual-silk-ground-ecology-native-pure-v3/actual-silk-ground-ecology-source-receipt-v3.json';assert sha(pp)=='19dd5c15321b8cbcb7d078e767664902fdcd5594e177d8c9e145aadd4921469f'and sha(op)=='3dec1a25965445a7ed62f2def8a44ae1fe234d407c72488327d9f56e3b8873ef';P=json.loads(pp.read_bytes());O=json.loads(op.read_bytes());pn=pp.parent/'actual-silk-low-branch-shedding-source-v3.npz';on=op.parent/'actual-silk-ground-ecology-numeric-v3.npz';assert sha(pn)==P['actual_candidate_numeric_sha256']and sha(on)==O['actual_numeric_archive_sha256']
 with np.load(on)as z:
  a=next(x for x in O['rows']if x['actor']=='Native uneven grass and shallow pebbles');k=a['archive_tag'];w=z[k+'_positions'];x=np.stack([z[r['archive']]for r in a['actual_shape_keys']]);assert np.array_equal(x[0],w);c=z[k+'_corners'];off=z[k+'_offsets'];mi=z[k+'_material_index'];f=[c[off[j]:off[j+1]]for j in range(len(mi))];clock=z[a['actual_shape_action_curves'][0]['array']];print('old shape source clock',clock,flush=True)
  # Source original curve after mature transition is exactly constant zero,
  # so both detached periods use the actual mature basis. We conservatively
  # retain both shape key extremes regardless of old clock for first screen.
  lo=np.asarray([x[:,i].min(axis=(0,1))for i in f]);hi=np.asarray([x[:,i].max(axis=(0,1))for i in f]);assert len(mi)==1235
 z=np.load(pn);rows=[];potential=set();count=0
 for i in range(2):
  t=f'branch_{i:02d}';c=z[t+'_center'].astype('f8');q=z[t+'_quaternion_xyzw'].astype('f8');q/=np.linalg.norm(q,axis=1)[:,None];p=z[t+'_location'].astype('f8');d=z[t+'_dates'];assert np.all(np.diff(d)==.5);th=2*np.arccos(np.clip(np.abs(np.sum(q[:-1]*q[1:],axis=1)),0,1));r=Rotation.from_quat(q).as_matrix();hits=set()
  for kind in ('_primary_cut_world_vertices','_secondary_world_vertices'):
   a=z[t+kind].astype('f8');tri=fans(*a.shape[:2]);a=a.reshape(-1,3)-c;rad=np.linalg.norm(a[tri],axis=2).max(axis=1);w=np.einsum('fij,vj->fvi',r,a)+p[:,None]
   for j in range(len(d)-1):
    margin=2*rad*np.sin(th[j]/2)+.000020;ww=w[j:j+2,tri];tl=ww.min(axis=(0,2))-margin[:,None];th0=ww.max(axis=(0,2))+margin[:,None];ids=np.flatnonzero(((lo<=th0.max(axis=0))&(hi>=tl.min(axis=0))).all(axis=1));count+=len(ids)*len(tri)
    if len(ids):
     h=((lo[ids,None,:]<=th0[None,:,:])&(hi[ids,None,:]>=tl[None,:,:])).all(axis=2).any(axis=1);hits.update(int(k)for k in ids[h])
  potential.update(hits);rows.append(dict(axis=P['rows'][i]['axis'],actual_potential_original_grass_faces=sorted(k for k in hits if mi[k]==0),actual_potential_original_mineral_faces=sorted(k for k in hits if mi[k]==1)))
 R=dict(scope='Continuous actual detached twig both triangle fans and exact old ground donor all shape-corner polygon envelope. Potential not exact intersection; no combined acceptance unless resolved.',actual_original_ground_source_sha256=sha(op),actual_twig_source_sha256=sha(pp),actual_old_original_shape_clock=clock.tolist(),actual_complete_old_ground_faces=len(mi),actual_envelope_comparisons=count,actual_potential_old_grass_faces=sum(mi[k]==0 for k in potential),actual_potential_old_mineral_faces=sum(mi[k]==1 for k in potential),actual_proven_disjoint_original_ground_faces=len(mi)-len(potential),actual_rows=rows,actual_full_old_ground_donor_separation_pass=not potential)
 out.write_text(json.dumps(R,indent=2,default=int)+'\n');print(json.dumps(R,default=int),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
