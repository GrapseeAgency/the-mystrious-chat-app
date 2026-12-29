"""Actual Rhodo original third-level parent13 larger coherent f188 crown.
Existing source-qualified core+12+13+2768 and all ten original actor donors
remain indexed byte-exact. Add three actual original legacy shoots16/14/17
at their original birth/front/axis clocks and true material footprints.
No new visible foliage created ahead of original source clocks. Whole
remaining canopy, optics and native lifecycle are still distinct."""
import json,hashlib,math,numpy as np
from pathlib import Path
from plant_graph import graph,ArcPath
from animation_plan import branch_rows,evaluated_scalar_rows
from floral_ap3_rhodo_legacy2768_third_level_crown_dec29 import source as previous
from floral_ap3_rhodo_constrained_material_annulus_dec29 import annulus
from floral_ap3_rhodo_multi_legacy_material_source_dec29 import ray_hits,unit
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
from floral_ap3_rhodo_coherent_young_stage_source_v3_dec28 import rows_at
D=Path(__file__).resolve().parent

def attach(C,H,axes,p,axisid,parent_start,u13,f=188):
 a=axes[axisid];assert a.parent==13;path=ArcPath(a.points,a.radii);l,d=branch_rows(a);front=evaluated_scalar_rows(l,f);depth=evaluated_scalar_rows(d,f);legacy=next(q for q in p['actual_visible_legacy_curve_source_rows']if q['axis']==axisid);assert front==legacy['actual_original_length_scalar']==1. and depth==legacy['actual_original_depth_scalar']and [a.birth,a.end]==[legacy['original_birth'],legacy['original_end']]and phash(a.points)==legacy['actual_new_source_path_sha256']and hashlib.sha256(np.asarray(a.radii,dtype='<f8').tobytes()).hexdigest()==legacy['actual_original_radii_sha256']
 rings=np.arange(parent_start,parent_start+16*len(u13)).reshape((-1,16));face_by={tuple(x):j for j,x in enumerate(H)};quads={}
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
 detail.update(actual_parent=13,original_axis=axisid,original_clock=[a.birth,a.end],original_station=a.station,actual_depth=depth,actual_ray_exits_m=exits,actual_first_ring_radius_m=neck,actual_material_keys=keys,actual_parent_removed_face_ids=sorted(removed),original_child_tip_m=list(a.points[-1]),actual_original_path_sha256=legacy['actual_new_source_path_sha256'],actual_original_source_radii_sha256=legacy['actual_original_radii_sha256'])
 return Z,G,removed,detail

def source(f=188):
 assert f==188;C0,H0,Z0,G0,R0,A,T,previous_meta=previous();H=[x for j,x in enumerate(H0)if j not in R0]+G0;C=Z0;prev=json.load(open(D/'floral-ap3-rhodo-legacy2768-third-level-crown-f188-dec29-proof.json'));assert prev['pass_local']and phash(C)==prev['new_wood_sha256']and fhash(H)==prev['new_faces_sha256'];prior=json.load(open(D/'floral-ap3-rhodo-two-legacy-material-junction-f188-dec29-proof.json'));meta13=prior['actual_source_axes'][1];u13=meta13['actual_original_outer_points_u'];n13=16*len(u13)+17;parent_start=len(C0)-n13
 cfg,axes,sites=graph('rhododendron-arboreum');p=json.load(open(D/'floral-ap3-rhodo-coherent-young-stage-f188-v3-dec28-proof.json'));actors=dict(A);actors['leaf-3940']=T;oldactors=tuple(actors);allZ=[C];allG=[];removed=set();meta=[];size=len(C)
 for axisid in(16,14,17):
  # These three actual original current shoots have no visible source
  # foliage yet. Preserve the real timing instead of painting leaves.
  existing=[(j,s['birth'])for j,s in enumerate(sites)if s['axis']==axisid and not rows_at(s,f)[2]];assert not existing,(axisid,existing)
  Z,G,R,m=attach(C,H,axes,p,axisid,parent_start,u13,f);assert not R&removed and np.array_equal(C,Z[:len(C)]);shift=size-len(C);allZ.append(Z[len(C):]);allG.extend(tuple(i if i<len(C)else i+shift for i in face)for face in G);size+=len(Z)-len(C);removed|=R;m['original_current_visible_source_actor_ids']=existing;meta.append(m)
 V=np.concatenate(allZ);assert np.array_equal(C,V[:len(C)])and tuple(actors)==oldactors
 return C,H,V,allG,removed,actors,meta
