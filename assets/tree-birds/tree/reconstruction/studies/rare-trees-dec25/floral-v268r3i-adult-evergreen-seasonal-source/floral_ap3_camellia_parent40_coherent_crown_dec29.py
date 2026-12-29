"""Coherent larger actual Cam f188 crown, parent10 exact qualified group
and second original parent40 five legacy branches41/42/49/56/63 plus 21
original donor actors. Preserve original growth clocks/paths and first
qualified group. All actual material apertures derived physically from
current original parent surface, existing 42 actor identities preserved.
No native/full lifecycle acceptance claim."""
import json,hashlib,math,collections,numpy as np
from pathlib import Path
from plant_graph import ArcPath,living_mount_site
from animation_plan import branch_rows,evaluated_scalar_rows
from floral_ap3_camellia_parent10_five_legacy_crown_dec29 import context
from floral_ap3_camellia_coherent_young_stage_source_v6_dec28 import donor
from floral_ap3_camellia_parent10_final_foliage_source_dec29 import source as previous
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from floral_ap3_rhodo_multi_legacy_material_source_dec29 import ray_hits,unit
from floral_ap3_rhodo_constrained_material_annulus_dec29 import annulus
from floral_ap3_camellia_live_owner_mount_table_dec28 import ray
from floral_ap3_camellia_terminal_woody_neck_dec28 import taper_existing_tube
D=Path(__file__).resolve().parent;AXES=(41,42,49,56,63);IDS=(27,*range(2209,2229))
def attach(C,H,axes,axisid,rings,u13,f=188):
 a=axes[axisid];assert a.parent==40;path=ArcPath(a.points,a.radii);l,d=branch_rows(a);front=evaluated_scalar_rows(l,f);depth=evaluated_scalar_rows(d,f);assert front==1.;legacy=dict(actual_new_source_path_sha256=phash(a.points),actual_original_radii_sha256=hashlib.sha256(np.asarray(a.radii,dtype='<f8').tobytes()).hexdigest())
 face_by={tuple(x):j for j,x in enumerate(H)};quads={}
 for k in range(len(u13)-1):
  for c in range(16):
   q=(c+1)%16;F=(int(rings[k,c]),int(rings[k,q]),int(rings[k+1,q]),int(rings[k+1,c]));
   if F in face_by:quads[k,c]=(face_by[F],F)
 planes=[];exits=[];P=np.asarray(a.points);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
 for diag in (0,1):
  ts=[];keys=[]
  for key,(fid,F) in quads.items():
   tri=((F[0],F[1],F[2]),(F[0],F[2],F[3]))if diag==0 else((F[0],F[1],F[3]),(F[1],F[2],F[3]));ts.extend(tri);keys.extend((key,key))
  V=C[ts];planes.append((V,keys));hits=[]
  for k in range(len(P)-1):
   v=P[k+1]-P[k];length=np.linalg.norm(v);t=unit(v);h,dist=ray_hits(P[k],t,V)
   hits.extend((float(arc[k]+dist[j]),keys[j])for j in h if dist[j]<=length+1e-10)
  assert hits;exits.append(min(hits))
 # Distinct biological developmental seat: advance along original child
 # centerline to actual fixed fan0 material exit. Develop coherent neck
 # circumferential sectors in the *parent chart*, not independent backward
 # rays which folded across the curved parent. Each sector is solved to
 # its actual physical projected radius using true parent triangle surface.
 distance=max(x[0]for x in exits);q,t,r=path.at(distance/path.length);u=(distance+1.5*r*depth)/path.length;assert u<.60;Q,T,root=path.at(u);Q=np.asarray(Q);T=unit(T);original_radius=root*depth;X=unit(np.cross(T,np.array((0.,0.,1.))))if abs(T[2])<.9 else unit(np.cross(T,np.array((0.,1.,0.))));Y=unit(np.cross(T,X))
 # True original source parent station radius at this physical date;
 # original graph requires child base thinner than .57 parent radius.
 j0=max(j for j,x in enumerate(u13)if x<=a.station);j1=min(j for j,x in enumerate(u13)if x>=a.station);t=(a.station-u13[j0])/(u13[j1]-u13[j0])if j0!=j1 else 0.;pr=(1-t)*C[rings[j0]]+t*C[rings[j1]];pc=pr.mean(0);parent_radius=float(np.min(np.linalg.norm(pr-pc,axis=1)));neck=min(original_radius,.57*parent_radius);assert neck>1e-7
 k0,cbase=exits[0][1];material_face=quads[k0,cbase][1];vertex=C[list(material_face)];origin=np.asarray(path.at(exits[0][0]/path.length)[0]);triangles0=((0,1,2),(0,2,3));coords=np.asarray(((0.,k0),(1.,k0),(1.,k0+1),(0.,k0+1)));sol=[]
 for t0 in triangles0:
  A,B,D=[vertex[j]for j in t0];M=np.column_stack((B-A,D-A));x,y=np.linalg.lstsq(M,origin-A,rcond=None)[0];p0=A+M@np.asarray((x,y));err=float(np.linalg.norm(p0-origin))
  if min(x,y,1-x-y)>=-1e-7:sol.append((err,t0,x,y,p0))
 err,t0,x,y,origin=min(sol,key=lambda a:a[0]);assert err<1e-7;uc=coords[list(t0)];center=uc[0]+x*(uc[1]-uc[0])+y*(uc[2]-uc[0]);J=np.column_stack((vertex[t0[1]]-vertex[t0[0]],vertex[t0[2]]-vertex[t0[0]]))@np.linalg.inv(np.column_stack((uc[1]-uc[0],uc[2]-uc[0])));project=np.stack((X@J,Y@J));assert np.linalg.det(project)>1e-12
 def surface(q):
  x,y=map(float,q);c=math.floor(x);k=math.floor(y);alpha=x-c;beta=y-k;key=(k,(cbase+c)%16)
  if key not in quads:return None,key
  P0=C[list(quads[key][1])];v=(1-alpha)*P0[0]+(alpha-beta)*P0[1]+beta*P0[2] if beta<=alpha else (1-beta)*P0[0]+alpha*P0[2]+(beta-alpha)*P0[3]
  return v,key
 def radius(v):
  d=v-origin;return float(np.linalg.norm(d-T*(d@T)))
 I=[];rim=[];material=set();sector_meta=[]
 for j in range(16):
  phi=2*math.pi*j/16;d=np.linalg.solve(project,np.array((math.cos(phi),math.sin(phi))));lo=0.;hi=neck/4
  # Locate first actual local material crossing, not a secondary back-side
  # ray: march no farther than 2x target radius in the local metric.
  for _ in range(8):
   v,key=surface(center+d*hi);assert v is not None,('actual developmental aperture meets already occupied material',axisid,j,key)
   if radius(v)>=neck:break
   lo=hi;hi+=neck/4
  else:raise AssertionError(('actual developmental sector cannot reach requested support radius',axisid,j))
  for _ in range(48):
   mid=(lo+hi)/2;v,key=surface(center+d*mid);assert v is not None
   if radius(v)>=neck:hi=mid
   else:lo=mid
  q=center+d*hi;v,key=surface(q);assert v is not None and abs(radius(v)-neck)<1e-10;I.append(q);rim.append(v);material.add(key);sector_meta.append(dict(actual_sector=j,actual_material_q=q.tolist(),actual_projected_neck_radius_m=radius(v)))
 # Include exact full material rectangle from continuous unwrapped chart
 # sector coordinates. Each existing quad must still exist.
 I=np.asarray(I);k0=int(np.floor(I[:,1].min()));k1=int(np.floor(I[:,1].max()))+1;c0=int(np.floor(I[:,0].min()));c1=int(np.floor(I[:,0].max()))+1;keys=[(k,(cbase+c)%16)for k in range(k0,k1)for c in range(c0,c1)];assert all(key in quads for key in keys),('actual developmental opening overlaps prior material aperture',axisid);removed={quads[key][0]for key in keys};outer=[int(rings[k0,(cbase+c)%16])for c in range(c0,c1+1)]+[int(rings[k,(cbase+c1)%16])for k in range(k0+1,k1+1)]+[int(rings[k1,(cbase+c)%16])for c in range(c1-1,c0-1,-1)]+[int(rings[k,(cbase+c0)%16])for k in range(k1-1,k0,-1)];chart={}
 for k in range(k0,k1):
  for c in range(c0,c1):
   F=quads[k,(cbase+c)%16][1];co=((c,k),(c+1,k),(c+1,k+1),(c,k+1))
   for v,z in zip(F,co):
    if v in chart:assert chart[v]==z
    chart[v]=z
 O=np.asarray([chart[x]for x in outer],float);base=len(C);inner=list(range(base,base+16));G,detail=annulus(O,I,outer,inner);points=list(C)+rim;detail.update(actual_original_child_radius_m=original_radius,actual_parent_support_radius_m=parent_radius,actual_developmental_neck_radius_m=neck,actual_parent_child_neck_ratio=neck/parent_radius,actual_neck_sector_witnesses=sector_meta,actual_center_chart=center.tolist())
 uu=[u]+[float(q/path.length)for q in arc if u<q/path.length<=1+1e-10];assert abs(uu[-1]-1)<1e-10;profile=np.asarray(((0.,1.),(.6,1.),(.8,.95),(.9,.75),(.96,.42),(.985,.19),(1.,.085)));rr=[];oldX=X
 for s in uu:
  P0,t,r=path.at(s);t=unit(t);x=unit(oldX-t*(oldX@t));y=unit(np.cross(t,x));oldX=x;rad=r*depth*np.interp(s,profile[:,0],profile[:,1]);weight=float(np.clip((s-u)*path.length/max(3*original_radius,1e-9),0,1));weight=weight*weight*(3-2*weight);rad=rad-(original_radius-neck)*(1-weight);assert rad>0;row=[]
  for k in range(16):phi=2*math.pi*k/16;row.append(len(points));points.append(np.asarray(P0)+rad*(math.cos(phi)*x+math.sin(phi)*y))
  rr.append(row)
 for j in range(16):k=(j+1)%16;G.append((inner[j],inner[k],rr[0][k],rr[0][j]))
 for A,B in zip(rr,rr[1:]):
  for j in range(16):k=(j+1)%16;G.append((A[j],A[k],B[k],B[j]))
 cap=len(points);points.append(np.asarray(a.points[-1]));G.extend((rr[-1][j],rr[-1][(j+1)%16],cap)for j in range(16));Z=np.asarray(points);assert np.array_equal(C,Z[:len(C)])
 detail.update(actual_parent=40,original_axis=axisid,original_clock=[a.birth,a.end],original_station=a.station,actual_depth=depth,actual_ray_exits_m=exits,actual_first_ring_radius_m=neck,actual_material_keys=keys,actual_parent_removed_face_ids=sorted(removed),original_child_tip_m=list(a.points[-1]),actual_original_path_sha256=legacy['actual_new_source_path_sha256'],actual_original_source_radii_sha256=legacy['actual_original_radii_sha256'])
 return Z,G,removed,detail

def source(f=188):
 assert f==188;C,H,host,old1,A,mount1=previous();prior=json.load(open(D/'floral-ap3-camellia-parent10-whole-lamina-clearance-f188-dec29-proof.json'));assert prior['pass_local']and phash(C)==prior['wood_sha256']and fhash(H)==prior['faces_sha256'];by1={x['name']:x for x in prior['actual_actor_rows']};assert len(A)==21 and all(phash(x['points'])==by1[n]['new']and fhash(x['faces'])==by1[n]['faces']for n,x in A.items())
 cfg,axes,sites,skin,M,org,rotation,C0,H0,original=context();assert np.array_equal(C0,C[:len(C0)]);u=skin.plans[40]['us'];assert skin.plans[40]['n']==16 and not skin.plans[40]['holes'];rid={(k,c):j for j,(a,k,c)in enumerate(skin.descriptors)if a==40};parent_ring=np.asarray([[rid[k,c]for c in range(16)]for k in range(len(u))]);size=len(C);parts=[C];G=[];removed=set();meta=[];tags=[];ringmap={40:(list(u),C[parent_ring])}
 for aid in AXES:
  Z,J,R,m=attach(C,H,axes,aid,parent_ring,u,f);assert not R&removed and np.array_equal(C,Z[:len(C)]);shift=size-len(C);parts.append(Z[len(C):]);G.extend(tuple(i if i<len(C)else i+shift for i in x)for x in J);size+=len(Z)-len(C);removed|=R;meta.append(m)
  path=ArcPath(axes[aid].points,axes[aid].radii);distance=max(x[0]for x in m['actual_ray_exits_m']);_,_,r=path.at(distance/path.length);u0=(distance+1.5*r*m['actual_depth'])/path.length;arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.asarray(axes[aid].points),axis=0),axis=1))];uu=[u0]+[float(x/path.length)for x in arc if u0<x/path.length<=1+1e-10];n=len(uu);start=len(C)+16;ringmap[aid]=(uu,Z[start:start+16*n].reshape((-1,16,3)));ann=m['actual_exact_boundary_edges'];assert len(J)==ann+16+16*(n-1)+16;tags.extend([40]*ann+[aid]*(len(J)-ann))
 V=np.concatenate(parts);F=[x for j,x in enumerate(H)if j not in removed]+G;face_host=[a for j,a in enumerate(host)if j not in removed]+tags;assert len(face_host)==len(F)and np.array_equal(C,V[:len(C)]);by={x['name']:x for x in original['actual_actor_world_rows']};old={};new={};mounts={}
 for i in IDS:
  s=sites[i];assert s['axis']in(40,*AXES)and not living_mount_site(s);g,L,k,w=donor(org,cfg,sites,M,i,f,rotation);P=L+np.asarray(s['point']);name='leaf-'+str(i);q0=by[name];assert phash(P)==q0['original']==q0['candidate']and fhash(g.f)==q0['faces_sha256'],name;old[name]=dict(points=P,faces=g.f);us,rings=ringmap[s['axis']];u=s['station'];info=dict(original_site=i,original_axis=s['axis'],original_station=u,original_birth=s['birth'],original_scale=w,kind=k)
  if k=='foliage':
   assert i==27 and u==1.;cap=rings[-1];prev=rings[-2];center=cap.mean(0);T=unit(center-prev.mean(0));r=float(np.linalg.norm(cap-center,axis=1).max());Q,factor=taper_existing_tube(P,r);base=Q[:8].mean(0);neck=float(np.linalg.norm(Q[:8]-base,axis=1).max());d=center-T*min(.00065,.35*r,.75*neck)-base;Q+=d;roles=list(range(32));info.update(actual_parent_cap_radius_m=r,actual_new_neck_radius_m=neck,actual_neck_factor=factor,actual_rigid_translation_m=d.tolist())
  else:
   assert k=='pioneer'and len(g.leaf_pivots)==1;lo=max(j for j,x in enumerate(us)if x<=u);hi=min(j for j,x in enumerate(us)if x>=u);t=(u-us[lo])/(us[hi]-us[lo])if hi!=lo else 0.;ring=(1-t)*rings[lo]+t*rings[hi];center=ring.mean(0);T=unit(rings[min(hi+1,len(rings)-1)].mean(0)-rings[max(lo-1,0)].mean(0));start,end,*_=g.leaf_pivots[0];base=P[start:start+6].mean(0);dr=P[start+6:start+12].mean(0)-base;rad=float(np.linalg.norm(P[start:start+6]-base,axis=1).max());r,radial=ray(ring,center,dr,T);inset=min(.00065,.25*r,.65*rad);seat=center+radial*(r-inset);Q=P.copy();Q[start:end]=P[start:end]-base+seat;roles=list(range(start,start+18));err=float(np.max(np.abs(np.linalg.norm(P[start:end]-base,axis=1)-np.linalg.norm(Q[start:end]-seat,axis=1))));assert err<1e-12;info.update(actual_ring_bracket=[lo,hi,t],actual_host_radius_m=r,actual_petiole_radius_m=rad,actual_inset_m=inset,actual_base_world_m=seat.tolist(),actual_leaf_shape_error_m=err)
  new[name]=dict(points=Q,faces=g.f,neck_roles=roles);mounts[name]=info
 assert set(A).isdisjoint(new)and len(A)==len(new)==21
 return C,H,V,F,G,removed,face_host,A,old,new,mounts,meta
