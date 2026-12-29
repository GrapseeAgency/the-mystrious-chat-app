"""Actual original visible f188 pioneer foliage on existing living
core axes 7/130/160/223/253, not new synthetic donors. Preserve original stations, clocks,
scales and complete geometry, true current material ring seating."""
import sys,json,hashlib
from pathlib import Path
from copy import copy
import numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
from plant_graph import source_mounted_tracks
from floral_ap3_camellia_coherent_young_stage_source_v6_dec28 import make_context,donor,old_free
from floral_ap3_camellia_live_owner_mount_table_dec28 import surface_mount
from floral_ap3_camellia_typed_rooted_crown_dec29 import source as rooted
from floral_ap3_camellia_pioneer_true_station_mount_v2_dec28 import mount as pioneer_mount
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
def source():
 from floral_ap3_camellia_typed_main_leader_pioneer_foliage_dec29 import source as prior_source
 from plant_graph import length_fraction
 V,F,groups,PO,PN,PD,PS=prior_source();groups['prior_six_pioneer']=dict(actors=PN);cfg,axes,sites,skin,M,org,rotation=make_context();raw=np.asarray(skin.positions(188));tracks=source_mounted_tracks(skin,axes,sites,skin.slug,[188]);oldraw,shift,_,_=old_free(skin,raw,188)
 census=json.load(open(D/'floral-ap3-camellia-typed-remaining-actors-dec29-proof.json'));old={};new={};detail={};targets=(7,130,160,223,253)
 for axis in targets:
  ids={(k,c):j for j,(a,k,c)in enumerate(skin.descriptors)if a==axis};us=skin.plans[axis]['us'];N=skin.plans[axis]['n']
  ref=copy(skin);ref.descriptors=list(skin.descriptors);ri=[]
  for k in range(len(us)):
   q=[]
   for c in range(N):
    if (k,c)in ids:q.append(ids[k,c])
    else:q.append(len(ref.descriptors));ref.descriptors.append((axis,k,c))
   ri.append(q)
  R=np.asarray(ref.positions(188));assert np.array_equal(R[:len(raw)],raw) and all(np.array_equal(raw[j],V[j])for j in ids.values());rings=R[np.asarray(ri)]
  for s0 in [x for x in census['actors']if x.get('axis')==axis and x.get('actual_kind')=='pioneer']:
   i=s0['site'];s=sites[i];n=s0['name'];g,local,k,w=donor(org,cfg,sites,M,i,188,rotation);assert k=='pioneer'and w==s0['actual_scale'];loc=np.asarray(s['point'])+np.asarray(dict(tracks[i])[188]if i in tracks else(0.,0.,0.));z,_=shift(axis,loc);P=local+loc+z;assert phash(P)==s0['original_world_sha256']==s0['candidate_world_sha256']and fhash(g.f)==s0['faces_sha256'],n
   old[n]=dict(points=P,faces=g.f);detail[n]=dict(original_site=i,original_axis=axis,original_station=s['station'],original_birth=s['birth'],original_scale=w)
   if not us[0]<=s['station']<=length_fraction(axes[axis],188)+1e-8:
    detail[n]['actual_material_mount_hold']='Original station outside existing free ring interval; no artificial relocation';continue
   pivot=local[:6].mean(0);tip=local[12:18].mean(0);radius=float(np.linalg.norm(local[:6]-pivot,axis=1).max());owner,m=pioneer_mount(rings,us,s,pivot,tip-pivot,radius,188,axes,skin.slug);Q=local+owner;assert np.max(np.abs(np.linalg.norm(Q-Q[:6].mean(0),axis=1)-np.linalg.norm(P-P[:6].mean(0),axis=1)))<1e-12
   new[n]=dict(points=Q,faces=g.f,neck_roles=list(range(18)));detail[n]['actual_material_mount']=m
 return V,F,groups,old,new,detail,skin
