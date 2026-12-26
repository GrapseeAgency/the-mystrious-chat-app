"""Pure new physically localized E5 bark tissue color/relief fields.
Uses actual exact recovered E5 phase bytes and original palette, preserves
original local clocks and every physical peel/root host. No painted replacement
phase map or external image. Source model alone is not native optical proof.
"""
import argparse,hashlib,json,sys,math
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
HERE=Path(__file__).resolve().parent;BASE=HERE.parent

def H(x):return hashlib.sha256(x).hexdigest()
def js(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def smooth(x,a,b):q=np.clip((x-a)/(b-a),0,1);return q*q*(3.-2.*q)
def phase(tex):return (np.arctan2(tex[:,:,1].astype('f4')/127.5-1.,tex[:,:,0].astype('f4')/127.5-1.)/math.tau)%1.
def palette(x,pal):return np.stack([np.interp(x,[v[0]for v in pal],[v[1][j]for v in pal])for j in range(3)],axis=-1)
def mix(a,b,w):return a*(1-w[:,:,None])+b*w[:,:,None]
def norm(a):a=np.asarray(a,'f4');lo,hi=np.percentile(a,(2.,98.));return np.clip((a-lo)/max(1e-7,hi-lo),0,1)
def derive_fields(A,B):
    a,b=phase(A),phase(B);w=A[:,:,2].astype('f4')/255.;weather=B[:,:,2].astype('f4')/255.;sep=np.abs((a-b+.5)%1-.5)
    # Old actual domain transitions and real aging discontinuity. Narrow
    # tissue ridges follow the real source phase boundary, no new phase.
    e=4*w*(1-w)*smooth(sep,.035,.27);fine=norm(weather-gaussian_filter(weather,sigma=(1.05,3.4),mode=('nearest','wrap')))
    powder=norm(.68*weather+.32*gaussian_filter(weather,sigma=(2.4,1.2),mode=('nearest','wrap')));ridge=e**1.8*(.52+.48*fine)
    return np.rint(np.stack([e,fine,ridge,powder],axis=-1).clip(0,1)*255).astype('u1')
def metrics(c):
    x=np.asarray(c,'f4');z=x@np.array([.2126,.7152,.0722],dtype='f4');d=np.r_[np.linalg.norm(np.diff(x,axis=1),axis=2).ravel(),np.linalg.norm(np.diff(x,axis=0),axis=2).ravel()];fib=z-gaussian_filter(z,1.5);sat=(x.max(2)-x.min(2))/np.maximum(x.max(2),1e-8)
    return dict(p99=float(np.percentile(d,99)),strong_jump_fraction=float(np.mean(d>.08)),fiber_luminance_std=float(np.std(fib)),sat_p50=float(np.median(sat)))
def old_model(a,b,w,weather,pal):
    # Old diffuse part only, constant old procedural noise midpoint. From
    # exact E5 published source equation, not claimed actual rendered pixel.
    c=mix(palette(a,pal),palette(b,pal),w)*(.54+.45*.5+.27*.5);m=np.minimum(.39,weather*.33+.09*.5)
    return mix(c,np.array([.156,.128,.083]),m)
def model(a,b,w,weather,fields,pal,recipe):
    edge,fiber,ridge,powder=[fields[:,:,i].astype('f4')/255 for i in range(4)];f=recipe['sharpen']*smooth(w,recipe['low'],recipe['high'])+(1-recipe['sharpen'])*w;age=a*(1-f)+b*f;col=mix(palette(a,pal),palette(b,pal),f)
    col*= (.83+.20*weather+.14*fiber)[:,:,None];older=smooth(age,.24,.82);fresh=1-smooth(age,.035,.16)
    # Real older cortical mineral dust appears only where existing weather
    # source is strong. Keep fresh green, indigo, rust and old maroon anchors.
    oxide=palette(powder,[(0.,(.067,.049,.035)),(.45,(.146,.113,.076)),(1.,(.281,.233,.166))]);weight=older*(.045+.20*powder+.11*weather)*(.42+.58*smooth(powder,.20,.80));weight+=edge**2*(.026+.070*powder)*(1-.8*fresh);weight=np.minimum(.28,weight);col=mix(col,oxide,weight)
    sep=np.abs((a-b+.5)%1-.5);rim=ridge*smooth(sep,.055,.23)*smooth(age,.25,.84)*recipe['rim']*(.38+.62*powder);d=palette(powder,[(0.,(.043,.029,.020)),(.5,(.123,.086,.055)),(1.,(.228,.187,.133))]);col=mix(col,d,rim)
    return np.clip(col,0,1)
def main(cache,out):
    assert not out.exists();p=json.loads((cache/'replay-proof.json').read_bytes());a=(cache/'phase-primary.raw').read_bytes();b=(cache/'phase-neighbor.raw').read_bytes();assert H(a)==p['primary_atlas_sha256']and H(b)==p['neighbor_atlas_sha256'];A=np.frombuffer(a,'u1').reshape(3072,768,4);B=np.frombuffer(b,'u1').reshape(3072,768,4);F=derive_fields(A,B);sys.path.insert(0,str(BASE/'rainbow-eucalyptus/revision-e5/Source'));import bark_field_e5 as E
    # Focus actual lower living bole source region and reference full atlas
    # edges across a full humid cycle. No source atlas bytes altered.
    A0=A[:640];B0=B[:640];F0=F[:640];q=phase(A0);z=phase(B0);w=A0[:,:,2].astype('f4')/255;weather=B0[:,:,2].astype('f4')/255;days=[0.,.047]+[i/12 for i in range(1,12)];baseline=[metrics(old_model((q+d)%1,(z+d)%1,w,weather,E.PALETTE))for d in days];opt=[]
    for sh,low,high,rim in [(s,l,1-l,r)for s in (.42,.62,.78)for l in (.12,.19,.25)for r in (.18,.26)]:
        recipe=dict(sharpen=sh,low=low,high=high,rim=rim);m=[metrics(model((q+d)%1,(z+d)%1,w,weather,F0,E.PALETTE,recipe))for d in days];g=float(np.mean([x['p99']/y['p99'] for x,y in zip(m,baseline)]));fiber=float(np.mean([x['fiber_luminance_std']/y['fiber_luminance_std']for x,y in zip(m,baseline)]));jump=float(np.mean([x['strong_jump_fraction']for x in m]));oldjump=float(np.mean([x['strong_jump_fraction']for x in baseline]));score=abs(g-1.21)+abs(fiber-1.20)+max(0,jump-oldjump)*12
        if 1.02<g<1.68 and 1.01<fiber<1.85 and jump<oldjump+.09:opt.append((score,recipe,m,g,fiber,jump,oldjump))
    out.mkdir(mode=0o700)
    if not opt:
        x=dict(scope='Pure bark source recipe held; no change or native claim',baseline=baseline);(out/'held-proof.json').write_bytes(js(x));print(x);return
    _,r,m,g,f,j,o=min(opt,key=lambda x:x[0]);data=F.tobytes();(out/'cortex-field.raw').write_bytes(data);q=dict(scope='Actual E5 recovered phase fields and exact palette retained. Source-model metric comparison of diffuse component, not native material/visual acceptance. New texture is only true phase-boundary, physical age/oxidation fibre and local weather witnesses.',source_replay_sha256=H((cache/'replay-proof.json').read_bytes()),actual_original_primary_phase_bytes_sha256=H(a),actual_original_neighbor_phase_bytes_sha256=H(b),actual_local_cortex_fields_sha256=H(data),actual_local_cortex_fields_bytes=len(data),actual_color_recipe=r,actual_lower_bole_source_days=len(days),actual_average_p99_gradient_ratio=g,actual_average_local_luminance_fiber_ratio=f,actual_old_mean_jump_fraction=o,actual_new_mean_jump_fraction=j,actual_phase_and_palette_unchanged=True,actual_old_model=baseline,actual_new_model=m,actual_no_native_claim=True);(out/'source-proof.json').write_bytes(js(q));print(json.dumps({k:v for k,v in q.items()if k not in ('actual_old_model','actual_new_model')},indent=2),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('cache',type=Path);ap.add_argument('out',type=Path);u=ap.parse_args();main(u.cache,u.out)
