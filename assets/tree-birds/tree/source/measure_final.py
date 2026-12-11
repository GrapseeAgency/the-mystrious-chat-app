"""Comparison of visible native tissue in the same orthographic photograph, not a hidden-rectangle or center-only density."""
from pathlib import Path
import numpy as np,json,math,sys
from PIL import Image
D=Path(sys.argv[1]);models={'previous':'prior-mask-final','ramified':'new-mask-final'}
Wm=2.89;target=np.array([-.265,.03,.720]);cam=np.array([.55,-7.62,1.76]);n=(cam-target);n/=np.linalg.norm(n);up=np.array([0.,0.,1.]);right=np.cross(up,n);right/=np.linalg.norm(right);up=np.cross(n,right);v={}
for label,folder in models.items():
 im=np.array(Image.open(D/folder/'0720.png').convert('RGB'));H,W=im.shape[:2];rootx=W*(.5-np.dot(target,right)/Wm);rooty=H*.5+W*np.dot(target,up)/Wm
 g=im[...,1].astype('f')/255.;pr=(im[...,0].astype('f')/255.);b=im[...,2].astype('f')/255.;msk=(g>127/255)&(g>pr)&(g>b);yy,xx=np.nonzero(msk);xm=(xx+.5-rootx)*Wm/W
 # Common cell grid in physical width/height. Count only cells carrying >= 8 high-confidence native leaf samples.
 cellX=np.floor((np.arange(W)+.5-rootx)*Wm/W/.15).astype(int);cellY=np.floor((rooty-np.arange(H)-.5)*Wm/W/.15).astype(int);cell,counts=np.unique(np.stack([cellX[xx],cellY[yy]],-1),axis=0,return_counts=True)
 v[label]={'nativePixelSize':[W,H],'rootPixelXY':[float(rootx),float(rooty)],'thresholdOnRawPNG':127,'highConfidenceVisibleLeafPixels':len(xx),'greenLeafBearing15cmCellsAtLeast8Px':int((counts>=8).sum()),'projectedLeafPixelsGreater30cmLeftOfCollar':int((xm<-.3).sum()),'projectedLeafPixelsGreater30cmRightOfCollar':int((xm>.3).sum()),'horizontalMedianDistanceM':float(np.median(abs(xm))),'horizInner90percentSpanM':[float(t)for t in np.quantile(xm,[.05,.95])]}
o={'method':'Native primary-sample tissue AOV. Same fixed camera, optics, lighting, time, physical units and facial material recipe for both. Green channel >127/255 and greater than red/blue; current living lamina/petioles/veins only, no dead litter. A 2-D view, not 3-D foliage density or naturalness. Measured from both final independently fitted native scenes.','studies':v};(D/'final-depth-observation.json').write_text(json.dumps(o,indent=2)+'\n');print(json.dumps(v))
