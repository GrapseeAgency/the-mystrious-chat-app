"""Actual original f188 juvenile terminal evergreen sprays, pioneer
leaves and lower stem axillary spray donors. Current root225 exact.
Only real living physical ring/cap/material surface seats, full original
clocks and blade shapes, original terminal neck taper supported by
current actual cap. Held original geometry retained."""
import json
from pathlib import Path
from copy import copy
import numpy as np
from floral_ap3_camellia_rooted28_225_compact_dec29 import source as prior
from floral_ap3_camellia_coherent_young_stage_source_v6_dec28 import donor,old_free
from floral_ap3_camellia_pioneer_true_station_mount_v2_dec28 import mount as pioneer_mount
from floral_ap3_camellia_terminal_woody_neck_dec28 import taper_existing_tube
from floral_ap3_camellia_live_owner_mount_table_dec28 import unit
from floral_ap3_camellia_pioneer_mixed_collar_mount_v2_dec28 import ray_triangle,tris
from floral_ap3_camellia_typed_crown140_compact_exact_dec29 import load,phash,fhash
from plant_graph import source_mounted_tracks,length_fraction
D=Path(__file__).resolve().parent
def source():
 V,F,groups,held,ctx,base=prior();cfg,axes,sites,skin,M,org,rotation=ctx;raw=np.asarray(skin.positions(188));tracks=source_mounted_tracks(skin,axes,sites,skin.slug,[188]);oldraw,shift,_,_=old_free(skin,raw,188);assert set(held)=={'leaf-2186'};groups['previous_held_for_peer_checks']=dict(actors=held)
 c=load('floral-ap3-camellia-typed-remaining-actors-dec29-proof.json','072ed4f6d7f879b2800f59ea84f1ae48960df1c8e12318bd44fe0e29e345e1fe');old={};new={};detail={};B=len(skin.descriptors);owners=[set(skin.descriptors[i][0]for i in f)if all(i<B for i in f)else set()for f in F];mn=np.array([V[list(f)].min(0)for f in F]);mx=np.array([V[list(f)].max(0)for f in F])
 for axis in (0,2608,2609,2610):
  ids={(k,c):j for j,(a,k,c)in enumerate(skin.descriptors)if a==axis};us=skin.plans[axis]['us'];N=skin.plans[axis]['n'];ri=[]
  if axis==0:
   # The root/branch collar may remove raw sectors. Reconstruct exact
   # original centerline reference only; actual physical surface ray below
   # traverses complete literal current mesh, not synthetic ring polygon.
   ref=copy(skin);ref.descriptors=list(skin.descriptors)
   for k in range(len(us)):
    q=[]
    for z in range(N):
     if (k,z)in ids:q.append(ids[k,z])
     else:q.append(len(ref.descriptors));ref.descriptors.append((axis,k,z))
    ri.append(q)
   R=np.asarray(ref.positions(188));assert all(np.array_equal(raw[j],V[j])for j in ids.values());rings=R[np.asarray(ri)]
  else:
   for k in range(len(us)):
    assert all((k,z)in ids for z in range(N)),(axis,k,'incomplete actual physical juvenile ring');ri.append([ids[k,z]for z in range(N)])
   rings=V[np.asarray(ri)]
  C=rings.mean(1);front=length_fraction(axes[axis],188)
  for s0 in [x for x in c['actors'] if x.get('axis')==axis and x.get('actual_kind') in (('foliage',)if axis==0 else ('foliage','pioneer'))]:
   i=s0['site'];s=sites[i];n=s0['name'];g,L,k,w=donor(org,cfg,sites,M,i,188,rotation);assert k==s0['actual_kind'] and w==s0['actual_scale'];loc=np.asarray(s['point'])+np.asarray(dict(tracks[i])[188]if i in tracks else(0.,0.,0.));z,_=shift(axis,loc);P=L+loc+z;assert phash(P)==s0['original_world_sha256'] and fhash(g.f)==s0['faces_sha256'];old[n]=dict(points=P,faces=g.f);detail[n]=dict(original_axis=axis,original_site=i,original_station=s['station'],original_birth=s['birth'],original_scale=w,actual_kind=k,actual_branch_current_front=front,old_candidate_world_sha256=s0['candidate_world_sha256'])
   if not us[0]<=s['station']<=front+1e-8:detail[n]['actual_material_mount_hold']='Original site not on current physical free ring interval';continue
   if k=='pioneer':
    pivot=L[:6].mean(0);tip=L[12:18].mean(0);r=float(np.linalg.norm(L[:6]-pivot,axis=1).max());o,m=pioneer_mount(rings,us,s,pivot,tip-pivot,r,188,axes,skin.slug);Q=L+o;neck=18
   elif axis!=0:
    assert s['station']==1. and front>.999999
    cap=C[-1];t=unit(cap-C[-2]);r=float(np.linalg.norm(rings[-1]-cap,axis=1).max());L2,factor=taper_existing_tube(L,r);pivot=L2[:8].mean(0);sr=float(np.linalg.norm(L2[:8]-pivot,axis=1).max());inset=min(.00065,.35*r,.75*sr);o=cap-t*inset-pivot;Q=L2+o;assert np.array_equal(L[32:],L2[32:]);m=dict(actual_parent_cap_center=cap.tolist(),actual_parent_cap_tangent=t.tolist(),actual_parent_cap_radius_m=r,actual_neck_factor=factor,actual_child_parent_ratio=sr/r,actual_inset_m=inset,actual_leaf_geometry_unchanged=True,actual_translation=o.tolist());neck=32
   else:
    u=s['station'];lo=max(j for j,x in enumerate(us)if x<=u);hi=min(j for j,x in enumerate(us)if x>=u);f=(u-us[lo])/(us[hi]-us[lo])if hi!=lo else 0.;center=(1-f)*C[lo]+f*C[hi];t=unit(C[min(hi+1,len(C)-1)]-C[max(0,lo-1)]);pivot=L[:8].mean(0);v=L[24:32].mean(0)-pivot;v=v-t*(v@t);r=float(np.linalg.norm(L[:8]-pivot,axis=1).max())
    if np.linalg.norm(v)<1e-8:detail[n]['actual_material_mount_hold']='Original sprig axis parallel to main stem; no invented radial direction';continue
    v=unit(v);end=center+v*.2;blo=np.minimum(center,end)-1e-10;bhi=np.maximum(center,end)+1e-10;ix=np.where(np.all(mx>=blo,axis=1)&np.all(mn<=bhi,axis=1))[0];hits=[]
    for d in (0,1):
     q=[]
     for j in ix:
      for tri in tris(F[j],d):
       y=ray_triangle(center,v,V[list(tri)])
       if y is not None and y<=.2:q.append((y,int(j),tri))
     if q:hits.append(min(q,key=lambda x:x[0]))
    if len(hits)!=2 or not all(owners[x[1]]=={0}for x in hits):
     detail[n]['actual_material_mount_hold']='No actual pure main-stem surface exit at original source radial';detail[n]['actual_ray_hits']=[dict(distance_m=x[0],face=x[1],original_axes=sorted(owners[x[1]]))for x in hits];continue
    sr=min(x[0]for x in hits);inset=min(.00065,.35*sr,.75*r);o=center+v*(sr-inset)-pivot;Q=L+o;neck=32;m=dict(actual_main_station_center=center.tolist(),actual_original_woody_sprig_radial=v.tolist(),actual_ray_exits=[dict(distance_m=x[0],face=x[1],triangle=list(x[2]))for x in hits],actual_inset_m=inset,actual_translation=o.tolist(),actual_donor_shape_unchanged=True)
   new[n]=dict(points=Q,faces=g.f,neck_roles=list(range(neck)));detail[n]['actual_material_mount']=m
 assert len(old)==18
 return V,F,groups,old,new,detail,skin
