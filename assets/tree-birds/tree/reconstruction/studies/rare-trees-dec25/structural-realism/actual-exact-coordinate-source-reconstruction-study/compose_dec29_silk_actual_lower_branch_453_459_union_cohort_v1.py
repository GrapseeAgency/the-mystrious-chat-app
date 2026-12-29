"""Actual lower mature Silk branch cohort: four original trunk laterals
beyond the qualified 451 collar. VTK true union, exact prior geometry
retained except physically internal old tissue, no cosmetic overlays.
No loss of original inputs; each accepted candidate independently closed."""
import json,sys
from pathlib import Path
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
from scipy.spatial import cKDTree
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
from compose_dec28_silk_fresh_mature_whole_canopy_common_subset_v4 import wire
def main(out):
 H=D/'dec29-silk-actual-low-branch451-local-collar-v2';h=need(H/'actual-silk-low-branch451-local-collar.npz','052f70cf2f4800313035ff300776e47acfbfd3d49363120157e4f0cfb30de7ef');hr=need(H/'actual-silk-low-branch451-local-collar-receipt.json','fe231293ac06f895d771e7e2665136f9c27a20ae373cf5a9991927ebde2e81c3');hc=need(D/'dec29-silk-actual-low-branch451-local-collar-contacts-v1/actual-silk-low-branch451-local-collar-contact-receipt.json','c54c8a5bb1631faf3f7cd1ce7f0199bbf075a28c81163684bba1ae874a2f0a7c')
 C=need(D/'dec28-silk-fresh-adult-canopy-original-terminal-recovery-v1/fresh-silk-adult-canopy-original-terminal-recovery.npz','ace1c6a06327d3a08828ec56fd2bdae58639cfb405370f1bd6e9aaf5ff7d45b9');hist=need(R/'persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json','0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe')
 J=json.loads(hist.read_bytes());assert json.loads(hc.read_bytes())['actual_local_collar_contacts_pass'];X=np.load(h,allow_pickle=False);Z=np.load(C,allow_pickle=False);V=X['vertices'].astype('f8');F=X['triangles'];o=Z['actual_wood_ring_offsets'];S=Z['actual_wood_ring_shapes'];old=Z['actual_wood_ring_world'][0]
 prior_changed=np.unique(F[X['changed_triangle_indices']]);protected=V[prior_changed].copy();assert len(protected)>22
 def edgeproof(v,f):
  E=np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]));U,ic,n=np.unique(np.sort(E,axis=1),axis=0,return_counts=True,return_inverse=True);b=np.bincount(ic,weights=np.where(E[:,0]<E[:,1],1,-1));P=v[f];areas=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)*.5;vol=float(np.sum(np.einsum('ij,ij->i',P[:,0],np.cross(P[:,1],P[:,2])))/6)
  return dict(vertices=len(v),triangles=len(f),undirected_open_edges=int(sum(n==1)),nonmanifold_edges=int(sum(n>2)),directed_unbalanced_edges=int(sum(b!=0)),euler=len(v)-len(U)+len(f),min_triangle_area_m2=float(areas.min()),signed_volume_m3=vol)
 def valid(q):return q['undirected_open_edges']==q['nonmanifold_edges']==q['directed_unbalanced_edges']==0 and q['euler']==2 and q['min_triangle_area_m2']>1e-12 and q['signed_volume_m3']>0
 def poly(v,f):
  p=vtk.vtkPolyData();pt=vtk.vtkPoints();pt.SetData(numpy_to_vtk(v,deep=True));p.SetPoints(pt);cells=vtk.vtkCellArray()
  for r in f:cells.InsertNextCell(3);[cells.InsertCellPoint(int(i))for i in r]
  p.SetPolys(cells);return p
 rows=[];arrays={};ok_axes=[451]
 for ax in (453,455,457,459):
  assert J['stable_axis_history'][ax]['parent']==0;B=old[o[ax]:o[ax+1]].astype('f8');G=wire(*S[ax],0);pv=edgeproof(V,F);pb=edgeproof(B,G);assert valid(pv)and valid(pb)
  alg=vtk.vtkBooleanOperationPolyDataFilter();alg.SetOperationToUnion();alg.SetTolerance(1e-8);alg.SetInputData(0,poly(V,F));alg.SetInputData(1,poly(B,G));alg.Update();raw=alg.GetOutput();clean=vtk.vtkCleanPolyData();clean.ToleranceIsAbsoluteOn();clean.SetAbsoluteTolerance(1e-8);clean.SetInputData(raw);clean.Update();P=clean.GetOutput()
  if not P.GetNumberOfPoints()or not P.GetNumberOfPolys():rows.append(dict(axis=ax,actual_union_pass=False,actual_hold='Empty source union'));continue
  v=vtk_to_numpy(P.GetPoints().GetData()).astype('f8');pol=vtk_to_numpy(P.GetPolys().GetData());assert len(pol)%4==0 and np.all(pol[::4]==3);f=pol.reshape(-1,4)[:,1:].astype('i4');proof=edgeproof(v,f)
  allp=np.concatenate((V,B));d,idx=cKDTree(allp).query(v);seed=np.flatnonzero(d>1e-7);near=cKDTree(v).query(protected)[0];preserved=bool(np.all(near<1e-7));ok=valid(proof) and proof['signed_volume_m3']>pv['signed_volume_m3'] and preserved and len(seed)>0
  rows.append(dict(axis=ax,actual_union_pass=bool(ok),actual_union_topology=proof,actual_prior_451_collar_geometry_preserved=preserved,actual_new_seam_vertices=len(seed),actual_retained_exact_input_points=int(sum(d==0)),actual_hold=None if ok else 'Closed/volume/existing earlier collar hold'))
  if not ok:continue
  # All earlier joined seam points preserved in next union. Original
  # source vertex identities remain in append-only candidate archive.
  arrays[f'axis_{ax:04d}_union_vertices']=v.astype('f4');arrays[f'axis_{ax:04d}_union_triangles']=f;arrays[f'axis_{ax:04d}_seam_vertices']=seed.astype('i4');protected=np.concatenate((protected,v[seed]));V=v;F=f;ok_axes.append(ax)
 assert not out.exists();out.mkdir();p=out/'actual-silk-lower-branch-cohort-union.npz';np.savez_compressed(p,**arrays,final_vertices=V.astype('f4'),final_triangles=F)
 r=out/'actual-silk-lower-branch-cohort-union-receipt.json';r.write_text(json.dumps(dict(scope='Actual source union candidates for exact four original trunk laterals453/455/457/459 following proven collar451. Each accepted candidate closed, prior collar exact, retain actual source axes separately. New union seams not yet sculpted/strictly cleared; no native or whole lifecycle/optic claim.',source_hashes={str(x.relative_to(R)):sha(x)for x in(h,hr,hc,C,hist)},actual_accepted_integrated_axes=ok_axes,actual_prior_proven_451_source_unchanged=True,actual_rows=rows,actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size),indent=2)+'\n');print(sha(r),ok_axes,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
