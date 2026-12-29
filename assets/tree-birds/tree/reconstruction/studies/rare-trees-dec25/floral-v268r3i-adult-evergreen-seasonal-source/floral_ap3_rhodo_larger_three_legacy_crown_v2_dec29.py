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
 distance=max(x[0]for x in exits);q,t,r=path.at(distance/path.length);u=(distance+1.5*r*depth)/path.length;assert u<.60;Q,T,root=path.at(u);Q=np.asarray(Q);T=unit(T);radius=root*depth;X=unit(np.cross(T,np.array((0.,0.,1.))))if abs(T[2])<.9 else unit(np.cross(T,np.array((0.,1.,0.))));Y=unit(np.cross(T,X));R=np.asarray([Q+radius*(math.cos(2*math.pi*j/16)*X+math.sin(2*math.pi*j/16)*Y)for j in range(16)]);material=set()
 for q in R:
  for V,keys in planes:
   h,t=ray_hits(q,-T,V);assert len(h);j=min(h,key=lambda i:t[i]);material.add(keys[j])
 k0=min(k for k,c in material);k1=max(k for k,c in material)+1;center=exits[0][1][1];cols=[((c-center+8)%16)-8 for k,c in material];c0=min(cols);c1=max(cols)+1;keys=[(k,(center+c)%16)for k in range(k0,k1)for c in range(c0,c1)];assert all(key in quads for key in keys),'source footprint crosses already qualified material aperture';removed={quads[key][0]for key in keys};outer=[int(rings[k0,(center+c)%16])for c in range(c0,c1+1)]+[int(rings[k,(center+c1)%16])for k in range(k0+1,k1+1)]+[int(rings[k1,(center+c)%16])for c in range(c1-1,c0-1,-1)]+[int(rings[k,(center+c0)%16])for k in range(k1-1,k0,-1)]
 chart={};tri=[];uv=[]
 for k in range(k0,k1):
  for c in range(c0,c1):
   F=quads[k,(center+c)%16][1];co=((c,k),(c+1,k),(c+1,k+1),(c,k+1))
   for v,q in zip(F,co):
    if v in chart:assert chart[v]==q
    chart[v]=q
   for t in ((0,1,2),(0,2,3)):tri.append(C[[F[i]for i in t]]);uv.append(np.asarray([co[i]for i in t],float))
 tri=np.asarray(tri);rim=[];I=[]
 for q in R:
  h,t=ray_hits(q,-T,tri);assert len(h);j=min(h,key=lambda z:t[z]);p=q-t[j]*T;a0,b,c=tri[j];M=np.column_stack((b-a0,c-a0));s,v=np.linalg.lstsq(M,p-a0,rcond=None)[0];assert min(s,v,1-s-v)>=-1e-8;rim.append(p);I.append(uv[j][0]+s*(uv[j][1]-uv[j][0])+v*(uv[j][2]-uv[j][0]))
 O=np.asarray([chart[x]for x in outer],float);I=np.asarray(I);base=len(C);inner=list(range(base,base+16));G,detail=annulus(O,I,outer,inner);points=list(C)+rim
 # Original child paths and current exact tapered radius; preserve real distal
 # source node positions. Ring sectors transported along original path.
 uu=[u]+[float(q/path.length)for q in arc if u<q/path.length<=1+1e-10];assert abs(uu[-1]-1)<1e-10;profile=np.asarray(((0.,1.),(.6,1.),(.8,.95),(.9,.75),(.96,.42),(.985,.19),(1.,.085)));rr=[];oldX=X
 for s in uu:
  P0,t,r=path.at(s);t=unit(t);x=unit(oldX-t*(oldX@t));y=unit(np.cross(t,x));oldX=x;rad=r*depth*np.interp(s,profile[:,0],profile[:,1]);row=[]
  for k in range(16):phi=2*math.pi*k/16;row.append(len(points));points.append(np.asarray(P0)+rad*(math.cos(phi)*x+math.sin(phi)*y))
  rr.append(row)
 for j in range(16):k=(j+1)%16;G.append((inner[j],inner[k],rr[0][k],rr[0][j]))
 for A,B in zip(rr,rr[1:]):
  for j in range(16):k=(j+1)%16;G.append((A[j],A[k],B[k],B[j]))
 cap=len(points);points.append(np.asarray(a.points[-1]));G.extend((rr[-1][j],rr[-1][(j+1)%16],cap)for j in range(16));Z=np.asarray(points);assert np.array_equal(C,Z[:len(C)])
 detail.update(actual_parent=13,original_axis=axisid,original_clock=[a.birth,a.end],original_station=a.station,actual_depth=depth,actual_ray_exits_m=exits,actual_first_ring_radius_m=radius,actual_material_keys=keys,actual_parent_removed_face_ids=sorted(removed),original_child_tip_m=list(a.points[-1]),actual_original_path_sha256=legacy['actual_new_source_path_sha256'],actual_original_source_radii_sha256=legacy['actual_original_radii_sha256'])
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
