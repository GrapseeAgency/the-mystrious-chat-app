"""Persistent actual whole-crown emergence from old source stages through
full mature f482 seam. New source-gated grow period only once current and
all subsequent sampled material seats exist; no premature appear/vanish.
Positive affine donor deformation widens compound leaf after rachis
extension, exact final morphology. Distinct adaptive petiole seating and
strict true source ray probes. Full distal/peer and continuous held."""
import sys,json
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,unit
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire,hits_many
PINS={'silk':('9a644149ce0bba0ce02d9750440e7a761de3dedf8fa41d221c3af886c9078738','61ab73d45934a4f3af286afff05a21b334cff349643887ce4f0c493ce24c3826'),'jac':('75a38c12115050dd3ff868fc271f52f7715d0eeb8b33f4f6e367dea31db5e80f','846a6f1a7171bcf57c8424a1ec8735633d8ba5cdeb8eb42a05cc173a8ac890c3')}
def main(s,out):
 H=D/f'dec29-{s}-whole-adult-transition-material-seats-v1';p=need(H/f'{s}-whole-adult-transition-material-seats.npz',PINS[s][0]);pr=need(H/f'{s}-whole-adult-transition-material-seats-receipt.json',PINS[s][1]);Z=dict(np.load(p));assert json.loads(pr.read_bytes())['actual_source_mature_full_seam_exact'];dates=Z['source_age_frames'];oldok=Z['visible_finite_material_seat'];persist=np.logical_and.accumulate(oldok[::-1],axis=0)[::-1];assert np.all(np.diff(persist.astype('i1'),axis=0)>=0);N=oldok.shape[1];first=Z['source_actor_first_original'];start=np.maximum(first,dates[np.argmax(persist,axis=0)]);finish=start+31.;assert np.all(finish<=482.);x=np.clip((dates[:,None]-start[None,:])/31.,0,1);q=(x*x*(3-2*x)).astype('f4');q[~persist]=0;assert np.all(q[-1]==1)and np.all(np.diff(q,axis=0)>=0)
 # A positive affine shape map preserves donor's internally shared
 # physical component incidence and all pair topology (not full root
 # patch adaptive modifications). Length develops first; width follows.
 # At zero no physical geometry, final all axes exactly1.
 scale=np.stack((q**1.40,q**.75,q**1.15),axis=2).astype('f4');assert np.all(scale[q>0]>0)and np.all(scale[q==0]==0)and np.all(scale[-1]==1)
 loc=Z['actual_source_world_locations'].copy();rr=Z['actual_source_radius_and_adaptive_petiole'].copy();basis=Z['actual_source_world_basis'];axis=Z['source_actor_axis'];stations=Z['source_actor_station'];W=Z['actual_wood_ring_world'];O=Z['actual_wood_ring_offsets'];S=Z['actual_wood_ring_shapes'];groups={};holds=[];rows=[];ok=np.zeros_like(oldok);adaptive=np.zeros_like(q);nom=rr[-1,:,1]/rr[-1,:,2];assert np.all(nom>0)
 for i,a in enumerate(axis):groups.setdefault(int(a),[]).append(i)
 for k,f in enumerate(dates):
  count=0;minpet=np.inf
  for ax,ls in groups.items():
   js=[i for i in ls if persist[k,i]and q[k,i]>0]
   if not js:continue
   v=W[k,O[ax]:O[ax+1]].reshape(*S[ax],3).astype('f8');center=v.mean(1);mesh=v.reshape(-1,3);t0=mesh[wire(*S[ax],0)];t1=mesh[wire(*S[ax],1)];rays=[];centers=[];probes=[];records=[]
   for i in js:
    j=min(len(center)-2,int(stations[i]*(len(center)-1)));t=stations[i]*(len(center)-1)-j;c=center[j]*(1-t)+center[j+1]*t;T=unit(center[j+1]-center[j]);rad=loc[k,i].astype('f8')-c;rad-=T*(rad@T);rad=unit(rad);oldpet=float(rr[k,i,1]);pet=min(oldpet,float(nom[i])*max(float(scale[k,i,0]),float(scale[k,i,2])));point=loc[k,i].astype('f8')+rad*.65*(oldpet-pet)
    # Current transform has radial factors x/z; adaptive root patch
    # reduced by max physical radial scale so actual max radius is pet.
    factor=float(pet/(float(nom[i])*max(float(scale[k,i,0]),float(scale[k,i,2]))));assert 0<factor<=1.000001
    rays.append(rad);centers.append(point);probes.append(point+rad*2*pet);records.append((i,pet,factor))
   rays=np.array(rays);centers=np.array(centers);probes=np.array(probes);h=[hits_many(t,centers,rays)for t in(t0,t1)];u=[hits_many(t,probes,rays)for t in(t0,t1)]
   for j,(i,pet,factor)in enumerate(records):
    if not all(len(x[j])%2 for x in h)or any(len(x[j])%2 for x in u):holds.append([float(f),int(Z['source_actor_ids'][i]),'adaptive physical emerging petiole ray held']);continue
    ok[k,i]=True;adaptive[k,i]=factor;loc[k,i]=centers[j];rr[k,i,1]=pet;rr[k,i,2]=factor;count+=1;minpet=min(minpet,pet)
  rows.append(dict(actual_source_age_frame=float(f),actual_original_material_support_count=int(persist[k].sum()),actual_developing_actor_requested=int(sum(q[k]>0)),actual_new_finite_adaptive_root_seats=count,actual_full_size_actor_count=int(sum(ok[k]&(q[k]==1))),actual_relative_leaf_area_proxy=float(sum(np.prod(scale[k,:,0:2],axis=1)*ok[k])),actual_min_adaptive_root_radius_m=float(minpet)if count else 0))
 # Exact mature seam when already physically qualified; no invented
 # source actor end. Failed actual new probe is held explicitly.
 assert np.array_equal(scale[-1],np.ones((N,3),'f4'));assert np.array_equal(loc[-1],Z['actual_source_world_locations'][-1]);assert np.array_equal(basis[-1],Z['actual_source_world_basis'][-1]);assert np.allclose(rr[-1],Z['actual_source_radius_and_adaptive_petiole'][-1],rtol=0,atol=1e-6)
 arr=dict(source_frames=dates,actual_source_actor_ids=Z['source_actor_ids'],actual_source_actor_original_first=first,actual_fresh_persistent_development_start=start.astype('f4'),actual_fresh_persistent_development_finish=finish.astype('f4'),actual_source_actor_donor_variants=Z['source_actor_donor_variants'],actual_persistent_material_seat=persist,actual_fresh_development_fraction=q,actual_shared_donor_positive_affine_xyz=scale,actual_local_finite_adaptive_root_source=ok,actual_adaptive_root_factor=adaptive,actual_world_locations=loc,actual_world_basis=basis,actual_radius_and_adaptive_root=rr)
 assert not out.exists();out.mkdir();a=out/f'{s}-persistent-adult-crown-growth-shape.npz';np.savez_compressed(a,**arr);r=out/f'{s}-persistent-adult-crown-growth-shape-receipt.json';r.write_text(json.dumps(dict(scope='Distinct V2 fixes local variable shadow and positive affine root radius physical cap; V1 failed before output. Prospective entire adult canopy growth from exact old finite material seats, monotonic support suffix, 31 source frame fresh opening after first persistently supported sample, separate seasonal time. New shared positive affine deformation represents rachis extension before width grows; full final original donor exactly identity. Physical root ray seating local only, exact parent/peer/global/continuous/art held, old source stages preserved. Not claim natural full emergent fold anatomy or historic exact lifetime.',source_hashes={str(v.relative_to(R)):sha(v)for v in(p,pr,D/'compose_dec29_silk_jac_persistent_adult_crown_growth_shape_v1.py')},actual_input_actor_count=N,actual_raw_intermittent_support_held_count=int(np.count_nonzero(oldok&~persist)),actual_fresh_growth_monotonic=True,actual_source_mature_transform_exact=True,actual_selected_rows=rows,actual_new_adaptive_root_holds=holds,actual_archive_sha256=sha(a),actual_archive_bytes=a.stat().st_size,actual_array_hashes={k:hd(v)for k,v in arr.items()}),indent=2)+'\n');print(s,sha(r),sha(a),rows,flush=True)
if __name__=='__main__':main(sys.argv[1],Path(sys.argv[2]))
