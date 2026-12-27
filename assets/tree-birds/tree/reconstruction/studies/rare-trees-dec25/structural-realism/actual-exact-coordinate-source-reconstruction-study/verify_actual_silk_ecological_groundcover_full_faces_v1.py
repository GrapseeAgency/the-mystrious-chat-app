"""Independent exact full source grass face/vertex shape-corner envelope
against complete actual root swept source mask, local true terrain slab,
old actual mineral donor projected triangles. Each entire linear quad
surface, not just vertices; all source original pressure/growth weights
in [0,1] enclosed by four additive shape corners. Native held."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.ndimage import binary_dilation
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def main(out):
 assert not out.exists()
 p=D/'actual-silk-ecological-groundcover-source-v1/actual-silk-ecological-groundcover-source-receipt-v1.json';assert sha(p)=='adc9be9918318f44d911e8f20126a023abcb7236667bd5808079b4b9cce86f79';P=json.loads(p.read_bytes());n=p.parent/'actual-silk-ecological-groundcover-source-v1.npz';assert sha(n)==P['actual_source_numeric_archive_sha256']and P['actual_full_root_swept_exclusion_and_slab_pass']
 ep=D/'actual-silk-root-ecology-exclusion-source-v1/actual-silk-root-ecology-exclusion-receipt-v1.json';assert sha(ep)==P['actual_root_exclusion_sha256'];E=json.loads(ep.read_bytes());en=ep.parent/'actual-silk-root-ecology-exclusion-v1.npz';assert sha(en)==E['actual_source_exclusion_numeric_sha256'];q=np.load(en);ex=q['root_exclusion'];gmin=q['terrain_min'];gmax=q['terrain_max'];origin=E['actual_grid_origin_m'];step=E['actual_grid_cell_m'];N=E['actual_grid_shape'][0]
 op=D/'actual-silk-ground-ecology-native-pure-v3/actual-silk-ground-ecology-source-receipt-v3.json';assert sha(op)==P['actual_old_ground_ecology_sha256'];O=json.loads(op.read_bytes());on=op.parent/'actual-silk-ground-ecology-numeric-v3.npz';assert sha(on)==O['actual_numeric_archive_sha256']
 def idx(x):return np.floor((x-origin)/step).astype('i4')
 pebble=np.zeros((N,N),bool)
 with np.load(on,allow_pickle=False)as z:
  a=next(x for x in O['rows']if x['actor']=='Native uneven grass and shallow pebbles');k=a['archive_tag'];v=z[k+'_positions'];c=z[k+'_corners'];off=z[k+'_offsets'];mi=z[k+'_material_index'];assert hd(v)==a['actual_positions_sha256']and hd(mi)==a['actual_material_index_sha256']and a['actual_native_parent_none']
  for j in np.flatnonzero(mi==1):
   x=v[c[off[j]:off[j+1]],:2];a0,b0=idx(x.min(0));a1,b1=idx(x.max(0))
   if a1<0 or b1<0 or a0>=N or b0>=N:continue
   pebble[max(0,a0):min(N-1,a1)+1,max(0,b0):min(N-1,b1)+1]=True
 pebble=binary_dilation(pebble,iterations=1)
 with np.load(n,allow_pickle=False)as z:
  V=z['basis'].astype('f8');Y=z['growth'].astype('f8');Q=z['pressure'].astype('f8');F=z['faces'];base=z['base_vertex_indices'];attr=z['foliar_attribute'];assert len(V)==P['actual_new_vertices']and len(F)==P['actual_new_quad_faces']and len(attr)==len(V)
  assert np.array_equal(V[base],Y[base])and np.array_equal(V[:,:2],Q[:,:2]);R=Y+(Q-V);lo=np.minimum.reduce([V[F].min(1),Y[F].min(1),Q[F].min(1),R[F].min(1)]);hi=np.maximum.reduce([V[F].max(1),Y[F].max(1),Q[F].max(1),R[F].max(1)])
  mn=1e9;mx=-1e9;held=[]
  for j in range(len(F)):
   x,y=idx(lo[j,:2]);xx,yy=idx(hi[j,:2]);assert 0<=x<=xx<N and 0<=y<=yy<N
   mask=bool(ex[x:xx+1,y:yy+1].any());stone=bool(pebble[x:xx+1,y:yy+1].any());l=float(lo[j,2]-gmin[x:xx+1,y:yy+1].max());h=float(hi[j,2]-gmax[x:xx+1,y:yy+1].min());mn=min(mn,l);mx=max(mx,h)
   if mask or stone or l<-.0015 or h>.145:held.append(dict(face=j,actual_root_mask_overlap=mask,actual_old_mineral_mask_overlap=stone,actual_min_face_slab_m=l,actual_max_face_slab_m=h))
  # Actual true root-contact base row and ribbon shape geometry all 18
  # vertices per blade, exact topology and nondegenerate all shape corners.
  mins=[]
  for v in (V,Y,Q,R):
   a=v[F[:,0]];b=v[F[:,1]];c=v[F[:,2]];d=v[F[:,3]];area=np.linalg.norm(np.cross(b-a,c-a),axis=1)+np.linalg.norm(np.cross(c-a,d-a),axis=1);mins.append(float(area.min()*.5))
  assert min(mins)>1e-12 and len(base)==3*P['actual_new_individual_blades']
 R0=dict(scope='Independent entire new grass quad AABB all four additive source shape corners, actual root swept exclusion and old mineral donor triangle mask, local true terrain slab. Complete faces (not merely vertices) enclosed for all pressure/growth weights in [0,1]; native/visual held.',actual_new_source_sha256=sha(p),actual_actual_source_faces=len(F),actual_new_individual_blades=P['actual_new_individual_blades'],actual_min_face_slab_m=mn,actual_max_face_slab_m=mx,actual_min_quad_area_across_all_shape_corners_m2=min(mins),actual_held_count=len(held),actual_held_rows=held,actual_full_source_face_swept_root_mineral_slab_pass=not held)
 out.write_text(json.dumps(R0,indent=2)+'\n');print(json.dumps({k:v for k,v in R0.items()if k!='actual_held_rows'}))
 if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
