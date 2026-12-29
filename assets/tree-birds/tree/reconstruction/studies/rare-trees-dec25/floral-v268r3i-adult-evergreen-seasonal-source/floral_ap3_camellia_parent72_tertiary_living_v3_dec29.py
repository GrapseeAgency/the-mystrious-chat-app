"""Actual living tertiary 75 proximal material clearance and 73
contact-avoidance bend, plus original leaf2235 remount to genuine
current parent72 material. Preserve previous rooted234 exactly; distinct
new source. No arbitrary radius/scale reduction or hidden collisions."""
import math,json
from pathlib import Path
import numpy as np
from plant_graph import graph,ArcPath
from animation_plan import branch_rows,evaluated_scalar_rows
from floral_ap3_camellia_parent72_tertiary_crown_dec29 import source as previous
from floral_ap3_camellia_typed_crown140_compact_exact_dec29 import load,phash,fhash
from floral_ap3_rhodo_axis2779_contact_deflection_dec29 import source_ring_plan,closest,rotate,unit
from floral_ap3_camellia_pioneer_mixed_collar_mount_v2_dec28 import ray_triangle,tris
D=Path(__file__).resolve().parent
def source():
 C,H,W,F,G,R,host,old,new,mounts,meta,prior=previous();_,axes,sites=graph('camellia-japonica');r=load('floral-ap3-camellia-parent72-tertiary-contact-roles-dec29-proof.json','8caf4626268a6c41f5022232bb280e5cc34f0baf49585fdafaad0ad63d607da9');assert phash(W)==r['actual_world_sha256']and fhash(F)==r['actual_faces_sha256']
 V=W.copy();notes={};detail=r['actual_axes']
 # Organic material aperture support correction, from actual finite
 # parent annulus maximum outward extent and original path only.
 a=75;q=detail[str(a)];m=next(x for x in meta if x['original_axis']==a);path=ArcPath(axes[a].points,axes[a].radii);uu=q['actual_stations'];start=q['start_free_ring'];cap=q['cap_vertex'];rings=W[start:cap].reshape(-1,16,3);P0=np.asarray(path.at(uu[0])[0]);T=unit(path.at(uu[0])[1]);ann=m['actual_exact_boundary_edges'];fs=q['patch_face_range'][0];annids=sorted({i for f in G[fs:fs+ann]for i in f});plane=float(max((W[annids]-P0)@T));margin=min(.000035,m['actual_developmental_neck_radius_m']*.05);old_planes=[float(min((x-P0)@T))for x in rings];anchor=next(k for k,x in enumerate(old_planes[1:],1)if x>=plane+margin);assert anchor<len(uu)-1
 def proj(k,u):return float(min((rings[k]+np.asarray(path.at(u)[0])-np.asarray(path.at(uu[k])[0])-P0)@T))
 req=[]
 for k in range(anchor):
  lo=uu[k];hi=uu[anchor]-(anchor-k)*1e-7;assert proj(k,hi)>=plane+margin,('actual supported proximal interval insufficient',k,plane,margin,proj(k,hi))
  for _ in range(60):
   s=(lo+hi)/2
   if proj(k,s)<plane+margin:lo=s
   else:hi=s
  req.append(hi)
 first=max(req[0],uu[0]);nu=[first+(uu[anchor]-first)*(uu[k]-uu[0])/(uu[anchor]-uu[0])for k in range(anchor)];assert all(nu[k]>=req[k]-1e-12 for k in range(anchor))
 for k,u in enumerate(nu):
  delta=np.asarray(path.at(u)[0])-np.asarray(path.at(uu[k])[0]);V[start+16*k:start+16*(k+1)]+=delta
 assert np.array_equal(V[start+16*anchor:cap+1],W[start+16*anchor:cap+1]);assert np.max(np.abs(np.linalg.norm(V[start:cap].reshape(-1,16,3)-V[start:cap].reshape(-1,16,3).mean(1)[:,None],axis=2)-np.linalg.norm(rings-rings.mean(1)[:,None],axis=2)))<1e-12
 notes['axis75']=dict(actual_original_clock=m['original_clock'],actual_current_front=uu[-1],actual_support_plane_m=plane,actual_margin_m=margin,actual_first_unchanged_ring=anchor,actual_original_stations=uu[:anchor],actual_physical_stations=nu,actual_distal_sections_unchanged=True,actual_annulus_unchanged=True)
 # Actual younger branch73 contact avoidance around fixed first ring,
 # conserve all original section radii and each segment length. Older75
 # physical post-clearance centerline (including measured first ring).
 q=detail['73'];s0=q['start_free_ring'];c0=q['cap_vertex'];A=W[s0:c0].reshape(-1,16,3);X=A.mean(1);rx=np.linalg.norm(A-X[:,None],axis=2).max(1);q75=detail['75'];B=V[q75['start_free_ring']:q75['cap_vertex']].reshape(-1,16,3);Y=B.mean(1);ry=np.linalg.norm(B-Y[:,None],axis=2).max(1);seg=np.diff(X,axis=0);length=np.linalg.norm(seg,axis=1);arc=np.r_[0.,np.cumsum(length)]
 def gap(P):
  rows=[]
  for i,(a,b)in enumerate(zip(P,P[1:])):
   for j,(c,d)in enumerate(zip(Y,Y[1:])):
    dist,s,t,I,J=closest(a,b,c,d);rows.append((dist-((1-s)*rx[i]+s*rx[i+1])-((1-t)*ry[j]+t*ry[j+1]),i,j,s,t,I,J))
  return min(rows,key=lambda x:x[0])
 bef=gap(X);_,i,j,s,t,I,J=bef;assert bef[0]<0;away=unit(I-J);ax=unit(np.cross(unit(seg[i]),away));critical=arc[i]+s*length[i];assert critical>0
 def ease(a):
  q=float(np.clip(a/critical,0,1));return q*q*(3-2*q)
 def bend(a):
  out=[X[0]]
  for i,d in enumerate(seg):out.append(out[-1]+rotate(ax,a*ease(arc[i]+length[i]/2))@d)
  return np.asarray(out)
 target=.0005;lo=0.;hi=math.radians(20);assert gap(bend(hi))[0]>=target,'actual contact avoidance exceeds previous finite physiological cap'
 for _ in range(40):
  s=(lo+hi)/2
  if gap(bend(s))[0]>=target:hi=s
  else:lo=s
 Z=bend(hi)
 for k in range(1,len(X)):V[s0+16*k:s0+16*(k+1)]=(A[k]-X[k])@rotate(ax,hi*ease(arc[k])).T+Z[k]
 V[c0]=Z[-1];assert np.array_equal(V[s0:s0+16],W[s0:s0+16]);le=float(np.max(np.abs(np.linalg.norm(np.diff(Z,axis=0),axis=1)-length)));re=float(np.max(np.abs(np.linalg.norm(V[s0:c0].reshape(-1,16,3)-Z[:,None],axis=2)-np.linalg.norm(A-X[:,None],axis=2))));assert le<1e-12 and re<1e-12
 n=next(k for k,m in mounts.items()if m['original_axis']==73);leaf=new[n]['points'];U=rotate(ax,hi*ease(arc[-1]));new[n]['points']=(leaf-X[-1])@U.T+Z[-1];assert np.max(np.abs(np.linalg.norm(new[n]['points']-Z[-1],axis=1)-np.linalg.norm(leaf-X[-1],axis=1)))<1e-12
 notes['axis73']=dict(actual_original_clock=q['original_clock'],actual_current_front=q['front'],actual_original_path_sha256=q['original_path_sha256'],actual_bend_axis=ax.tolist(),actual_contact_bend_angle_rad=hi,actual_centerline_gap_before_m=bef[0],actual_centerline_gap_after_m=gap(Z)[0],actual_segment_length_error_m=le,actual_section_radius_error_m=re,actual_max_displacement_m=float(np.linalg.norm(Z-X,axis=1).max()),actual_tip_old=X[-1].tolist(),actual_tip_new=Z[-1].tolist(),actual_terminal_donor=n,actual_terminal_donor_rigid_rotation=U.tolist(),actual_first_ring_preserved=True)
 # True parent72 material at the old persistent leaf station .8.
 # The new annulus is actual parent72 chart material; only a ray through
 # real current intended host, and leaf root region on that host, counts.
 q70=load('floral-ap3-camellia-parent70-crown-v3-f188-dec29-proof.json','8ee8c79625634edfaeacd621b66e5bef5811b0ea1d998f9d6175618895c93ee8');d=q70['actual_new_mounts']['leaf-2235']
 # Derive literal parent72 original station center from exact original
 # branch metadata; its current material surface is queried on V,F.
 p72=dict(next(x for x in q70['actual_new_axes']if x['original_axis']==72));actual_front=evaluated_scalar_rows(branch_rows(axes[72])[0],188);assert actual_front==1.0;p72['actual_current_growth_front']=actual_front;us=source_ring_plan(axes,p72);pa=ArcPath(axes[72].points,axes[72].radii);lo,hi,f=d['actual_ring_bracket'];center=(1-f)*np.asarray(pa.at(us[lo])[0])+f*np.asarray(pa.at(us[hi])[0]);root=prior['leaf-2235']['points'][:6].mean(0);rad=unit(root-center);rr=prior['leaf-2235']['points'];assert np.linalg.norm(root-np.asarray(d['actual_base_world_m']))<1e-12
 mn=np.array([V[list(f)].min(0)for f in F]);mx=np.array([V[list(f)].max(0)for f in F]);p1=center+rad*.015;bl=np.minimum(center,p1)-1e-10;bh=np.maximum(center,p1)+1e-10;ids=np.where(np.all(mx>=bl,axis=1)&np.all(mn<=bh,axis=1))[0];hits=[]
 for fan in(0,1):
  js=[]
  for j in ids:
   for t in tris(F[j],fan):
    x=ray_triangle(center,rad,V[list(t)])
    if x is not None and x<=.015:js.append((x,int(j),t))
  if js:hits.append(min(js,key=lambda x:x[0]))
 ln=dict(original_axis=72,original_station=.8,original_birth=d['original_birth'],original_scale=d['original_scale'],actual_root_old=root.tolist(),actual_station_center=center.tolist(),actual_original_radial=rad.tolist(),actual_rays=[dict(distance_m=x[0],face=x[1],triangle=list(x[2]),actual_host=sorted(host[x[1]]))for x in hits])
 if len(hits)==2 and all(host[x[1]]=={72}for x in hits):
  sr=min(x[0]for x in hits);inset=min(d['actual_inset_m'],sr*.25);seat=center+rad*(sr-inset);Q=rr+(seat-root);assert np.max(np.abs(np.linalg.norm(Q-seat,axis=1)-np.linalg.norm(rr-root,axis=1)))<1e-12
  prior['leaf-2235']=dict(points=Q,faces=prior['leaf-2235']['faces']);ln.update(actual_new_root=seat.tolist(),actual_inset_m=inset,actual_support_radius_m=sr,actual_exact_unchanged_shape=True,actual_root_translation_m=(seat-root).tolist())
 else:ln['hold']='Current actual first ray exits not purely parent72 material on both original fans; no unsupported attachment'
 notes['leaf2235']=ln
 return C,H,W,V,F,G,R,host,old,new,mounts,meta,prior,notes
