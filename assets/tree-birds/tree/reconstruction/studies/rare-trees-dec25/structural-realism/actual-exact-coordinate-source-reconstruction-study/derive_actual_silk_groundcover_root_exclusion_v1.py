"""Actual integrated Silk root all-age geometry and true original soil
terrain. Conservative projected grid marks every root triangle whose
complete linear source key interval AABB could occupy above-soil blade
height. Per-cell local min terrain source bound from both actual face fans,
not arbitrary root radius. Burial proof excludes only guaranteed below
terrain triangles. Source future ecological grass must avoid all marked
cells at mature/young source XY envelope."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.ndimage import binary_dilation
from verify_actual_silk_integrated_root_crown_all_halfdate_seating_v1 import triangulate
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def main(out):
 assert not out.exists();out.mkdir()
 p=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-arrays-v5.npz';assert sha(p)=='9fe76871b10e261839c0bcd5a2178e01e88bed0674906506da89b7d8be37179a'
 z=np.load(p);V=z['vertices'];F=[z['faces_flat'][z['face_offsets'][i]:z['face_offsets'][i+1]].tolist()for i in range(len(z['face_offsets'])-1)];top=[triangulate(F,f)for f in(0,1)]
 gp=D.parent/'actual-welded-lateral-root-emergence-source-study/exact-original-ground-payload-attempt1/silk.json';assert sha(gp)=='20448fd302cd2aa0de44dceb1103298c34cbc2f42b66f2b8ee54135adeb516aa';G=json.loads(gp.read_bytes());B=np.asarray(G['actual_original_ground_shape_basis_xyz'],dtype='f4');Q=np.asarray(G['actual_original_ground_relative_pressure_xyz'],dtype='f4');c=np.asarray(G['actual_original_ground_corner_vertices'],dtype='i4');off=np.asarray(G['actual_original_ground_face_offsets'],dtype='i4');assert hd(B)==G['actual_original_ground_vertex_sha256']and hd(Q)==G['actual_old_ground_relative_shape_key_rows'][1]['positions_sha256']and hd(c)==G['actual_original_ground_corner_vertices_sha256']and hd(off)==G['actual_original_ground_face_offsets_sha256']
 GF=[c[off[j]:off[j+1]].tolist()for j in range(len(off)-1)];gt=np.concatenate([triangulate(GF,f)for f in(0,1)])
 # Grid cells [-1.35,1.35] at 5mm resolution, each cell conservatively
 # represented by the complete projected rectangle, not merely center.
 origin=-1.35;step=.005;N=540
 def idx(a):return np.floor((a-origin)/step).astype('i4')
 lo=B[gt,:2].min(1);hi=B[gt,:2].max(1);low=np.minimum(B[gt,2].min(1),Q[gt,2].min(1));high=np.maximum(B[gt,2].max(1),Q[gt,2].max(1));L=idx(lo);H=idx(hi)
 gmin=np.full((N,N),np.inf);gmax=np.full((N,N),-np.inf)
 for i in range(len(gt)):
  a,b=L[i];x,y=H[i]
  if x<0 or y<0 or a>=N or b>=N:continue
  a,b=max(a,0),max(b,0);x,y=min(x,N-1),min(y,N-1)
  gmin[a:x+1,b:y+1]=np.minimum(gmin[a:x+1,b:y+1],float(low[i]));gmax[a:x+1,b:y+1]=np.maximum(gmax[a:x+1,b:y+1],float(high[i]))
 assert np.isfinite(gmin).all() and np.isfinite(gmax).all()
 # Any blade base ≥ actual local terrain -1.5mm and blade top ≤ local
 # terrain +0.145m. For root triangles with possible overlap with this
 # slab, mark whole XY swept AABB; otherwise strictly disjoint in Z.
 mask=np.zeros((N,N),dtype=bool);total=buried=above=potential=0
 for i in range(len(V)-1):
  for T in top:
   a=V[i,T].astype('f8');b=V[i+1,T].astype('f8');lo=np.minimum(a.min(1),b.min(1));hi=np.maximum(a.max(1),b.max(1));L=idx(lo[:,:2]);H=idx(hi[:,:2])
   for j in range(len(T)):
    x,y=L[j];xx,yy=H[j]
    if xx<0 or yy<0 or x>=N or y>=N:continue
    x,y=max(x,0),max(y,0);xx,yy=min(xx,N-1),min(yy,N-1);total+=1
    mn=float(gmin[x:xx+1,y:yy+1].min());mx=float(gmax[x:xx+1,y:yy+1].max())
    if hi[j,2]<mn-.0017:buried+=1;continue
    if lo[j,2]>mx+.1452:above+=1;continue
    potential+=1;mask[x:xx+1,y:yy+1]=True
 # 15mm clear visible cortex margin in addition to exact swept root AABB.
 margin=3;ex=binary_dilation(mask,iterations=margin);assert ex.sum()>mask.sum() and ex.sum()<.6*N*N
 a=out/'actual-silk-root-ecology-exclusion-v1.npz';np.savez_compressed(a,root_mask=mask,root_exclusion=ex,terrain_min=gmin.astype('f4'),terrain_max=gmax.astype('f4'))
 r=out/'actual-silk-root-ecology-exclusion-receipt-v1.json';r.write_text(json.dumps(dict(scope='Actual all-age Silk integrated root source conservative swept XY exclusion for future true grass blades, both native source fans and actual original terrain local per-cell min/max vertex envelope. No actual source new grass author yet. Excluded every root surface potentially occupying actual abovegrade blade slab; physical 15mm visual margin. Source exact new roots and old terrain unchanged.',actual_root_source_numeric_sha256=sha(p),actual_original_terrain_source_sha256=sha(gp),actual_root_key_intervals=len(V)-1,actual_source_projected_tri_interval_checks=total,actual_proven_buried_triangle_intervals=buried,actual_proven_above_blade_triangle_intervals=above,actual_potential_root_overlap_triangle_intervals=potential,actual_grid_origin_m=origin,actual_grid_cell_m=step,actual_grid_shape=[N,N],actual_excluded_cells_before_margin=int(mask.sum()),actual_excluded_cells_with_margin=int(ex.sum()),actual_actual_visual_margin_m=margin*step,actual_source_exclusion_numeric_sha256=sha(a),actual_source_exclusion_numeric_bytes=a.stat().st_size),indent=2)+'\n');print(sha(r))
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
