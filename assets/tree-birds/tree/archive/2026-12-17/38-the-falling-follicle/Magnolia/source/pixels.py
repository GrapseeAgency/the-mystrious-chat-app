"""Compare the temporary native review pairs without incorporating images into release source."""
from pathlib import Path
import sys,json,numpy as np
from PIL import Image
W,Q=map(Path,sys.argv[1:]); R={}
for k in ('Before','Late','Turning'):
 vals=[np.asarray(Image.open(W/x/(k+'.png'))).astype('i2') for x in ('old','new')]
 a,b=vals;assert a.shape==b.shape
 m=np.max(abs(a-b),axis=2)
 r=dict(dimensions=list(reversed(m.shape)),pixels=int(m.size),changed_pixels=int((m>0).sum()),pixels_greater_than_12_levels=int((m>12).sum()),largest_encoded_channel_difference=int(m.max()))
 if k=='Turning':
  h,w=m.shape
  def margins(a):
   y,x=np.nonzero(a[:,:,3]>30)
   return dict(left=int(np.min(x)),right=int(w-1-np.max(x)),top=int(np.min(y)),bottom=int(h-1-np.max(y)))
  r['inherited_phone_alpha_margins']=[margins(a),margins(b)]
 R[k]=r
assert R['Before']['changed_pixels']==0 and R['Late']['pixels_greater_than_12_levels']>400
Q.write_text(json.dumps(dict(comparisons=R,scope='Native Blender images at deliberately matched optics; only temporary image checksums and summary evidence publish. No device or system-level crop guarantee.'),indent=2)+'\n')
