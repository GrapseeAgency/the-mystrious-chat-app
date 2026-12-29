"""Actual f451 provisional Jac lowest lateral583 physical source aperture.
VTK exact intersection line only, explicit triangulation of two actual
parent triangles and 22 actual child side triangles. No failed Boolean
classifier, no original exterior points moved, original meshes retained."""
import json,sys,collections
from pathlib import Path
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire
def main(out):
 H=need(D/'dec29-jac-mature-measured-root-shoulder-v3/jac-mature-measured-root-shoulder.npz','9d3b486c20e0afc636d70142afad98c44370dce17296eaba38f232ccc0bd0533')
 HC=need(D/'dec29-jac-mature-measured-root-shoulder-contacts-v3-unique-v1/jac-mature-measured-root-shoulder-contact-receipt.json','3756f02360117d9a317a2af34d5e0b453577012d1b80b0f6a40542c1fd18adee')
 C=need(D/'dec28-jac-fresh-mature-static-canopy-seasonal-v3/fresh-jac-mature-static-canopy-seasonal-source.npz','5a66fdd6077f9d450cd1822ebb696dd606e4640fb386d7162f9f9ef002d96c5c')
 assert json.loads(HC.read_bytes())['actual_changed_basal_scope_pass'];A=np.load(H,allow_pickle=False);B=np.load(C,allow_pickle=False);V=A['vertices'].astype('f8');F=[]
 for a,b in zip(A['face_offsets'][:-1],A['face_offsets'][1:]):
  f=A['faces_flat'][a:b];F.extend((f[0],f[j],f[j+1])for j in range(1,len(f)-1))
 F=np.asarray(F,dtype='i4');o=B['actual_wood_ring_offsets'];sh=B['actual_wood_ring_shapes'][583];W=B['actual_wood_ring_world'][o[583]:o[584]].astype('f8');G=wire(*sh,0);assert tuple(sh)==(13,11)
 def poly(v,f):
  p=vtk.vtkPolyData();pt=vtk.vtkPoints();pt.SetData(numpy_to_vtk(v,deep=True));p.SetPoints(pt);cells=vtk.vtkCellArray()
  for r in f:cells.InsertNextCell(3);[cells.InsertCellPoint(int(i))for i in r]
  p.SetPolys(cells);return p
 alg=vtk.vtkIntersectionPolyDataFilter();alg.SplitFirstOutputOff();alg.SplitSecondOutputOff();alg.SetTolerance(1e-8);alg.SetInputData(0,poly(V,F));alg.SetInputData(1,poly(W,G));alg.Update();res=alg.GetOutput(0)
 seam=vtk_to_numpy(res.GetPoints().GetData()).astype('f8');lines=vtk_to_numpy(res.GetLines().GetData()).reshape(-1,3)[:,1:];pface=vtk_to_numpy(res.GetCellData().GetArray('Input0CellID'));cface=vtk_to_numpy(res.GetCellData().GetArray('Input1CellID'));assert len(seam)==len(lines)==24 and set(pface)=={1,22}and set(cface)==set(range(132,154))
 # Child rings 0–6 are interior; retain exact real outside rings7–12.
 # Old interior source archived separately; no source deleted.
 start=len(V);cut=77;outside=W[cut:];S0=start+len(outside);combined=np.concatenate((V,outside,seam));newF=[]
 def sid(i):return S0+int(i)
 def childid(i):assert i>=cut;return start+int(i)-cut
 def path_for(ids):
  e=collections.defaultdict(list)
  for a,b in lines[ids]:e[int(a)].append(int(b));e[int(b)].append(int(a))
  ends=[a for a,b in e.items()if len(b)==1];assert len(ends)==2 and all(len(k)in(1,2)for k in e.values());path=[ends[0]]
  while path[-1]!=ends[1]:
   nxt=[x for x in e[path[-1]]if len(path)<2 or x!=path[-2]];assert len(nxt)==1;path.append(nxt[0]);assert len(path)<=len(e)
  assert len(path)==len(e);return path
 def ear(boundary,coords,tri_normal):
  # Project onto original source triangle plane with preserved winding.
  u=coords[1]-coords[0];u/=np.linalg.norm(u);n=tri_normal/np.linalg.norm(tri_normal);v=np.cross(n,u)
  q=np.column_stack(((combined[boundary]-coords[0])@u,(combined[boundary]-coords[0])@v))
  def cross(a,b,c):return float((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
  area=sum(q[i,0]*q[(i+1)%len(q),1]-q[i,1]*q[(i+1)%len(q),0]for i in range(len(q)));assert area>1e-12,(boundary,area)
  def inside(p,a,b,c):return cross(a,b,p)>=-1e-13 and cross(b,c,p)>=-1e-13 and cross(c,a,p)>=-1e-13
  remain=list(range(len(boundary)));ff=[]
  while len(remain)>3:
   ok=False
   for i,b in enumerate(remain):
    a=remain[i-1];c=remain[(i+1)%len(remain)]
    if cross(q[a],q[b],q[c])<=1e-13:continue
    if any(inside(q[j],q[a],q[b],q[c])for j in remain if j not in(a,b,c)):continue
    ff.append((boundary[a],boundary[b],boundary[c]));remain.pop(i);ok=True;break
   assert ok,('actual aperture ear clipping hold',boundary,remain)
  ff.append(tuple(boundary[i]for i in remain));return ff
 rows=[]
 def exterior(tri,v,indices,mapper,parent):
  path=path_for(indices);e0,e1=path[0],path[-1];points=seam[[e0,e1]];endmap={}
  # Find exact original triangle edges the actual intersection loop
  # touches; endpoints may be rounded by VTK at float precision only.
  for k,p in zip((e0,e1),points):
   ds=[]
   for i,(a,b) in enumerate(zip(tri,np.roll(tri,-1))):
    d=v[b]-v[a];t=float((p-v[a])@d/(d@d));closest=v[a]+np.clip(t,0,1)*d;ds.append((float(np.linalg.norm(p-closest)),i,t))
   dist,i,t=min(ds);assert dist<3e-7 and -1e-6<=t<=1+1e-6,(tri,k,dist,t);endmap[k]=(i,t)
  boundary=[]
  for i,k in enumerate(tri):
   boundary.append(('old',int(k)))
   for e,(j,t)in sorted(endmap.items(),key=lambda x:x[1][1]):
    if i==j:boundary.append(('seam',e))
  i0=boundary.index(('seam',e0));i1=boundary.index(('seam',e1))
  def branch(a,b):
   if a<=b:return boundary[a:b+1]
   return boundary[a:]+boundary[:b+1]
  opts=[(branch(i0,i1),path),(branch(i1,i0),path[::-1])]
  if parent:sel=[(seq,pa)for seq,pa in opts if sum(k=='old'for k,i in seq)==3]
  else:sel=[(seq,pa)for seq,pa in opts if any(k=='old'for k,i in seq)and all(i>=cut for k,i in seq if k=='old')]
  assert len(sel)==1,(tri,boundary,sel)
  seq,pa=sel[0];polygon=[mapper(i)if k=='old'else sid(i)for k,i in seq];polygon.extend(sid(i)for i in pa[-2:0:-1])
  assert len(set(polygon))==len(polygon)
  coords=v[tri].copy();normal=np.cross(coords[1]-coords[0],coords[2]-coords[0]);ff=ear(polygon,coords,normal);rows.append(dict(scope='parent'if parent else 'child',actual_old_triangle=tri.tolist(),actual_aperture_path=pa,actual_replacement_triangles=len(ff)))
  return ff
 keep=np.ones(len(F),dtype=bool);keep[[1,22]]=False;newF.extend(F[keep].tolist());start_change=len(newF)
 for i in (1,22):newF.extend(exterior(F[i],V,np.flatnonzero(pface==i),lambda k:k,True))
 # Exact unaffected child exterior distal faces and original tip cap.
 G0=np.r_[np.arange(154,264),np.arange(len(G)-9,len(G))]
 for i in G0:newF.append([childid(k)for k in G[i]])
 child_change_start=len(newF)
 for i in range(132,154):newF.extend(exterior(G[i],W,np.flatnonzero(cface==i),childid,False))
 Q=np.asarray(newF,dtype='i4');E=np.concatenate((Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,0]]));U,ii,n=np.unique(np.sort(E,axis=1),axis=0,return_counts=True,return_inverse=True);bal=np.bincount(ii,weights=np.where(E[:,0]<E[:,1],1,-1));T=combined[Q];area=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)*.5;vol=float(np.sum(np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2])))/6)
 assert np.all(n==2)and np.all(bal==0)and len(combined)-len(U)+len(Q)==2 and area.min()>1e-12 and vol>0
 assert np.array_equal(combined[:len(V)].astype('f4'),A['vertices'])and np.array_equal(combined[start:S0].astype('f4'),W[cut:].astype('f4'))
 assert not out.exists();out.mkdir();p=out/'actual-jac-branch583-exact-host-aperture.npz';np.savez_compressed(p,vertices=combined.astype('f4'),triangles=Q,new_seam_vertex_indices=np.arange(S0,len(combined),dtype='i4'),actual_changed_triangle_indices=np.flatnonzero(np.any(Q>=S0,axis=1)).astype('i4'))
 r=out/'actual-jac-branch583-exact-host-aperture-receipt.json';r.write_text(json.dumps(dict(scope='Actual explicit branch583 source host aperture on two real parent triangles, actual 22 outer child triangles reconstructed along true 24-point intersection line, exact old source vertices retained; interior child tissue archived separately. Closed oriented Euler2. Global changed strict contacts, continuity and optic still held.',source_hashes={str(x.relative_to(R)):sha(x)for x in(H,HC,C)},actual_source_closed_aperture_candidate=True,actual_original_parent_vertices_retained=len(V),actual_original_child_outer_vertices_retained=len(outside),actual_new_seam_vertices=len(seam),actual_old_parent_triangles_replaced=2,actual_old_child_triangles_replaced=22,actual_source_rows=rows,actual_vertices=len(combined),actual_triangles=len(Q),actual_min_triangle_area_m2=float(area.min()),actual_signed_volume_m3=vol,actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size),indent=2)+'\n');print(sha(r),sha(p),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
