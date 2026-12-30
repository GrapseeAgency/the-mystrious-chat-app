"""Deterministic broad, irregular material-age atlas on the actual E5 bole chart.

This is a fresh art candidate, not a recovered native file. The 48 previous
physical sheet footprints retain their original phase at every fully covered
sample. The original E5 geometry/rings/clock/UVs remain immutable.
"""
from pathlib import Path
import hashlib, json, math, random, sys
import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
SRC = BASE/'rainbow-eucalyptus/revision-e5/Source'
sys.path.insert(0, str(SRC))
sys.dont_write_bytecode = True
import bark_field_e5 as OLD
TAU = 2*math.pi

def sha(b): return hashlib.sha256(b).hexdigest()
def smooth(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)
def angular(x): return (x+math.pi)%TAU-math.pi

def original_sheet_plan(length):
    # Literal E5 continuity_wood source seed, counts and ranges. Its source
    # seed/placement is replayed, not edited or called a new empirical scan.
    rng=random.Random(61052);patch=[];n=max(4,int(length/.66))
    for j in range(n):
        s=length*(j+.40)/n
        for k in range(5):
            patch.append(dict(s=s+rng.uniform(-.25,.25),theta=(k*TAU/5+j*1.17+rng.uniform(-.55,.55))%TAU,length=rng.uniform(.65,2.65),width=rng.uniform(.23,.60),phase=rng.random()))
    _,sheets=OLD.seed_plan(length,patch)
    return sheets

def patches(length):
    rng=random.Random(30261230);out=[];n=max(12,int(length/1.03))
    for j in range(n):
        count=7+(j%3==1)
        for k in range(count):
            # Nonperiodic elongated tissue areas, angularly staggered as
            # they approach one another. No repeated axial colour band.
            z=length*(j+rng.uniform(.035,.965))/n
            az=(k*TAU/count+j*1.438+rng.uniform(-.44,.44))%TAU
            h=rng.uniform(.47,1.86)*(1.40 if rng.random()<.25 else 1.)
            width=rng.uniform(.19,.53)
            out.append(dict(id=len(out),z=z,az=az,height=h,width=width,
                slant=rng.uniform(-.14,.14),bend=rng.uniform(.035,.13),
                phase=rng.random(),seed=rng.random()*TAU))
    return out

def field(length, old_sheets, width=OLD.WIDTH, height=OLD.HEIGHT):
    seed=patches(length); primary=np.empty((height,width,4),np.uint8);neighbor=np.empty_like(primary)
    ids=np.empty((height,width),np.int32);sheet_count=np.zeros(len(old_sheets),np.int64)
    sheet_exact=np.zeros_like(sheet_count);edge_pixels=0;weather_total=0.
    a=(np.arange(width)[None,:]+.5)*TAU/width
    for j in range(0,height,64):
        end=min(height,j+64);z=(np.arange(j,end)[:,None]+.5)*length/height
        # Bounded continuous periodic warp makes the areas taper, meander
        # and tear without introducing a visible seam at azimuth zero.
        zz=z+.045*np.sin(a*3+z*1.2)+.017*np.sin(a*9-z*4.9)
        aa=a+.051*np.sin(z*2.3+a*3)+.016*np.sin(z*17.-a*8)
        shape=(end-j,width);d=np.full(shape,np.inf);q=d.copy()
        ph=np.zeros(shape);ph2=np.zeros(shape);lab=np.zeros(shape,np.int32)
        lo=float(z.min());hi=float(z.max())
        # Conservative lower axial bound for this chunk. Widest likely
        # patches are still evaluated under the exact same metric.
        for k in sorted(seed,key=lambda x:abs(x['z']-(lo+hi)/2)):
            lower=max(0.,lo-k['z']-.065,k['z']-hi-.065)/k['height']
            if lower*lower-.14>float(q.max()): continue
            u=(zz-k['z'])/k['height'];v=angular(aa-k['az']-k['slant']*(zz-k['z'])-k['bend']*np.sin(u*2.2+k['seed']))/k['width']
            x=u*u+v*v+.082*np.sin(u*13.2+v*3.1+k['seed'])+.041*np.sin(u*29.7-v*8.9+k['seed'])
            first=x<d;second=(~first)&(x<q)
            ph2=np.where(first,ph,np.where(second,k['phase'],ph2));q=np.where(first,d,np.minimum(q,x))
            d=np.where(first,x,d);ph=np.where(first,k['phase'],ph);lab=np.where(first,k['id'],lab)
        # Narrow actual age boundaries; weather comes from separate metric
        # variation instead of blurring all pigments to a common brown.
        blend=.5*np.exp(-11.2*np.maximum(0,q-d))
        weather=np.clip(.24+.115*np.sin(a*9+z*5.7)+.10*np.sin(a*17-z*11.5)+.08*np.sin(a*3+z*1.7)+.06*np.sin(a*41+z*28.3),0,1)
        # Preserve exact old footprint phase where its physical lamina is
        # present, maintaining original sheet/mark correspondence at all
        # dates. Ragged real chart margin only affects narrow feather.
        for i,k in enumerate(old_sheets):
            s0=k['s']-.5*k['length'];s1=k['s']+.5*k['length']
            if s0>hi+.025 or s1<lo-.025:continue
            u=(z-s0)/k['length'];mid,l,r=OLD.sheet_border(k,u)
            delta=angular(a-mid);t=np.abs(delta)/np.where(delta<0,l,r)
            inside=(u>=0)&(u<=1)&(t<=1)
            inner=(u>=.025)&(u<=.975)&(t<=.90)
            shell=(u>=-.015)&(u<=1.015)&(t<1.07)
            f=smooth((1.07-t)/.17)*smooth((.015+np.minimum(u,1-u))/.04)
            ph2=np.where(shell,ph,ph2);ph=np.where(shell,k['phase'],ph)
            blend=np.where(shell,1-f,blend);blend=np.where(inner,0.,blend)
            lab=np.where(inside,len(seed)+i,lab)
            # A physically exposed edge weathers differently. It does not
            # change the actual shoot, root or annual clock of the tree.
            weather=np.where(shell,np.maximum(weather,.14+.24*(1-f)),weather)
            sheet_count[i]+=int(inner.sum())
        # Actual native sheets are non-overlapping. Restore their literal
        # interiors after all feather contributions, then independently
        # re-read the final phase arrays. No fringe may recolour old skin.
        for i,k in enumerate(old_sheets):
            s0=k['s']-.5*k['length'];s1=k['s']+.5*k['length']
            if s0>hi+.025 or s1<lo-.025:continue
            u=(z-s0)/k['length'];mid,l,r=OLD.sheet_border(k,u);delta=angular(a-mid);t=np.abs(delta)/np.where(delta<0,l,r)
            inner=(u>=.025)&(u<=.975)&(t<=.90)
            ph=np.where(inner,k['phase'],ph);blend=np.where(inner,0.,blend)
        for i,k in enumerate(old_sheets):
            s0=k['s']-.5*k['length'];s1=k['s']+.5*k['length']
            if s0>hi+.025 or s1<lo-.025:continue
            u=(z-s0)/k['length'];mid,l,r=OLD.sheet_border(k,u);delta=angular(a-mid);t=np.abs(delta)/np.where(delta<0,l,r)
            inner=(u>=.025)&(u<=.975)&(t<=.90)
            sheet_exact[i]+=int((inner&(np.abs(ph-k['phase'])<1e-12)&(blend==0)).sum())
        ids[j:end]=lab
        for tex,p,v in ((primary,ph,blend),(neighbor,ph2,weather)):
            tex[j:end,:,0]=np.rint(127.5+127.5*np.cos(TAU*p)).astype(np.uint8)
            tex[j:end,:,1]=np.rint(127.5+127.5*np.sin(TAU*p)).astype(np.uint8)
            tex[j:end,:,2]=np.rint(255*np.clip(v,0,1)).astype(np.uint8);tex[j:end,:,3]=255
        edge_pixels+=int(((blend>.12)&(blend<.78)).sum());weather_total+=float(weather.sum())
    assert np.all(sheet_count>0) and np.array_equal(sheet_count,sheet_exact)
    unique,counts=np.unique(ids,return_counts=True)
    assert len(unique)>=len(old_sheets)+65
    p=dict(scope='Fresh broad age-region candidate on exact existing bole chart, no new physical sheet geometry; old actual sheet phase retained at interior texels',
        atlas_pixels=[width,height],actual_seed_count=len(seed),actual_visible_patch_ids=int(len(unique)),actual_original_sheet_count=len(old_sheets),
        old_sheet_interior_texels_each=sheet_count.tolist(),old_sheet_exact_phase_texels_each=sheet_exact.tolist(),
        transition_fraction=edge_pixels/(width*height),average_weather_amount=weather_total/(width*height),
        patch_pixel_area_min=int(counts.min()),patch_pixel_area_max=int(counts.max()),
        primary_atlas_bytes_sha256=sha(primary.tobytes()),neighbour_atlas_bytes_sha256=sha(neighbor.tobytes()),
        original_age_clock='local age Day/365 with existing original sheet offsets retained; age and weather are not annual defoliation')
    return primary,neighbor,p

def main(out, source):
    assert not out.exists(); src=json.loads((source/'source-expectations.json').read_bytes());orig=json.loads((source/'replay-proof.json').read_bytes())
    assert sha((source/'source-expectations.json').read_bytes())==orig['actual_cache_sha256']
    B=src['blueprint'];r=B['rings'];sheets=original_sheet_plan(r[-1]['s']);assert len(sheets)==len(B['ribbons'])==48
    assert [(x['patch_id'],x['phase']) for x in sheets]==[(x['patch_id'],x['phase']) for x in B['ribbons']]
    a,b,p=field(r[-1]['s'],sheets);p.update(original_replay_cache_sha256=orig['actual_cache_sha256'],original_geometry_sha256=orig['geometry_sha256'],original_source_reference='GitHub main 47deeecf44a86363aab8ff0331b9b2e54276dae0 E5 readable source')
    out.mkdir();(out/'phase-primary.raw').write_bytes(a.tobytes());(out/'phase-neighbor.raw').write_bytes(b.tobytes());(out/'artfield-proof.json').write_text(json.dumps(p,indent=2,sort_keys=True)+'\n')
    print(json.dumps(p,sort_keys=True))

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('out',type=Path);ap.add_argument('source',type=Path);x=ap.parse_args();main(x.out,x.source)
