"""Ginkgo weathered lamellar correction after actual V42 f506 showed
overstrong charcoal longitudinal ribs. Species-scale irregular interrupted
furrows plus staggered cork beds, muted gray-brown mineral tones and less
aggressive actual normal relief. Authored source, not photo scan.
"""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
RES=(640,1152);WIDTH=.46;HEIGHT=1.23;BUMP=.0075
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def wrap(a,b,p):return (a-b+p*.5)%p-p*.5
def wave(r,y,fs,amt):return sum(amt/(i+1)**1.2*r.uniform(.55,1)*np.sin(math.tau*f*y+r.uniform(0,math.tau))for i,f in enumerate(fs))
def noise(r,nx,ny,fx,fy):
 a=r.normal(0.,1.,(ny,nx));x=np.fft.rfftfreq(nx)*nx;y=np.fft.fftfreq(ny)*ny;q=np.fft.irfft2(np.fft.rfft2(a)*np.exp(-.5*((x[None,:]/fx)**2+(y[:,None]/fy)**2)),s=a.shape,axes=(-2,-1));return q/max(float(q.std()),1e-9)
def atlas():
 nx,ny=RES;r=np.random.default_rng(81927743);x=(np.arange(nx)+.5)*WIDTH/nx;y=(np.arange(ny)+.5)/ny;u=x[None,:]
 n=11;pitch=r.uniform(.46,1.50,n);pitch*=WIDTH/pitch.sum();cent=np.cumsum(pitch)-.5*pitch
 dep=np.zeros((ny,nx));ridge=np.zeros_like(dep);plate=np.zeros_like(dep);notch=np.zeros_like(dep);tracks=[];proof=[]
 for i,c in enumerate(cent):
  local=.5*(pitch[i]+pitch[(i+1)%n]);line=c+wave(r,y,(1,2,3,5,8),.011);tracks.append(line)
  width=float(np.clip(local*r.uniform(.09,.16),.0032,.0078))
  # Individual furrows are interrupted by overlapping cortical beds;
  # long vertical paths are present but never constant full-depth pipes.
  gate=np.zeros(ny)
  for _ in range(int(r.integers(2,5))):
   cy=r.uniform(0,1);length=r.uniform(.075,.22);dy=wrap(y,cy,1.);gate=np.maximum(gate,1.-sm(.25,.95,np.abs(dy)/length))
  gate=.12+.88*gate
  asym=np.where(wrap(u,line[:,None],WIDTH)<0,r.uniform(.78,1.25),r.uniform(.82,1.25))
  d=np.abs(wrap(u,line[:,None],WIDTH))/(width*(.72+.52*sm(-.6,.7,wave(r,y,(2,4,7),1.)))[:,None]*asym)
  fiss=(1.-sm(.16,1.25,d))**.86;strength=.46*r.uniform(.65,1.)*gate[:,None]
  dep=np.maximum(dep,strength*fiss)
  mantle=np.exp(-.5*((d-1.55)/1.25)**2)*(1-.75*fiss);ridge=np.maximum(ridge,.14*gate[:,None]*mantle)
  proof.append({'track':i,'pitch_m':float(local),'fissure_halfwidth_m':width,'strong_track_fraction':float(np.mean(gate>.65))})
 for i,line in enumerate(tracks):
  gap=float((cent[(i+1)%n]-cent[i])%WIDTH);mid=line+.5*wrap(tracks[(i+1)%n],line,WIDTH)
  for _ in range(int(r.integers(7,13))):
   cy=r.uniform(0,1);dy=wrap(y,cy,1.);length=r.uniform(.024,.077);ww=gap*r.uniform(.17,.43);cx=mid+r.uniform(-.16,.16)*gap+ww*.35*np.tanh(dy/(length*.40))
   dx=wrap(u,cx[:,None],WIDTH);q=(dx/ww)**2+(dy[:,None]/length)**2;shape=(1-sm(.15,1.33,q))**.72
   plate=np.maximum(plate,r.uniform(.08,.20)*shape)
   e=np.exp(-.5*((dy[:,None]-length*r.uniform(.65,.90))/(length*.15))**2)*np.exp(-.5*(dx/(ww*.78))**2);notch=np.maximum(notch,r.uniform(.035,.10)*e)
 fib=noise(r,nx,ny,54,18);weather=noise(r,nx,ny,9,8);coarse=noise(r,nx,ny,23,27);micro=noise(r,nx,ny,110,120)
 H=np.clip(.52+ridge+plate-dep-notch+.045*np.tanh(fib*.8)+.035*np.tanh(coarse)+.018*np.tanh(micro),0,1)
 # Muted real cavity pigment and broad patchy mineral weathering; the
 # current harsh V42 charcoal fissure pigment is substantially reduced.
 C=np.clip(.56+.115*np.tanh(weather*.7)+.060*np.tanh(coarse*.65)+.033*np.tanh(fib*.65)+.10*plate-.28*dep-.10*notch,0,1)
 Q=np.clip(.81+.05*np.tanh(micro)+.05*dep-.04*ridge,.65,.98)
 rgba=np.rint(np.stack((H,C,Q,np.ones_like(H)),axis=-1)*255).astype(np.uint8)
 ny2=int(HEIGHT/.004);nx2=int(WIDTH/.004);ys=np.floor(np.linspace(0,ny,ny2+1)).astype(int);xs=np.floor(np.linspace(0,nx,nx2+1)).astype(int);ds=np.empty((ny2,nx2,2),float)
 for yy in range(ny2):
  for xx in range(nx2):ds[yy,xx]=rgba[ys[yy]:ys[yy+1],xs[xx]:xs[xx+1],:2].mean((0,1))/255.
 rec={'schema':'anuxeve.ginkgo.v43.weathered-lamellar-bark-atlas-source','physical_size_m':[WIDTH,HEIGHT],'size_px':list(RES),'actual_source_halfwidth_m_range':[min(q['fissure_halfwidth_m']for q in proof),max(q['fissure_halfwidth_m']for q in proof)],'actual_primary_tracks':proof,'nominal_bump_m':BUMP,'full_4mm_footprint_height_pigment_std':np.std(ds,axis=(0,1)).tolist(),'actual_channel_quantiles':np.quantile(rgba[:,:,:3]/255.,[.01,.1,.5,.9,.99],axis=(0,1)).tolist(),'actual_4mm_footprint_height_pigment_quantiles':np.quantile(ds,[.01,.1,.5,.9,.99],axis=(0,1)).tolist(),'rgba_sha256':digest(rgba),'scope':'Species-grounded authored interrupted longitudinal relief and weathered lamellar texture reference. Actual V42 painted charcoal fold artifact motivated reduced relief/contrast. Native optic/emotional acceptance separate.'}
 return rgba,rec
def main():
 p=argparse.ArgumentParser();p.add_argument('--proof',type=Path,required=True);p.add_argument('--raw',type=Path);a=p.parse_args();assert not a.proof.exists();v,r=atlas();a.proof.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
 if a.raw:
  with a.raw.open('xb')as f:f.write(v.tobytes())
 print(r['rgba_sha256'],r['full_4mm_footprint_height_pigment_std'])
if __name__=='__main__':main()
