"""Actual original mature provisional Jac first low lateral axis583 union into local
qualified measured f451 basal host. Exact existing outer meshes supplied.
Native VTK computational mesh boolean (not Blender). No original deletion.
If seam is not closed and oriented, preserve explicit hold."""
import json,sys
from pathlib import Path
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire
def main(out):
 H=D/'dec29-jac-mature-measured-root-shoulder-v3';h=need(H/'jac-mature-measured-root-shoulder.npz','9d3b486c20e0afc636d70142afad98c44370dce17296eaba38f232ccc0bd0533');hr=need(H/'jac-mature-measured-root-shoulder-receipt.json','294561799249c7fb2a28b612ee2993558c93fbe2f3e79213c434bd17261b2d9e');cr=need(D/'dec29-jac-mature-measured-root-shoulder-contacts-v3-unique-v1/jac-mature-measured-root-shoulder-contact-receipt.json','3756f02360117d9a317a2af34d5e0b453577012d1b80b0f6a40542c1fd18adee')
 C=need(D/'dec28-jac-fresh-mature-static-canopy-seasonal-v3/fresh-jac-mature-static-canopy-seasonal-source.npz','5a66fdd6077f9d450cd1822ebb696dd606e4640fb386d7162f9f9ef002d96c5c')
 hist=need(R/'cerrado-jacaranda-study/v2-publish-source/cerrado-jacaranda-native-v2-dry-living-crown.author.json','539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3')
 J=json.loads(hist.read_bytes());assert J['stable_axis_history'][583]['parent']==0 and json.loads(cr.read_bytes())['actual_changed_basal_scope_pass'];Z=np.load(h,allow_pickle=False);W=np.load(C,allow_pickle=False);V=Z['vertices'].astype('f8');F=[]
 for a,b in zip(Z['face_offsets'][:-1],Z['face_offsets'][1:]):
  f=Z['faces_flat'][a:b];F.extend((f[0],f[i],f[i+1])for i in range(1,len(f)-1))
 F=np.asarray(F,dtype='i4');o=W['actual_wood_ring_offsets'];sh=W['actual_wood_ring_shapes'];B=W['actual_wood_ring_world'][o[583]:o[584]].astype('f8');G=wire(*sh[583],0)
 def edgeproof(v,f):
  E=np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]));U,ic,n=np.unique(np.sort(E,axis=1),axis=0,return_counts=True,return_inverse=True);b=np.bincount(ic,weights=np.where(E[:,0]<E[:,1],1,-1));P=v[f];areas=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)*.5;vol=float(np.sum(np.einsum('ij,ij->i',P[:,0],np.cross(P[:,1],P[:,2])))/6)
  return dict(vertices=len(v),triangles=len(f),undirected_open_edges=int(sum(n==1)),nonmanifold_edges=int(sum(n>2)),directed_unbalanced_edges=int(sum(b!=0)),euler=len(v)-len(U)+len(f),min_triangle_area_m2=float(areas.min()),signed_volume_m3=vol)
 def poly(v,f):
  p=vtk.vtkPolyData();pt=vtk.vtkPoints();pt.SetData(numpy_to_vtk(v,deep=True));p.SetPoints(pt);cells=vtk.vtkCellArray()
  for r in f:cells.InsertNextCell(3);[cells.InsertCellPoint(int(i))for i in r]
  p.SetPolys(cells);return p
 p0=edgeproof(V,F);p1=edgeproof(B,G);assert p0['undirected_open_edges']==p1['undirected_open_edges']==0 and p0['directed_unbalanced_edges']==p1['directed_unbalanced_edges']==0 and p0['signed_volume_m3']>0 and p1['signed_volume_m3']>0
 parent=poly(V,F);child=poly(B,G)
 # Distinct exact face-level split and original closed-solid exterior
 # classification: do not trust VTK Boolean's built-in seam classifier.
 alg=vtk.vtkIntersectionPolyDataFilter();alg.SplitFirstOutputOn();alg.SplitSecondOutputOn();alg.SetTolerance(1e-8);alg.SetInputData(0,parent);alg.SetInputData(1,child);alg.Update()
 split0=alg.GetOutput(1);split1=alg.GetOutput(2);selected=[];counts=[]
 for mesh,other in ((split0,child),(split1,parent)):
  vv=vtk_to_numpy(mesh.GetPoints().GetData()).astype('f8');pp=vtk_to_numpy(mesh.GetPolys().GetData());assert len(pp)%4==0 and np.all(pp[::4]==3);ff=pp.reshape(-1,4)[:,1:].astype('i4');centroid=vv[ff].mean(1)
  q=vtk.vtkPolyData();pts=vtk.vtkPoints();pts.SetData(numpy_to_vtk(centroid,deep=True));q.SetPoints(pts);selection=vtk.vtkSelectEnclosedPoints();selection.SetInputData(q);selection.SetSurfaceData(other);selection.SetTolerance(1e-8);selection.CheckSurfaceOn();selection.Update();state=vtk_to_numpy(selection.GetOutput().GetPointData().GetArray('SelectedPoints'));assert len(state)==len(ff)
  exterior=ff[state==0];ind=np.unique(exterior);remap=np.full(len(vv),-1,dtype='i4');remap[ind]=np.arange(len(ind));selected.append(poly(vv[ind],remap[exterior]));counts.append(dict(split_faces=len(ff),exterior_faces=len(exterior),interior_faces=int(sum(state!=0))))
 join=vtk.vtkAppendPolyData()
 for piece in selected:join.AddInputData(piece)
 join.Update();raw=join.GetOutput();clean=vtk.vtkCleanPolyData();clean.ToleranceIsAbsoluteOn();clean.SetAbsoluteTolerance(1e-8);clean.SetInputData(raw);clean.Update();P=clean.GetOutput()
 q={'scope':'Actual lowest mature axis583 computational source closed junction candidate; current provisional measured basal host + exact source branch. VTK 9.3.1 split face then exact original closed-solid exterior classification, previous Boolean/Loop and membrane holds preserved; no pretend fillet/continuous/native acceptance. Original branch and root source untouched.',source_hashes if False else 'source_hashes':{str(x.relative_to(R)):sha(x)for x in(h,hr,cr,C,hist)},'actual_source_parent_axis':0,'actual_source_child_axis':583,'actual_parent_topology':p0,'actual_child_topology':p1,'actual_vtk_version':vtk.vtkVersion.GetVTKVersion(),'actual_vtk_raw_points':raw.GetNumberOfPoints(),'actual_vtk_raw_triangles':raw.GetNumberOfPolys(),'actual_split_classification':counts}
 assert not out.exists();out.mkdir()
 if not P.GetNumberOfPoints()or not P.GetNumberOfPolys():q.update(actual_closed_source_union_pass=False,actual_hold='VTK returned no physical union')
 else:
  vv=vtk_to_numpy(P.GetPoints().GetData()).astype('f8');pol=vtk_to_numpy(P.GetPolys().GetData());assert len(pol)%4==0 and np.all(pol[::4]==3);ff=pol.reshape(-1,4)[:,1:].astype('i4');top=edgeproof(vv,ff);ok=top['undirected_open_edges']==top['nonmanifold_edges']==top['directed_unbalanced_edges']==0 and top['euler']==2 and top['min_triangle_area_m2']>1e-12 and top['signed_volume_m3']>p0['signed_volume_m3']
  q.update(actual_closed_source_union_pass=bool(ok),actual_union_topology=top,actual_hold=None if ok else 'Source union not closed/oriented or volume/area held')
  p=out/'actual-jac-low-branch583-living-union.npz';np.savez_compressed(p,vertices=vv.astype('f4'),triangles=ff);q.update(actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size)
 r=out/'actual-jac-low-branch583-living-union-receipt.json';r.write_text(json.dumps(q,indent=2)+'\n');print(sha(r),q['actual_closed_source_union_pass'],flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
