"""Source-only all original key dates integrated Jacaranda welded basal crown.
Actual mature V1 frozen source exact; early geometry scaled on actual stem
radius and delayed living root arch, exact original soil pressure. All
original upper trunk rings remain exactly supplied source arrays. Strong
geometry/collision/optical full acceptance separate."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import actual_jac_integrated_root_crown_age_geometry_v1 as model
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def soil():
 gp=D.parent/'actual-welded-lateral-root-emergence-source-study/exact-original-ground-payload-attempt1/jac.json';assert sha(gp)==model.GROUND_SHA
 G=json.loads(gp.read_bytes());B=np.asarray(G['actual_original_ground_shape_basis_xyz'],dtype='f4');P=np.asarray(G['actual_original_ground_relative_pressure_xyz'],dtype='f4');c=np.asarray(G['actual_original_ground_corner_vertices'],dtype='i4');off=np.asarray(G['actual_original_ground_face_offsets'],dtype='i4')
 assert hd(B)==G['actual_original_ground_vertex_sha256']and hd(P)==G['actual_old_ground_relative_shape_key_rows'][1]['positions_sha256']and hd(c)==G['actual_original_ground_corner_vertices_sha256']and hd(off)==G['actual_original_ground_face_offsets_sha256']and np.array_equal(B[:,:2],P[:,:2])
 U=D.parent/'jacaranda-v33-opaque-continued-bed-study/opaque_continued_bed_kernel.py';assert sha(U)=='1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798';H={'__name__':'exact_prior_source_definitions'};exec(compile(U.read_bytes(),U.name,'exec'),H)
 kk=np.asarray(G['actual_old_ground_pressure_bezier_control_points'],dtype='f8');dates=np.arange(1.,840.01,.5);weights=H['eval_bezier'](kk,dates);assert hd(weights[::2])==G['actual_old_ground_pressure_values_sha256']
 t=[]
 for fan in(0,1):
  for j in range(len(off)-1):
   a=c[off[j]:off[j+1]].tolist();a=a if fan==0 else a[1:]+a[:1];t.extend([a[0],a[k],a[k+1]]for k in range(1,len(a)-1))
 t=np.asarray(t,dtype='i4');xx=B[t,:2].astype('f8');mask=np.all((xx.min(1)<=1.5)&(xx.max(1)>=-1.5),axis=1);t=t[mask];xx=xx[mask]
 a=xx[:,0];u=xx[:,1]-a;v=xx[:,2]-a;den=u[:,0]*v[:,1]-u[:,1]*v[:,0];assert np.all(np.abs(den)>1e-12)
 zb=B[t,2].astype('f8');zp=P[t,2].astype('f8')
 def for_date(f):
  pos=int(round((f-1)*2));assert dates[pos]==f;g=float(weights[pos]);z=zb+g*(zp-zb)
  def ground(q):
   q=np.asarray(q,dtype='f8').reshape(-1,2);assert np.max(abs(q))<=1.4;out=[]
   for j in range(0,len(q),256):
    w=q[j:j+256,None]-a[None];b=(w[:,:,0]*v[:,1]-w[:,:,1]*v[:,0])/den;d=(u[:,0]*w[:,:,1]-u[:,1]*w[:,:,0])/den
    m=(b>=-1e-9)&(d>=-1e-9)&(b+d<=1+1e-9);assert np.all(m.any(1));height=z[:,0]+b*(z[:,1]-z[:,0])+d*(z[:,2]-z[:,0]);out.append(np.max(np.where(m,height,-np.inf),axis=1))
   return np.concatenate(out)
  return ground,g
 return for_date
def verify_topology(v,F):
 edges={};adj=[set()for _ in v];tris=[[],[]];changed=[[],[]]
 for p in F:
  assert len(set(p))==len(p)
  for x,y in zip(p,p[1:]+p[:1]):edges.setdefault(tuple(sorted((x,y))),[]).append((x,y));adj[x].add(y);adj[y].add(x)
  for fan in (0,1):
   a=p if fan==0 else p[1:]+p[:1];tris[fan].extend([a[0],a[j],a[j+1]]for j in range(1,len(a)-1))
 assert all(len(k)==2 and k[0]==tuple(reversed(k[1]))for k in edges.values())and len(v)-len(edges)+len(F)==2
 done={0};todo=[0]
 while todo:
  i=todo.pop()
  for j in adj[i]-done:done.add(j);todo.append(j)
 assert len(done)==len(v)
 rows=[]
 for f in (0,1):
  idx=np.asarray(tris[f],dtype='i4');t=v[idx].astype('f8');cross=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);A=np.linalg.norm(cross,axis=1)*.5;new=np.any((idx<11)|(idx>=132),axis=1);roof=np.all((idx>=132)&(idx<132+132*30),axis=1)
  rows.append(dict(fan=f,actual_new_triangle_min_area=float(A[new].min()),actual_old_exact_upper_triangle_min_area=float(A[~new].min()),actual_new_roof_xy_min_double_area=float(cross[roof,2].min()),actual_signed_closed_source_volume=float(np.sum(np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])))/6)))
 return rows
def main(base,out):
 assert not out.exists();out.mkdir()
 matp=D/'actual-jac-integrated-root-crown-mature-f474-v1/actual-jac-integrated-root-crown-mature-f474-source-v1.json';mp=D/'actual-jac-integrated-root-crown-mature-f474-v1/actual-jac-integrated-root-crown-mature-f474-v1.npz'
 assert sha(matp)=='495d7d2d640d3a9c933121d8af3720d97b19d54ca4418ad4859054889553c10b'and sha(mp)=='498f1f97600563a2a2fe19cbf3a79b84e3ecd13359e88838db38192f315a157c'
 E=orig.binding(base,'jac');n=D/'actual-jac-merged-grounded-root-upper-host-source-v1/actual-jac-merged-grounded-root-upper-host-targets-v1.npz';assert sha(n)=='c5f01ca1edaa8ab45ee2048b7539ad94f272a30abd8a2b501252f1e419c990c3'
 with np.load(n,allow_pickle=False)as z:S={i:(z[f'axis_{i:04d}_dates'],z[f'axis_{i:04d}_rings'])for i in range(7)}
 dates=np.unique(np.concatenate([x[0]for x in S.values()]+[np.array([115,170,221,245,338,451,474],dtype='f4')])).astype('f4');G=soil()
 rows=[];arrays=[];F0=None;held=[]
 for t in dates:
  f=float(t);ground,w=G(f);v,F,r=model.roof_geometry(E,S,ground,f)
  if F0 is None:F0=F
  else:assert F==F0
  top=verify_topology(v,F);ok=all(a['actual_new_triangle_min_area']>1e-14 and a['actual_new_roof_xy_min_double_area']>0. and a['actual_signed_closed_source_volume']>0. for a in top)
  if not ok:held.append(dict(frame=f,actual_new_topology=top))
  mature=None
  if f==474.:
   with np.load(mp,allow_pickle=False)as z:
    old=z['vertices'];mature=float(np.max(np.abs(v.astype('f8')-old)));assert np.array_equal(v,old),(mature,hd(v),hd(old))
  rows.append(dict(frame=f,actual_soil_pressure=w,actual_new_topology=top,actual_mature_v3_coordinate_max_error=mature,actual_geometry_sha256=hd(v),actual_topology_gate_pass=ok,**r));arrays.append(v)
  print(f,'topology',ok,flush=True)
 a=np.asarray(arrays,dtype='f4');p=out/'actual-jac-integrated-root-crown-all-age-arrays-v1.npz';np.savez_compressed(p,dates=dates,vertices=a,faces_flat=np.asarray([j for f in F0 for j in f],dtype='i4'),face_offsets=np.r_[0,np.cumsum([len(f)for f in F0])].astype('i4'))
 j=out/'actual-jac-integrated-root-crown-all-age-source-v1.json';j.write_text(json.dumps(dict(scope='Candidate all actual source ring key dates integrated welded Jacaranda crown. Mature f474 byte replay, real physical stem age and delayed root arch with exact source terrain. New local triangle/XY roof orientation source gate, old upper original unmodified; full self/other wood between-date/optical held.',actual_source_mature_v3_sha256=sha(matp),actual_source_age_geometry_kernel_sha256=sha(Path(model.__file__)),actual_source_dates_count=len(dates),actual_new_topology_all_source_dates_pass=not held,actual_new_topology_held_rows=held,actual_source_numeric_archive_sha256=sha(p),actual_source_numeric_archive_bytes=p.stat().st_size,rows=rows),indent=2)+'\n');print(sha(j))
 if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
