"""Actual original graph full halfdate clock source audit only. No raw skin
full cache, no all-age donor collision or native/render. Confirms the
distinct continuous future source age modulation is genuinely gradual."""
import argparse,hashlib,json,sys,math
from pathlib import Path
from floral_ap3_rhodo_continuous_young_terminal_pose_v31_source_dec28 import TARGETS,QUALIFIED_COMPACT_LEAVES,chronological_existing_leaf_flex,activation_weight
from floral_ap3_rhodo_living_tip_primordia_dec28 import smooth
D=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
for k in ('engine','manifest','output'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();assert not a.output.exists()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(a.manifest)=='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d'
assert all(sha(a.engine/n)==h for n,h in json.loads(a.manifest.read_text())['prepared_source_sha256'].items())
sys.path.insert(0,str(a.engine));from plant_graph import graph,length_fraction
cfg,axes,sites=graph('rhododendron-arboreum');times=[i/2 for i in range(2,1441)]
tips=[];leaves=[]
for i in TARGETS:
 ax=axes[i];assert ax.parent==0 and hasattr(ax,'_living_parent_support')
 fronts=[length_fraction(ax,t)for t in times];assert all(b>=c-1e-10 for c,b in zip(fronts,fronts[1:]))
 vals=[activation_weight(ax,t,f)for t,f in zip(times,fronts)]
 assert max(abs(x-y)for x,y in zip(vals,vals[1:]))<=.15
 first=next(t for t,v in zip(times,vals)if v>1e-4);last=next(t for t,v in reversed(list(zip(times,vals)))if v>1e-4)
 assert first>=ax.birth and last<=ax.end
 assert vals[0]==vals[-1]==0 and max(vals)<=1 and min(vals)>=0
 tips.append(dict(axis=i,original_birth=ax.birth,original_length_completion=ax.end,actual_first_visible_clock_halfdate=first,actual_last_visible_clock_halfdate=last,clock_weight_f115=vals[times.index(115.)],actual_max_single_halfdate_weight_delta=max(abs(x-y)for x,y in zip(vals,vals[1:])),all_original_front_monotonic=True))
for i in QUALIFIED_COMPACT_LEAVES:
 s=sites[i];vals=[chronological_existing_leaf_flex(i,s,t)for t in times]
 assert max(vals)<=.32*.82+1e-12 and min(vals)>=0 and vals[0]==vals[-1]==0
 assert all(v==0 for t,v in zip(times,vals)if t<=s['birth'] or t>=s['fade_start'])
 nz=[t for t,v in zip(times,vals)if v>1e-4]
 leaves.append(dict(site=i,variant=s['variant'],original_birth=s['birth'],original_fade_start=s['fade_start'],original_fade_end=s['fade_end'],actual_first_flex_halfdate=nz[0],actual_last_flex_halfdate=nz[-1],actual_f115_pitch_rad=vals[times.index(115.)],actual_max_single_halfdate_pitch_delta=max(abs(x-y)for x,y in zip(vals,vals[1:])),exact_f115_compact_dose=abs(vals[times.index(115.)]-.32*.82)<1e-12))
r=dict(kind='future full young-age source clock audit only, compact f115 source unchanged',source_manifest_sha256=sha(a.manifest),continuous_source_sha256=sha(D/'floral_ap3_rhodo_continuous_young_terminal_pose_v31_source_dec28.py'),prior_sharp_activation_clock_witness_sha256=sha(D/'floral-ap3-rhodo-continuous-tip-leaf-clock-dec28-source-proof.json'),audit_source_sha256=sha(Path(__file__)),actual_original_halfdates=len(times),tips=tips,leaves=leaves,original_graph_birth_and_season_clocks_not_changed=True,actual_all_age_geometry_and_contact_not_run=True,native_or_optical_acceptance=False)
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(sha(a.output),tips,leaves,flush=True)
