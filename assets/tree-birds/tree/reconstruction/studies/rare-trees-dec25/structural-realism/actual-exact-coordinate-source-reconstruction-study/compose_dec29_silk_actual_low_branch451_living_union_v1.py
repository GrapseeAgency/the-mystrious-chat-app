"""Actual original mature Silk first low lateral axis451 union into local
qualified measured f451 basal host. Exact existing outer meshes supplied.
Native VTK computational mesh boolean (not Blender). No original deletion.
If seam is not closed and oriented, preserve explicit hold."""
import json,sys
from pathlib import Path
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
from compose_dec28_silk_fresh_mature_whole_canopy_common_subset_v4 import wire
def main(out):
 H=D/'dec29-silk-mature-measured-root-shoulder-v2';h=need(H/'silk-mature-measured-root-shoulder.npz','e4f16f34a4d187c4840fd609bb0154cd6e6213ab10a75f03fbfb93202de615a8');hr=need(H/'silk-mature-measured-root-shoulder-receipt.json','3b08eed94b5e178cb5a1399e8b60ccd0f6efbaede7e5e4840ea29def541a03a8');cr=need(D/'dec29-silk-mature-measured-root-shoulder-contacts-v1/silk-mature-measured-root-shoulder-contact-receipt.json','4b37f47a682a72f874c88726f99fc5dcf206328d68aed40a5df2027444fa0f57')
 C=need(D/'dec28-silk-fresh-adult-canopy-original-terminal-recovery-v1/fresh-silk-adult-canopy-original-terminal-recovery.npz','ace1c6a06327d3a08828ec56fd2bdae58639cfb405370f1bd6e9aaf5ff7d45b9')
 hist=need(R/'persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json','0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe')
 J=json.loads(hist.read_bytes());assert J['stable_axis_history'][451]['parent']==0 and json.loads(cr.read_bytes())['actual_changed_basal_scope_pass'];Z=np.load(h,allow_pickle=False);W=np.load(C,allow_pickle=False);V=Z['vertices'].astype('f8');F=[]
 for a,b in zip(Z['face_offsets'][:-1],Z['face_offsets'][1:]):
  f=Z['faces_flat'][a:b];F.extend((f[0],f[i],f[i+1])for i in range(1,len(f)-1))
 F=np.asarray(F,dtype='i4');o=W['actual_wood_ring_offsets'];sh=W['actual_wood_ring_shapes'];B=W['actual_wood_ring_world'][0,o[451]:o[452]].astype('f8');G=wire(*sh[451],0)
 def edgeproof(v,f):
  E=np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]));U,ic,n=np.unique(np.sort(E,axis=1),axis=0,return_counts=True,return_inverse=True);b=np.bincount(ic,weights=np.where(E[:,0]<E[:,1],1,-1));P=v[f];areas=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)*.5;vol=float(np.sum(np.einsum('ij,ij->i',P[:,0],np.cross(P[:,1],P[:,2])))/6)
  return dict(vertices=len(v),triangles=len(f),undirected_open_edges=int(sum(n==1)),nonmanifold_edges=int(sum(n>2)),directed_unbalanced_edges=int(sum(b!=0)),euler=len(v)-len(U)+len(f),min_triangle_area_m2=float(areas.min()),signed_volume_m3=vol)
 def poly(v,f):
  p=vtk.vtkPolyData();pt=vtk.vtkPoints();pt.SetData(numpy_to_vtk(v,deep=True));p.SetPoints(pt);cells=vtk.vtkCellArray()
  for r in f:cells.InsertNextCell(3);[cells.InsertCellPoint(int(i))for i in r]
  p.SetPolys(cells);return p
 p0=edgeproof(V,F);p1=edgeproof(B,G);assert p0['undirected_open_edges']==p1['undirected_open_edges']==0 and p0['directed_unbalanced_edges']==p1['directed_unbalanced_edges']==0 and p0['signed_volume_m3']>0 and p1['signed_volume_m3']>0
 alg=vtk.vtkBooleanOperationPolyDataFilter();alg.SetOperationToUnion();alg.SetTolerance(1e-8);alg.SetInputData(0,poly(V,F));alg.SetInputData(1,poly(B,G));alg.Update();raw=alg.GetOutput();clean=vtk.vtkCleanPolyData();clean.ToleranceIsAbsoluteOn();clean.SetAbsoluteTolerance(1e-8);clean.SetInputData(raw);clean.Update();P=clean.GetOutput()
 q={'scope':'Actual lowest mature axis451 computational source closed junction candidate; current provisional measured basal host + exact source branch. VTK 9.3.1 boolean union only; no pretend fillet/continuous/native acceptance. Original branch and root source untouched.',source_hashes if False else 'source_hashes':{str(x.relative_to(R)):sha(x)for x in(h,hr,cr,C,hist)},'actual_source_parent_axis':0,'actual_source_child_axis':451,'actual_parent_topology':p0,'actual_child_topology':p1,'actual_vtk_version':vtk.vtkVersion.GetVTKVersion(),'actual_vtk_raw_points':raw.GetNumberOfPoints(),'actual_vtk_raw_triangles':raw.GetNumberOfPolys()}
 assert not out.exists();out.mkdir()
 if not P.GetNumberOfPoints()or not P.GetNumberOfPolys():q.update(actual_closed_source_union_pass=False,actual_hold='VTK returned no physical union')
 else:
  vv=vtk_to_numpy(P.GetPoints().GetData()).astype('f8');pol=vtk_to_numpy(P.GetPolys().GetData());assert len(pol)%4==0 and np.all(pol[::4]==3);ff=pol.reshape(-1,4)[:,1:].astype('i4');top=edgeproof(vv,ff);ok=top['undirected_open_edges']==top['nonmanifold_edges']==top['directed_unbalanced_edges']==0 and top['euler']==2 and top['min_triangle_area_m2']>1e-12 and top['signed_volume_m3']>p0['signed_volume_m3']
  q.update(actual_closed_source_union_pass=bool(ok),actual_union_topology=top,actual_hold=None if ok else 'Source union not closed/oriented or volume/area held')
  p=out/'actual-silk-low-branch451-living-union.npz';np.savez_compressed(p,vertices=vv.astype('f4'),triangles=ff);q.update(actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size)
 r=out/'actual-silk-low-branch451-living-union-receipt.json';r.write_text(json.dumps(q,indent=2)+'\n');print(sha(r),q['actual_closed_source_union_pass'],flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
