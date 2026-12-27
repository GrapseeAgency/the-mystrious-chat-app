#!/usr/bin/env python3
"""Distinct stronger Fagus ground material atlas, actual triangulated soil grade, no changes to
terrain coordinates. Source-only compressed old organic fragments, subtle
damp humus patches and uneven grain. No false detached leaf actors or raised
collision surface. Rendered material consumption pending, not optical proof.
"""
import argparse,hashlib,json,math,sys,time
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,__version__ as PIL_VERSION
HERE=Path(__file__).resolve().parent
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(v):return hashlib.sha256(np.asarray(v,dtype='<f4').tobytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def rgb(h):return tuple(int(h[i:i+2],16) for i in (0,2,4))
def smooth(v):v=np.clip(v,0.,1.);return v*v*(3.-2.*v)
def main():
 t=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh material source output')
 S=a.root/'copper-beech';src=S/'revision-c2-10-2-exact-c29-local-transfer-patch/src';need(H(src/'detached_petiole_transfer.py')=='263bc9ba5541989aacb380140718a5f5b10ad4e5483653dae443c4895abc0f6a','exact same source triangulated Fagus soil')
 sys.path.insert(0,str(S/'revision-c2-9-persistent-spray-wood-node-leaves/src'));sys.path.insert(0,str(src));from detached_petiole_transfer import exact_terrain_grid,ActualPolarGround
 v,faces,r=exact_terrain_grid();need(F(v)=='3845335b016dd01e0aeef48670ff278ca9a95146629a506d7fc66cee6abadfc2','actual native soil source exact');grade=ActualPolarGround(v,faces,r)
 N=2048;extent=3.2;rng=np.random.default_rng(313807)
 # Actual grade-derived local moisture: higher slopes drain, small
 # hollows retain old darker humus. World XY projection, no radial disc.
 Q=256;xx=np.linspace(-extent,extent,Q);yy=np.linspace(extent,-extent,Q);X,Y=np.meshgrid(xx,yy);Z=grade(X,Y)
 zmean=(np.roll(Z,4,0)+np.roll(Z,-4,0)+np.roll(Z,4,1)+np.roll(Z,-4,1))/4.;low=np.clip((zmean-Z)*110.,-.3,.3)
 slope=np.sqrt(sum(q*q for q in np.gradient(Z,xx[1]-xx[0])))
 def noise_grid(n):
  u=rng.integers(0,256,(n,n),dtype='u1');return np.asarray(Image.fromarray(u,'L').resize((Q,Q),Image.Resampling.BICUBIC),float)/255.
 patch=.39*noise_grid(13)+.29*noise_grid(31)+.19*noise_grid(79)+.13*noise_grid(193)
 humid=np.clip(.67*patch+.24*(low+.3)/.6-.17*np.clip(slope/.13,0,1),0,1)
 rmax=np.maximum(abs(X),abs(Y));fade=smooth((extent-rmax)/.55);alpha=(.21+.39*humid)*fade
 # Warm decomposed organic soil, not painted grass. Local low-humus
 # pockets have darker brown, patch edges blend through original soil.
 wet=np.array(rgb('423b32'),float);dry=np.array(rgb('897257'),float);c=dry[None,None,:]+(wet-dry)[None,None,:]*humid[:,:,None]
 lowimg=np.concatenate((c,(alpha*255.)[:,:,None]),axis=2).clip(0,255).astype('u1');base=Image.fromarray(lowimg,'RGBA').resize((N,N),Image.Resampling.BICUBIC)
 layer=Image.new('RGBA',(N,N));draw=ImageDraw.Draw(layer,'RGBA')
 pal=[rgb(h) for h in ('745039','8b6743','a17a4b','584535','aa8352','786342','7b5038','4c3c30')]
 accepted=[];small=0
 def xy(x,y):return ((x+extent)/(2.*extent)*(N-1),(extent-y)/(2.*extent)*(N-1))
 def px_length(x):return x/(2.*extent)*(N-1)
 for trial in range(20000):
  # Uneven old litter under canopy, small torn fragments concentrated in
  # quiet damp local pockets. Not new falling leaves; no ungrounded geometry.
  x,y=rng.uniform(-2.95,2.95,2);rr=math.hypot(x,y);u=int(np.clip((x+extent)/(2*extent)*(Q-1),0,Q-1));w=int(np.clip((extent-y)/(2*extent)*(Q-1),0,Q-1))
  if rr>3.4 or rng.random()>(.15+.82*humid[w,u])*(.60+.40*math.exp(-rr*rr/2.4)):continue
  L=float(rng.uniform(.012,.036) if rng.random()<.70 else rng.uniform(.035,.061));W=L*float(rng.uniform(.32,.62));angle=float(rng.uniform(0,math.tau));d=np.array([math.cos(angle),math.sin(angle)]);n=np.array([-d[1],d[0]])
  # Broken or intact tiny elliptic Fagus lamina pieces with asymmetry and
  # restrained undulate margin. Never identical triangles.
  count=int(rng.integers(7,12));edge=[];phase=float(rng.uniform(0,math.tau));trunc=float(rng.uniform(.70,1.0));raw=np.linspace(0.,1.,count)
  for side in (-1,1):
   for q in (raw if side==-1 else raw[::-1]):
    q=float(q);width=W*.5*math.sin(math.pi*q)**.60*(1.0-.14*q);wiggle=1.+.14*math.sin(q*13.0+phase+side*.7);tear=.62 if (side==1 and abs(q-trunc)<.07) else 1.
    edge.append(np.array([x,y])+d*L*(q-.5)+n*side*width*wiggle*tear)
  pts=[xy(*q) for q in edge];col=pal[int(rng.integers(0,len(pal)))];opacity=int(rng.integers(136,224)*fade[w,u]);shadow=[xy(*(q+n*.00065-d*.0007)) for q in edge]
  # Soft local soil-color border, faint off-center midrib, no polygonal
  # bright highlight. This is compressed organic surface pigment only.
  draw.polygon(shadow,fill=(*rgb('48392d'),max(0,int(opacity*.42))))
  draw.polygon(pts,fill=(*col,opacity))
  if L>.020 and rng.random()<.74:
   a0=np.array([x,y])-d*L*.34;b0=np.array([x,y])+d*L*.19+n*.08*W
   vc=tuple(min(255,c+16) for c in col);draw.line([xy(*a0),xy(*b0)],fill=(*vc,max(0,int(opacity*.57))),width=1)
  accepted.append((x,y,L,W,float(grade(x,y)),float(opacity/255.)))
  if L<.018:small+=1
  if len(accepted)>=2600:break
 need(len(accepted)==2600,'bounded distinct compressed leaf fragment material mask')
 # Fine uneven humus flecks; source texture alpha only, no height.
 for i in range(4600):
  x,y=rng.uniform(-2.96,2.96,2);u=int(np.clip((x+extent)/(2*extent)*(Q-1),0,Q-1));w=int(np.clip((extent-y)/(2*extent)*(Q-1),0,Q-1))
  if rng.random()>.35+.55*humid[w,u]:continue
  sx,sy=xy(x,y);r0=px_length(float(rng.uniform(.001,.006)));col=pal[int(rng.integers(0,len(pal)))];draw.ellipse((sx-r0,sy-r0*.3,sx+r0,sy+r0*.3),fill=(*col,int(rng.integers(28,85)*fade[w,u])))
 img=Image.alpha_composite(base,layer);a.out.mkdir(mode=0o700);atlas=a.out/'fagus-compressed-litter-humus-rgba.png';img.save(atlas,compress_level=9)
 arr=np.asarray(img);frag=np.asarray(accepted,dtype='<f4');need(np.max(arr[[0,-1],:,3])<=2 and np.max(arr[:,[0,-1],3])<=2,'smooth atlas outskirts fully fade, no hard square/circular border')
 rec={'kind':'Fagus organic actual-grade soil material mask with compressed leaf fragment color and damp humus; no terrain shape/leaf contact modification; native material/optical acceptance pending','actualTerrainSourceSHA256':H(src/'detached_petiole_transfer.py'),'actualOriginalNativeTerrainFloat32SHA256':F(v),'actualGroundGradeDepressionAndSlopeComputed':True,'actualOriginalTerrainGeometryChanged':False,'actualOnlySubtleSurfacePigmentNoRaisedMesh':True,'actualLocalExtentM':extent,'actualAtlasPixels':[N,N],'actualAtlasWorldMPerPixel':2*extent/N,'actualFragmentVisualMarks':len(accepted),'actualShortUnder18mmVisualMarks':small,'actualMaterialFragmentSizeRangeM':[float(frag[:,2].min()),float(frag[:,2].max())],'actualMaterialFragmentSourceXYGradeRowsSHA256':F(frag),'actualAtlasRGBABytesSHA256':hashlib.sha256(arr.tobytes()).hexdigest(),'actualAtlasFileSHA256':H(atlas),'actualAtlasFileBytes':atlas.stat().st_size,'actualSourceRuntime':{'numpy':np.__version__,'Pillow':PIL_VERSION},'actualPriorSourceAtlasProofSHA256':'895a9adb7db55b616a404565ba1ed147f34f85fa7094d24b2cccf1cc4e71715c','nativeStarted':False,'artAccepted':False,'wallSeconds':round(time.monotonic()-t,3)}
 q=a.out/'FAGUS-ORGANIC-SOIL-DETRITUS-ATLAS-V2-PROOF.json';q.write_text(json.dumps(rec,indent=2,sort_keys=True)+'\n');print(H(q),H(atlas),flush=True)
if __name__=='__main__':main()
