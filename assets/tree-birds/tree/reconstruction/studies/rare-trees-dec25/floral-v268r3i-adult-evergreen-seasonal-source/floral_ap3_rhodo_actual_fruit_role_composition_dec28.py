"""Compose the independently qualified real Rhodo developmental donor
roles. This is source data only: exact full original closed-body vertex
arrays, existing valve IDs/seed IDs/open targets, actual nine flower
pedicels/central rachis, original bridge and attached style/stigma.
No synthetic new pedicels, no changed clock, no native integration.
"""
import numpy as np
from floral_ap3_rhodo_true_ovary_capsule_reseat_v2_dec28 import reseat
from floral_ap3_rhodo_variant6_central_capsule_clearance_dec28 import correct
from floral_ap3_rhodo_ovary_inner_valve_source_dec28 import young_inner
from floral_ap3_rhodo_young_seed_source_dec28 import young_seeds
from floral_ap3_rhodo_ovary_to_capsule_outer_source_dec28 import exact_young_outer,growth_progress
from floral_ap3_rhodo_actual_ovary_receptacle_bridge_dec28 import receptacle
from floral_ap3_rhodo_style_common_surface_dec28 import common
from floral_ap3_rhodo_style_retained_stigma_dec28 import pose
def compose(bloom,fruit,closed,variant,scale):
 Q,G,roles=reseat(bloom,fruit,closed);B=np.asarray(bloom.v)
 if variant==6:Q,G,_=correct(Q,G,roles,B[:36])
 Y,m=young_inner(bloom,fruit,closed,Q,roles);Z,seeds=young_seeds(bloom,closed,Q,Y,roles,m)
 a=growth_progress(scale);X=(1-a)*Z+a*Q
 support=[i for i,f in enumerate(bloom.f)if set(f)<=set(range(36))]
 parts=[]
 for r in roles:
  k,j=r['role'],r['original_flower'];first=bloom.rho_bell_bases[j][0];oi=list(range(first+1210,first+1228))
  nfi=[closed.capsule_original_face_map[k*85+t]for t in range(78,85)];ni=sorted({i for fi in nfi for i in closed.f[fi]})
  o,n,style_faces=common(B[oi],Q[ni]);S=(1-a)*o+a*n
  si=list(range(oi[-1]+1,oi[-1]+24));sf=[tuple(si.index(t)for t in f)for f in bloom.f if set(f)<=set(si)]
  stigma=pose(B[si],o[-1],n[-1],a)
  _,_,_,ovfirst=exact_young_outer(bloom,fruit,closed,k,j);rp,rf,rm=receptacle(bloom,r,ovfirst)
  support.extend(r['true_pedicel_faces'])
  old_style_faces=[fi for fi,ff in enumerate(bloom.f)if set(ff)<=set(oi)];assert len(old_style_faces)==14
  assert len({bloom.mi[fi]for fi in old_style_faces})==1 and len({closed.mi[fi]for fi in nfi})==1
  body_faces=[i for i in r['body_faces']if i not in nfi]
  parts.append(dict(role=k,original_body_materials=[closed.mi[i]for i in body_faces],original_flower_style_material=bloom.mi[old_style_faces[0]],original_ripe_style_material=closed.mi[nfi[0]],actual_bridge_material=bloom.mi[r['true_pedicel_faces'][0]],original_flower=j,original_body_faces=body_faces,original_replaced_style_faces=nfi,original_style_source_vertices=oi,original_stigma_source_vertices=si,style_points=S,style_faces=style_faces,stigma_points=stigma,stigma_faces=sf,bridge_points=rp,bridge_faces=rf,actual_true_pedicel_faces=r['true_pedicel_faces'],original_valve_roles=[v for v in closed.capsule_valves if v['capsule']==k],original_seed_roles=closed.capsule_seed_ids[k*15:(k+1)*15]))
 return dict(actual_original_bloom_points=B,actual_original_support_faces=support,original_closed_body_points=X,closed_body_target=G,parts=parts,maturity=a)
