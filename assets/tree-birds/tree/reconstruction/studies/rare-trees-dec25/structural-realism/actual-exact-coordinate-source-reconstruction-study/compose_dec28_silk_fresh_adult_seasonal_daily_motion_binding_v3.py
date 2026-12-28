"""Actual 2690 mature adult source identities, seasonal attachment
gates UNCHANGED, and distinct age-sensitive selected diel leaf motion
states from qualified real V5 donor local hinge geometry."""
import json,sys
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
def main(out):
 A=need(R/'persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json','0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe')
 C=D/'dec28-silk-fresh-mature-whole-canopy-common-subset-v4';c=need(C/'fresh-silk-mature-whole-canopy-common-subset-source.npz','f2d0528b4d8a043c7b444ec685b51db640dbe19988fef5e5bc54d1d13c15a90a')
 H=D/'dec28-silk-fresh-mature-nyctinastic-leaflet-motion-v1';h=need(H/'fresh-silk-mature-nyctinastic-leaflet-motion-receipt.json','47285bdb33fec1bdeebe57e7b5cf8fe5e01dc31fbe4cf28774ce403920b3b26b');hp=need(H/'fresh-silk-mature-nyctinastic-leaflet-motion.npz','b3eb789e16ebaef211d2d8fdc1f8a0cde80d8d3e1f8eac7146bd09f3b451ed13')
 J=json.loads(A.read_bytes());P=json.loads(h.read_bytes());Z=np.load(c,allow_pickle=False);W=np.load(hp,allow_pickle=False);assert P['actual_all_motion_poses_qualified'];F=Z['source_frames'];ids=Z['source_actor_ids'];G=Z['source_actor_gate'];E=Z['source_actor_events'];N=Z['source_actor_generation'];opening=Z['source_actor_open_fraction'];variants=Z['source_actor_donor_variants']
 assert len(ids)==2690 and len(F)==5 and np.all(opening[G>0]==1)
 first=np.asarray([J['leaf_anchor_witnesses'][int(i)]['first']for i in ids]);assert np.all(first<=451) and int(np.count_nonzero(first==451))==5
 for k in set(variants):assert np.array_equal(W[f'donor_{k}_qualified_rotation_deg'],np.asarray([0,20,40],dtype='f4'))
 # Relative source development proxy, not empirical calendar: older
 # original cohort progressively closes less and opens earlier; new
 # fully expanded replacement remains a distinct young organ. No
 # attachment/geometry shrink or seasonal event time change.
 old=np.clip((F[:,None]-first[None,:])/(E[:,0]-first)[None,:],0,1);age=np.where(N>0,0,old);older=(age>.72)&(G>0)
 # Discrete source solar-hour diagnostic states only; no civil timezone
 # or latitude/date claims. Existing geometry qualified 0/20/40, not
 # arbitrary interpolation or biologically full closure.
 hours=np.asarray([0,4,6,8,12,16,18,20,22,24],dtype='f4');angles=np.zeros((len(F),len(hours),len(ids)),dtype='i1')
 for fi,f in enumerate(F):
  for hi,t in enumerate(hours):
   for k in np.flatnonzero(G[fi]>0):
    if older[fi,k]:val=20 if t<=4 or t>=20 else 0
    else:val=40 if t<=4 or t>=22 else 20 if t==6 or t==20 else 0
    angles[fi,hi,k]=val
 assert np.all(angles[np.broadcast_to(G[:,None,:]==0,angles.shape)]==0)and np.all(angles[:,0]==angles[:,-1])
 rows=[]
 for fi,f in enumerate(F):
  rows.append(dict(source_frame=float(f),actual_unchanged_attached=int(G[fi].sum()),actual_older_source_proxy_actors=int(older[fi].sum()),actual_qualified_midnight_partial_hinge_20deg=int(sum(angles[fi,0]==20)),actual_qualified_midnight_partial_hinge_40deg=int(sum(angles[fi,0]==40)),actual_day_all_attached_open=not np.any(angles[fi,4])))
 assert not out.exists();out.mkdir();p=out/'fresh-silk-adult-seasonal-daily-motion-binding.npz';X=dict(source_frames=F,source_actor_ids=ids,source_actor_generation=N,source_actor_gate=G,source_actor_open_fraction=opening,independent_relative_solar_hour_samples=hours,actual_donor_hinge_selected_deg=angles,actual_older_source_age_proxy=older,source_actor_donor_variant=variants);np.savez_compressed(p,**X);r=out/'fresh-silk-adult-seasonal-daily-motion-binding-receipt.json';r.write_text(json.dumps(dict(scope='Fresh adult source selected separate diel motion states from actual local hinge qualified 0/20/40deg, unchanged seasonal attachment, source dates and physical donor identity. Exact discrete states, not interpolation, empirical calendar, complete night closure, global canopy contact, native or art acceptance. Age-dependent timing qualitative experimental support; relative source threshold and selected degrees are art-model parameters not measured species.',source_hashes={str(x.relative_to(R)):sha(x)for x in(A,c,h,hp)},botanical_primary='https://pubmed.ncbi.nlm.nih.gov/16663959/',actual_all_source_actor_count=len(ids),actual_original_seasonal_gates_unchanged=True,actual_source_selected_clock_pass=True,actual_source_rows=rows,actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in X.items()}),indent=2)+'\n');print(sha(r),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
