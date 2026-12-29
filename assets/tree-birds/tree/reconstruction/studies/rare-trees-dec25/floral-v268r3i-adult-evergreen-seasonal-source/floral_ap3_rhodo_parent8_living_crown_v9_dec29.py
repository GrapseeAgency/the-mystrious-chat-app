"""Actual original Rhodo f188 parent8 five live branches and 11 original visible actors. Preserve true current fronts, original clocks and physical source donor shapes. Common raw core, rooted assembly untouched."""
import ast,hashlib,json,math,types,collections
from copy import copy
from pathlib import Path
import numpy as np
from plant_graph import graph,source_mounted_tracks
from floral_ap3_rhodo_coherent_young_stage_source_v3_dec28 import rows_at,Mats
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
from floral_ap3_rhodo_legacy12_projected_material_rim_v2_dec29 import source as exact12
from floral_ap3_rhodo_multi_legacy_projected_rim_dec29 import source as generic
from floral_ap3_rhodo_terminal_4621_true_neck_dec28 import pose as terminal_pose
from floral_ap3_camellia_live_owner_mount_table_dec28 import unit,ray
from animation_plan import wind_bin,wind_samples,evaluated_scalar_rows
from juvenile_arrangement import JUVENILE_ARRANGEMENT,flex_upper_blade
from juvenile_foliage_spacing import JUVENILE_FOLIAGE_SPACING,flex_foliage_member
from rhododendron_crown_orientation import rho_crown_roll,rho_cluster_signature
from floral_ap3_rhodo_dec28_qualified_artist_candidate import QUALIFIED_LEAVES
from floral_ap3_rhodo_terminal_preformed_blade_unfold_dec28 import apply as terminal
from floral_ap3_rhodo_v4c_leaf4674_physical_early_rest_dec28 import apply as rest
from vascular_skin_final import Skin
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source';IDS=(2,2316,2317,2318,2319,2320,2321,2322,2323)
from plant_graph import ArcPath,living_mount_site
from animation_plan import branch_rows
from floral_ap3_rhodo_multi_legacy_material_source_dec29 import ray_hits
from floral_ap3_rhodo_constrained_material_annulus_dec29 import annulus
AXES=(9,10,2762,2763,2764);IDS=(0,1,*range(2310,2316),3934,3935,3936)
ORIGINAL=json.load(open(D/'floral-ap3-rhodo-coherent-young-stage-f188-v3-dec28-proof.json'))
def attach(C,H,axes,axisid,rings,u13,f=188):
 a=axes[axisid];assert a.parent==8;path=ArcPath(a.points,a.radii);l,d=branch_rows(a);front=evaluated_scalar_rows(l,f);depth=evaluated_scalar_rows(d,f);assert 0<front<=1.;q0=next(q for q in ORIGINAL['actual_visible_legacy_curve_source_rows']if q['axis']==axisid);assert q0['actual_original_length_scalar']==front and q0['actual_original_depth_scalar']==depth and [q0['original_birth'],q0['original_end']]==[a.birth,a.end] and q0['actual_new_source_path_sha256']==phash(a.points) and q0['actual_original_radii_sha256']==hashlib.sha256(np.asarray(a.radii,dtype='<f8').tobytes()).hexdigest();legacy=dict(actual_new_source_path_sha256=phash(a.points),actual_original_radii_sha256=hashlib.sha256(np.asarray(a.radii,dtype='<f8').tobytes()).hexdigest())
 N=rings.shape[1];assert N==24;face_by={tuple(x):j for j,x in enumerate(H)};quads={}
 for k in range(len(u13)-1):
  for c in range(N):
   q=(c+1)%N;F=(int(rings[k,c]),int(rings[k,q]),int(rings[k+1,q]),int(rings[k+1,c]));
   if -1 in F:continue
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
 distance=max(x[0]for x in exits);q,t,r=path.at(distance/path.length);u=(distance+1.5*r*depth)/path.length;assert u<min(.60,front);Q,T,root=path.at(u);Q=np.asarray(Q);T=unit(T);original_radius=root*depth;X=unit(np.cross(T,np.array((0.,0.,1.))))if abs(T[2])<.9 else unit(np.cross(T,np.array((0.,1.,0.))));Y=unit(np.cross(T,X))
 # True original source parent station radius at this physical date;
 # original graph requires child base thinner than .57 parent radius.
 j0=max(j for j,x in enumerate(u13)if x<=a.station);j1=min(j for j,x in enumerate(u13)if x>=a.station);t=(a.station-u13[j0])/(u13[j1]-u13[j0])if j0!=j1 else 0.;pr=(1-t)*C[rings[j0]]+t*C[rings[j1]];pc=pr.mean(0);parent_radius=float(np.min(np.linalg.norm(pr-pc,axis=1)));neck=min(original_radius,.57*parent_radius);assert neck>1e-7
 k0,cbase=exits[0][1];material_face=quads[k0,cbase][1];vertex=C[list(material_face)];origin=np.asarray(path.at(exits[0][0]/path.length)[0]);triangles0=((0,1,2),(0,2,3));coords=np.asarray(((0.,k0),(1.,k0),(1.,k0+1),(0.,k0+1)));sol=[]
 for t0 in triangles0:
  A,B,D=[vertex[j]for j in t0];M=np.column_stack((B-A,D-A));x,y=np.linalg.lstsq(M,origin-A,rcond=None)[0];p0=A+M@np.asarray((x,y));err=float(np.linalg.norm(p0-origin))
  if min(x,y,1-x-y)>=-1e-7:sol.append((err,t0,x,y,p0))
 err,t0,x,y,origin=min(sol,key=lambda a:a[0]);assert err<1e-7;uc=coords[list(t0)];center=uc[0]+x*(uc[1]-uc[0])+y*(uc[2]-uc[0]);J=np.column_stack((vertex[t0[1]]-vertex[t0[0]],vertex[t0[2]]-vertex[t0[0]]))@np.linalg.inv(np.column_stack((uc[1]-uc[0],uc[2]-uc[0])));project=np.stack((X@J,Y@J));assert np.linalg.det(project)>1e-12
 def surface(q):
  x,y=map(float,q);c=math.floor(x);k=math.floor(y);alpha=x-c;beta=y-k;key=(k,(cbase+c)%N)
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
 I=np.asarray(I);k0=int(np.floor(I[:,1].min()));k1=int(np.floor(I[:,1].max()))+1;c0=int(np.floor(I[:,0].min()));c1=int(np.floor(I[:,0].max()))+1;keys=[(k,(cbase+c)%N)for k in range(k0,k1)for c in range(c0,c1)];assert all(key in quads for key in keys),('actual developmental opening overlaps prior material aperture',axisid);removed={quads[key][0]for key in keys};outer=[int(rings[k0,(cbase+c)%N])for c in range(c0,c1+1)]+[int(rings[k,(cbase+c1)%N])for k in range(k0+1,k1+1)]+[int(rings[k1,(cbase+c)%N])for c in range(c1-1,c0-1,-1)]+[int(rings[k,(cbase+c0)%N])for k in range(k1-1,k0,-1)];chart={}
 for k in range(k0,k1):
  for c in range(c0,c1):
   F=quads[k,(cbase+c)%N][1];co=((c,k),(c+1,k),(c+1,k+1),(c,k+1))
   for v,z in zip(F,co):
    if v in chart:assert chart[v]==z
    chart[v]=z
 O=np.asarray([chart[x]for x in outer],float);base=len(C);inner=list(range(base,base+16));G,detail=annulus(O,I,outer,inner);points=list(C)+rim;detail.update(actual_original_child_radius_m=original_radius,actual_parent_support_radius_m=parent_radius,actual_developmental_neck_radius_m=neck,actual_parent_child_neck_ratio=neck/parent_radius,actual_neck_sector_witnesses=sector_meta,actual_center_chart=center.tolist())
 uu=[u]+[float(q/path.length)for q in arc if u<q/path.length<front-1e-10]+[front];assert abs(uu[-1]-front)<1e-10;profile=np.asarray(((0.,1.),(.6,1.),(.8,.95),(.9,.75),(.96,.42),(.985,.19),(1.,.085)));rr=[];oldX=X
 for s in uu:
  P0,t,r=path.at(s);t=unit(t);x=unit(oldX-t*(oldX@t));y=unit(np.cross(t,x));oldX=x;rad=r*depth*np.interp(s/front,profile[:,0],profile[:,1]);weight=float(np.clip((s-u)*path.length/max(3*original_radius,1e-9),0,1));weight=weight*weight*(3-2*weight);rad=rad-(original_radius-neck)*(1-weight);assert rad>0;row=[]
  for k in range(16):phi=2*math.pi*k/16;row.append(len(points));points.append(np.asarray(P0)+rad*(math.cos(phi)*x+math.sin(phi)*y))
  rr.append(row)
 for j in range(16):k=(j+1)%16;G.append((inner[j],inner[k],rr[0][k],rr[0][j]))
 for A,B in zip(rr,rr[1:]):
  for j in range(16):k=(j+1)%16;G.append((A[j],A[k],B[k],B[j]))
 cap=len(points);points.append(np.asarray(path.at(front)[0]));G.extend((rr[-1][j],rr[-1][(j+1)%16],cap)for j in range(16));Z=np.asarray(points);assert np.array_equal(C,Z[:len(C)])
 detail.update(actual_parent=8,original_axis=axisid,original_clock=[a.birth,a.end],original_station=a.station,actual_depth=depth,actual_ray_exits_m=exits,actual_first_ring_radius_m=neck,actual_material_keys=keys,actual_parent_removed_face_ids=sorted(removed),actual_current_growth_front=front,actual_current_child_tip_m=list(path.at(front)[0]),original_child_tip_m=list(a.points[-1]),actual_original_path_sha256=legacy['actual_new_source_path_sha256'],actual_original_source_radii_sha256=legacy['actual_original_radii_sha256'])
 return Z,G,removed,detail

from floral_ap3_rhodo_axis9_bridge_aperture_v6_dec29 import attach as attach9
def source(f=188):
 assert f==188
 cfg,axes,sites=graph('rhododendron-arboreum');skin=Skin(cfg,axes,'rhododendron-arboreum');M=Mats();org=types.ModuleType('actual_rho_two_legacy_leaf_donors');src=(E/'organs.py').read_text();exec(compile(src.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),str(E/'organs.py'),'exec'),org.__dict__)
 pred=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py';assert hashlib.sha256(pred.read_bytes()).hexdigest()=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7';names={'qt_mul','qt_normal','quat_xyz','matrix','rotation'};nodes=[n for n in ast.parse(pred.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names];rot=next(n for n in nodes if n.name=='rotation');s=ast.unparse(rot).replace('rotation(s, roll)','rotation(s, roll, frame)').replace('], 115)','], frame)').replace('matrix(host) @ matrix(wind)','matrix(wind) @ matrix(host)');nodes=[ast.parse(s).body[0]if n.name=='rotation'else n for n in nodes];ns=dict(np=np,math=math,wind_bin=wind_bin,wind_samples=wind_samples,evaluated_scalar_rows=evaluated_scalar_rows);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(pred),'exec'),ns)
 C=np.asarray(skin.positions(f));H=skin.faces;host=skin.face_axis;u=skin.plans[8]['us'];assert skin.plans[8]['n']==24 and len(skin.plans[8]['holes'])==5;rid={(k,c):j for j,(a,k,c)in enumerate(skin.descriptors)if a==8};parent_ring=np.asarray([[rid.get((k,c),-1)for c in range(24)]for k in range(len(u))]);reference=copy(skin);reference.descriptors=list(skin.descriptors);reference_ids=parent_ring.copy()
 for k,c in zip(*np.where(parent_ring<0)):
  reference_ids[k,c]=len(reference.descriptors);reference.descriptors.append((8,int(k),int(c)))
 ref=np.asarray(reference.positions(f));assert np.array_equal(ref[:len(C)],C);size=len(C);parts=[C];G=[];removed=set();meta=[];tags=[];ringmap={8:(list(u),ref[reference_ids])}
 for aid in AXES:
  Z,J,R,m=attach9(C,H,axes,skin,f) if aid==9 else attach(C,H,axes,aid,parent_ring,u,f);assert not R&removed,('overlapping actual original material cells',aid);assert np.array_equal(C,Z[:len(C)]);shift=size-len(C);parts.append(Z[len(C):]);G.extend(tuple(i if i<len(C)else i+shift for i in x)for x in J);size+=len(Z)-len(C);removed|=R;meta.append(m)
  path=ArcPath(axes[aid].points,axes[aid].radii);distance=max(x[0]for x in m['actual_ray_exits_m']);_,_,r=path.at(distance/path.length);u0=(distance+1.5*r*m['actual_depth'])/path.length;arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.asarray(axes[aid].points),axis=0),axis=1))];front=m['actual_current_growth_front'];uu=[u0]+[float(x/path.length)for x in arc if u0<x/path.length<front-1e-10]+[front];uu=m.get("actual_free_stations",uu);n=len(uu);start=m.get("actual_first_free_start",len(C)+16);ringmap[aid]=(uu,Z[start:start+16*n].reshape((-1,16,3)));ann=m['actual_exact_boundary_edges'];assert len(J)==ann+m.get("actual_bridge_count",16)+16*(n-1)+16;tags.extend([8]*ann+[aid]*(len(J)-ann))
 V=np.concatenate(parts);F=[x for j,x in enumerate(H)if j not in removed]+G;face_host=[a for j,a in enumerate(host)if j not in removed]+tags;assert len(face_host)==len(F);old={};new={};mounts={};old_by={x['name']:x for x in ORIGINAL['actual_actor_rows']};upper=JUVENILE_ARRANGEMENT[skin.slug];fol=JUVENILE_FOLIAGE_SPACING.get(skin.slug,{})
 for i in IDS:
  s=sites[i];k,w,h=rows_at(s,f);assert not h;v=s['variant'];g=org.juvenile_upper_leaf_geo(True,cfg,v,M)if k=='upper'else org.pioneer_geo(True,cfg,v,M)if k=='pioneer'else org.adult_annual_foliage_geo(True,cfg,v,M)[0]
  if i in upper:_,pitch,roll=upper[i];flex_upper_blade(g,pitch,roll)
  if i in fol:
   for member,pitch,roll in fol[i]:flex_foliage_member(g,True,member,pitch,roll)
  if i in QUALIFIED_LEAVES:
   vv,p,r=QUALIFIED_LEAVES[i];assert vv==v;w115=rows_at(s,115)[1];t=max(0.,min(1.,w/max(1e-12,w115)));dose=t*t*(3.-2.*t);flex_upper_blade(g,p*dose,r*dose)
  terminal(g,i,s,w,f);rest(g,i,s,w,f);roll=s['real_leaf_azimuth']if k=='upper'else rho_crown_roll(s,rho_cluster_signature(g))if k=='foliage'else 0.
  P=w*np.asarray(g.v)@ns['rotation'](s,roll,f).T+np.asarray(s['point']);name='leaf-'+str(i);q=old_by[name];assert phash(P)==q['original_world_sha256']==q['candidate_world_sha256']and fhash(g.f)==q['faces_sha256'],name
  old[name]=dict(points=P,faces=g.f);Q=P.copy();roles=[];info=dict(actual_original_site=i,original_station=s['station'],original_birth=s['birth'],original_scale=w,kind=k,host_axis=s['axis'])
  us,rings=ringmap[s['axis']]
  if k=='foliage':
   assert s['station']==1.;Q,detail=terminal_pose(P,rings[-1],rings[-2]);roles=list(range(32));info['actual_terminal_neck']=detail
  else:
   assert k=='pioneer' and len(g.leaf_pivots)==3;u=s['station'];lo=max(j for j,x in enumerate(us)if x<=u);hi=min(j for j,x in enumerate(us)if x>=u);t=(u-us[lo])/(us[hi]-us[lo])if hi!=lo else 0.;R=(1-t)*rings[lo]+t*rings[hi];center=R.mean(0);T=unit(rings[min(hi+1,len(rings)-1)].mean(0)-rings[max(lo-1,0)].mean(0));details=[]
   for start,end,*_ in g.leaf_pivots:
    base0=P[start:start+6].mean(0);pdir=P[start+6:start+12].mean(0)-base0;radius=float(np.linalg.norm(P[start:start+6]-base0,axis=1).max());r,rad=ray(R,center,pdir,T);inset=min(radius*.65,r*.20);seat=center+rad*(r-inset);Q[start:end]=P[start:end]-base0+seat;roles.extend(range(start,start+18));err=float(np.max(np.abs(np.linalg.norm(P[start:end]-base0,axis=1)-np.linalg.norm(Q[start:end]-seat,axis=1))));assert err<1e-12;details.append(dict(first_vertex=start,actual_host_radius_m=r,actual_petiole_radius_m=radius,actual_inset_m=inset,actual_seat_m=seat.tolist(),shape_error_m=err))
   # The two original third pioneer petioles hit adjacent welded 8→71
   # and 8→101 branch collars. Their whole intact leaf rotates around
   # the actual parent axis from the same developmental station toward
   # the adjacent unoccupied material sector; original growth unchanged.
   if i in (2313,2314):
    start,end,*_=g.leaf_pivots[2];oldseat=Q[start:start+6].mean(0)
    obstacle_axis={2313:71,2314:101}[i];collision=json.load(open(D/'floral-ap3-rhodo-parent8-crown-v6-f188-dec29-proof.json'))
    obstacle_indices=sorted({k['wood_face']for x in collision['checks']for k in x['actual_actor_rows'][name]['forbidden_wood_sample']if k['wood_axis']==obstacle_axis})
    # F index changes when upstream patch has a different face count;
    # old core faces remain ahead of all new patches, so check source
    # owner and use old raw welded bridge faces from exact parent mapping.
    old_removed=set(collision['actual_new_axes'][0]['actual_removed_parent_faces'])
    for m0 in collision['actual_new_axes'][1:]:old_removed.update(m0['actual_parent_removed_face_ids'])
    old_faces=[(j,x)for j,x in enumerate(H)if j not in old_removed]
    actual=[old_faces[k]for k in obstacle_indices];assert all(host[j]==obstacle_axis for j,x in actual)
    obstacle=np.mean([C[list(x)].mean(0)for j,x in actual],axis=0)
    radial=unit(oldseat-center-T*((oldseat-center)@T));tangent=unit(np.cross(T,radial));sign=-1 if (obstacle-oldseat)@tangent>0 else 1
    angle=sign*math.tau/12;X=np.asarray(T);K=np.asarray(((0.,-X[2],X[1]),(X[2],0.,-X[0]),(-X[1],X[0],0.)));rot=np.eye(3)+math.sin(angle)*K+(1-math.cos(angle))*(K@K)
    direction=rot@(Q[start+6:start+12].mean(0)-oldseat);r,rad=ray(R,center,direction,T);radius=details[2]['actual_petiole_radius_m'];inset=min(radius*.65,r*.20);seat=center+rad*(r-inset);Q[start:end]=(Q[start:end]-oldseat)@rot.T+seat
    err=float(np.max(np.abs(np.linalg.norm(Q[start:end]-seat,axis=1)-np.linalg.norm(P[start:end]-P[start:start+6].mean(0),axis=1))));assert err<1e-12
    details[2].update(actual_host_radius_m=r,actual_inset_m=inset,actual_seat_m=seat.tolist(),shape_error_m=err,actual_original_sector_departure_radians=angle,actual_neighbor_axis=obstacle_axis)
   info['actual_bracket']=[lo,hi,t];info['actual_individual_perimeter_seats']=details
  info['original_axis']=s['axis'];new[name]=dict(points=Q,faces=g.f,neck_roles=roles);mounts[name]=info
 assert len(new)==11
 return C,H,V,F,G,removed,face_host,old,new,mounts,meta
