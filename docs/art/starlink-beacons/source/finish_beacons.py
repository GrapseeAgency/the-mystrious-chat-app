"""Premultiplied optical grading and original alpha halo, no input art."""
from pathlib import Path
from PIL import Image, ImageFilter
import numpy as np
import subprocess
HERE=Path(__file__).resolve().parent
def to_linear(x):return np.where(x>.04045,((x+.055)/1.055)**2.4,x/12.92)
def to_srgb(x):
    x=np.clip(x,0,1)
    return np.where(x>.0031308,1.055*x**(1/2.4)-.055,12.92*x)
for label,glo in {'anchor':(.78,.42,.14),'link':(.26,.44,.92)}.items():
    path=HERE/('raw-'+label+'.png')
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-f','rawvideo',
        '-pix_fmt','rgba64le','-frames:v','1','-'])
    data=np.frombuffer(raw,dtype='<u2').reshape(192,192,4).astype(float)/65535.0
    rgb=to_linear(data[:,:,:3]);a=data[:,:,3]
    lum=(rgb@np.array([.2126,.7152,.0722]))*a
    src=Image.fromarray(np.uint8(np.rint(255*np.clip(lum**.63,0,1))))
    halo=(np.asarray(src.filter(ImageFilter.GaussianBlur(5)),dtype=float)*.20
          +np.asarray(src.filter(ImageFilter.GaussianBlur(10.5)),dtype=float)*.085)/255.
    # Fade to zero before the padded square's edge so the native plate cannot stamp a halo rectangle.
    y,x=np.mgrid[:192,:192];rr=np.sqrt(((x-95.5)/95.5)**2+((y-95.5)/95.5)**2)
    edge=np.clip((.99-rr)/.18,0,1);halo*=edge**2*(3-2*edge)
    extra=halo*(1-a)
    out_a=a+extra;out_pre=rgb*a[:,:,None]+np.asarray(glo)[None,None,:]*extra[:,:,None]
    def shrink(arr):
        return np.array(Image.fromarray(arr.astype(np.float32),mode='F').resize((128,128),Image.Resampling.LANCZOS))
    alpha=np.clip(shrink(out_a),0,1)
    linear=np.stack([shrink(out_pre[:,:,j]) for j in range(3)],axis=2)/np.maximum(alpha[:,:,None],1e-6)
    rgb8=np.uint8(np.rint(to_srgb(linear)*255));a8=np.uint8(np.rint(alpha*255))
    rgb8[a8==0]=0
    Image.fromarray(np.dstack([rgb8,a8]),'RGBA').save(HERE/('starlink_beacon_'+label+'.png'),compress_level=9)
