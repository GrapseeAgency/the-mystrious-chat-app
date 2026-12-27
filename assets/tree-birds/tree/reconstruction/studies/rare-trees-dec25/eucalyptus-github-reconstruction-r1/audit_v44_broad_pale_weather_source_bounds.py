"""Actual lower-bole source age/field bounds for V44 pale weathered cortex.
No procedural native noise evaluation presumed. Bound the V44 source
weathering mask at patch noise extremes, compare V43 field mask, prove
fresh exposed phase remains unchanged. Source metric, not visual proof."""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
def H(x):return hashlib.sha256(x).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def sm(x,a,b):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def main(cache,fields,out):
    assert not out.exists();q=json.loads((cache/'replay-proof.json').read_bytes());raw=(cache/'source-expectations.json').read_bytes();assert H(raw)==q['actual_cache_sha256'];S=json.loads(raw);p=json.loads((fields/'source-proof.json').read_bytes())
    a=(cache/'phase-primary.raw').read_bytes();b=(cache/'phase-neighbor.raw').read_bytes();f=(fields/'cortex-field.raw').read_bytes();assert H(a)==q['primary_atlas_sha256'] and H(b)==q['neighbor_atlas_sha256'] and H(f)==p['actual_local_cortex_fields_sha256']
    n=int(3072*6.5/S['blueprint']['rings'][-1]['s']);assert n>=240
    tex=np.frombuffer(a,'u1').reshape(3072,768,4)[:n].astype('f8')/255.;tex2=np.frombuffer(b,'u1').reshape(3072,768,4)[:n].astype('f8')/255.;field=np.frombuffer(f,'u1').reshape(3072,768,4)[:n].astype('f8')/255.
    phase0=np.arctan2(2*tex[:,:,1]-1,2*tex[:,:,0]-1)/math.tau;phase1=np.arctan2(2*tex2[:,:,1]-1,2*tex2[:,:,0]-1)/math.tau;edge,fiber,ridge,powder=np.moveaxis(field,-1,0);weight=tex[:,:,2];weather=tex2[:,:,2];recipe=p['actual_color_recipe'];w=recipe['sharpen']*sm(weight,recipe['low'],recipe['high'])+(1-recipe['sharpen'])*weight
    rows=[]
    for d in (0,30,60,90,120,150,180,210,240,270,300,330,365):
        age=((phase0+d/365.)%1)*(1-w)+((phase1+d/365.)%1)*w
        v43=np.minimum(.61,sm(age,.38,.91)*sm(powder,.37,.84)*(.12+.47*sm(weather,.19,.78))+.24*sm(edge,.23,.83)*sm(age,.24,.78)*sm(fiber,.24,.77))
        ox=sm(age,.15,.73);dry=sm(powder,.12,.76);torn=.38*sm(edge,.09,.67)*sm(age,.18,.75)*sm(fiber,.17,.79)
        lo=np.minimum(.92,ox*(.18+.74*dry*.48)+torn);hi=np.minimum(.92,ox*(.18+.74*dry*.96)+torn)
        fresh=age<.15;assert np.all(lo[fresh]==0)and np.all(hi[fresh]==0) and np.all(hi>=lo)
        rows.append(dict(local_day=d,actual_old_v43_mean_weather_mix=float(v43.mean()),actual_v44_lower_mean_weather_mix=float(lo.mean()),actual_v44_upper_mean_weather_mix=float(hi.mean()),actual_old_v43_area_mix_over_25pct=float(np.mean(v43>.25)),actual_new_lower_area_mix_over_25pct=float(np.mean(lo>.25)),actual_new_upper_area_mix_over_25pct=float(np.mean(hi>.25)),actual_fresh_exposure_area=float(fresh.mean()),actual_fresh_no_weather_change=True))
    assert all(x['actual_new_lower_area_mix_over_25pct']>x['actual_old_v43_area_mix_over_25pct']for x in rows)
    out.mkdir(mode=0o700);r=dict(scope='Actual lower-bole phase and metric fields from prior exact source; V44 broad pale weathering mask conservative lower/upper values over actual patch noise domain. No native shading or visual claim.',actual_parent_cache_sha256=H(raw),actual_prior_fields_sha256=H(f),actual_lower_source_atlas_rows=n,actual_lower_source_pixels=n*768,actual_13_local_day_witness_rows=rows,actual_original_phase_texture_and_clock_unchanged=True,actual_early_fresh_tissue_no_weather_mask=True)
    (out/'source-proof.json').write_bytes(J(r));print(json.dumps(r,indent=2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('cache','fields','out')];a=p.parse_args();main(a.cache,a.fields,a.out)
