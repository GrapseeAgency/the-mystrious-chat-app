"""Actual original upper lateral branch source intersection aperture V2.
V1 held all eight primary crown junctions because several true seam paths
meet one source parent triangle. Distinct planar constrained triangulation
with every original triangle edge and intersection seam retained, actual
physical centroid signed distance classification; global topology strict.
No old source replacement without actual closed support."""
from compose_dec29_jac_actual_lower_living_branch_cohort_v1 import *

def union(V,F,W,G):
 P=poly(V,F);C=poly(W,G);alg=vtk.vtkIntersectionPolyDataFilter();alg.SplitFirstOutputOff();alg.SplitSecondOutputOff();alg.SetTolerance(1e-8);alg.SetInputData(0,P);alg.SetInputData(1,C);alg.Update();res=alg.GetOutput(0);assert res.GetNumberOfPoints()>0 and res.GetNumberOfLines()>0,'missing exact intersection'
 seam=vtk_to_numpy(res.GetPoints().GetData()).astype('f8');lines=vtk_to_numpy(res.GetLines().GetData()).reshape(-1,3)[:,1:];pface=vtk_to_numpy(res.GetCellData().GetArray('Input0CellID'));cface=vtk_to_numpy(res.GetCellData().GetArray('Input1CellID'));edges=collections.Counter(lines.ravel().tolist());assert len(edges)==len(seam) and all(n==2 for n in edges.values()),'open actual seam'
 def signed(p):q=vtk.vtkImplicitPolyDataDistance();q.SetInput(p);return q
 pv=signed(C);cv=signed(P);combined=np.concatenate((V,W,seam));S=len(V)+len(W);rows=[];new=[];changed=[]
 def process(v,f,faceid,sdf,offset):
  dist=np.array([sdf.EvaluateFunction(x)for x in v]);assert np.min(abs(dist))>3e-7,('ambiguous original vertex near true seam',float(np.min(abs(dist))));ext=dist>0
  for i,tri in enumerate(f):
   ids=np.flatnonzero(faceid==i)
   if not len(ids):
    loc=ext[tri]
    if np.all(loc):new.append((tri+offset).tolist())
    else:assert not np.any(loc),('unclassified mixed source triangle',i)
    continue
   # Planar graph for all true seam segments in this original triangle.
   names=(tri+offset).tolist();local_seam=np.unique(lines[ids]);names+=list(S+local_seam);names=np.asarray(names,dtype='i4');coords=v[tri].copy();u=coords[1]-coords[0];u/=np.linalg.norm(u);n=np.cross(coords[1]-coords[0],coords[2]-coords[0]);n/=np.linalg.norm(n);w=np.cross(n,u);X=combined[names]-coords[0];xy=np.column_stack((X@u,X@w,np.zeros(len(X))));assert np.max(abs(X@n))<3e-7
   remap={int(n):j for j,n in enumerate(names)};bound=[];entity=[];deg=collections.Counter(lines[ids].ravel().tolist())
   for j in range(3):
    a=xy[j,:2];b=xy[(j+1)%3,:2];d=b-a;vals=[]
    for k in range(3,len(xy)):
     t=float((xy[k,:2]-a)@d/(d@d));r=float(np.linalg.norm(xy[k,:2]-(a+t*d)))
     if r<3e-7 and -1e-6<=t<=1+1e-6:vals.append((t,k))
    chain=[j]+[k for t,k in sorted(vals)]+[(j+1)%3];assert len(chain)==len(set(chain));bound.extend(zip(chain,chain[1:]));entity+=chain[1:-1]
   for k in range(3,len(xy)):
    if deg[int(names[k]-S)]==1:assert k in entity,('actual seam endpoint not on original material edge',i,k)
   E=bound+[(remap[S+int(a)],remap[S+int(b)])for a,b in lines[ids]];E={tuple(sorted((int(a),int(b))))for a,b in E};assert all(a!=b for a,b in E)
   # Coordinates are only planar for triangulation; native output uses
   # actual old 3D source points and exact intersection-line points.
   inp=vtk.vtkPolyData();pt=vtk.vtkPoints();pt.SetData(numpy_to_vtk(xy,deep=True));inp.SetPoints(pt);source=vtk.vtkPolyData();source.SetPoints(pt);cells=vtk.vtkCellArray()
   for a,b in sorted(E):cells.InsertNextCell(2);cells.InsertCellPoint(a);cells.InsertCellPoint(b)
   source.SetLines(cells);alg=vtk.vtkDelaunay2D();alg.SetInputData(inp);alg.SetSourceData(source);alg.SetTolerance(1e-10);alg.BoundingTriangulationOff();alg.Update();result=alg.GetOutput();assert result.GetNumberOfPoints()==len(xy)and np.array_equal(vtk_to_numpy(result.GetPoints().GetData()),xy),'triangulator changed actual point set';pol=vtk_to_numpy(result.GetPolys().GetData()).reshape(-1,4);assert len(pol)and np.all(pol[:,0]==3);q=pol[:,1:];OE={tuple(sorted((int(a),int(b))))for f0 in q for a,b in zip(f0,np.roll(f0,-1))};assert E.issubset(OE),('true segment constraint was not retained',i,len(E-OE))
   included=0
   for q0 in q:
    q0=q0.copy();a,b,c=xy[q0,:2];area=float(np.cross(b-a,c-a));assert abs(area)>2e-12
    if area<0:q0=q0[[0,2,1]]
    t=combined[names[q0]];mid=t.mean(0);d=float(sdf.EvaluateFunction(mid));assert abs(d)>1e-8,('ambiguous source triangle physical side',i,d)
    if d>0:changed.append(len(new));new.append(names[q0].tolist());included+=1
   assert included>0,('no actual exterior triangle',i);rows.append([offset,i,len(ids),len(q),included])
 process(V,F,pface,pv,0);process(W,G,cface,cv,len(V));Q=np.asarray(new,'i4');used=np.unique(Q);rmap=np.full(len(combined),-1,'i4');rmap[used]=np.arange(len(used));v=combined[used];f=rmap[Q];top=topology(v,f);assert top['open']==top['nonmanifold']==top['imbalance']==0 and top['euler']==2 and top['min_area']>1e-12 and top['signed_volume']>0,top
 assert np.array_equal(v[used<len(V)],V[used[used<len(V)]])and np.array_equal(v[(used>=len(V))&(used<S)],W[used[(used>=len(V))&(used<S)]-len(V)])
 return v,f,dict(actual_seam_count=len(seam),actual_parent_retained=int(sum(used<len(V))),actual_child_retained=int(sum((used>=len(V))&(used<S))),actual_parent_removed_interior=int(len(V)-sum(used<len(V))),actual_child_removed_interior=int(len(W)-sum((used>=len(V))&(used<S))),actual_topology=top,actual_replaced_faces=rows),rmap[np.arange(S,len(combined))],np.asarray(changed,'i4')

def main(out):
 h=need(D/'dec29-jac-actual-three-lower-living-collars-v1/actual-jac-three-lower-living-collars.npz','5727f0bf01cde0393203afe713a2f6833fcbc7fb280e048f339914d1da9f66d1');c=need(D/'dec29-jac-actual-three-lower-living-collars-contacts-v1/actual-jac-three-lower-living-collars-contact-receipt.json','35c35354464f1a184b82a3135b385ade9bad4acdffd96c49ed1aedff498f8ea4');p=need(D/'dec28-jac-fresh-mature-static-canopy-seasonal-v3/fresh-jac-mature-static-canopy-seasonal-source.npz','5a66fdd6077f9d450cd1822ebb696dd606e4640fb386d7162f9f9ef002d96c5c');old=need(D/'dec29-jac-actual-primary-crown-living-branch-cohort-v1/jac-actual-primary-crown-living-branch-cohort-receipt.json','0f7a2729da125bee5c5c716f7cf8587d60c5ee44e15113c2dc486071c84993c5');helper=need(D/'compose_dec29_jac_actual_lower_living_branch_cohort_v1.py','ab43185269e5a36265f233f0319772db3ee84bbd3583422e922670b1bd227cf7');X=np.load(h);Z=np.load(p);assert json.loads(c.read_bytes())['actual_local_collar_contacts_pass'];v=X['vertices'].astype('f8');f=X['triangles'];W=Z['actual_wood_ring_world'];O=Z['actual_wood_ring_offsets'];S=Z['actual_wood_ring_shapes'];rows=[];held=[];arr={}
 for ax in(7,307,219,510,393,439,75,137):
  u=W[O[ax]:O[ax+1]].astype('f8');g=wire(*S[ax],0)
  try:w,t,r,seam,changed=union(v,f,u,g)
  except (AssertionError,ValueError,IndexError)as e:held.append([ax,str(e)]);print('held',ax,str(e),flush=True);continue
  r['actual_child_axis']=ax;rows.append(r);arr[f'axis_{ax}_candidate_vertices']=w.astype('f4');arr[f'axis_{ax}_candidate_triangles']=t;arr[f'axis_{ax}_new_seam_vertex_indices']=seam;arr[f'axis_{ax}_changed_triangle_indices']=changed;v=w.astype('f4').astype('f8');f=t;print('closed',ax,r['actual_seam_count'],flush=True)
 assert not out.exists();out.mkdir();arc=out/'jac-actual-primary-crown-living-branch-cohort.npz';np.savez_compressed(arc,**arr);r=out/'jac-actual-primary-crown-living-branch-cohort-receipt.json';r.write_text(json.dumps(dict(scope='Distinct actual provisional Jac original primary crown branch physical explicit source aperture using complete local constrained planar seam graph and actual side classification. Exact four prior root/lower collar and child exterior points retained, old V1 negative preserved. Strict local contacts/sculpt/full scope/native/optic held.',source_hashes={str(x.relative_to(R)):sha(x)for x in(h,c,p,old,helper)},actual_closed_source_candidates=len(rows),actual_rows=rows,actual_holds=held,actual_archive_sha256=sha(arc),actual_archive_bytes=arc.stat().st_size),indent=2)+'\n');print(sha(r),sha(arc),len(rows),len(held),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
