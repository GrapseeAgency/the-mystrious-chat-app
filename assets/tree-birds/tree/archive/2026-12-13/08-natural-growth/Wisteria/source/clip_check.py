"""Review motion frames against their studio background; run after bash encode."""
from PIL import Image
import numpy as np,sys
import json, subprocess, hashlib
from pathlib import Path
clip=Path("Kasane-Growth.mp4")
files=sorted(Path(sys.argv[1]).glob("Wisteria-*.png"))
last=int(files[-1].stem[-4:])
assert last in (810,1089)
assert [int(p.stem[-4:]) for p in files] == list(range(1,528,4))+list(range(531,last+1,9))
meta=json.loads(subprocess.check_output(["ffprobe","-loglevel","error","-show_entries","stream=codec_name,width,height,r_frame_rate,duration,nb_frames","-of","json",str(clip)]))['streams'][0]
assert meta["width"]==360 and meta["height"]==640 and meta["r_frame_rate"]=="16/1" and int(meta["nb_frames"])==len(files)
subprocess.run(["ffmpeg","-v","error","-xerror","-threads","2","-i",str(clip),"-f","null","-"],check=True)
result={'preview':meta,'sha256':hashlib.sha256(clip.read_bytes()).hexdigest(),'source_windows':[[1,525,4],[531,last,9]],'camera':'25 · Animated pullback, settles to fixed framing from 397','master_sha256':hashlib.sha256(Path('Wisteria-Kasane.blend').read_bytes()).hexdigest(),'background_check':'Estimated foreground from each PNG. Maximum RGB channel difference over 20/255 from the row-wise median of the outer four pixels at each edge. Record outer-border differences separately; studio highlights are not segmentation masks. Not an alpha matte.','minimum_clearance_px_LTRB':[]}
prev=None
bounds=[];edges=[]
delta=[]
for p in files:
 f=int(p.stem[-4:])
 with Image.open(p) as im:
  assert im.size==(360,640)
  a=np.array(im.convert('RGB'),dtype='int16')
 edge=np.concatenate([a[:,:4,:],a[:,-4:,:]],axis=1)
 bg=np.median(edge,axis=1).astype('int16')
 diff=np.abs(a-bg[:,None,:]).max(axis=2)
 edges.append(int(max(diff[0,:].max(),diff[-1,:].max(),diff[:,0].max(),diff[:,-1].max())))
 mask=(diff>20)
 y,x=mask.nonzero()
 bounds.append([int(x.min()),int(y.min()),359-int(x.max()),639-int(y.max())])
 if prev is not None:delta.append((float(np.abs(a-prev).mean()),f))
 prev=a
result['outer_border_maximum_difference_8bit']=dict(minimum=min(edges),maximum=max(edges))
result['minimum_clearance_px_LTRB']=np.min(bounds,axis=0).tolist()
result['identical_adjacent_PNG_pairs']=sum(d==0 for d,f in delta)
result['largest_mean_RGB_frame_changes']=[{'frame':f,'delta_8bit':round(d,4)} for d,f in sorted(delta,reverse=True)[:8]]
Path("clip_verified.json").write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
