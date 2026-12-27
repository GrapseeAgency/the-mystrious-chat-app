"""Continuous conservative source separation between both actual falling woody
pairs and complete new living groundcover quad surfaces, all additive shape
corners, exact source rigid motion endpoints. Not native or contact resolution.
"""
from pathlib import Path
import json,hashlib,sys
import numpy as np
from scipy.spatial.transform import Rotation
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def fans(n,k):
 f=[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i)for j in range(n-1)for i in range(k)];f.extend([tuple(range(k-1,-1,-1)),tuple((n-1)*k+i for i in range(k))]);return np.asarray([(a[0],a[j],a[j+1])for a in f for j in range(1,len(a)-1)] + [(a[1],a[j],a[(j+1)%len(a)])for a in f for j in range(2,len(a))],dtype='i4')
def main(out):
 assert not out.exists()
 pp=D/'actual-silk-low-branch-shedding-source-v3/actual-silk-low-branch-shedding-source-receipt-v3.json';gp=D/'actual-silk-ecological-groundcover-source-v1/actual-silk-ecological-groundcover-source-receipt-v1.json';fp=D/'actual-silk-ecological-groundcover-full-face-source-v1.json';assert sha(pp)=='19dd5c15321b8cbcb7d078e767664902fdcd5594e177d8c9e145aadd4921469f'and sha(gp)=='adc9be9918318f44d911e8f20126a023abcb7236667bd5808079b4b9cce86f79'and sha(fp)=='b2d3f33de56dc22849fbecd814b984665e0d23ce91d2368112022ecfd847431c'
 P=json.loads(pp.read_bytes());G0=json.loads(gp.read_bytes());assert json.loads(fp.read_bytes())['actual_full_source_face_swept_root_mineral_slab_pass'];pn=pp.parent/'actual-silk-low-branch-shedding-source-v3.npz';gn=gp.parent/'actual-silk-ecological-groundcover-source-v1.npz';assert sha(pn)==P['actual_candidate_numeric_sha256']and sha(gn)==G0['actual_source_numeric_archive_sha256']
 g=np.load(gn,allow_pickle=False);v=g['basis'].astype('f8');y=g['growth'].astype('f8');q=g['pressure'].astype('f8');f=g['faces'];assert np.array_equal(f//18,np.repeat((np.arange(len(f))//10)[:,None],4,axis=1));x=np.stack((v,y,q,y+q-v));lo=x[:,f].min(axis=(0,2));hi=x[:,f].max(axis=(0,2));z=np.load(pn,allow_pickle=False);rows=[];union=set();comparison=0
 for i in range(2):
  t=f'branch_{i:02d}';c=z[t+'_center'].astype('f8');Q=z[t+'_quaternion_xyzw'].astype('f8');Q/=np.linalg.norm(Q,axis=1)[:,None];p=z[t+'_location'].astype('f8');d=z[t+'_dates'];assert np.all(np.diff(d)==.5)
  theta=2*np.arccos(np.clip(np.abs(np.sum(Q[:-1]*Q[1:],axis=1)),0,1));r=Rotation.from_quat(Q).as_matrix();potential=set();maxmargin=0.
  for kind in ('_primary_cut_world_vertices','_secondary_world_vertices'):
   a=z[t+kind].astype('f8');tri=fans(*a.shape[:2]);a=a.reshape(-1,3)-c;rad=np.linalg.norm(a[tri],axis=2).max(axis=1);w=np.einsum('fij,vj->fvi',r,a)+p[:,None]
   for j in range(len(d)-1):
    # Native uses normalized linear quaternion interpolation inside source
    # half-date intervals; all orientations lie on the same shortest arc.
    # Translation ranges between endpoints. Per triangle max angular chord
    # plus 20um float/native margin encloses every vertex; affine face interior
    # lies inside its vertex envelope. Last pose remains constant to day840.
    margin=2*rad*np.sin(theta[j]/2)+.000020;maxmargin=max(maxmargin,float(margin.max()));ww=w[j:j+2,tri];tl=ww.min(axis=(0,2))-margin[:,None];th=ww.max(axis=(0,2))+margin[:,None]
    ids=np.flatnonzero(((lo<=th.max(axis=0))&(hi>=tl.min(axis=0))).all(axis=1));comparison+=len(ids)*len(tri)
    if len(ids):
     h=((lo[ids,None,:]<=th[None,:,:])&(hi[ids,None,:]>=tl[None,:,:])).all(axis=2).any(axis=1);potential.update(int(k)for k in ids[h]);
  ids=sorted(potential);bi=sorted(set(k//10 for k in ids));union.update(bi);rows.append(dict(actual_primary_axis=P['rows'][i]['axis'],actual_secondary_axis=P['rows'][i]['secondary_axis'],actual_motion_key_count=len(d),actual_max_source_angular_chord_envelope_with_margin_m=maxmargin,actual_potential_quad_count=len(ids),actual_potential_blade_indices=bi))
 R=dict(scope='Actual complete triangle (both native quad fans) plus continuous rigid angular chord/translation envelope, all new grass entire quad shape-corner envelopes. Potential only, no claim of exact intersection or resolved contact. Unaffected blade disjoint continuously; actual previously proved root/terrain unaffected.',actual_wood_plan_sha256=sha(pp),actual_grass_plan_sha256=sha(gp),actual_grass_full_face_sha256=sha(fp),actual_triangle_face_envelope_pairs=comparison,actual_source_total_blades=G0['actual_new_individual_blades'],actual_source_total_quad_faces=len(f),actual_potential_blades=len(union),actual_potential_blade_indices=sorted(union),actual_proven_disjoint_blades=G0['actual_new_individual_blades']-len(union),actual_rows=rows,actual_all_combined_contacts_resolved=not union)
 out.write_text(json.dumps(R,indent=2)+'\n');print(json.dumps(R))
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
