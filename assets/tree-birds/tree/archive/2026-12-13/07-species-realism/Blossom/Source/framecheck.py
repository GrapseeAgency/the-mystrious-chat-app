"""Stream the final encoded preview, then measure the full image, the season boundary and the meadow edge."""
from pathlib import Path
import json,sys,hashlib,subprocess
import numpy as np
src=Path(sys.argv[1]);dest=Path(sys.argv[2])
assert src.suffix=='.mp4'and dest.suffix=='.json'
proc=subprocess.Popen(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(src),'-map','0:v:0','-threads','1','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
w,h=380,456;step=w*h*3;prior=None;summary=[];i=0
while True:
 b=proc.stdout.read(step)
 if not b:break
 assert len(b)==step
 a=np.frombuffer(b,np.uint8).reshape(h,w,3).astype('i')
 edge=a[-6:]
 row={'frame':i*3+1,'mean_rgb':round(float(a.mean()),3),'std_rgb':round(float(a.std()),3),'max_far_sky_fraction_per_bottom_row':round(float((((edge[:,:,2]>100)&(edge[:,:,0]<edge[:,:,2])).mean(1)).max()),5)}
 if prior is not None:row['difference_from_previous_percent']=round(float(np.abs(a-prior).mean()*100/255),5)
 summary.append(row);prior=a;i+=1
assert not proc.wait() and i==254
stepvals=[k['difference_from_previous_percent']for k in summary[1:]]
ranked=sorted(summary[1:],key=lambda k:k['difference_from_previous_percent'],reverse=True)
s={'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'frames':i,'max_transition':ranked[0],'median_difference_percent':round(float(np.median(stepvals)),5),'minimum_difference_percent':min(stepvals),'lowest_mean_rgb':min(x['mean_rgb']for x in summary),'largest_bottom_sky_fraction':max(x['max_far_sky_fraction_per_bottom_row']for x in summary),'transition_across_winter_reset':next(x for x in summary if x['frame']==628),'note':'These are descriptive measurements, not a proof of smoothness. Difference is the full-frame mean absolute RGB change as a percentage of 255. Edge check looks for the brighter blue sweep in bottom six rows.'}
print(s)
print('LARGEST',[(row['frame'],row['difference_from_previous_percent'])for row in ranked[:10]])
s['measurements']=summary
assert min(stepvals)>0 and s['lowest_mean_rgb']>10
dest.write_text(json.dumps(s,indent=2))
