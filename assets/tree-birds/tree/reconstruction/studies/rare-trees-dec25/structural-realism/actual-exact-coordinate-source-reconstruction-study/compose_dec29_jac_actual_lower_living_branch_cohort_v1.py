"""Actual remaining original provisional Jac lower laterals585/587/589/591:
explicit source aperture from true VTK intersection line; no Boolean
classifier, preserve each surviving existing vertex and prior qualified583.
Every candidate and hold retained; local smooth/native later."""
import json,sys,collections
from pathlib import Path
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire

def poly(v,f):
 p=vtk.vtkPolyData();pt=vtk.vtkPoints();pt.SetData(numpy_to_vtk(v,deep=True));p.SetPoints(pt);cells=vtk.vtkCellArray()
 for r in f:cells.InsertNextCell(3);[cells.InsertCellPoint(int(i))for i in r]
 p.SetPolys(cells);return p

def topology(v,f):
 E=np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]));U,ii,n=np.unique(np.sort(E,axis=1),axis=0,return_counts=True,return_inverse=True);bal=np.bincount(ii,weights=np.where(E[:,0]<E[:,1],1,-1));T=v[f];area=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)*.5;vol=float(np.sum(np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2])))/6)
 return dict(open=int(sum(n==1)),nonmanifold=int(sum(n>2)),imbalance=int(sum(bal!=0)),euler=len(v)-len(U)+len(f),min_area=float(area.min()),signed_volume=vol)

def union(V,F,W,G):
 P=poly(V,F);C=poly(W,G);alg=vtk.vtkIntersectionPolyDataFilter();alg.SplitFirstOutputOff();alg.SplitSecondOutputOff();alg.SetTolerance(1e-8);alg.SetInputData(0,P);alg.SetInputData(1,C);alg.Update();res=alg.GetOutput(0)
 assert res.GetNumberOfPoints()>0 and res.GetNumberOfLines()>0,'missing actual intersection line'
 seam=vtk_to_numpy(res.GetPoints().GetData()).astype('f8');lines=vtk_to_numpy(res.GetLines().GetData()).reshape(-1,3)[:,1:];pface=vtk_to_numpy(res.GetCellData().GetArray('Input0CellID'));cface=vtk_to_numpy(res.GetCellData().GetArray('Input1CellID'));edges=collections.Counter(lines.ravel().tolist());assert len(edges)==len(seam) and all(n==2 for n in edges.values()),'not closed actual seam'
 def outside(v,p):
  sdf=vtk.vtkImplicitPolyDataDistance();sdf.SetInput(p);d=np.array([sdf.EvaluateFunction(x)for x in v]);assert np.min(abs(d))>3e-7,('ambiguous original point on intersection',float(np.min(abs(d))));return d>0
 pv=outside(V,C);cv=outside(W,P);combined=np.concatenate((V,W,seam));S=len(V)+len(W);rows=[];new=[];changed=[]
 def path_for(indices):
  e=collections.defaultdict(list)
  for a,b in lines[indices]:e[int(a)].append(int(b));e[int(b)].append(int(a))
  ends=[a for a,b in e.items()if len(b)==1];assert len(ends)==2 and all(len(k)in(1,2)for k in e.values()),'actual local intersection not single edge-to-edge path';path=[ends[0]]
  while path[-1]!=ends[1]:
   nxt=[x for x in e[path[-1]]if len(path)<2 or x!=path[-2]];assert len(nxt)==1;path.append(nxt[0]);assert len(path)<=len(e)
  assert len(path)==len(e);return path
 def ear(boundary,coords):
  u=coords[1]-coords[0];u/=np.linalg.norm(u);n=np.cross(coords[1]-coords[0],coords[2]-coords[0]);n/=np.linalg.norm(n);v=np.cross(n,u);q=np.column_stack(((combined[boundary]-coords[0])@u,(combined[boundary]-coords[0])@v))
  def cross(a,b,c):return float((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
  area=sum(q[i,0]*q[(i+1)%len(q),1]-q[i,1]*q[(i+1)%len(q),0]for i in range(len(q)));assert area>1e-12,('nonpositive actual polygon',area)
  def inside(p,a,b,c):return cross(a,b,p)>=-1e-13 and cross(b,c,p)>=-1e-13 and cross(c,a,p)>=-1e-13
  remain=list(range(len(boundary)));ff=[]
  while len(remain)>3:
   ok=False
   for i,b in enumerate(remain):
    a=remain[i-1];c=remain[(i+1)%len(remain)]
    if cross(q[a],q[b],q[c])<=1e-13:continue
    if any(inside(q[j],q[a],q[b],q[c])for j in remain if j not in(a,b,c)):continue
    ff.append((boundary[a],boundary[b],boundary[c]));remain.pop(i);ok=True;break
   assert ok,'actual aperture ear clipping hold'
  ff.append(tuple(boundary[i]for i in remain));return ff
 def process(v,f,faceid,ext,offset):
  for i,tri in enumerate(f):
   ids=np.flatnonzero(faceid==i)
   if not len(ids):
    loc=ext[tri]
    if np.all(loc):new.append((tri+offset).tolist())
    else:assert not np.any(loc),('unclassified mixed source triangle',i)
    continue
   path=path_for(ids);e0,e1=path[0],path[-1];endmap={}
   for k,p in zip((e0,e1),seam[[e0,e1]]):
    ds=[]
    for j,(a,b) in enumerate(zip(tri,np.roll(tri,-1))):
     d=v[b]-v[a];t=float((p-v[a])@d/(d@d));closest=v[a]+np.clip(t,0,1)*d;ds.append((float(np.linalg.norm(p-closest)),j,t))
    dist,j,t=min(ds);assert dist<3e-7 and -1e-6<=t<=1+1e-6,('endpoint actual rounding',i,dist,t);endmap[k]=(j,t)
   boundary=[]
   for j,k in enumerate(tri):
    boundary.append(('old',int(k)))
    for e,(side,t)in sorted(endmap.items(),key=lambda x:x[1][1]):
     if j==side:boundary.append(('seam',e))
   i0=boundary.index(('seam',e0));i1=boundary.index(('seam',e1))
   def branch(a,b):return boundary[a:b+1]if a<=b else boundary[a:]+boundary[:b+1]
   opts=[]
   for seq,pa in ((branch(i0,i1),path),(branch(i1,i0),path[::-1])):
    old=[k for role,k in seq if role=='old']
    if old and all(ext[k]for k in old):opts.append((seq,pa))
   assert len(opts)==1,('actual exterior classification held',i,ext[tri].tolist(),len(opts));seq,pa=opts[0];polygon=[k+offset if role=='old'else S+k for role,k in seq];polygon.extend(S+j for j in pa[-2:0:-1]);assert len(set(polygon))==len(polygon)
   ff=ear(polygon,v[tri]);changed.extend(range(len(new),len(new)+len(ff)));new.extend(ff);rows.append([offset,i,len(ff)])
 process(V,F,pface,pv,0);process(W,G,cface,cv,len(V));Q=np.asarray(new,'i4');used=np.unique(Q);remap=np.full(len(combined),-1,'i4');remap[used]=np.arange(len(used));v=combined[used];f=remap[Q];top=topology(v,f);assert top['open']==top['nonmanifold']==top['imbalance']==0 and top['euler']==2 and top['min_area']>1e-12 and top['signed_volume']>0,top
 assert np.array_equal(v[used<len(V)],V[used[used<len(V)]])and np.array_equal(v[(used>=len(V))&(used<S)],W[used[(used>=len(V))&(used<S)]-len(V)])
 return v,f,dict(actual_seam_count=len(seam),actual_parent_retained=int(sum(used<len(V))),actual_child_retained=int(sum((used>=len(V))&(used<S))),actual_parent_removed_interior=int(len(V)-sum(used<len(V))),actual_child_removed_interior=int(len(W)-sum((used>=len(V))&(used<S))),actual_topology=top,actual_replaced_faces=rows),remap[np.arange(S,len(combined))],np.asarray(changed,'i4')

def main(out):
 h=need(D/'dec29-jac-actual-branch583-local-collar-v1/actual-jac-branch583-local-collar.npz','8596314d7a1a546f8641b3e030ffa0e0a0475fba822b3f5ecec33203b73fde81');c=need(D/'dec29-jac-actual-branch583-local-collar-contacts-v1/actual-jac-branch583-local-collar-contact-receipt.json','3c8e10021fb617ae16c6021c8d4b2b020cc611fd4a58e57947e41d9e73aec96c');p=need(D/'dec28-jac-fresh-mature-static-canopy-seasonal-v3/fresh-jac-mature-static-canopy-seasonal-source.npz','5a66fdd6077f9d450cd1822ebb696dd606e4640fb386d7162f9f9ef002d96c5c');X=np.load(h);Z=np.load(p);assert json.loads(c.read_bytes())['actual_local_collar_contacts_pass'];v=X['vertices'].astype('f8');f=X['triangles'];W=Z['actual_wood_ring_world'];O=Z['actual_wood_ring_offsets'];S=Z['actual_wood_ring_shapes'];rows=[];held=[];arr={}
 for ax in(585,587,589,591):
  u=W[O[ax]:O[ax+1]].astype('f8');g=wire(*S[ax],0)
  try:w,t,r,seam,changed=union(v,f,u,g)
  except (AssertionError,ValueError,IndexError)as e:held.append([ax,str(e)]);print('held',ax,str(e),flush=True);continue
  r['actual_child_axis']=ax;rows.append(r);arr[f'axis_{ax}_candidate_vertices']=w.astype('f4');arr[f'axis_{ax}_candidate_triangles']=t;arr[f'axis_{ax}_new_seam_vertex_indices']=seam;arr[f'axis_{ax}_changed_triangle_indices']=changed;v=w.astype('f4').astype('f8');f=t;print('closed',ax,r['actual_seam_count'],flush=True)
 assert not out.exists();out.mkdir();arc=out/'jac-actual-lower-living-branch-cohort.npz';np.savez_compressed(arc,**arr);r=out/'jac-actual-lower-living-branch-cohort-receipt.json';r.write_text(json.dumps(dict(scope='Provisional Jac actual original lower branch closed candidate apertures, exact old prior qualified583 smooth source and actual child coordinates preserved except actual enclosed interior old vertices. Newly inserted seams exact intersection-line points. Strict changed local triangle contacts and close collar sculpt, continuity/native/art held; original raw source intact.',source_hashes={str(x.relative_to(R)):sha(x)for x in(h,c,p)},actual_closed_source_candidates=len(rows),actual_rows=rows,actual_holds=held,actual_archive_sha256=sha(arc),actual_archive_bytes=arc.stat().st_size),indent=2)+'\n');print(sha(r),sha(arc),len(rows),len(held),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
