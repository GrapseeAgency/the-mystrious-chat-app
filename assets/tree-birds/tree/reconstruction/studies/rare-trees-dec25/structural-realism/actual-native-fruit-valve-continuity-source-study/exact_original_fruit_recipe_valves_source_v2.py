"""Exact original fruit-recipe/actual native census source linkage.
No native .blend decode; original body coordinates evaluated from the
pinned existing fruit_shape source and species settings. Full old native
topology indices/face offsets are independently matched from actual prior
native census. Exact actual native body bytes, full old seam tube position
bytes and mesh/owner runtime readback remain required before native author.
"""
from pathlib import Path
import ast,hashlib,json,math,random,sys,collections,numpy as np
AUTHOR='7fa6aea85a77d03c1e3a31a2ee1fb62489fa7381c3a58ddd4e65281a4c747837'
PIN={
 'jac':('cerrado-jacaranda-study/specimen.json','03dfda00ed5fc1269b7255455e7bd1b78a3453370a2580f85f0e4a139c2620b3','30a36330eeb50364ae39e883975a10b098a766c250b7d623fbeff3651cb8d890'),
 'silk':('persian-silk-tree/specimen.json','33ab9d24ab8fcbfc092c5dd90f73427e82f6cca03d02cd85b7dd24c75d473b67','64d3673b6ed74d02276c97aca97b8d8b6feba7aaad6f5d1f42172019aa5a320d')}
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def sm(t):t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
class SourceRecipeCapture:
 """Existing original source's pre-mesh pure body coordinates and exact
 old source tube topology; seam centerline source data only, NOT synthetic
 seam tube surface points masquerading as actual native bytes."""
 def __init__(self):self.p=[];self.f=[];self.m=[];self.tubes=[]
 def face(self,poly,mat):self.f.append(tuple(poly));self.m.append(mat)
 def tube(self,path,radii,N=6,mat=0,ripple=0):
  p0=len(self.p);self.p.extend([None]*(len(path)*N));self.tubes.append(dict(first_original_vertex=p0,station_centerline_xyz_m=np.array(path,dtype='f8').tolist(),original_source_radii_m=radii,sides=N))
  for i in range(len(path)-1):
   for j in range(N):
    k=(j+1)%N;self.face((p0+i*N+j,p0+i*N+k,p0+(i+1)*N+k,p0+(i+1)*N+j),mat[i]if isinstance(mat,list)else mat)
  self.face(tuple(p0+k for k in reversed(range(N))),mat[0]if isinstance(mat,list)else mat)
  self.face(tuple(p0+(len(path)-1)*N+k for k in range(N)),mat[-1]if isinstance(mat,list)else mat)
def original(base,sp,var):
 a=base/'author_native_tree.py';spec=base/PIN[sp][0];c=base/'structural-realism/actual-seasonal-organ-continuity-study/actual-seasonal-census-v2-attempt1'/(sp+'.json')
 assert sha(a)==AUTHOR and sha(spec)==PIN[sp][1] and sha(c)==PIN[sp][2]
 Q=read(spec);fl=next(x for x in ast.parse(a.read_text()).body if isinstance(x,ast.FunctionDef)and x.name=='fruit_shape')
 e=dict(G=SourceRecipeCapture,Q=Q,H=Q['habit'],A=sp=='silk',random=random,sin=math.sin,cos=math.cos,pi=math.pi,W=2*math.pi,V=lambda x:np.asarray(x,dtype='f4'))
 exec(compile(ast.Module(body=[fl],type_ignores=[]),'exact-pinned-native-fruit-recipe','exec'),e)
 g,L=e['fruit_shape'](var);v=np.asarray(g.p[:196],dtype='f4').reshape(14,14,3)
 assert len(g.p)==252 and len(g.f)==234 and len(g.tubes)==2 and all(x is None for x in g.p[196:])
 C=np.array([j for f in g.f for j in f],dtype='i4');F=np.array([0]+list(np.cumsum([len(f)for f in g.f])),dtype='i4')
 cc=read(c);key='Dry actual '+('legume'if sp=='silk'else'capsule')+' '+str(var);actual=cc['actual_old_fruit_donor_geometries'][key]
 assert actual['counts']==[len(g.p),len(g.f),len(C)] and actual['corner_sha256']==hd(C)and actual['face_offset_sha256']==hd(F)
 assert np.all(v.reshape(-1,3).min(0)>=np.array(actual['actual_local_bounds_m'][0])-1.e-7)and np.all(v.reshape(-1,3).max(0)<=np.array(actual['actual_local_bounds_m'][1])+1.e-7)
 assert all(g.m[i]==0 for i in range(13*14)) and all(g.m[i]==1 for i in range(13*14,len(g.m)))
 return v,g,L,actual,cc
def local_mesh(v,sp,sign):
 # Exact original half exterior: each old face belongs exactly one of
 # the two valves. Duplicate only shared seam boundary vertices, never
 # inflate/replace the old body's outer dimensions at phase0.
 K=np.arange(8) if sign>0 else np.array([7,8,9,10,11,12,13,0])
 out=v[:,K].astype('f8');center=.5*(v[:,0].astype('f8')+v[:,7].astype('f8'))
 axis=(out-center[:,None,:]);inner_scale=(.955,.86)if sp=='jac'else(.982,.91)
 # Thin inner surface derived from measured outer half. The shell
 # thickness shrinks toward ends naturally, not a flat interior cap.
 inside=out.copy();inside[:,:,0]=center[:,None,0]+axis[:,:,0]*inner_scale[0];inside[:,:,2]=center[:,None,2]+axis[:,:,2]*inner_scale[1]
 p=np.concatenate([out.reshape(-1,3),inside.reshape(-1,3)]);m=14*8
 # Original source outer face order is preserved for both sign halves.
 f=[];mat=[];old_faces=[]
 def face(row,kind):f.append(tuple(row));mat.append(kind)
 for i in range(13):
  for j in range(7):
   a=i*8+j;b=a+1;c=a+9;d=a+8
   face((a,b,c,d),0);face((m+d,m+c,m+b,m+a),1)
   old_faces.append(i*14+int(K[j]))
 # Boundary walls follow consistent reversed exterior edge orientation.
 for j in range(7):
  a=j;b=j+1;face((b,a,m+a,m+b),2)
  a=13*8+j;b=a+1;face((a,b,m+b,m+a),2)
 for i in range(13):
  a=i*8;b=a+8;face((a,b,m+b,m+a),2)
  a=i*8+7;b=a+8;face((b,a,m+a,m+b),2)
 ids=np.array([14*i+j for i in range(14)for j in K],dtype='i4')
 # Actual exact old ribbon face order is inward for the pinned
 # original source recipe (+Y along the keel, positive angular direction
 # +Z from +X). New additive valve solid needs positive signed volume,
 # so reverse all candidate shell winding without moving old exterior
 # coordinates or changing old source file. Hold the v1 inward result.
 return p,np.array(f,dtype='i4')[:,::-1].copy(),np.array(mat,dtype='i4'),ids,old_faces,center
def opened(p,center,phase,sign,sp):
 # Source-station-preserving curved opening: both valves keep a common,
 # strictly increasing y coordinate per station. The basal station is
 # the exact old root; upper/lower transverse shapes remain fixed.
 t=np.arange(14)/13.;ph=float(sm(phase))
 # Jac has thicker woody valved mouth; Albizia thinner strap valve and
 # more distal compliant curvature. This is explicit model choice, not
 # measured species-specific dehiscence rate/angle.
 th=np.deg2rad((28. if sp=='jac' else 17.)*ph)*sm(t/(.31 if sp=='jac'else .53))
 cy=center[:,1];cz=center[:,2]
 y=cy*np.cos(th);z=cz*np.cos(th)+sign*cy*np.sin(th)
 x=p.reshape(2,14,8,3).copy()
 x[:,:,:,1]=y[None,:,None];x[:,:,:,2]+=((z-cz)[None,:,None])
 if phase==0:return p.copy(),center.copy(),th
 assert np.array_equal(x[:,0],p.reshape(2,14,8,3)[:,0]) and np.all(np.diff(y)>0.)
 return x.reshape(-1,3),np.column_stack([center[:,0],y,z]),th
def topo(f,p):
 E=collections.defaultdict(list)
 for i,row in enumerate(f):
  assert len(set(row))==len(row)
  for a,b in zip(row,np.roll(row,-1)):E[tuple(sorted([int(a),int(b)]))].append((int(a),int(b)))
 assert all(len(z)==2 and z[0]==z[1][::-1]for z in E.values())
 # One closed orientable genus-0 shell per anatomical valve.
 assert len(p)-len(E)+len(f)==2
 T0=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]);T1=np.concatenate([f[:,[1,2,3]],f[:,[1,3,0]]]);Ts=[T0,T1];ns=[];ar=[];vol=[]
 for T in Ts:
  w=p[T];n=np.cross(w[:,1]-w[:,0],w[:,2]-w[:,0]);areas=np.linalg.norm(n,axis=1);assert float(areas.min())>1.e-11
  v=float(np.einsum('ij,ij->i',w[:,0],np.cross(w[:,1],w[:,2])).sum()/6.);assert v>0.
  ns.append(n);ar.append(float(areas.min()));vol.append(v)
 return Ts,ns,dict(points=len(p),faces=len(f),undirected_manifold_edges=len(E),euler_characteristic=2,minimum_basis_triangle_double_area_m2=min(ar),actual_both_basis_fan_outward_positive_signed_volume_m3=vol)
def sweep(v,sp):
 halves=[local_mesh(v,sp,s)for s in (1,-1)]
 used=[];models=[]
 for p,f,m,ids,old,c in halves:
  T,n,r=topo(f,p);used+=old
  assert np.array_equal(p[:len(ids)].astype('f4'),v.reshape(-1,3)[ids])
  models.append((T,n,r))
 assert sorted(used)==list(range(182)) and len(set(used))==182
 # Independent cross-section separation bound across all linearly
 # interpolated slabs: both valves share station y and are piecewise
 # linear in the original face quads. At every station, all upper
 # tissue lies at/above its seam plane, all lower at/below. Separation
 # is strictly positive in every non-root station of the open stage;
 # no triangle cross-valve collision away from shared rooted seam.
 phases=np.linspace(0.,1.,41);results=[]
 for ph in phases:
  z=[]
  for side,base,model in zip((1,-1),halves,models):
   p,f,mat,ids,old,c=base;Ts,ns,A=model;xx,ctr,theta=opened(p,c,float(ph),side,sp);oldx=p.reshape(2,14,8,3);newx=xx.reshape(2,14,8,3)
   assert np.array_equal(newx[:,0],oldx[:,0])
   signed=side*(newx[:,:,:,2]-ctr[None,:,None,2]);assert float(signed.min())>-1.e-8
   a0=[];n0=[];vv=[]
   for T,n_old in zip(Ts,ns):
    q=xx[T];nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);area=np.linalg.norm(nn,axis=1);orig=np.linalg.norm(n_old,axis=1);dots=(nn*n_old).sum(1)/(area*orig)
    assert np.all(area>orig*.12) and np.all(dots>.20)
    volume=float(np.einsum('ij,ij->i',q[:,0],np.cross(q[:,1],q[:,2])).sum()/6.);assert volume>0.
    a0.append(float((area/orig).min()));n0.append(float(dots.min()));vv.append(volume)
   z.append((xx,ctr,theta,min(a0),min(n0),float(signed.min()),vv))
  assert np.array_equal(z[0][1][:,1],z[1][1][:,1]) and np.all(np.diff(z[0][1][:,1])>0)
  sep=z[0][1][:,2]-z[1][1][:,2];assert sep[0]==0 and np.all(sep[1:]>=0)
  if ph>0:assert np.all(sep[1:]>0)
  results.append(dict(phase=float(ph),source_hinge_all_old_outer_first_ring_fixed=True,same_station_y_strict_monotone=True,actual_upper_lower_seam_nonroot_station_minimum_gap_m=float(sep[1:].min()),actual_distal_gap_m=float(sep[-1]),source_tri_fan_min_area_ratio=min(z[0][3],z[1][3]),source_tri_fan_min_normal_cosine=min(z[0][4],z[1][4]),minimum_upper_lower_signed_station_halfspace_m=min(z[0][5],z[1][5]),actual_both_sampled_fan_positive_solid_volume_m3=z[0][6]+z[1][6]))
 return halves,models,results
def main(base,sp):
 rows=[]
 for var in range(2):
  v,g,L,a,c=original(base,sp,var);halves,models,results=sweep(v,sp)
  out=[]
  for s,d,m in zip((1,-1),halves,models):
   p,f,mat,ids,old,center=d;T,n,top=m
   out.append(dict(valve_sign=s,old_exterior_vertex_indices=ids.tolist(),old_exterior_original_face_indices=old,new_closed_local_valve_xyz_m=p.astype('f4').tolist(),new_local_valve_quads=f.tolist(),new_material_class=mat.tolist(),candidate_local_topology=top,old_outer_exact_recipe=True))
  rows.append(dict(variant=var,actual_native_old_full_donor_position_sha256=a['positions_sha256'],actual_native_old_topology_corner_sha256=a['corner_sha256'],actual_native_old_topology_face_offset_sha256=a['face_offset_sha256'],exact_pinned_original_recipe_body_xyz_float32_sha256=hd(v),exact_pinned_original_recipe_body_xyz_m=v.tolist(),actual_full_old_native_topology_census_equal=True,old_native_full_body_coordinate_byte_equality_not_yet_read_back=True,old_native_original_seam_tube_source_centerlines=g.tubes,old_native_full_seam_tube_actual_position_bytes_not_yet_replayed=True,source_recipe_native_fruit_length_m=L,new_two_actual_source_recipe_valves=out,source_sampled_local_opening_checks=results))
 return dict(scope='Actual native old donor topology census exact (all 252 vertices/234 old faces/936 corners, full old topology fingerprints). Old exterior position forecast evaluated from exact pinned original author recipe and native species config. Two genuine outer-half+inner-wall manifold source valves, root attachment station retained, sampled outward positive signed volume for both fans, and local half-space separation; source formula not actual native old coordinate readback or scene collision. Original raised seam tube source path retained separately, exact actual tube surface proof needed before author.',species_slug=sp,source_author_script_sha256=AUTHOR,exact_source_specimen_sha256=PIN[sp][1],exact_evidence_actual_native_old_fruit_census_sha256=PIN[sp][2],source_master_sha256=c['source_master_sha256'],source_author_receipt_sha256=c['source_author_sha256'],actual_native_old_two_variants_body_recipe_valve_rows=rows,actual_all_182_old_recipe_outer_face_geometries_retained=True,actual_old_recipe_inward_winding_v1_held_new_valve_outward_orientation_corrected=True,actual_native_old_donor_full_geometry_future_gate_required=True,actual_source_no_native_decompression_or_launch=True)
if __name__=='__main__':
 assert len(sys.argv)==3 and sys.argv[2]in PIN
 print(json.dumps(main(Path(sys.argv[1]),sys.argv[2]),ensure_ascii=False,separators=(',',':')))
