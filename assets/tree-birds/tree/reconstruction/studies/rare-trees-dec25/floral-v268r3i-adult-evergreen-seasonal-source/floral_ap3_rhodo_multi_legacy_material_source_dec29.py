"""Actual Rhododendron f188 original legacy axis12 (parent11). Replace its
unqualified buried legacy curve neck with a candidate genuine parent material
aperture. The opening is determined by projection of the exact existing
child radius onto current parent surface, retaining the original path,
clock, terminal position and source radii. No new shoot, no free floating
collar. Only this new geometry's core contact can be considered; other
legacy surfaces, foliage, temporal/native and whole-life remain held."""
import numpy as np,math,json,hashlib,collections
from pathlib import Path
from plant_graph import graph,ArcPath
from vascular_skin_final import Skin
from animation_plan import branch_rows,evaluated_scalar_rows
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
D=Path(__file__).resolve().parent

def unit(x):
 x=np.asarray(x,float);return x/np.linalg.norm(x)
def ray_hits(origin,direction,tri):
 A=tri[:,0];e=tri[:,1]-A;f=tri[:,2]-A;h=np.cross(direction,f);den=np.einsum('ij,ij->i',e,h);good=np.abs(den)>1e-13;inv=np.divide(1,den,out=np.zeros_like(den),where=good);s=origin-A;u=inv*np.einsum('ij,ij->i',s,h);q=np.cross(s,e);v=inv*(q@direction);t=inv*np.einsum('ij,ij->i',f,q)
 return np.flatnonzero(good&(u>=-1e-10)&(v>=-1e-10)&(u+v<=1+1e-10)&(t>=0)),t

def source(axisid,frame=188):
 assert frame==188;slug='rhododendron-arboreum';cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug);W=np.asarray(skin.positions(frame));F=skin.faces;child=axes[axisid];parent=child.parent;assert parent==11 and axisid not in skin.plans and parent in skin.plans
 prior=json.load(open(D/'floral-ap3-rhodo-coherent-young-stage-f188-v3-dec28-proof.json'));old=next(x for x in prior['actual_visible_legacy_curve_source_rows']if x['axis']==axisid)
 L,H=branch_rows(child);front=evaluated_scalar_rows(L,frame);depth=evaluated_scalar_rows(H,frame);assert front==old['actual_original_length_scalar']==1. and depth==old['actual_original_depth_scalar'] and [child.birth,child.end]==[old['original_birth'],old['original_end']]
 assert phash(np.asarray(child.points))==old['actual_new_source_path_sha256'] and hashlib.sha256(np.asarray(child.radii,dtype='<f8').tobytes()).hexdigest()==old['actual_original_radii_sha256'] and old['actual_rigid_attachment_delta_m']==[0.,0.,0.]
 path=ArcPath(child.points,child.radii);U=skin.plans[parent]['us'];N=skin.plans[parent]['n'];ids={(k,c):j for j,(a,k,c)in enumerate(skin.descriptors)if a==parent};face_by={tuple(f):j for j,f in enumerate(F)};quads={}
 for k in range(len(U)-1):
  for c in range(N):
   d=(c+1)%N;key=((k,c),(k,d),(k+1,d),(k+1,c))
   if not all(x in ids for x in key):continue
   f=tuple(ids[x]for x in key);fid=face_by.get(f)
   if fid is not None:quads[k,c]=(fid,f)
 # Real parent skin, both quad diagonal evaluation independently gives
 # exact exit; use conservative larger station to seat physical free ring.
 T0=unit(np.asarray(child.points[1])-child.points[0]);P0=np.asarray(child.points[0]);hits=[];planes=[]
 for diag in(0,1):
  ix=[];fc=[]
  for key,(fid,f) in quads.items():
   ts=((f[0],f[1],f[2]),(f[0],f[2],f[3]))if diag==0 else((f[0],f[1],f[3]),(f[1],f[2],f[3]));ix.extend(ts);fc.extend([key,key])
  tri=W[ix];h,dist=ray_hits(P0,T0,tri);assert len(h);i=min(h,key=lambda j:dist[j]);key=fc[i];hits.append((float(dist[i]),key));planes.append((tri,fc))
 # Actual first source segment supports projection; no extrapolated child
 # centre before crossing its original path. ArcPath thereafter retained.
 dist=max(x[0]for x in hits);assert dist<np.linalg.norm(np.asarray(child.points[1])-P0);cross=dist/path.length;_,_,r=path.at(cross);radius=r*depth
 # At the derived physical neck station sample the same actual native
 # pre-taper section (native tip profile =1 until .60).
 u=(dist+radius*1.5)/path.length;Q,T,R=path.at(u);Q=np.asarray(Q);T=unit(T);R*=depth;assert u<.6
 X=unit(np.cross(T,np.array((0.,0.,1.)))) if abs(T[2])<.9 else unit(np.cross(T,np.array((0.,1.,0.))));Y=unit(np.cross(T,X));samples=[];material=set()
 for j in range(16):
  phi=2*math.pi*j/16;q=Q+R*(math.cos(phi)*X+math.sin(phi)*Y);row=[]
  for tri,fc in planes:
   h,t=ray_hits(q,-T,tri);assert len(h);i=min(h,key=lambda j:t[j]);row.append((float(t[i]),fc[i]));material.add(fc[i])
  samples.append(row)
 # Exact minimum containing rectangular material chart, preserving all
 # edges and actual source vertices. No crossing another real aperture.
 k0=min(k for k,c in material);k1=max(k for k,c in material)+1;center=hits[0][1][1];cols=[((c-center+N//2)%N)-N//2 for k,c in material];c0=min(cols);c1=max(cols)+1
 patchkeys=[(k,(center+c)%N)for k in range(k0,k1)for c in range(c0,c1)];assert all(key in quads for key in patchkeys),'actual neck material overlaps existing branch aperture; held'
 removed={quads[key][0]for key in patchkeys};p=[ids[k0,(center+c)%N]for c in range(c0,c1+1)]+[ids[k,(center+c1)%N]for k in range(k0+1,k1+1)]+[ids[k1,(center+c)%N]for c in range(c1-1,c0-1,-1)]+[ids[k,(center+c0)%N]for k in range(k1-1,k0,-1)]
 # Keep all actual outer material boundary vertices. Interior obsolete
 # parent vertices removed only from the indexed surface, not source data.
 # Original path samples outside material opening plus exact tip.
 arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.asarray(child.points),axis=0),axis=1))]/path.length
 samples_u=[u]+[float(x)for x in arc if u<x<=front+1e-12];assert abs(samples_u[-1]-1)<1e-9
 profile=np.array(((0.,1.),(.60,1.),(.80,.95),(.90,.75),(.96,.42),(.985,.19),(1.,.085)))
 vertices=[tuple(x)for x in W];rings=[];old_X=X
 for k,s in enumerate(samples_u):
  C,t0,r0=path.at(s);C=np.asarray(C);t0=unit(t0);x=unit(old_X-t0*(old_X@t0));y=unit(np.cross(t0,x));old_X=x;r=r0*depth*float(np.interp(s,profile[:,0],profile[:,1]));ring=[]
  for h in range(16):
   phi=2*math.pi*h/16;ring.append(len(vertices));vertices.append(tuple(C+r*(math.cos(phi)*x+math.sin(phi)*y)))
  rings.append(ring)
 a=Q;z=rings[0];start=max(range(len(z)),key=lambda i:float(unit(np.asarray(vertices[z[i]])-a)@unit(W[p[0]]-a)));z=z[start:]+z[:start];m=len(p);n=len(z);j=k=0;G=[]
 while j<m or k<n:
  a=p[j%m];b=z[k%n];jn=(j+1)*n;kn=(k+1)*m
  if j<m and k<n and jn==kn:G.append((a,p[(j+1)%m],z[(k+1)%n],b));j+=1;k+=1
  elif j<m and(k==n or jn<kn):G.append((a,p[(j+1)%m],b));j+=1
  else:G.append((a,z[(k+1)%n],b));k+=1
 for A,B in zip(rings,rings[1:]):
  for k in range(16):G.append((A[k],A[(k+1)%16],B[(k+1)%16],B[k]))
 # Distal cap follows the exact original tip center, no artificial spike.
 cap=len(vertices);vertices.append(tuple(child.points[-1]));G.extend((rings[-1][k],rings[-1][(k+1)%16],cap)for k in range(16))
 meta=dict(original_axis=axisid,parent=parent,original_station=child.station,original_clock=[child.birth,child.end],native_depth_scalar=depth,original_path_sha256=old['actual_new_source_path_sha256'],actual_ray_exit_m=hits,actual_first_free_ring_u=u,actual_first_free_radius_m=R,actual_original_outer_points_u=samples_u,actual_material_samples=samples,actual_patch_material_keys=patchkeys,actual_patch_face_ids=sorted(removed),actual_original_tip_m=list(child.points[-1]),actual_material_boundary=p,actual_material_face_chart=[dict(face=quads[k,(center+c)%N][0],vertices=list(quads[k,(center+c)%N][1]),chart=[(c,k),(c+1,k),(c+1,k+1),(c,k+1)])for k in range(k0,k1)for c in range(c0,c1)],actual_material_first_free_tangent=T.tolist())
 return W,F,np.asarray(vertices),G,removed,meta
