from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
import json,hashlib,sys
base=Path(__file__).resolve().parent.parent
src=base/'evidence/moon-blender-linear-light.png'
def srgb(x):
    return np.where(x<=.0031308,12.92*x,1.055*np.power(np.maximum(x,0),1/2.4)-.055)
def linear(x):
    return np.where(x<=.04045,x/12.92,np.power((x+.055)/1.055,2.4))
a=np.asarray(Image.open(src).convert('RGBA'),np.float32)/255
rgb=linear(a[:,:,:3]); luma=rgb@[.2126,.7152,.0722]
t=np.clip((luma-.0004)/.010,0,1)
alpha=a[:,:,3]*t*t*(3-2*t)
# Hand-set display exposure, small surface tint retained; no diffuse bloom or background.
rgb=1-np.exp(-4.7*(.32*rgb+.68*luma[:,:,None])*np.array([1.,1.009,1.025]))
def down(channel):
    return np.asarray(Image.fromarray(channel.astype(np.float32)).resize((256,256),Image.Resampling.LANCZOS)).clip(0,1)
fa=down(alpha); pre=np.stack([down(rgb[:,:,i]*alpha) for i in range(3)],2)
result=srgb(np.clip(pre/np.maximum(fa[:,:,None],1e-6),0,1))
q=np.round(np.dstack([result,fa]).clip(0,1)*255).astype(np.uint8)
q[q[:,:,3]==0,:3]=0
dest=base/'files/apps/android/ui/src/main/res/drawable-nodpi/profile_moon_lunar.png'
dest.parent.mkdir(parents=True,exist_ok=True)
moon=Image.fromarray(q); moon.save(dest,optimize=True)
# Color-matched context chips only. These are not Android screenshots nor an app simulation.
ev=base/'evidence'
grid=Image.new('RGB',(760,296),'#121a2d')
draw=ImageDraw.Draw(grid)
for x,sky,label,side,opacity in [
    (0,(39,58,85),'Dusk / 34 px',34,.93),(190,(11,19,42),'Night / 34 px',34,1.0),
    (380,(49,55,86),'Twilight / 25 px',25,.70),(570,(12,19,40),'Detail / 136 px',136,1.)
]:
    draw.rectangle((x,0,x+189,295),fill=sky)
    draw.text((x+10,15),label,fill='white')
    plate=moon.resize((side,side),Image.Resampling.LANCZOS)
    plate.putalpha(plate.getchannel('A').point(lambda z:round(z*opacity)))
    grid.paste(plate,(x+(190-side)//2,(296-side)//2),plate)
grid.save(ev/'moon-sky-composite-review.png')
with Image.open(dest) as reopened:
    reopened.load()
    assert reopened.mode=='RGBA' and reopened.size==(256,256)
assert not q[0,:,3].any() and not q[-1,:,3].any() and not q[:,0,3].any() and not q[:,-1,3].any()
assert q[:,:,3].max()==255
limb=(q[:,:,3]>127); lum=q[:,:,:3].mean(2)
ys,xs=np.nonzero(limb); y,x=np.indices(limb.shape)
projected=np.sum((x-127.5)**2+(y-127.5)**2<(256/2.145)**2)
metric={'artifact':str(dest.relative_to(base)),'bytes':dest.stat().st_size,
    'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'size_px':[256,256],
    'illuminated_disk_coverage_approx':round(float(limb.sum()/projected),4),
    'analytic_spherical_phase_illuminated_fraction':round((1+np.cos(np.deg2rad(114)))/2,4),
    'luma_percentiles_over_visible_plate':np.percentile(lum[limb],[10,50,90,99]).round(2).tolist(),
    'alpha_bbox':list(moon.getchannel('A').getbbox()),
    'transparent_edge_guard':True,'contexts':'Analytical composite checks only, not app screenshots.'}
(ev/'asset-verification.json').write_text(json.dumps(metric,indent=2)+'\n')
print(json.dumps(metric,indent=2))
