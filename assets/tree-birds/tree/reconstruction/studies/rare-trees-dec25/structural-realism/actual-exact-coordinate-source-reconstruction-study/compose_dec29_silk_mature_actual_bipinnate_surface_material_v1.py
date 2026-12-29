"""Actual Albizia paired lamina surface material correction: exact V5
physical donor source built with adaxial/abaxial shells but originally
both faces received same color. Distinct actual underside material
index on genuine paired lower surface only; geometry untouched.
Actual crown exposure/season per leaf actor illustration, not measured light."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
def main(out):
 B=D/'dec28-silk-fresh-mature-bipinnate-leaf-donors-v5';b=need(B/'fresh-silk-mature-bipinnate-leaf-donors.npz','43cd810e756e7b5c5f3bad2173a645c23fb18a4465e082d4bf8e337295f76f85');br=need(B/'fresh-silk-mature-bipinnate-leaf-donors-receipt.json','aedc3f1b96f3d290b3d577efc7a2ad41c37408ca33d3745a17f73acdbfe86aab')
 P=need(D/'dec28-silk-fresh-mature-leaf-instancing-partition-v1/fresh-silk-mature-leaf-instancing-partition-source.npz','0cf2581967b60fd42c3dcbe01844de931ae2411f63897e6aed592a231093b83a')
 C=need(D/'dec29-silk-fresh-adult-nonterminal-canopy-recovery-v1/fresh-silk-adult-nonterminal-canopy-recovery.npz','ad700a65fc7444913b0e5d035188068df70ca4a44bd9be68d4bbc6639e122e7d')
 Z=np.load(b,allow_pickle=False);A=np.load(P,allow_pickle=False);K=np.load(C,allow_pickle=False);J=json.loads(br.read_bytes());arr={};rows=[]
 for k in range(2,7):
  tag=f'donor_{k}';V=Z[tag+'_vertices'];F=Z[tag+'_triangles'];M=Z[tag+'_material_indices'];grp=Z[tag+'_group_ranges'];roles=Z[tag+'_group_roles'];N=M.copy();lower=[];upper=[]
  for (s,t,a,e),role in zip(grp,roles):
   if role!=3:continue
   assert t-s==30 and e-a==56
   # Exact original source loops zsign=(1,-1) and per quad face
   # ordering upper upper lower lower, 16 each, 24 closed rim.
   for j in range(0,32,4):
    lo=np.arange(a+j+2,a+j+4);hi=np.arange(a+j,a+j+2);assert np.all(F[lo]>=s+15)and np.all(F[lo]<t)and np.all(F[hi]>=s)and np.all(F[hi]<s+15);lower.extend(lo.tolist());upper.extend(hi.tolist())
  lower=np.asarray(lower,dtype='i4');upper=np.asarray(upper,dtype='i4');assert len(lower)==len(upper)and len(lower)==int(sum(roles==3))*16;N[lower]=4
  roots=np.r_[np.arange(14),63];mask=np.all(np.isin(F,roots),axis=1);assert int(mask.sum())==21 and not np.any(mask[lower]);assert np.array_equal(M[~mask],A[tag+'_distal_material_indices']);new=N[~mask];assert np.array_equal(N[mask],A[tag+'_root_material_indices'])
  d=np.flatnonzero(new!=M[~mask]);assert len(d)==len(lower);arr[tag+'_distal_material_indices']=new;arr[tag+'_actual_lower_face_indices_distal']=d.astype('i4')
  area=lambda idx:float(np.linalg.norm(np.cross(V[F[idx,1]]-V[F[idx,0]],V[F[idx,2]]-V[F[idx,0]]),axis=1).sum()*.5)
  rows.append(dict(variant=k,actual_leaflet_count=int(sum(roles==3)),actual_upper_face_count=len(upper),actual_lower_face_count=len(lower),actual_upper_surface_area_m2=area(upper),actual_lower_surface_area_m2=area(lower),actual_unchanged_distal_geometry_hash=hd(A[tag+'_distal_vertices']),actual_unchanged_distal_triangle_hash=hd(A[tag+'_distal_triangles']),actual_root_source_material_exact=True))
 # Actual original mature compound actor crown neighbourhood. A real
 # position-based shade/age proxy, not arbitrary single green tint;
 # actual source actor identities, old gate and season clocks unchanged.
 ids=K['source_actor_ids'];positions=K['source_actor_world_locations'];lens=K['source_actor_donor_lengths'];gate=K['source_actor_gate'];gen=K['source_actor_generation'];op=K['source_actor_open_fraction'];assert len(ids)==2850
 exposure=[];colors=[]
 for i,f in enumerate(K['source_frames']):
  active=np.flatnonzero(gate[i]>0);v=positions[i];sun=np.ones(len(v));rgb=np.ones((len(v),3),dtype='f4')
  if len(active):
   tree=cKDTree(v[active,:2]);cand=tree.query_ball_point(v[active,:2],.65)
   for ai,near in zip(active,cand):
    j=active[np.asarray(near,dtype='i4')];j=j[(v[j,2]>v[ai,2]+.025)&(v[j,2]-v[ai,2]<1.20)];r=((v[j,:2]-v[ai,:2])**2).sum(1);tau=np.sum(np.exp(-r/(2*(.16+.45*lens[j])**2))*.08);sun[ai]=np.exp(-tau)
   # Sun-facing leaves brighter yellow-green, shaded leaves deeper
   # saturated green; seasonal cooler/dry leaves modestly warmer.
   leaf_young=np.clip((gen[i]>0)*(.35+.65*(1-op[i])),0,1)
   warmth=(0.,0.,.18,0.,.025)[i]
   rgb[:,0]=.70+.28*sun+.09*leaf_young+.10*warmth
   rgb[:,1]=.77+.23*sun+.08*leaf_young-.07*warmth
   rgb[:,2]=.71+.27*sun+.08*leaf_young-.14*warmth
   rgb=np.clip(rgb,.58,1.10)
  exposure.append(sun.astype('f4'));colors.append(rgb)
 arr.update(source_frames=K['source_frames'],actual_source_actor_ids=ids,actual_crown_exposure_proxy=np.asarray(exposure),actual_actor_leaf_pigment_multiplier=np.asarray(colors))
 assert not out.exists();out.mkdir();p=out/'silk-mature-actual-bipinnate-surface-material.npz';np.savez_compressed(p,**arr);r=out/'silk-mature-actual-bipinnate-surface-material-receipt.json';r.write_text(json.dumps(dict(scope='Actual original physical leaflet lower/upper surface assignment correction, immutable V5 donor geometry and exact source partition, all source clocks old preserved. New crown pigment exposure proxy derives real overhead leaf positions and source gates; illustration not empirical measured leaf reflectance/light. Native/optic and complete mature form held.',source_hashes={str(x.relative_to(R)):sha(x)for x in(b,br,P,C)},actual_source_pass=True,actual_source_actor_count=len(ids),actual_fresh_actual_lower_face_count=sum(x['actual_lower_face_count']for x in rows),actual_total_actor_lower_face_exposure_by_shared_donor=True,actual_rows=rows,actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in arr.items()}),indent=2)+'\n');print(sha(r),sha(p),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
