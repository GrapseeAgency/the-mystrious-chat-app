"""Actual axis9 physical aperture across existing parent8→41 bridge and
adjacent original parent/child faces. True current full radius, exit,
clock and tip preserved. Project original finite local material chart;
no generic parent cylinder or fabricated branch."""
import math,json,collections,hashlib,numpy as np
from pathlib import Path
from plant_graph import ArcPath
from animation_plan import branch_rows,evaluated_scalar_rows
from floral_ap3_rhodo_multi_legacy_material_source_dec29 import ray_hits,unit
from floral_ap3_rhodo_constrained_material_annulus_dec29 import annulus,signed,orient,inside
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash
D=Path(__file__).resolve().parent
def attach(C,H,axes,skin,f=188):
 a=axes[9];path=ArcPath(a.points,a.radii);l,d=branch_rows(a);front=evaluated_scalar_rows(l,f);depth=evaluated_scalar_rows(d,f);assert front==1.;p=json.load(open(D/'floral-ap3-rhodo-axis9-bridge-material-dec29-proof.json'));assert p['original_clock']==[a.birth,a.end]
 dist=max(q['first_actual_exit'][0]for q in p['rows']);_,_,r=path.at(dist/path.length);u=(dist+1.5*r*depth)/path.length;Q,T,r=path.at(u);Q=np.asarray(Q);T=unit(T);X=unit(np.cross(T,(0.,0.,1.)))if abs(T[2])<.9 else unit(np.cross(T,(0.,1.,0.)));Y=unit(np.cross(T,X));r*=depth
 chart=(C-Q)@np.stack((X,Y)).T
 first=[j for j,face in enumerate(H)if {skin.descriptors[i][0]for i in face}<={8,41}]
 tri=[];faces=[];triv=[]
 for j in first:
  face=H[j];ts=((0,1,2),)if len(face)==3 else((0,1,2),(0,2,3));tri.extend(C[[face[k]for k in t]]for t in ts);triv.extend(tuple(face[k]for k in t)for t in ts);faces.extend([j]*len(ts))
 tri=np.asarray(tri);rim=[];selected=set();I=[];witness=[]
 for k in range(16):
  theta=math.tau*k/16;x=Q+r*(math.cos(theta)*X+math.sin(theta)*Y);hh,dd=ray_hits(x,-T,tri);assert len(hh);i=min(hh,key=lambda z:dd[z]);p0=x-dd[i]*T;rim.append(p0);selected.add(faces[i]);A0,B0,D0=tri[i];U0=np.column_stack((B0-A0,D0-A0));aa,bb=np.linalg.lstsq(U0,p0-A0,rcond=None)[0];witness.append((triv[i],(1-aa-bb,aa,bb)));I.append((r*math.cos(theta),r*math.sin(theta)))
 I=np.asarray(I);assert selected=={x['actual_face']for x in p['rows'][0]['actual_sector_rows']}
 # The full physical section's sector rays reach two DISCONNECTED
 # surfaces (far parent bole component and near live 8→41 bridge).
 # Retain full downstream section radius; derive material neck support
 # only from connected actual near bridge tissue, not far-side rays.
 dg=json.load(open(D/'floral-ap3-rhodo-axis9-intrinsic-patch-dec29-proof.json'));near=set(dg['rows'][1]['actual_face_ids']);edges=collections.defaultdict(list)
 for j in near:
  for aa,bb in zip(H[j],H[j][1:]+H[j][:1]):edges[tuple(sorted((aa,bb)))].append(j)
 local={35017};todo=[35017]
 while todo:
  j=todo.pop()
  for aa,bb in zip(H[j],H[j][1:]+H[j][:1]):
   for v in edges[tuple(sorted((aa,bb)))]:
    if v not in local:local.add(v);todo.append(v)
 assert local<near,'far parent material remained connected unexpectedly'
 tr=[];tv=[];tf=[]
 for j in sorted(local):
  face=H[j];ts=((0,1,2),)if len(face)==3 else((0,1,2),(0,2,3))
  for t in ts:vi=tuple(face[z]for z in t);tr.append(C[list(vi)]);tv.append(vi);tf.append(j)
 tr=np.asarray(tr)
 def material(theta,rr):
  x=Q+rr*(math.cos(theta)*X+math.sin(theta)*Y);hh,dd=ray_hits(x,-T,tr)
  if not len(hh):return None
  j=min(hh,key=lambda z:dd[z]);p0=x-dd[j]*T;A0,B0,D0=tr[j];M=np.column_stack((B0-A0,D0-A0));aa,bb=np.linalg.lstsq(M,p0-A0,rcond=None)[0];return p0,tv[j],(1-aa-bb,aa,bb),tf[j]
 capacities=[]
 for j in range(16):
  theta=math.tau*j/16;assert material(theta,0.) is not None;lo=0.;hi=r
  for step in range(1,65):
   rr=r*step/64
   if material(theta,rr) is None:hi=rr;break
   lo=rr
  for _ in range(48):
   t=(lo+hi)/2
   if material(theta,t) is None:hi=t
   else:lo=t
  capacities.append(lo)
 full_radius=r;neck=min(r,min(capacities)-.00002);assert neck>0
 rim=[];witness=[];selected=set();I=[]
 for j in range(16):
  theta=math.tau*j/16;hit=material(theta,neck);assert hit is not None;p0,ids,weights,face=hit;rim.append(p0);witness.append((ids,weights));selected.add(face)
 # Keep the entire actual connected local material chart, no nonexistent
 # missing face or detached rear material. Full physical ellipse remains.
 selected=local
 ec=collections.Counter(tuple(sorted((aa,bb)))for j in selected for aa,bb in zip(H[j],H[j][1:]+H[j][:1]));directed=[(aa,bb)for j in selected for aa,bb in zip(H[j],H[j][1:]+H[j][:1])if ec[tuple(sorted((aa,bb)))]==1];nxt=dict(directed);assert len(nxt)==len(directed)and set(nxt)==set(nxt.values()),'finite intrinsic material patch boundary not manifold';outer=[min(nxt)]
 while nxt[outer[-1]]!=outer[0]:outer.append(nxt[outer[-1]]);assert len(outer)<=len(nxt)
 assert len(outer)==len(nxt),'actual intrinsic selected surface has multiple boundaries'
 original_vertices={v for j in selected for v in H[j]};interior=original_vertices-set(outer);neigh=collections.defaultdict(set)
 for j in selected:
  face=H[j]
  for x,y in zip(face,face[1:]+face[:1]):neigh[x].add(y);neigh[y].add(x)
  if len(face)==4:neigh[face[0]].add(face[2]);neigh[face[2]].add(face[0])
 # Convex intrinsic boundary proportional to true original edge length.
 L=np.asarray([np.linalg.norm(C[outer[k]]-C[outer[(k+1)%len(outer)]])for k in range(len(outer))]);assert min(L)>0;ang=np.r_[0.,np.cumsum(L[:-1])]/sum(L)*math.tau;scale=float(sum(L)/math.tau);O=np.column_stack((np.cos(ang),np.sin(ang)))*scale
 UV={v:O[k]for k,v in enumerate(outer)};ids=sorted(interior);index={x:j for j,x in enumerate(ids)};M=np.zeros((len(ids),len(ids)));B=np.zeros((len(ids),2))
 for j,v in enumerate(ids):
  for t in neigh[v]:
   w=1./np.linalg.norm(C[v]-C[t]);M[j,j]+=w
   if t in index:M[j,index[t]]-=w
   else:B[j]+=w*UV[t]
 if len(ids):
  q=np.linalg.solve(M,B);UV.update({v:q[i]for i,v in enumerate(ids)})
 assert all(signed(np.asarray([UV[i]for i in H[j]]))>1e-14 for j in selected),'intrinsic chart material fold'
 I=np.asarray([sum(weight*UV[v]for weight,v in zip(weights,ids))for ids,weights in witness]);assert signed(I)>0 and all(inside(x,O)for x in I),'actual intrinsic physical ray footprint folded'
 chart=UV
 # Original material interior nodes outside hole must not disappear:
 # insert them at their actual projected position in annulus triangles.
 from floral_ap3_rhodo_actual_triangle_overlay_dec29 import cut
 points,G,sectors,m=cut(C,tv,UV,outer,I);kept=sorted(set(v for t in G for v in t)&interior);inner=[z[0]for z in sectors]
 # Exact aperture ray column -> living neck -> transported full
 # original first section. The entire retained material has known
 # physical axial support; place full original radius only after its
 # actual support slab, on the unchanged old developmental centerline.
 ann=len(G);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.asarray(a.points),axis=0),axis=1))];old_uu=[u]+[float(x/path.length)for x in arc if u<x/path.length<front-1e-10]+[front];profile=np.asarray(((0.,1.),(.6,1.),(.8,.95),(.9,.75),(.96,.42),(.985,.19),(1.,.085)))
 V0=np.asarray(points);rim_ids=[v for z in sectors for v in z[:-1]];rim_axial=(V0[rim_ids]-Q)@T;collar_axial=max(0.,float(max(rim_axial)))+.00015;assert min(collar_axial-rim_axial)>0
 # Retain every exact material-ring split in a straight rooted column.
 # Projection along original branch tangent does not modify actual
 # substrate or radius; intermediate neck follows the measured aperture.
 collar={}
 for v in rim_ids:
  collar[v]=len(points);p0=V0[v];points.append(p0+T*(collar_axial-(p0-Q)@T))
 support=float(np.max((C[list(original_vertices)]-Q)@T))
 def margin(z):
  P,t,r=path.at(z);t=unit(t);return float((P-Q)@T-full_radius*math.sqrt(max(0.,1.-float(t@T)**2))-max(support+.00015,collar_axial+2*(full_radius-neck)))
 # Analytic geometry support, continuous along actual longitudinal source.
 brackets=[x for x in old_uu if x>u and margin(x)>0];assert brackets,'no viable living clearance before current branch tip';hi=min(brackets);lo=u
 for _ in range(50):
  mid=(lo+hi)/2
  if margin(mid)>0:hi=mid
  else:lo=mid
 zfull=hi;assert zfull<front and zfull>u and margin(zfull)>0
 # Preserve every original downstream frame byte-for-byte; only replace
 # the intersecting proximal free station with real elongated neck.
 old_frames={};oldX=X
 for z in old_uu:
  P0,t,r=path.at(z);t=unit(t);x=unit(oldX-t*(oldX@t));y=unit(np.cross(t,x));oldX=x;old_frames[z]=(np.asarray(P0),x,y,r*depth*np.interp(z/front,profile[:,0],profile[:,1]))
 P0,t,_=path.at(zfull);t=unit(t);pre=max(z for z in old_uu if z<zfull);x0=old_frames[pre][1];x=unit(x0-t*(x0@t));y=unit(np.cross(t,x));uu=[zfull]+[z for z in old_uu if z>zfull];frames={zfull:(np.asarray(P0),x,y,full_radius),**{z:old_frames[z]for z in uu[1:]}}
 assert all(frames[z][3]<=full_radius+1e-10 for z in uu)
 first_free_start=len(points);rr=[]
 for z in uu:
  P0,x,y,radius=frames[z];row=[]
  for j in range(16):
   theta=math.tau*j/16;row.append(len(points));points.append(P0+radius*(math.cos(theta)*x+math.sin(theta)*y))
  rr.append(row)
 bridge_start=len(G)
 for j,z in enumerate(sectors):
  k=(j+1)%16
  for a0,b0 in zip(z,z[1:]):G.append((a0,b0,collar[b0],collar[a0]))
  for a0,b0 in zip(z,z[1:]):G.append((collar[a0],collar[b0],rr[0][k]))
  G.append((collar[z[0]],rr[0][k],rr[0][j]))
 bridge_count=len(G)-bridge_start
 for a0,b0 in zip(rr,rr[1:]):
  for j in range(16):k=(j+1)%16;G.append((a0[j],a0[k],b0[k],b0[j]))
 cap=len(points);points.append(np.asarray(path.at(front)[0]));G.extend((rr[-1][j],rr[-1][(j+1)%16],cap)for j in range(16));Z=np.asarray(points)
 m.update(actual_free_station=zfull,actual_free_stations=uu,actual_original_first_station=u,actual_material_max_axial_support_m=support,actual_rim_max_axial_m=float(max(rim_axial)),actual_neck_collar_axial_m=collar_axial,actual_full_section_axial_margin_m=margin(zfull),actual_original_downstream_stations_preserved=uu[1:],actual_neck_extra_length_m=(zfull-u)*path.length,actual_first_free_start=first_free_start,actual_bridge_count=bridge_count,actual_parent=8,actual_connected_material_neck_radius_m=neck,actual_original_full_free_ring_radius_m=full_radius,actual_material_support_capacities_m=capacities,actual_far_side_material_excluded=sorted(near-local),original_axis=9,actual_bridge_material_axis=41,actual_exact_boundary_edges=ann,actual_actual_parent_outer_boundary_count=len(outer),actual_retained_original_interior_material_nodes=kept,actual_removed_parent_faces=sorted(selected),actual_current_growth_front=front,actual_depth=depth,actual_ray_exits_m=[q['first_actual_exit']for q in p['rows']],original_clock=[a.birth,a.end],actual_original_path_sha256=phash(a.points),actual_original_source_radii_sha256=hashlib.sha256(np.asarray(a.radii,dtype='<f8').tobytes()).hexdigest())
 return Z,G,selected,m
