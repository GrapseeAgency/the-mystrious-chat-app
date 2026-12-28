"""Fresh selected dry flowering shoot maturation, not historical
source recovery. Original physical terminal centerlines, junctions,
and source clocks unchanged. Only actually unbranched source axes that
can sustain real donor preceding shaft radius and currently no dry leaf/
fruit witness. No arbitrary later shrinking or whole art claim."""
import json,sys
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire
from compose_dec28_silk_fresh_epigeal_to_alternate_juvenile_stages_v2 import pairs,K as CONTACT_KERNEL
from derive_dec28_silk_jac_species_seasonal_cohort_events_v1 import phase
def main(out):
 A=need(R/'cerrado-jacaranda-study/v2-publish-source/cerrado-jacaranda-native-v2-dry-living-crown.author.json','539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3')
 C=D/'dec28-jac-fresh-mature-static-canopy-seasonal-v3';c=need(C/'fresh-jac-mature-static-canopy-seasonal-source.npz','5a66fdd6077f9d450cd1822ebb696dd606e4640fb386d7162f9f9ef002d96c5c')
 H=D/'dec28-jac-fresh-actual-terminal-extension-seats-v1';h=need(H/'fresh-jac-actual-terminal-extension-seats-receipt.json','92fff587c08e55b052187449c6a67c881984b2b384e8497c71615f421f958bae')
 Q=json.loads(A.read_bytes());T=json.loads(h.read_bytes());Z=np.load(c,allow_pickle=False);W=Z['actual_wood_ring_world'];off=Z['actual_wood_ring_offsets'];sh=Z['actual_wood_ring_shapes'];K={};exec(compile(CONTACT_KERNEL.read_bytes(),CONTACT_KERNEL.name,'exec'),K)
 # All admitted original dry phase identities, including old physical
 # holds, not merely the smaller qualified rendered scaffold.
 L=Q['leaf_anchor_witnesses'];dryax={L[int(i)]['axis']for i,e in zip(Z['all_original_adult_actor_ids'],Z['all_original_actor_events'])if phase(e,493.)[1]};fax={r['axis']for r in Q['fruit_anchor_witnesses']}
 wood=[W[off[i]:off[i+1]].astype('f8') for i in range(len(sh))];boxes=np.asarray([[v.min(0),v.max(0)]for v in wood]);answer=[];hold=[];archive={};newwood={};topology=[(wire(*s,0),wire(*s,1))for s in sh];target=.0019
 for row in T['actual_new_support_rows']:
  ax=row['axis'];n,m=sh[ax];old=wood[ax].reshape(n,m,3);C0=old.mean(1);delta=old-C0[:,None];r=np.linalg.norm(delta,axis=2).min(1)
  if ax in dryax or ax in fax:hold.append([ax,'actual old dry attached leaf or fruit axis']);continue
  if r[2]<target*1.15:hold.append([ax,'actual protected proximal shaft radius cannot sustain donor cap']);continue
  # Actual current-year dry flowering shoot wall expansion only: preserve
  # first 3 exact rings/junction; radius map from measured existing taper
  # to terminal donor basal radius. New radii must never decrease old
  # radius or create a locally swollen terminal over proximal stem.
  w=np.linspace(0,1,n-2)[1:];w=w*w*(3-2*w);rad=r.copy();rad[3:]+=w*(target-r[-1]);rad[-1]=target
  if np.any(rad<r-1e-12)or np.any(np.diff(rad[2:])>1e-8):hold.append([ax,'actual mature taper cannot meet smooth monotone reproductive wall growth',r.tolist(),rad.tolist()]);continue
  v=old.copy();v[3:]=C0[3:,None]+delta[3:]*(rad[3:]/r[3:])[:,None,None]
  assert np.array_equal(v[:3],old[:3])and np.max(abs(v.mean(1)-C0))<1e-12
  lo=v.min((0,1));hi=v.max((0,1));near=np.flatnonzero(np.all((boxes[:,0]<=hi+1e-7)&(boxes[:,1]>=lo-1e-7),axis=1));near=near[near!=ax]
  # Check exact old vs new strict nonadjacent source wood triangles both
  # source fans at initial, midpoint, final. No seat or existing source
  # contact optimized away by deleting triangles.
  OK=True;checks=[];maxarea0=0.
  for f,faces in enumerate(topology[ax]):
   touched=np.flatnonzero(np.any(faces>=3*m,axis=1));base=old.reshape(-1,3)[faces]
   def selfpairs(X):
    p=X.reshape(-1,3)[faces];nn,hit=pairs(p[touched],p,K);s=set()
    for j,k in hit:
     a=int(touched[j]);b=int(k)
     if a==b or np.intersect1d(faces[a],faces[b]).size:continue
     s.add(tuple(sorted((a,b))))
    return nn,s
   _,base_self=selfpairs(old);base_cross={}
   for j in near:
    _,hit=pairs(base[touched],wood[j][topology[j][f]],K);base_cross[int(j)]={tuple(x)for x in hit.tolist()}
   for t in(.5,1.):
    X=old+t*(v-old);nn,si=selfpairs(X);newsi=si-base_self;newcross=0;nn0=nn
    tt=X.reshape(-1,3)[faces][touched]
    for j in near:
     p0,h0=pairs(tt,wood[j][topology[j][f]],K);nn0+=p0;newcross+=len({tuple(x)for x in h0.tolist()}-base_cross[int(j)])
    area=np.linalg.norm(np.cross(tt[:,1]-tt[:,0],tt[:,2]-tt[:,0]),axis=1)*.5
    checks.append([f,t,nn0,len(newsi),newcross,float(area.min())]);OK&=len(newsi)==0 and newcross==0 and area.min()>1e-12
  if not OK:hold.append([ax,'new exact wood strict contact or degenerate face',checks]);continue
  newwood[ax]=v.reshape(-1,3);archive[f'axis_{ax:04d}_new_rings']=v.astype('f4');archive[f'axis_{ax:04d}_old_rings']=old.astype('f4');answer.append(dict(axis=ax,actual_no_old_dry_foliage_fruit=True,actual_old_min_radii_m=r.tolist(),actual_new_min_radii_m=rad.tolist(),actual_protected_first_three_exact=True,actual_centerline_exact_f8=True,actual_neighbor_axis_count=len(near),actual_checks=checks))
 # All simultaneous selected new growth pairs must not introduce a
 # contact not already present in exact old source at both fan states.
 simultaneous=[];bad=set()
 for i,a in enumerate(answer):
  ax=a['axis'];V=newwood[ax];lo=V.min(0);hi=V.max(0)
  for b in answer[i+1:]:
   j=b['axis'];U=newwood[j]
   if np.any(lo>U.max(0)+1e-7)or np.any(hi<U.min(0)-1e-7):continue
   for fan in (0,1):
    _,oldhit=pairs(wood[ax][topology[ax][fan]],wood[j][topology[j][fan]],K)
    for t in(.5,1.):
     A0=wood[ax]+t*(V-wood[ax]);B0=wood[j]+t*(U-wood[j]);nn,hh=pairs(A0[topology[ax][fan]],B0[topology[j][fan]],K);new=len({tuple(x)for x in hh.tolist()}-{tuple(x)for x in oldhit.tolist()});simultaneous.append([ax,j,fan,t,nn,new])
     if new:bad|={ax,j}
 selected=[a for a in answer if a['axis']not in bad];assert len(selected)+len(hold)+len(bad)==len(T['actual_new_support_rows'])
 # Distinct subset with actual checked dry developmental stage. Never
 # shrink back: all wet/replacement material seats must be relocated and
 # cross-crown checked before a life-stage bridge.
 S={f'axis_{a["axis"]:04d}_{k}_rings':archive[f'axis_{a["axis"]:04d}_{k}_rings']for a in selected for k in('old','new')}
 assert not out.exists();out.mkdir();p=out/'fresh-jac-dry-reproductive-terminal-growth.npz';np.savez_compressed(p,**S);r=out/'fresh-jac-dry-reproductive-terminal-growth-receipt.json';r.write_text(json.dumps(dict(scope='Fresh selected provisional Jac mature dry-bloom source stem wall development to matched physical donor cap radius1.9mm. Actual terminal axis centerline and first 3 source rings exact; no existing dry foliage/fruit axis changed. Original static pre-affine source separate; selected half/final strict wood contact checks both fans, no claim actual native, donor attachment, optical or continuous full life. New wood must persist and all later leaf seats updated, not shrink back.',source_hashes={str(x.relative_to(R)):sha(x)for x in(A,c,h,CONTACT_KERNEL)},actual_source_subset_pass=bool(selected),actual_original_whole_coverage_hold_preserved=True,actual_target_terminal_donor_radius_m=target,actual_original_terminal_candidates=len(T['actual_new_support_rows']),actual_selected_dry_axis_count=len(selected),actual_rows=selected,actual_held=hold,actual_simultaneous_checks=simultaneous,actual_simultaneous_held=sorted(bad),actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in S.items()}),indent=2)+'\n');print(sha(r),len(selected),len(hold),len(bad),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
