"""Actual Camellia original parent10 five-legacy-child foliage source.
Reconstruct all twenty-one exact original f188 donor geometries from
historical actor receipt, preserve every original actor/clock/shape and
physically seat the 20 pioneer petioles plus genuine terminal woody neck
on exact original growing ring polygons. Existing qualified five-branch
wood remains byte-identical. Other original actors/legacy/temporal held."""
import json,hashlib,collections,math,numpy as np
from pathlib import Path
from plant_graph import ArcPath,living_mount_site
from floral_ap3_camellia_parent10_five_legacy_crown_dec29 import context,attach
from floral_ap3_camellia_coherent_young_stage_source_v6_dec28 import donor
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
from floral_ap3_camellia_live_owner_mount_table_dec28 import ray,unit
from floral_ap3_camellia_terminal_woody_neck_dec28 import taper_existing_tube
D=Path(__file__).resolve().parent;AXES=(11,12,19,26,33);IDS=(2,*range(2189,2209))
def source(f=188):
 assert f==188;cfg,axes,sites,skin,M,org,rotation,C,H,prior=context();u=skin.plans[10]['us'];rid={(k,c):j for j,(a,k,c)in enumerate(skin.descriptors)if a==10};parent_ring=np.asarray([[rid[k,c]for c in range(16)]for k in range(len(u))]);size=len(C);parts=[C];G=[];removed=set();meta=[];tags=[];ringmap={10:(list(u),C[parent_ring])}
 for aid in AXES:
  Z,J,R,m=attach(C,H,axes,aid,parent_ring,u,f);assert not R&removed and np.array_equal(C,Z[:len(C)]);shift=size-len(C);parts.append(Z[len(C):]);begin=len(G);G.extend(tuple(i if i<len(C)else i+shift for i in x)for x in J);size+=len(Z)-len(C);removed|=R;meta.append(m)
  path=ArcPath(axes[aid].points,axes[aid].radii);distance=max(x[0]for x in m['actual_ray_exits_m']);_,_,r=path.at(distance/path.length);u0=(distance+1.5*r*m['actual_depth'])/path.length;arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.asarray(axes[aid].points),axis=0),axis=1))];uu=[u0]+[float(x/path.length)for x in arc if u0<x/path.length<=1+1e-10];n=len(uu);start=len(C)+16;ringmap[aid]=(uu,Z[start:start+16*n].reshape((-1,16,3)));ann=m['actual_exact_boundary_edges'];assert len(J)==ann+16+16*(n-1)+16;tags.extend([10]*ann+[aid]*(len(J)-ann))
 V=np.concatenate(parts);F=[x for j,x in enumerate(H)if j not in removed]+G;face_host=[a for j,a in enumerate(skin.face_axis)if j not in removed]+tags;assert len(face_host)==len(F);q=json.load(open(D/'floral-ap3-camellia-parent10-five-legacy-crown-f188-dec29-proof.json'));assert q['pass_local']and phash(V)==q['new_wood_sha256']and fhash(F)==q['new_faces_sha256']and np.array_equal(C,V[:len(C)])
 by={x['name']:x for x in prior['actual_actor_world_rows']};old={};new={};mounts={}
 for i in IDS:
  s=sites[i];assert s['axis']in (10,*AXES)and not living_mount_site(s);g,L,k,w=donor(org,cfg,sites,M,i,f,rotation);P=L+np.asarray(s['point']);name='leaf-'+str(i);q0=by[name];assert phash(P)==q0['original']==q0['candidate']and fhash(g.f)==q0['faces_sha256'],name;old[name]=dict(points=P,faces=g.f);us,rings=ringmap[s['axis']];u=s['station'];info=dict(original_site=i,original_axis=s['axis'],original_station=u,original_birth=s['birth'],original_scale=w,kind=k)
  if k=='foliage':
   assert i==2 and u==1.;cap=rings[-1];prev=rings[-2];center=cap.mean(0);T=unit(center-prev.mean(0));r=float(np.linalg.norm(cap-center,axis=1).max());Q,factor=taper_existing_tube(P,r);base=Q[:8].mean(0);neck=float(np.linalg.norm(Q[:8]-base,axis=1).max());d=center-T*min(.00065,.35*r,.75*neck)-base;Q+=d;roles=list(range(32));info.update(actual_parent_cap_radius_m=r,actual_new_neck_radius_m=neck,actual_neck_factor=factor,actual_rigid_translation_m=d.tolist())
  else:
   assert k=='pioneer'and len(g.leaf_pivots)==1;lo=max(j for j,x in enumerate(us)if x<=u);hi=min(j for j,x in enumerate(us)if x>=u);t=(u-us[lo])/(us[hi]-us[lo])if hi!=lo else 0.;ring=(1-t)*rings[lo]+t*rings[hi];center=ring.mean(0);T=unit(rings[min(hi+1,len(rings)-1)].mean(0)-rings[max(lo-1,0)].mean(0));start,end,*_=g.leaf_pivots[0];base=P[start:start+6].mean(0);dr=P[start+6:start+12].mean(0)-base;rad=float(np.linalg.norm(P[start:start+6]-base,axis=1).max());r,radial=ray(ring,center,dr,T);inset=min(.00065,.25*r,.65*rad);seat=center+radial*(r-inset);Q=P.copy();Q[start:end]=P[start:end]-base+seat;roles=list(range(start,start+18));err=float(np.max(np.abs(np.linalg.norm(P[start:end]-base,axis=1)-np.linalg.norm(Q[start:end]-seat,axis=1))));assert err<1e-12;info.update(actual_ring_bracket=[lo,hi,t],actual_host_radius_m=r,actual_petiole_radius_m=rad,actual_inset_m=inset,actual_base_world_m=seat.tolist(),actual_leaf_shape_error_m=err)
  new[name]=dict(points=Q,faces=g.f,neck_roles=roles);mounts[name]=info
 return V,F,face_host,old,new,mounts
