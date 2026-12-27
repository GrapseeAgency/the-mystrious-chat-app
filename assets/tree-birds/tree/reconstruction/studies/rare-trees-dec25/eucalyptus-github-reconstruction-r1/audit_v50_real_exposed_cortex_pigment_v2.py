"""Actual lower-bole source phase masks audit. Detect old scalar age-wrap mixing
error and prove independent tissue masks preserve new exposed tissue and old
rind boundaries. New subdued pigment recipe is an artistic source, not a
measured reflectance spectrum or native rendering claim."""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
from native_age_specific_strata_from_exact_fields_v48 import V48_PALETTE
from native_age_specific_strata_from_exact_fields_v50 import V50_PALETTE,E
def H(x):return hashlib.sha256(x).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def sm(x,a,b):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def palette(x,P):
    t=np.array([q[0]for q in P]);v=np.array([q[1][:3]for q in P]);return np.stack([np.interp(x,t,v[:,i])for i in range(3)],axis=-1)
def chroma(x):return (x.max(axis=-1)-x.min(axis=-1))/np.maximum(.001,x.max(axis=-1))
def main(cache,fields,out):
    assert not out.exists();p=json.loads((cache/'replay-proof.json').read_bytes());r=(cache/'source-expectations.json').read_bytes();assert H(r)==p['actual_cache_sha256'];B=json.loads(r)['blueprint'];c=json.loads((fields/'source-proof.json').read_bytes());a=(cache/'phase-primary.raw').read_bytes();b=(cache/'phase-neighbor.raw').read_bytes();f=(fields/'cortex-field.raw').read_bytes();assert H(a)==p['primary_atlas_sha256'] and H(b)==p['neighbor_atlas_sha256'] and H(f)==c['actual_local_cortex_fields_sha256']
    n=int(3072*6.5/B['rings'][-1]['s']);X=np.frombuffer(a,'u1').reshape(3072,768,4)[:n].astype('f8')/255;Y=np.frombuffer(b,'u1').reshape(3072,768,4)[:n].astype('f8')/255;F=np.frombuffer(f,'u1').reshape(3072,768,4)[:n].astype('f8')/255
    x=np.arctan2(X[:,:,1]*2-1,X[:,:,0]*2-1)/math.tau;y=np.arctan2(Y[:,:,1]*2-1,Y[:,:,0]*2-1)/math.tau;w=X[:,:,2]
    recipe=c['actual_color_recipe'];f44=recipe['sharpen']*sm(w,recipe['low'],recipe['high'])+(1-recipe['sharpen'])*w;f48=.84*sm(w,.34,.66)+.16*w;f50=.94*sm(w,.43,.57)+.06*w
    rows=[]
    for day in (1,30,59,90,120,150,180,203,240,270,300,330,364):
        a0=np.mod(x+day/365,1);a1=np.mod(y+day/365,1);mix44=a0*(1-f44)+a1*f44
        oldmask=sm(mix44,.24,.76);newmask=sm(a0,.24,.76)*(1-f50)+sm(a1,.24,.76)*f50
        wrap=(np.abs(a0-a1)>.75)&(f44>.15)&(f44<.85);fresh0=a0<.18;fresh1=a1<.18;assert np.all(sm(a0,.24,.76)[fresh0]==0)and np.all(sm(a1,.24,.76)[fresh1]==0)
        oldrgb=palette(a0,E.PALETTE)*(1-f44[...,None])+palette(a1,E.PALETTE)*f44[...,None]
        baseline=palette(a0,V48_PALETTE)*(1-f48[...,None])+palette(a1,V48_PALETTE)*f48[...,None];newrgb=palette(a0,V50_PALETTE)*(1-f50[...,None])+palette(a1,V50_PALETTE)*f50[...,None]
        rows.append(dict(actual_day=day,actual_source_wrap_mixed_pixels=int(wrap.sum()),actual_old_mid_age_mask_mean=float(oldmask[wrap].mean())if wrap.any()else 0.,actual_separate_local_tissue_mask_mean=float(newmask[wrap].mean())if wrap.any()else 0.,actual_wrap_mask_abs_difference_mean=float(np.mean(np.abs(oldmask[wrap]-newmask[wrap])))if wrap.any()else 0.,actual_old_mean_pigment_chroma=float(chroma(oldrgb).mean()),actual_v48_mean_pigment_chroma=float(chroma(baseline).mean()),actual_new_mean_pigment_chroma=float(chroma(newrgb).mean()),actual_fresh_tissue_independent_old_weather_mask_zero=True,actual_old_ambiguous_boundary_pixels=int(np.count_nonzero((f44>.25)&(f44<.75))),actual_v48_ambiguous_boundary_pixels=int(np.count_nonzero((f48>.25)&(f48<.75))),actual_new_ambiguous_boundary_pixels=int(np.count_nonzero((f50>.25)&(f50<.75)))))
    assert all(x['actual_new_mean_pigment_chroma']<x['actual_v48_mean_pigment_chroma']for x in rows) and all(x['actual_new_ambiguous_boundary_pixels']<x['actual_v48_ambiguous_boundary_pixels']for x in rows)
    out.mkdir(mode=0o700);q=dict(scope='Actual source lower-bole phase fields, separate local fresh/older cohort masks and coherent muted ordered pigment palette. No native renderer or photoreal claim.',actual_parent_cache_sha256=H(r),actual_exact_original_two_phase_images_retained=[H(a),H(b)],actual_exact_fields_sha256=H(f),actual_source_lower_bole_pixels=n*768,actual_13_source_date_rows=rows,actual_new_palette=V50_PALETTE,actual_v48_palette=V48_PALETTE,actual_v50_living_pale_weathering_coefficient_upper_bound=.28,actual_v48_living_pale_weathering_coefficient_upper_bound=.85,actual_old_pale_cortex_intended_to_be_supplied_by_independently_verified_physical_laminae=True,actual_old_source_palette_preserved=E.PALETTE,actual_candidate_ready=True);(out/'source-proof.json').write_bytes(J(q));print(json.dumps(q,sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','fields','out')];q=a.parse_args();main(q.cache,q.fields,q.out)
