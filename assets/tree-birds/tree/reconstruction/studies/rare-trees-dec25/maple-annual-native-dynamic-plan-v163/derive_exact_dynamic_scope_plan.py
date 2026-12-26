"""Pure source-bound native witness plan for future accepted V16 stage.
All true 256 release identities covered; full chronology stage/date grid;
all final landed leaf prototype grade rays divided into bounded native
scope. Original cap shall not be widened. No native launch."""
import hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;G='595ec7c31d3bd6b99daf31a65dc1f6db208b75916cf99f1b42ba575d9d004b30';V='a86c7363228861d4573e71133c965514dfcb7915bc200a90128f759bf8a93413';B='63fa65fd029c8f7be3283c953d2e484f57135a1e80aec29f25fe0c79e3da10ca'
def H(x):return hashlib.sha256(x).hexdigest()
def read(p,h):b=p.read_bytes();assert H(b)==h;return json.loads(b)
def main(out):
 assert not out.exists();r=BASE/'japanese-maple';q=read(r/'adult-vegetative-renewal-v164-expectations/annual-shoot-grafts-and-seats.json',G);v=read(r/'annual-rooted-leaf-wind-v167-expectations/source-proof.json',V);b=read(r/'new-annual-winter-bud-source-v16-expectations/source-proof.json',B);assert len(q['leaves'])==256 and v['actual_256_distinct_same_pose_release_max_origin_or_rotation_norm_gap']==0 and b['actual_true_new_persistent_winter_bud_count']==128
 stages=[1,43,88,140,250,366,484,552,596,720,721,750,770,810,845,880,930,940,950,970,980,1040,1085];released={}
 for i,x in enumerate(q['leaves']):released.setdefault(x['leaf_release'],[]).append(i)
 assert len(set(i for f,a in released.items()for i in a))==256
 f=sorted(released);assert f[0]>=940 and f[-1]<=976;groups=[]
 # Group exact stage AND release/first detached quarter dates once, no
 # redundant repeated source time probes. Eight dates per existing 75s
 # cap; this is a prospective bounded plan, not actual runtime guarantee.
 dates=sorted(set(stages)|set(x for date in f for x in (date,date+.25)))
 for j in range(0,len(dates),8):
  ds=dates[j:j+8];groups.append(dict(scope=f'time-{j//8:02d}',date_samples=ds,source_full_stage_samples=[x for x in ds if x in stages],source_exact_release_indices={str(x):released[x]for x in ds if x in released},source_exact_first_detached_quarter_indices={str(x):released[int(x)]for x in ds if x%1==.25 and int(x) in released}))
 landing=[dict(scope=f'landed-{i//64:02d}',source_actor_indices=list(range(i,i+64)),source_final_real_winter_frame=1085)for i in range(0,256,64)]
 assert set(i for x in landing for i in x['source_actor_indices'])==set(range(256))
 ground=[946,950,970,980,1000,1030]
 assert all(any(x<g for x in released)for g in ground) # actual detached actors present; final1085 already exhaustive landing scopes
 assert sorted(x for g in groups for x in g['date_samples'])==dates and len(dates)==len(set(dates))
 assert sorted(i for g in groups for a in g['source_exact_release_indices'].values()for i in a)==list(range(256))and sorted(i for g in groups for a in g['source_exact_first_detached_quarter_indices'].values()for i in a)==list(range(256))
 z=dict(scope='Exact source planned distinct bounded actual V16 native gates, all same-tree ages/seasons and every true release identity, no duplicate stage probe. Full actual native final ground requires all section receipts. No native launch or acceptance.',source_exact_graft_sha256=G,source_exact_V167_wind_sha256=V,source_exact_winter_bud_sha256=B,actual_native_future_per_slot_original_wall_seconds=75,actual_native_future_same_original_thread_limit=2,actual_stage_dates=stages,actual_all_256_release_and_first_detached_quarter_identities_exactly_once=True,actual_time_sample_count=len(dates),actual_time_scope_count=len(groups),actual_time_scopes=groups,actual_final_native_landed_all256_prototype_rays=landing,actual_flight_terrain_sample_scopes=[dict(scope=f'flight-ground-{x:04d}',source_frame=x)for x in ground],actual_native_or_visual_acceptance=False)
 with out.open('x')as handle:json.dump(z,handle,sort_keys=True,indent=2);handle.write('\n')
 print(H(out.read_bytes()),out.stat().st_size,len(groups),len(f),flush=True)
if __name__=='__main__':assert len(sys.argv)==2;main(Path(sys.argv[1]))
