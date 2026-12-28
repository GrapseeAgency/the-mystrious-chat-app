"""Actual source roles for one old flowering/fruiting Camellia cohort.
No duplicate sepals or new site clocks. Nonfruiting and second-year donor
actors use original source without alteration. Closed-body qualification is
local; native animated author, open capsule geometry, neighboring canopy and
735 unqualified ground flights remain held, not implicit acceptance.
"""
import hashlib,json
from pathlib import Path
import numpy as np
from floral_ap3_camellia_persistent_inner_calyx_dec28 import partition
from floral_ap3_camellia_calyx_custody_clock_dec28 import existing_clock,native_closed_partition,actual_closed_pose,THRESHOLDS
from floral_ap3_camellia_calyx_receptacle_candidate_dec28 import root_pose,smooth
from animation_plan import (second_year_reproductive_plan,scale_rows,evaluated_scalar_rows,fruit_maturity_rows,flower_senescence_rows,member_detachment_date,capsule_dehiscence_rows)
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
PINS={
 'actual-closed-custody-dec28-proof': '9407939daa0463e54c7d887e496ed692e04494efa81d2777b62efb600b487b17',
 'release-ground-dec28-proof': '6fb0ecaa0cd87b001cd393385765cefea09e2962ddb3f189867a7b0bc2a75199',
 'release-ground-batch0-10-dec28-proof': '2dc9f545222b30e40865853aef632a3d4ef779573645c16514b7a8d7b220b525',
 'release-ground-batch10-10-dec28-proof': 'ed355aa0f858b4f3a2488c4b0c79c75e9c152f59ae1c00d085560a2c21ac777d',
 'release-ground-site1716-shell0-alternate-dec28-proof': 'a9e115366225d77f5fd314aade3cf5214dae456c3f8dc8f5941d2316eb74a8ad',
}
def pinned(end):
 p=D/('floral-ap3-camellia-calyx-'+end+'.json');assert sha(p)==PINS[end];return json.loads(p.read_text())
def role(d,face_ids,name,fields=()):
 face_ids=tuple(face_ids);ids=sorted({i for j in face_ids for i in d.f[j]});remap={i:k for k,i in enumerate(ids)}
 r=dict(name=name,original_vertex_ids=ids,original_face_ids=list(face_ids),points=np.asarray(d.v)[ids],faces=[tuple(remap[i]for i in d.f[j])for j in face_ids],materials=[d.mi[j]for j in face_ids])
 for field in fields:r[field]=[getattr(d,field)[i]for i in ids]
 return r
def donor(org,cfg,v,M):
 flower=org.local_anthesis_donor(cfg,v,False,M);closed=org.capsule_dehiscence_geo(False,cfg,v,M);oldfruit=org.fruit_geo(False,cfg,v,M)
 vi,fi,members=partition(flower,M);sp,sf,bf=native_closed_partition(closed,np.asarray(oldfruit.v))
 remaining=role(flower,[i for i in range(len(flower.f))if i not in set(fi)],'original-corolla-with-outer-bracts-and-style',('anthesis_fields','senescence_fields'))
 # Retain all authored noncalyx folding, senescence and detached member IDs
 # and exact per-point field data, mapped by original role owner.
 remaining['folded_v']={i:flower.folded_v[i]for i in remaining['original_vertex_ids']if i in flower.folded_v}
 remaining['senescence_members']=flower.senescence_members
 calyx=[role(flower,faces,'retained-inner-sepal-%d'%j,('anthesis_fields','senescence_fields'))for j,(ids,faces)in enumerate(members)]
 stalk=role(closed,sf,'original-capsule-stalk',('capsule_fields',))
 # Partition original woody body and sampled actual seeds. Future opening
 # uses original target/delay fields; no unsupported seed escape acceptance.
 seed_ids={i for ids in closed.capsule_seed_ids for i in ids};wood_faces=[];seed_faces=[]
 for j in bf:
  ids=set(closed.f[j]);assert not ids&seed_ids or ids<=seed_ids
  (seed_faces if ids<=seed_ids else wood_faces).append(j)
 body=role(closed,wood_faces,'original-woody-valve-body',('capsule_fields',));seed=role(closed,seed_faces,'original-seed-mesh-held-opening',('capsule_fields',))
 for n,groups in [(len(flower.f),[remaining,*calyx]),(len(closed.f),[stalk,body,seed])]:
  ids=[i for r in groups for i in r['original_face_ids']];assert len(ids)==n and set(ids)==set(range(n))
 assert set(seed['original_vertex_ids'])==seed_ids
 return dict(bloom=remaining,calyx=calyx,stalk=stalk,body=body,seed=seed,closed=closed,calyx_points=np.asarray(flower.v)[list(vi)],closed_points=np.asarray(closed.v))
def flights():
 rows={};held={}
 for end in ('release-ground-dec28-proof','release-ground-batch0-10-dec28-proof','release-ground-batch10-10-dec28-proof','release-ground-site1716-shell0-alternate-dec28-proof'):
  for r in pinned(end)['actual_flight_rows']:
   key=(r['site'],r['member'])
   if not r['pass_local']:held[key]=r;continue
   assert key not in rows;rows[key]=dict(source_receipt=end,source_receipt_sha256=PINS[end],**r)
 assert len(rows)==115 and set(held)=={(1716,0)} and rows[1716,0]['landing_attempt']==2
 return rows,held
def site_rows(i,s):
 a=second_year_reproductive_plan(i,s,False);assert s['flower']and s['phase']<.32 and not a['selected']
 e=a['actual_first_end'];drop=member_detachment_date(flower_senescence_rows(s,False),.64)
 fr0=scale_rows(a['old_flower']);fr1=scale_rows(a['fruit']);mat=fruit_maturity_rows(s,False);op=capsule_dehiscence_rows(s,False)
 releases=[member_detachment_date(mat,t)for t in THRESHOLDS]
 rows=[]
 for f in range(1,721):
  old,fruit,m,d=(evaluated_scalar_rows(k,f)for k in(fr0,fr1,mat,op))
  seat=smooth((f-drop)/max(1,e-1-drop));scale=old if f<=e-1 else 1.
  mask=sum((1<<j)for j,t in enumerate(THRESHOLDS)if m<=t)
  assert not(d>0 and (fruit!=1 or mask))
  rows.append((f,old,fruit,m,d,scale,seat,mask))
 assert rows[e-2][5:]==rows[e-1][5:]
 for j,r in enumerate(releases):assert rows[r-2][-1]&(1<<j) and not rows[r-1][-1]&(1<<j)
 return rows,releases
def attached_pose(parts,i,s,f):
 c=existing_clock(i,s,f)
 C,_=root_pose(parts['calyx_points'],parts['closed_points'][:12],c['original_fruit_scale'],c['seat_progress'])
 X,lift=actual_closed_pose(parts['closed_points'],c)
 return C*c['calyx_and_support_scale'],X,c
