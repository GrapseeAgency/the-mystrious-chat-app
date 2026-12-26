"""Actual authored source event trajectories, to select meaningful future
native optics rather than arbitrary attractive dates. Source/camera planning,
not native or optical approval and not a substitute for lifecycle film."""
import argparse,hashlib,json,sys
from pathlib import Path
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--engine',type=Path,required=True);p.add_argument('--species',required=True,choices=['rhododendron-arboreum','camellia-japonica']);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 E=a.engine.resolve();manifest=json.loads((D/'prepared-source-hashes.json').read_text());assert not a.output.exists()
 assert all(sha(E/n)==h for n,h in manifest['prepared_source_sha256'].items());sys.path.insert(0,str(E))
 import numpy as np
 from plant_graph import graph
 from animation_plan import foliage_rows,pioneer_rows,renewal_rows,flower_rows,flower_open_rows,scale_rows
 c,axes,sites=graph(a.species);rho=a.species.startswith('rho');fs=np.arange(1,721)
 keys=['evergreen','pioneer','renewal','bud','flower','fully_open_flower','fruit'];counts={k:np.zeros(720,dtype=np.int32) for k in keys};weighted={k:np.zeros(720) for k in ('evergreen','pioneer','renewal','bud','flower','fruit')}
 def arr(rows):
  x,y=zip(*rows);return np.interp(fs,x,y)
 def add(k,values,threshold):
  counts[k]+=(values>threshold);weighted[k]+=values
 for s in sites:
  if s.get('interim'):
   add('pioneer',arr(scale_rows(pioneer_rows(s))),.45);continue
  add('evergreen',arr(scale_rows(foliage_rows(s))),.45)
  if not s.get('juvenile') and s['phase']<.42:add('renewal',arr(scale_rows(renewal_rows(s,rho))),.45)
  if s['flower']:
   b,c,fr,fe=flower_rows(s,rho);b=arr(scale_rows(b));c=arr(scale_rows(c));fr=arr(scale_rows(fr));op=arr(flower_open_rows(s,rho))
   add('bud',b,.30);add('flower',c,.60);add('fruit',fr,.30)
   counts['fully_open_flower']+=((c>=.75)&(op>=.85))
 peak=407 if rho else 390;pts=[1,85,115,180,365,peak,533,648,720]
 rows=[dict(frame=f,actual_authored_source_visible_cohorts={k:int(v[f-1]) for k,v in counts.items()},actual_authored_source_scale_sums={k:float(v[f-1]) for k,v in weighted.items()}) for f in pts]
 best=int(np.argmax(counts['fully_open_flower'][:600]))+1
 assert counts['flower'][114]==0 and counts['bud'][114]==0 and counts['fruit'][114]==0
 assert counts['fully_open_flower'][peak-1]>0 and counts['fruit'][532]>0 and counts['bud'][647]>0
 # Exact prior dense source action rows; native independent source
 # actor and optical stock still required. Whole-crown sudden transitions
 # are a separate issue from individual organ abscission morphology.
 result=dict(scope='Actual ordinary source per-site action schedule interpolation for optics date planning; no actual native or visual outcome claimed.',species=a.species,
  source_manifest_sha256=sha(D/'prepared-source-hashes.json'),actual_selected_source_optic_stage_rows=rows,actual_nominal_peak_frame=peak,actual_more_fully_open_source_peak_frame=best,
  fully_open_at_nominal_peak=int(counts['fully_open_flower'][peak-1]),fully_open_at_source_max=int(counts['fully_open_flower'][best-1]),
  maximum_one_frame_source_cohort_change_counts={k:int(np.max(np.abs(np.diff(v)))) for k,v in counts.items()},
  actual_adult_evergreen_source_min_substantial_count=int(np.min(counts['evergreen'][364:])),
  actual_adult_evergreen_source_max_substantial_count=int(np.max(counts['evergreen'][364:])),
  limitation='Existing recovered fresh generator uses authored corolla unfolding geometry and smooth source organ scales; actual individual calyx, petal fall/seed release and whole-life optics require fresh native and artist review. Missing later native-only corrections not claimed.',
  native_validated=False,render_validated=False)
 a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print('SEALED SEASONAL OPTIC PLAN',sha(a.output),a.output.stat().st_size,flush=True)
if __name__=='__main__':main()
