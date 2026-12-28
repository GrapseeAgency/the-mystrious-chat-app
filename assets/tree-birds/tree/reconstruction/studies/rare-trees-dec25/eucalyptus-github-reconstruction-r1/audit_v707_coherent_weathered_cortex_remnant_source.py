import numpy as np,json,hashlib,math
from pathlib import Path
from scipy.ndimage import label,find_objects
C=Path('/workspace/scratch/95c7f6fd97aa/euc-dec28-fresh-source-reconstruction-run1/caches');rec=json.loads((C.parent/'fresh-source-reconstruction-complete.json').read_bytes());rows={r['stage']+'/'+r['filename']:r for r in rec['actual_outputs_exact']}
def get(p):
 b=(C/p).read_bytes();q=rows[p];assert hashlib.sha256(b).hexdigest()==q['sha256']and len(b)==q['bytes'];return b
def sm(x,a,b):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
span=json.loads(get('cache/source-expectations.json'))['blueprint']['rings'][-1]['s'];n=int(3072*6.5/span)
A=np.frombuffer(get('cache/phase-primary.raw'),'u1').reshape(3072,768,4)[:n].astype('f4')/255;B=np.frombuffer(get('cache/phase-neighbor.raw'),'u1').reshape(3072,768,4)[:n].astype('f4')/255;M=np.frombuffer(get('mineral-v66/actual-metric-living-cortex-mineral-grain.raw'),'u1').reshape(3072,768,4)[:n].astype('f4')/255
x=np.arctan2(A[:,:,1]*2-1,A[:,:,0]*2-1)/math.tau;y=np.arctan2(B[:,:,1]*2-1,B[:,:,0]*2-1)/math.tau;f=.94*sm(A[:,:,2],.43,.57)+.06*A[:,:,2];dry,grain,rim,patch=np.moveaxis(M,-1,0);ret=(.12+.80*sm(patch,.16,.72))*(.70+.30*sm(dry,.30,.76));dates=[];m203=None
for day in (1,59,120,180,203,240,300,364):
 a0=(x+day/365)%1;a1=(y+day/365)%1;old=sm(a0,.39,.81)*(1-f)+sm(a1,.39,.81)*f;prev=old*(.11+.47*sm(dry,.37,.81)+.11*rim);a=sm(a0,.34,.75);b=sm(a1,.34,.75);new=(a*(1-f)+b*f)*ret
 fresh=(a0<.18)&(a1<.18);assert np.max(new[fresh])==0 and float(new.max())<=.92+1e-7
 dates.append({'day':day,'old_mean':float(prev.mean()),'old_above_30_fraction':float(np.mean(prev>.30)),'new_mean':float(new.mean()),'new_above_30_fraction':float(np.mean(new>.30)),'fully_fresh_exact_zero_count':int(fresh.sum()),'new_max':float(new.max()),'old_strong_pixels_still_strong_fraction':float(np.mean(new[prev>.30]>.30))})
 if day==203:m203=(prev,new)
components={}
for title,v in zip(('old','new'),m203):
 for cutoff in (.3,.65):
  seg=v>cutoff;L,k=label(seg);counts=np.bincount(L.ravel());counts[0]=0;areas=counts[counts>=64];big=np.argsort(counts)[-5:][::-1];obj=find_objects(L);sizes=[]
  for i in big:
   y0,x0=obj[i-1];sizes.append((int(counts[i]),y0.stop-y0.start,x0.stop-x0.start))
  components[title+str(cutoff)]={'fraction':float(seg.mean()),'planar_components':int(k),'components_ge64_pixels':len(areas),'area_cells_in_ge64':int(areas.sum()),'five_largest_area_height_width_cells':sizes}
 components[title+'gradient']={'axial_mean_abs':float(np.mean(np.abs(np.diff(v,axis=0)))),'circumferential_mean_abs':float(np.mean(np.abs(v-np.roll(v,1,axis=1))))}
print(json.dumps({'scope':'Actual literal pinned mature lower-bole source atlas potential weather coverage; no new pigment or random texture, no grade/native/optical acceptance; planar component seam cut','actual_lower_bole_cells':n*768,'axial_m_per_texel':span/3072,'actual_date_rows':dates,'actual_f423_components':components,'native_executed':False},sort_keys=True))
