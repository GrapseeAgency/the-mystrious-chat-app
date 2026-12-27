"""Species-grounded authored physical macro bark. Not a photo scan.
Mature sweetgum fissured gray-brown cork, asymmetric vertical ridges and
staggered exfoliating smaller blocks; Ginkgo has comparatively broad
gray shallow long furrows. Metric source atlas designed for actual
f506 pixel footprint, not subpixel-only 1–3mm fissures.
"""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
RES=(640,1152)
SPEC={
 'sweetgum':dict(seed=76192312,width=.43,length=1.23,n=12,depth=.82,wmin=.0038,wmax=.0092,meander=.013,raised=.20,rough=.86,bump=.016,base=(112,101,88),light=(160,148,129),dark=(65,54,43),young=(139,129,113)),
 'ginkgo':dict(seed=81927712,width=.46,length=1.23,n=10,depth=.63,wmin=.0045,wmax=.0120,meander=.011,raised=.16,rough=.81,bump=.012,base=(111,107,97),light=(153,149,135),dark=(75,70,60),young=(141,137,122))}
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def dist(a,b,p):return (a-b+p*.5)%p-p*.5
def harmonics(r,y,fs,amp):
 return sum(amp/(i+1)**1.35*r.uniform(.6,1.)*np.sin(math.tau*f*y+r.uniform(0.,math.tau))for i,f in enumerate(fs))
def noise(r,nx,ny,fx,fy):
 a=r.normal(0.,1.,(ny,nx));x=np.fft.rfftfreq(nx)*nx;y=np.fft.fftfreq(ny)*ny
 w=np.exp(-.5*((x[None,:]/fx)**2+(y[:,None]/fy)**2));q=np.fft.irfft2(np.fft.rfft2(a)*w,s=a.shape,axes=(-2,-1));return q/max(float(q.std()),1e-9)
def atlas(k):
 p=SPEC[k];nx,ny=RES;r=np.random.default_rng(p['seed']);w=p['width'];h=p['length'];x=(np.arange(nx)+.5)*w/nx;y=(np.arange(ny)+.5)/ny
 pitch=r.uniform(.63,1.45,p['n']);pitch*=w/pitch.sum();cent=np.cumsum(pitch)-.5*pitch;u=x[None,:]
 depth=np.zeros((ny,nx));ridge=np.zeros_like(depth);plates=np.zeros_like(depth);end=np.zeros_like(depth);tracks=[];rows=[]
 for i,c in enumerate(cent):
  # Irregular interrupted furrow network; every deep fissure remains a longitudinal path.
  walk=harmonics(r,y,(1,2,3,5),p['meander']);line=c+walk;tracks.append(line)
  local=.5*(pitch[i]+pitch[(i+1)%len(pitch)]);half=float(np.clip(local*r.uniform(.15,.24),p['wmin'],p['wmax']))
  var=.78+.37*sm(-.7,.8,harmonics(r,y,(2,4,7),1.))
  gate=.33+.67*sm(-.68,.28,harmonics(r,y,(1,2,5),1.))
  d=dist(u,line[:,None],w);asym=np.where(d<0,r.uniform(.84,1.20),r.uniform(.80,1.18));q=np.abs(d)/(half*var[:,None]*asym)
  fiss=(1-sm(.20,1.25,q))**.82;strength=p['depth']*r.uniform(.74,1.)*gate[:,None]
  depth=np.maximum(depth,strength*fiss)
  # Distinct physical cork flanks, broad enough to survive actual close-view sampling.
  mantle=np.exp(-.5*((np.abs(d)-half*1.65)/(local*.22))**2)*(1-.78*fiss)
  ridge=np.maximum(ridge,p['raised']*gate[:,None]*mantle)
  rows.append({'track':i,'pitch_m':float(local),'fissure_halfwidth_m':half,'centre_meander_m':float(np.max(np.abs(walk)))})
 for i,line in enumerate(tracks):
  j=(i+1)%len(tracks);gap=float((cent[j]-cent[i])%w);mid=line+.5*dist(tracks[j],line,w)
  for _ in range(int(r.integers(5,11))):
   cy=r.uniform(0.,1.);dy=dist(y,cy,1.);length=r.uniform(.035,.093);ww=gap*r.uniform(.18,.39)
   cx=mid+r.uniform(-.13,.13)*gap+ww*.24*np.sin(dy/max(length,1e-6)*3.+r.uniform(0.,math.tau))
   dx=dist(u,cx[:,None],w);shape=(dx/ww)**2+(dy[:,None]/length)**2
   slab=(1.-sm(.15,1.35,shape))**.67
   plates=np.maximum(plates,r.uniform(.08,.24)*slab)
   notch=np.exp(-.5*((dy[:,None]-length*.77)/(length*.16))**2)*np.exp(-.5*(dx/(ww*.72))**2)
   end=np.maximum(end,r.uniform(.05,.16)*notch)
 # Physical independent fine fibrous weathering within macro bark; no Voronoi.
 fib=noise(r,nx,ny,51,14);weather=noise(r,nx,ny,11,7);micro=noise(r,nx,ny,113,128)
 H=np.clip(.53+ridge+plates-depth-end+.045*np.tanh(fib)+.023*np.tanh(micro),0,1)
 # Cavity pigmentation is intentionally visible at 4mm/pixel; ridge
 # tannins, mineral weathering and fine grain remain separate.
 C=np.clip(.54+.15*np.tanh(weather*.72)+.095*np.tanh(fib*.6)+.17*plates-.57*depth-.16*end,0,1)
 Q=np.clip(p['rough']+.04*np.tanh(micro)+.075*depth-.05*ridge,.63,.99)
 rgba=np.rint(np.stack((H,C,Q,np.ones_like(H)),axis=-1)*255).astype(np.uint8)
 # Diagnostic actual footprint: downsample at 4mm physical spacing using
 # conservative box-averaged atlas. Both pigment and physical height survive.
 ny2=max(1,int(h/.004));nx2=max(1,int(w/.004));ys=np.floor(np.linspace(0,ny,ny2+1)).astype(int);xs=np.floor(np.linspace(0,nx,nx2+1)).astype(int)
 ds=np.empty((ny2,nx2,2),float)
 for yy in range(ny2):
  for xx in range(nx2):ds[yy,xx]=rgba[ys[yy]:ys[yy+1],xs[xx]:xs[xx+1],:2].mean((0,1))/255.
 proof={'species':k,'source':'Authored physical bark from species facts; not photogrammetry or actual optics','size_px':list(RES),'physical_size_m':[w,h],'primary_irregular_tracks':rows,'new_fissure_halfwidth_m_range':[min(x['fissure_halfwidth_m'] for x in rows),max(x['fissure_halfwidth_m'] for x in rows)],'physical_bump_distance_m':p['bump'],'normalized_source_full_channel_quantiles':np.quantile(rgba[:,:,:3]/255.,[.01,.10,.50,.90,.99],axis=(0,1)).tolist(),'normalized_4mm_box_footprint_height_pigment_quantiles':np.quantile(ds,[.01,.10,.50,.90,.99],axis=(0,1)).tolist(),'normalized_4mm_box_footprint_height_pigment_stdev':np.std(ds,axis=(0,1)).tolist(),'rgba_sha256':digest(rgba)}
 return rgba,proof
def main():
 p=argparse.ArgumentParser();p.add_argument('--species',choices=SPEC,required=True);p.add_argument('--proof',type=Path,required=True);p.add_argument('--raw',type=Path)
 a=p.parse_args();assert not a.proof.exists();v,j=atlas(a.species);a.proof.write_text(json.dumps(j,sort_keys=True,indent=2)+'\n')
 if a.raw:
  with a.raw.open('xb')as f:f.write(v.tobytes())
 print(a.species,j['rgba_sha256'],j['normalized_4mm_box_footprint_height_pigment_stdev'])
if __name__=='__main__':main()
