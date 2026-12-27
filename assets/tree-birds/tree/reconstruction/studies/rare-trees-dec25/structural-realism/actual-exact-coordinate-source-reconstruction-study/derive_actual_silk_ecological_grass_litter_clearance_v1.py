"""Resolve sixteen conservative prospective litter contacts by actual local
rooted ribbon growth direction, without relocating any root base, changing
blade topology/height/clock, or touching 1,881 proven unaffected blades.
Conservative all-age terrain/mineral/root and continuous twig envelopes.
"""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.ndimage import binary_dilation
from verify_actual_silk_detached_twigs_ecological_grass_envelope_v1 import fans
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(out):
 assert not out.exists();out.mkdir()
 e=D/'actual-silk-detached-twigs-ecological-grass-envelope-v1.json';assert sha(e)=='4b0af76efcd9cb9686ce8abb4179a09f76ce3168bf64760878d4e82a1869f051';E=json.loads(e.read_bytes());ids=E['actual_potential_blade_indices'];assert len(ids)==16
 pp=D/'actual-silk-low-branch-shedding-source-v3/actual-silk-low-branch-shedding-source-receipt-v3.json';gp=D/'actual-silk-ecological-groundcover-source-v1/actual-silk-ecological-groundcover-source-receipt-v1.json';assert sha(pp)==E['actual_wood_plan_sha256']and sha(gp)==E['actual_grass_plan_sha256'];P=json.loads(pp.read_bytes());G=json.loads(gp.read_bytes());pn=pp.parent/'actual-silk-low-branch-shedding-source-v3.npz';gn=gp.parent/'actual-silk-ecological-groundcover-source-v1.npz';assert sha(pn)==P['actual_candidate_numeric_sha256']and sha(gn)==G['actual_source_numeric_archive_sha256']
 ep=D/'actual-silk-root-ecology-exclusion-source-v1/actual-silk-root-ecology-exclusion-receipt-v1.json';assert sha(ep)==G['actual_root_exclusion_sha256'];epj=json.loads(ep.read_bytes());en=ep.parent/'actual-silk-root-ecology-exclusion-v1.npz';assert sha(en)==epj['actual_source_exclusion_numeric_sha256'];u=np.load(en);excluded=u['root_exclusion'];gmin=u['terrain_min'];gmax=u['terrain_max'];origin=epj['actual_grid_origin_m'];step=epj['actual_grid_cell_m'];N=epj['actual_grid_shape'][0]
 op=D/'actual-silk-ground-ecology-native-pure-v3/actual-silk-ground-ecology-source-receipt-v3.json';assert sha(op)==G['actual_old_ground_ecology_sha256'];O=json.loads(op.read_bytes());on=op.parent/'actual-silk-ground-ecology-numeric-v3.npz';assert sha(on)==O['actual_numeric_archive_sha256']
 def idx(x):return np.floor((x-origin)/step).astype('i4')
 peb=np.zeros((N,N),bool)
 with np.load(on)as q:
  a=next(x for x in O['rows']if x['actor']=='Native uneven grass and shallow pebbles');k=a['archive_tag'];v=q[k+'_positions'];c=q[k+'_corners'];o=q[k+'_offsets'];mi=q[k+'_material_index']
  for j in np.flatnonzero(mi==1):
   x=v[c[o[j]:o[j+1]],:2];a0,b0=idx(x.min(0));a1,b1=idx(x.max(0));
   if a1<0 or b1<0 or a0>=N or b0>=N:continue
   peb[max(0,a0):min(N-1,a1)+1,max(0,b0):min(N-1,b1)+1]=True
 peb=binary_dilation(peb,iterations=1)
 z=np.load(pn);ml=[];mh=[]
 for i in range(2):
  t=f'branch_{i:02d}';c=z[t+'_center'].astype('f8');q=z[t+'_quaternion_xyzw'].astype('f8');q/=np.linalg.norm(q,axis=1)[:,None];p=z[t+'_location'].astype('f8');d=z[t+'_dates'];assert np.all(np.diff(d)==.5);th=2*np.arccos(np.clip(np.abs(np.sum(q[:-1]*q[1:],axis=1)),0,1));r=Rotation.from_quat(q).as_matrix()
  for name in ('_primary_cut_world_vertices','_secondary_world_vertices'):
   a=z[t+name].astype('f8');t0=fans(*a.shape[:2]);a=a.reshape(-1,3)-c;rad=np.linalg.norm(a[t0],axis=2).max(axis=1);w=np.einsum('fij,vj->fvi',r,a)+p[:,None]
   for j in range(len(d)-1):
    margin=2*rad*np.sin(th[j]/2)+.000020;ww=w[j:j+2,t0];ml.append(ww.min(axis=(0,2))-margin[:,None]);mh.append(ww.max(axis=(0,2))+margin[:,None])
 ml=np.concatenate(ml);mh=np.concatenate(mh)
 g=np.load(gn);V=np.stack([g[k]for k in ('basis','growth','pressure')]).astype('f8');orig=V.copy();F=g['faces'];f=F[:10];assert (f<18).all();rows=[];held=[]
 def inspect(a):
  a=a.astype('f4').astype('f8');x=np.stack((a[0],a[1],a[2],a[1]+a[2]-a[0]));p=x[:,f];l=p.min(axis=(0,2));h=p.max(axis=(0,2));
  possible=((ml<=h.max(axis=0))&(mh>=l.min(axis=0))).all(axis=1);hit=((ml[possible,None]<=h[None])&(mh[possible,None]>=l[None])).all(axis=2).any()
  if hit:return None
  mn=1e9;mx=-1e9;area=1e9
  for lo,hi in zip(l,h):
   i,j=idx(lo[:2]);ii,jj=idx(hi[:2]);
   if i<0 or j<0 or ii>=N or jj>=N:return None
   if (excluded[i:ii+1,j:jj+1]|peb[i:ii+1,j:jj+1]).any():return None
   lo0=float(lo[2]-gmin[i:ii+1,j:jj+1].max());hi0=float(hi[2]-gmax[i:ii+1,j:jj+1].min());mn=min(mn,lo0);mx=max(mx,hi0)
   if lo0<-.0015 or hi0>.145:return None
  for xx in x:
   aa=xx[f[:,0]];b=xx[f[:,1]];c=xx[f[:,2]];d=xx[f[:,3]];area=min(area,float((np.linalg.norm(np.cross(b-aa,c-aa),axis=1)+np.linalg.norm(np.cross(c-aa,d-aa),axis=1)).min()*.5))
  if area<=1e-12:return None
  return [mn,mx,area]
 for i in ids:
  start=18*i;a=orig[:,start:start+18];center=np.asarray(G['blades'][i]['actual_base_xy']);best=None
  # Gradual bending of each rooted ribbon, base triplet remains byte-exact.
  # Explore small natural changes first. Height and root attachment exact.
  for deg in [0]+[s*d for d in range(5,181,5)for s in (1,-1)]:
   for lean in (1.,1.22,1.45,.82,.64):
    t=np.repeat(np.linspace(0.,1.,6)**.75,3);th=np.radians(deg)*t;ct=np.cos(th);st=np.sin(th);xx=a.copy();p=a[:,:,:2]-center;xy=np.stack((ct*p[:,:,0]-st*p[:,:,1],st*p[:,:,0]+ct*p[:,:,1]),axis=2);xy*=1+(lean-1)*t[None,:,None];xx[:,:,:2]=xy+center;xx[:,:3]=a[:,:3];w=inspect(xx)
    if w is not None:best=(xx,deg,lean,w);break
   if best is not None:break
  if best is None:held.append(i);continue
  xx,deg,lean,w=best;V[:,start:start+18]=xx;rows.append(dict(blade=i,actual_base_triplet_exact=True,actual_all_source_vertex_heights_exact=True,actual_local_bend_angle_deg=deg,actual_local_lean_factor=lean,actual_max_xy_shift_m=float(np.max(np.linalg.norm(xx[:,:,:2]-a[:,:,:2],axis=2))),actual_terrain_min_m=w[0],actual_terrain_max_m=w[1],actual_min_quad_area_m2=w[2]))
 print('resolved',len(rows),'held',held,flush=True);unchanged=np.ones(V.shape[1],bool)
 for i in ids:unchanged[i*18:i*18+18]=False
 base=g['base_vertex_indices'];assert np.array_equal(V[:,base],orig[:,base])and np.array_equal(V[:,:,2],orig[:,:,2])and np.array_equal(V[:,unchanged],orig[:,unchanged]);assert np.array_equal(V[0,:,:2],V[2,:,:2])
 n=out/'actual-silk-ecological-grass-litter-clearance-v1.npz';np.savez_compressed(n,basis=V[0].astype('f4'),growth=V[1].astype('f4'),pressure=V[2].astype('f4'),faces=F,foliar_attribute=g['foliar_attribute'],base_vertex_indices=base)
 p=out/'actual-silk-ecological-grass-litter-clearance-receipt-v1.json';p.write_text(json.dumps(dict(scope='Actual pure source prospective woody litter-safe organic blade directions, complete rooted bases/heights/other blades unchanged, conservative continuous twig and all-age source terrain/root/mineral envelope per changed quad. Native held.',actual_original_envelope_sha256=sha(e),actual_original_grass_sha256=sha(gp),actual_new_numeric_sha256=sha(n),actual_local_reoriented_blades=len(rows),actual_unchanged_proven_disjoint_blades=1881,actual_all_root_triplets_and_vertex_heights_exact=True,actual_complete_contact_source_pass=not held,actual_held_blades=held,actual_rows=rows),indent=2)+'\n');print(sha(p),flush=True)
 if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
