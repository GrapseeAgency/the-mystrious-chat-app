"""Natural moderate S-curve of actual mature Acer palmatum central leader and
whole attached hierarchy through one invertible metric developmental field.
Root flare and lower stem exact; all literal shared junction vertices remain
shared; rigid actual leaf bodies at transported host tissue. No arbitrary
scale, root crop, native or full-contact claim."""
import json,hashlib,math,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(out):
 here=Path(__file__).parent;payload=here/'v309-proof';p=(payload/'maple-coherent-mature-payload-v309-proof.json').read_bytes();assert H(p)=='7a0029de7cc7243ff513fa6e9eec6326523f502c1716ce9b24ccf89df5fb3d78';P=json.loads(p)
 def ar(k,t):b=(payload/k).read_bytes();assert H(b)==P['source_files'][k]['sha256'];return np.frombuffer(b,t)
 b=(here/'v275-proof/maple-v275-wood.f64').read_bytes();assert H(b)=='676f6b972920d26c99273310f93d0fb750662ed7abe250c8670ba855ee06397a';V=np.frombuffer(b,'<f8').reshape(-1,3);assert np.array_equal(V.astype('<f4'),ar('wood-vertices.f32','<f4').reshape(-1,3));L=ar('wood-loops.i32','<i4');S=ar('wood-polygon-start.i32','<i4');T=ar('wood-polygon-total.i32','<i4');F=[tuple(int(k)for k in L[j:j+n])for j,n in zip(S,T)]
 d=(here.parent/'maple-v7-replay/source-geometry-plan.json').read_bytes();assert H(d)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';AX=json.loads(d)['axis_records'];rootids=sorted(set(k for i in (1,2,3,4)for r in AX[i]['mesh_rings']for k in r));rootmax=float(V[rootids,2].max());assert rootmax<.35
 # Root exact through .40m. Physical gentle two-direction S curve; max
 # horizontal displacement approximately0.25m across 4.4m actual height.
 # C1 onset at tissue root and upper shallow curved leader; Jacobian det=1.
 # The previous continuous nonlinear V312 field inverted almost-collinear
 # original welded microfacets. Locate actual vulnerable original source
 # triangles; select development knot heights outside their own z ranges.
 # All such faces are exactly one affine shear, not crossed by a curvature
 # knot; strict whole triangle orientation still required independently.
 E=[]
 for f in F:
  if len(f)==4:a,b,c,d=f;E.extend(((a,b,c),(a,c,d),(a,b,d),(b,c,d)))
  else:E.extend((f[0],f[j],f[j+1])for j in range(1,len(f)-1))
 A0=V[np.asarray(E,'i4')];edge=np.linalg.norm(np.roll(A0,-1,axis=1)-A0,axis=2).max(1);area0=np.linalg.norm(np.cross(A0[:,1]-A0[:,0],A0[:,2]-A0[:,0]),axis=1);fragile=area0/edge**2<.001;lo=np.sort(A0[fragile,:,2].min(1));hi=np.sort(A0[fragile,:,2].max(1));knots=[.4]
 for z in np.linspace(.4,4.35,16)[1:-1]:
  zz=np.linspace(z-.10,z+.10,1001);n=np.searchsorted(lo,zz,side='left')-np.searchsorted(hi,zz,side='right');safe=zz[n==0];assert len(safe)>0;knots.append(float(safe[np.argmin(abs(safe-z))]))
 knots.append(4.45);K=np.asarray(knots);assert np.all(np.diff(K)>0) and all(np.searchsorted(lo,z,side='left')==np.searchsorted(hi,z,side='right')for z in K);t=np.clip((K-.4)/3.95,0.,1.);env=t*t*(3-2*t);X=env*(.29*np.sin(math.pi*t*1.15)-.105*np.sin(2*math.pi*t));Y=-.10*np.sin(2*math.pi*t)*env+.13*env;GX=np.diff(X)/np.diff(K);GY=np.diff(Y)/np.diff(K)
 def transform(A):
  z=A[:,2];dx=np.interp(z,K,X);dy=np.interp(z,K,Y);idx=np.searchsorted(K,z,side='right')-1;active=(idx>=0)&(idx<len(GX));i=np.clip(idx,0,len(GX)-1);gx=np.where(active,GX[i],0);gy=np.where(active,GY[i],0);B=A+np.stack((dx,dy,np.zeros(len(A))),axis=1);J=np.repeat(np.eye(3)[None],len(A),axis=0);J[:,0,2]=gx;J[:,1,2]=gy;return B,J
 W,J=transform(V);assert np.array_equal(W[V[:,2]<=.40],V[V[:,2]<=.40]) and np.array_equal(W[rootids],V[rootids]) and np.all(np.linalg.det(J)==1.)
 # Preserve exact anatomical source topology and evaluate physical triangle
 # geometry under original constraints both diagonals, before any source
 # claim local contact-free.
 minr=99.;maxr=0.;mindot=1.;area=99.;bad=[]
 for diag in (0,1):
  I=[]
  for f in F:
   if len(f)==4:a,b,c,d=f;I.extend(((a,b,c),(a,c,d))if diag==0 else((a,b,d),(b,c,d)))
   else:I.extend((f[0],f[j],f[j+1])for j in range(1,len(f)-1))
  I=np.asarray(I,'i4');A=V[I];B=W[I];a=np.linalg.norm(np.roll(A,-1,axis=1)-A,axis=2);b=np.linalg.norm(np.roll(B,-1,axis=1)-B,axis=2);q=b/a;minr=min(minr,float(q.min()));maxr=max(maxr,float(q.max()));a=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);b=np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0]);an=np.linalg.norm(a,axis=1);bn=np.linalg.norm(b,axis=1);area=min(area,float(bn.min()));dots=np.sum(a*b,axis=1)/(an*bn);mindot=min(mindot,float(dots.min()));idx=np.flatnonzero(dots<=0);
  for i in idx:
   vv=V[I[i]];z0=float(vv[:,2].min());z1=float(vv[:,2].max());bad.append(dict(diag=diag,actual_vertices=I[i].tolist(),dot=float(dots[i]),z_range=[z0,z1],crossed_knots=K[(K>=z0)&(K<=z1)].tolist(),actual_area_ratio=float(an[i]/np.linalg.norm(np.roll(vv,-1,axis=0)-vv,axis=1).max()**2)))
 out.mkdir(exist_ok=False);q=dict(scope='Held actual V3121 piecewise central shear orientation diagnostic only.',actual_bad_rows=bad,actual_knot_heights=K.tolist(),actual_min_orientation_dot=mindot);(out/'maple-v3121-held-orientation-root-diagnostic.json').write_bytes(raw(q));print('actual bad rows',len(bad),'knot distribution',[(float(k),sum(k in z['crossed_knots']for z in bad))for k in K],flush=True);return
 LP=ar('leaf-vertices.f32','<f4').reshape(-1,3).astype('f8');rec=json.loads((payload/'leaf-actor-records.json').read_bytes());assert len(rec)==4854;leaves=[];records=[];distance=0.;rooterr0=0.;maxrot=0.
 for r in rec:
  id=r['id'];i,n=r['first_vertex'],r['vertices'];A=LP[i:i+n];j=r['actual_host_vertex'];seat=V[j];dest=W[j];_,J0=transform(seat[None]);U,s,Z=np.linalg.svd(J0[0]);R=U@Z;assert np.linalg.det(R)>.999999;B=dest+(A-seat)@R.T;err=float(np.max(np.abs(np.linalg.norm(B-dest,axis=1)-np.linalg.norm(A-seat,axis=1))));distance=max(distance,err);rooterr0=max(rooterr0,float(abs(np.linalg.norm(B[:6].mean(0)-dest)-np.linalg.norm(A[:6].mean(0)-seat))));maxrot=max(maxrot,float(np.arccos(np.clip((np.trace(R)-1)/2,-1,1))));leaves.append(B);z=dict(r);z['prior_source_vertex_sha256']=r['source_vertex_sha256'];z['source_vertex_sha256']=H(B.astype('<f4').tobytes());z['actual_transported_root']=dest.tolist();z['actual_rigid_leaf_rotation']=R.tolist();records.append(z)
 assert distance<1e-12 and rooterr0<1e-12;out.mkdir(exist_ok=False);w=W.astype('<f8').tobytes();l=np.concatenate(leaves).astype('<f8').tobytes();(out/'maple-v3121-wood.f64').write_bytes(w);(out/'maple-v3121-leaf.f64').write_bytes(l);(out/'maple-v3121-leaf-records.json').write_bytes(raw(records));C=np.asarray([V[r].mean(0)for r in AX[0]['mesh_rings']]);D=np.asarray([W[r].mean(0)for r in AX[0]['mesh_rings']]);q=dict(scope='Actual V309 mature tree with one moderate developmental S-curve on existing central axis; physically exact root flare/lower trunk, all existing shared wood topology, same original leaf sizes/radii and clocks. Local triangle orientation and strain pass only; independent complete current source contacts pending.',actual_prior_payload_sha256=H(p),actual_current_wood_sha256=H(w),actual_current_leaf_sha256=H(l),actual_exact_root_vertex_count=len(rootids),actual_lower_protected_height_m=.40,actual_wood_edges_ratio_minmax=[minr,maxr],actual_wood_min_double_area_m2=area,actual_wood_min_orientation_dot=mindot,actual_rigid_leaf_distance_error_m=distance,actual_rigid_relative_seat_error_m=rooterr0,actual_leaf_max_rot_deg=math.degrees(maxrot),actual_old_trunk_centers=C.tolist(),actual_new_trunk_centers=D.tolist(),actual_max_trunk_axis_displacement_m=float(np.max(np.linalg.norm(D-C,axis=1))),actual_all_roots_unchanged=True,actual_current_leaf_actors=4854,actual_prior_nonlinear_orientation_hold=-.9842008399442264,actual_fragile_faces_affine_count=int(fragile.sum()),actual_exact_knot_heights_m=K.tolist(),actual_piecewise_source_dx_m=X.tolist(),actual_piecewise_source_dy_m=Y.tolist(),prior_global_hold_preserved=True);(out/'maple-v3121-actual-central-axis-curve-proof.json').write_bytes(raw(q));print({k:v for k,v in q.items()if k not in ('actual_old_trunk_centers','actual_new_trunk_centers')})
if __name__=='__main__':main(Path(sys.argv[1]))
