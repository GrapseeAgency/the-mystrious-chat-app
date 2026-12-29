"""Append real physically supported original nonterminal adult leaf actors.
All earlier 2835 identities, exact old poses, and all old wood untouched."""
import json,sys
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
def main(out):
 C=D/'dec28-silk-fresh-adult-canopy-original-terminal-recovery-v1';c=need(C/'fresh-silk-adult-canopy-original-terminal-recovery.npz','ace1c6a06327d3a08828ec56fd2bdae58639cfb405370f1bd6e9aaf5ff7d45b9');cr=need(C/'fresh-silk-adult-canopy-original-terminal-recovery-receipt.json','de5683211b4156cf32698885b359c1543f2f067244b3bb3d8814d073d56b2a33')
 P=D/'dec29-silk-fresh-nonterminal-leaf-material-reseat-v1';p=need(P/'fresh-silk-nonterminal-leaf-material-reseat.npz','9585a89aa063c1a3710bca2994248c568d43d5f1617ff3c96926d7302b3f56c1');pr=need(P/'fresh-silk-nonterminal-leaf-material-reseat-receipt.json','351bae9e075eb80412786b03289a4aef925b9d17cdbedb7cb8b574287a6410b9')
 H=need(D/'dec28-silk-fresh-mature-bipinnate-leaf-donors-v5/fresh-silk-mature-bipinnate-leaf-donors-receipt.json','aedc3f1b96f3d290b3d577efc7a2ad41c37408ca33d3745a17f73acdbfe86aab')
 J=json.loads(pr.read_bytes());Q=json.loads(cr.read_bytes());E=json.loads(H.read_bytes());assert J['actual_selected_fresh_same_actor_count']==15 and Q['actual_new_source_qualified_count']==2835
 Z=dict(np.load(c,allow_pickle=False));W=np.load(p,allow_pickle=False);R0=J['actual_rows'];ids=[r['actual_old_actor_id']for r in R0];existing=Z['source_actor_ids'];allids=Z['all_original_adult_actor_ids'];events=Z['all_original_actor_events'];ix={int(x):k for k,x in enumerate(allids)};assert len(existing)==2835 and len(ids)==15 and set(ids).isdisjoint(existing) and set(ids).issubset(allids)
 donor={r['variant']:r for r in E['rows']};vars=np.asarray([r['actual_original_adult_donor']for r in R0],dtype='i1');new=dict(source_actor_ids=np.asarray(ids,dtype='i4'),source_actor_axis=np.asarray([r['actual_original_parent_axis']for r in R0],dtype='i4'),source_actor_stations=np.asarray([r['fresh_same_internode_actual_material_station']for r in R0],dtype='f8'),source_actor_events=np.asarray([events[ix[i]]for i in ids],dtype='f8'),source_actor_donor_variants=vars,source_actor_donor_lengths=np.asarray([donor[k]['actual_prior_species_variant_traits']['rachis_length_m']for k in vars],dtype='f4'))
 for a,b in (('source_actor_world_locations','locations'),('source_actor_world_basis','basis'),('source_actor_parent_radius_and_petiole_base','radii'),('source_actor_generation','generation'),('source_actor_gate','gate'),('source_actor_open_fraction','opening')):
  new[a]=np.stack([W[f'actor_{i:04d}_{b}']for i in ids],axis=1)
 new['source_actor_original_stations']=np.asarray([r['actual_old_station']for r in R0],dtype='f8')
 new['source_actor_fresh_subapical_reseat_flag']=np.zeros(15,dtype='i1')
 Y=dict(Z);prefix={}
 for k,v in new.items():
  axis=1 if k in ('source_actor_world_locations','source_actor_world_basis','source_actor_parent_radius_and_petiole_base','source_actor_generation','source_actor_gate','source_actor_open_fraction')else 0
  Y[k]=np.concatenate((Z[k],v),axis=axis);keep=Y[k][:,:2835]if axis==1 else Y[k][:2835];assert np.array_equal(keep,Z[k]);prefix[k]=hd(keep)
 Y['source_actor_fresh_nonterminal_reseat_flag']=np.r_[np.zeros(2835,dtype='i1'),np.ones(15,dtype='i1')]
 assert len(set(Y['source_actor_ids']))==2850;unchanged={k:hd(v)for k,v in Z.items()if k not in new};assert all(np.array_equal(Y[k],Z[k])for k in unchanged)
 rows=[]
 for fi,f in enumerate(Y['source_frames']):
  old=int(Z['source_actor_gate'][fi].sum());n=int(new['source_actor_gate'][fi].sum());total=int(Y['source_actor_gate'][fi].sum());assert total==old+n
  rows.append(dict(source_frame=float(f),actual_old_attached=old,actual_original_held_actor_recovered_attached=n,actual_new_total_attached=total,actual_new_recovered_leaflet_count=sum(donor[int(k)]['actual_fresh_donor_leaflet_count']for k,b in zip(vars,new['source_actor_gate'][fi])if b)))
 assert not out.exists();out.mkdir();a=out/'fresh-silk-adult-nonterminal-canopy-recovery.npz';np.savez_compressed(a,**Y);r=out/'fresh-silk-adult-nonterminal-canopy-recovery-receipt.json';r.write_text(json.dumps(dict(scope='Exact original common canopy source only. Original 2835 leaves retained byte-identically, 15 previously held genuine source actors restored at physical original between-adjacent-node envelopes across five dates and original clocks. Remaining 24 physical and 156 fallback actors explicitly held. Full mesh/cross-crown continuous contacts and native/optic remain unverified.',source_hashes={str(x.relative_to(R)):sha(x)for x in(c,cr,p,pr,H)},actual_source_subset_pass=True,actual_old_source_qualified_count=2835,actual_new_recovered_original_actor_count=15,actual_new_source_qualified_count=2850,actual_remaining_original_physical_holds=24,actual_remaining_original_fallback_holds=156,actual_unchanged_old_prefix_sha256=prefix,actual_unchanged_all_source_arrays_sha256=unchanged,actual_selected_frame_rows=rows,actual_archive_sha256=sha(a),actual_archive_bytes=a.stat().st_size,actual_array_hashes={k:hd(v)for k,v in Y.items()}),indent=2)+'\n');print(sha(r),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
