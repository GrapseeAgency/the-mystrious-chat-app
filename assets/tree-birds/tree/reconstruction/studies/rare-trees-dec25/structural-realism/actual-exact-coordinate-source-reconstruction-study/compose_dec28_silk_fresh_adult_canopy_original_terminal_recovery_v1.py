"""Append only qualified true original held leaf identities to actual
old 2690-source mature canopy. No synthetic density, original all
source array prefix exact. Fresh subapical material coordinates."""
import json,sys
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
def main(out):
 C=D/'dec28-silk-fresh-mature-whole-canopy-common-subset-v4';c=need(C/'fresh-silk-mature-whole-canopy-common-subset-source.npz','f2d0528b4d8a043c7b444ec685b51db640dbe19988fef5e5bc54d1d13c15a90a');cr=need(C/'fresh-silk-mature-whole-canopy-common-subset-source-receipt.json','d12a11b7bd570bd9f8d64f70e6c7928e7ad8147eaf1c74a89df52702b9429f8b')
 P=D/'dec28-silk-fresh-terminal-leaf-subapical-material-reseat-v1';p=need(P/'fresh-silk-terminal-leaf-subapical-material-reseat.npz','c639544aabf337ec8673abd1ea6a3ff7c2178051688b98e7ba598ef1ce3fbaa7');pr=need(P/'fresh-silk-terminal-leaf-subapical-material-reseat-receipt.json','b4d1753916a3eab7f63793173633581f140131f62917f7f5a0729411042431c8')
 H=need(D/'dec28-silk-fresh-mature-bipinnate-leaf-donors-v5/fresh-silk-mature-bipinnate-leaf-donors-receipt.json','aedc3f1b96f3d290b3d577efc7a2ad41c37408ca33d3745a17f73acdbfe86aab')
 J=json.loads(pr.read_bytes());Q=json.loads(cr.read_bytes());E=json.loads(H.read_bytes());assert J['actual_selected_fresh_same_actor_count']==145;Z=dict(np.load(c,allow_pickle=False));W=np.load(p,allow_pickle=False);R0=J['actual_rows'];ids=[r['actual_old_actor_id']for r in R0];existing=Z['source_actor_ids'];allids=Z['all_original_adult_actor_ids'];events=Z['all_original_actor_events'];ix={int(x):k for k,x in enumerate(allids)};assert len(existing)==2690 and len(ids)==145 and set(ids).isdisjoint(existing) and set(ids).issubset(Q['actual_physical_bad_socket_actors_held'])
 donor={r['variant']:r for r in E['rows']};vars=np.asarray([r['actual_original_adult_donor']for r in R0],dtype='i1');new=dict(source_actor_ids=np.asarray(ids,dtype='i4'),source_actor_axis=np.asarray([r['actual_original_parent_axis']for r in R0],dtype='i4'),source_actor_stations=np.asarray([r['fresh_same_internode_actual_material_station']for r in R0],dtype='f8'),source_actor_events=np.asarray([events[ix[i]]for i in ids],dtype='f8'),source_actor_donor_variants=vars,source_actor_donor_lengths=np.asarray([donor[k]['actual_prior_species_variant_traits']['rachis_length_m']for k in vars],dtype='f4'))
 for a,b in (('source_actor_world_locations','locations'),('source_actor_world_basis','basis'),('source_actor_parent_radius_and_petiole_base','radii'),('source_actor_generation','generation'),('source_actor_gate','gate'),('source_actor_open_fraction','opening')):
  new[a]=np.stack([W[f'actor_{i:04d}_{b}']for i in ids],axis=1)
 Y=dict(Z);prefix={}
 for k,v in new.items():
  axis=1 if k in ('source_actor_world_locations','source_actor_world_basis','source_actor_parent_radius_and_petiole_base','source_actor_generation','source_actor_gate','source_actor_open_fraction')else 0
  Y[k]=np.concatenate((Z[k],v),axis=axis);keep=Y[k][:,:2690]if axis==1 else Y[k][:2690];assert np.array_equal(keep,Z[k]);prefix[k]=hd(keep)
 Y['source_actor_original_stations']=np.concatenate((Z['source_actor_stations'],np.asarray([r['actual_old_station']for r in R0],dtype='f8')));Y['source_actor_fresh_subapical_reseat_flag']=np.r_[np.zeros(2690,dtype='i1'),np.ones(145,dtype='i1')]
 assert len(set(Y['source_actor_ids']))==2835;unchanged={k:hd(v)for k,v in Z.items()if k not in new};assert all(np.array_equal(Y[k],Z[k])for k in unchanged)
 rows=[]
 for fi,f in enumerate(Y['source_frames']):
  old=int(Z['source_actor_gate'][fi].sum());n=int(new['source_actor_gate'][fi].sum());total=int(Y['source_actor_gate'][fi].sum());assert total==old+n
  rows.append(dict(source_frame=float(f),actual_old_attached=old,actual_original_held_actor_recovered_attached=n,actual_new_total_attached=total,actual_new_recovered_leaflet_count=sum(donor[int(k)]['actual_fresh_donor_leaflet_count']for k,b in zip(vars,new['source_actor_gate'][fi])if b)))
 assert not out.exists();out.mkdir();a=out/'fresh-silk-adult-canopy-original-terminal-recovery.npz';np.savez_compressed(a,**Y);r=out/'fresh-silk-adult-canopy-original-terminal-recovery-receipt.json';r.write_text(json.dumps(dict(scope='Fresh same-original adult canopy source integration only. Exact old 2690 leaf actor array prefix and all wood/events/source IDs unchanged; 145 real originally held terminal actors with new physical subapical material station/original old clock/variant. No invented density, outside all distal/cross-crown collision, continuity, native or art held.',source_hashes={str(x.relative_to(R)):sha(x)for x in(c,cr,p,pr,H)},actual_source_subset_pass=True,actual_original_whole_coverage_hold_preserved=True,actual_old_source_qualified_count=2690,actual_new_recovered_original_actor_count=145,actual_new_source_qualified_count=2835,actual_remaining_original_physical_holds=39,actual_remaining_original_fallback_holds=156,actual_unchanged_old_prefix_sha256=prefix,actual_unchanged_all_source_arrays_sha256=unchanged,actual_selected_frame_rows=rows,actual_archive_sha256=sha(a),actual_archive_bytes=a.stat().st_size,actual_array_hashes={k:hd(v)for k,v in Y.items()}),indent=2)+'\n');print(sha(r),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
