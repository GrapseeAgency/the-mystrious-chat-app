"""Derive distinct actual mineral weather texture from original exact
source phase-boundary/weather/fibre images, not arbitrary noise.
Locally older exposed cortex receives discontinuous matte oxide grain;
fresh green remains exact, separate tissue age computed before blend.
This is a source optical material study, not measured real reflectance."""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
def H(x):return hashlib.sha256(x).hexdigest()
def J(x):return(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def sm(x,a,b):u=np.clip((x-a)/(b-a),0,1);return u*u*(3-2*u)
def norm(x,lo,hi):return np.clip((x-lo)/(hi-lo),0,1)
def main(cache,field,out):
    assert not out.exists();p=json.load(open(cache/'replay-proof.json'));q=json.load(open(field/'source-proof.json'));a=(cache/'phase-primary.raw').read_bytes();b=(cache/'phase-neighbor.raw').read_bytes();c=(field/'cortex-field.raw').read_bytes()
    assert H(a)==p['primary_atlas_sha256']and H(b)==p['neighbor_atlas_sha256']and H(c)==q['actual_local_cortex_fields_sha256'];A=np.frombuffer(a,'u1').reshape(3072,768,4).astype('f4')/255.;B=np.frombuffer(b,'u1').reshape(3072,768,4).astype('f4')/255.;C=np.frombuffer(c,'u1').reshape(3072,768,4).astype('f4')/255.
    edge,fib,ridge,powder=np.moveaxis(C,-1,0);weather=B[:,:,2]
    # Actual original field information only. Mean weather at three
    # metric scales, not a new random texture. At lower bole actual
    # physical angular grid ~4mm and axial grid several mm per texel.
    def g(x,s):return gaussian_filter(x,sigma=s,mode=('nearest','wrap'))
    mineral=.58*g(powder,(3.2,2.1))+.42*g(weather,(5.4,3.2))
    grain=powder-g(powder,(5.0,3.0));grain2=fib-g(fib,(3.5,1.8));grain=np.clip(.5+2.3*grain+1.4*grain2,0,1)
    patch=sm(mineral,.27,.69);dry=np.clip(.57*patch+.43*sm(grain,.31,.83),0,1)
    # Physically old phase margins have local powder and fine broken
    # adhesion fragments; avoid outlining all age islands uniformly.
    old_rim=np.clip(sm(edge,.15,.61)*sm(ridge,.07,.58)*(.42+.58*dry),0,1)
    actual=np.rint(np.stack((dry,grain,old_rim,patch),axis=-1)*255).astype('u1')
    out.mkdir(mode=0o700);blob=actual.tobytes();(out/'actual-metric-living-cortex-mineral-grain.raw').write_bytes(blob)
    # Evaluate actual lower bole source age by separate original phase
    # domains, not scalar blend across old/fresh wrap.
    d=json.load(open(cache/'source-expectations.json'));span=d['blueprint']['rings'][-1]['s'];n=int(3072*6.5/span);X=A[:n];Y=B[:n];F=actual[:n].astype('f8')/255.;f=.94*sm(X[:,:,2],.43,.57)+.06*X[:,:,2]
    x=np.arctan2(X[:,:,1]*2-1,X[:,:,0]*2-1)/math.tau;y=np.arctan2(Y[:,:,1]*2-1,Y[:,:,0]*2-1)/math.tau
    rows=[]
    for day in (1,30,59,90,120,150,180,203,240,270,300,330,364):
        a0=(x+day/365)%1;a1=(y+day/365)%1;old0=sm(a0,.39,.81);old1=sm(a1,.39,.81);old=old0*(1-f)+old1*f
        actual0=old0*(.11+.47*sm(F[:,:,0],.37,.81))+.11*old0*F[:,:,2];actual1=old1*(.11+.47*sm(F[:,:,0],.37,.81))+.11*old1*F[:,:,2];mix=(actual0*(1-f)+actual1*f)
        assert np.all(actual0[a0<.18]==0) and np.all(actual1[a1<.18]==0) and mix.max()<=.69+1e-8
        fully_fresh=(a0<.18)&(a1<.18);assert np.all(mix[fully_fresh]==0)
        rows.append({'actual_day':day,'actual_original_pixels':int(mix.size),'actual_fresh_both_domains_unchanged_pixels':int(fully_fresh.sum()),'actual_aged_weather_mask_mean':float(mix.mean()),'actual_coherent_strong_weather_pixel_fraction':float(np.mean(mix>.30)),'actual_aged_weather_mask_max':float(mix.max()),'actual_fresh_tissue_cohort_weather_zero_exact':True})
    fact={'scope':'Distinct source-only living cortex mineral grain derived from literal original phase/weather/fibre fields. Genuine source age masks independently applied; no uniform saturation, no new random texture, no native or optic claim.','actual_candidate_ready':True,'actual_original_primary_sha256':H(a),'actual_original_neighbor_sha256':H(b),'actual_original_cortex_field_sha256':H(c),'actual_mineral_grain_source_sha256':H(blob),'actual_mineral_grain_bytes':len(blob),'actual_source_lower_bole_atlas_pixels':n*768,'actual_source_axial_atlas_m_per_texel':span/3072.,'actual_weather_mask_fresh_age_less_than':.18,'actual_weather_mask_maximum_literal':.69,'actual_original_source_phase_clocks_unchanged':True,'actual_source_date_rows':rows,'actual_new_local_aged_oxide_palette':[(0.,(.103,.093,.071)),(.35,(.174,.156,.124)),(.65,(.260,.222,.166)),(1.,(.314,.287,.223))]}
    (out/'source-proof.json').write_bytes(J(fact));print(json.dumps({k:v for k,v in fact.items()if k!='actual_source_date_rows'},sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','field','out')];q=a.parse_args();main(q.cache,q.field,q.out)
