"""Actual current f188 original upper40 individual foliage donors on
seven living juvenile axes2608..2614. Same original station/scale and
growth clock; current physically retained actual root assembly ring surface, not using
different stage's replacement branch. Prior rooted28/185/held2186 exact."""
import json
from pathlib import Path
from copy import copy
import numpy as np
from floral_ap3_camellia_core46_leaf2397_exact_dec29 import qualified_diagnostic
from floral_ap3_camellia_coherent_young_stage_source_v6_dec28 import donor,old_free
from floral_ap3_camellia_live_owner_mount_table_dec28 import surface_mount
from floral_ap3_camellia_typed_crown140_compact_exact_dec29 import load,phash,fhash
from plant_graph import source_mounted_tracks,length_fraction
D=Path(__file__).resolve().parent
def source():
 V,F,groups,held,ctx,base=qualified_diagnostic();cfg,axes,sites,skin,M,org,rotation=ctx;raw=np.asarray(skin.positions(188));tracks=source_mounted_tracks(skin,axes,sites,skin.slug,[188]);oldraw,shift,_,_=old_free(skin,raw,188);assert set(held)=={'leaf-2186'};groups['previous_held_for_peer_checks']=dict(actors=held)
 c=load('floral-ap3-camellia-typed-remaining-actors-dec29-proof.json','072ed4f6d7f879b2800f59ea84f1ae48960df1c8e12318bd44fe0e29e345e1fe');old={};new={};detail={}
 for axis in range(2608,2615):
  ids={(k,c):j for j,(a,k,c)in enumerate(skin.descriptors)if a==axis};us=skin.plans[axis]['us'];N=skin.plans[axis]['n'];ri=[]
  # Actual prior root185 retains some earlier corrected young axis coordinates,
  # unlike fresh raw Skin. Use literal existing full current ring vertex IDs.
  # No alternate original raw donor surface or interpolation of a missing ring.
  for k in range(len(us)):
   assert all((k,z)in ids for z in range(N)),(axis,k,'actual physical ring incomplete')
   ri.append([ids[k,z]for z in range(N)])
  used=np.asarray(ri);rings=V[used];source_raw_error=float(np.linalg.norm(rings-raw[used],axis=2).max());front=length_fraction(axes[axis],188)
  for s0 in [x for x in c['actors']if x.get('axis')==axis and x.get('actual_kind')=='upper']:
   i=s0['site'];s=sites[i];n=s0['name'];g,L,k,w=donor(org,cfg,sites,M,i,188,rotation);assert k=='upper' and w==s0['actual_scale'];loc=np.asarray(s['point'])+np.asarray(dict(tracks[i])[188]if i in tracks else(0.,0.,0.));z,_=shift(axis,loc);P=L+loc+z;assert phash(P)==s0['original_world_sha256']and fhash(g.f)==s0['faces_sha256'];old[n]=dict(points=P,faces=g.f);detail[n]=dict(original_axis=axis,original_site=i,original_station=s['station'],original_birth=s['birth'],original_scale=w,actual_branch_birth=axes[axis].birth,actual_branch_end=axes[axis].end,actual_branch_current_front=front,old_candidate_world_sha256=s0['candidate_world_sha256'],actual_current_raw_ring_count=len(us),actual_current_material_root185_exact=True,actual_current_raw_source_max_delta_m=source_raw_error)
   if not us[0]<=s['station']<=front+1e-8:detail[n]['actual_material_mount_hold']='Original site not on current free physical ring interval; no fake terminal placement';continue
   pivot=L[:6].mean(0);tip=L[12:18].mean(0);r=float(np.linalg.norm(L[:6]-pivot,axis=1).max());owner,m=surface_mount(rings,us,s,pivot,tip-pivot,r,188,axes,skin.slug,True);Q=L+owner;assert np.max(np.abs(np.linalg.norm(Q-Q[:6].mean(0),axis=1)-np.linalg.norm(P-P[:6].mean(0),axis=1)))<1e-12
   new[n]=dict(points=Q,faces=g.f,neck_roles=list(range(18)));detail[n]['actual_material_mount']=m
 assert len(old)==40
 return V,F,groups,old,new,detail,skin
