"""Quantify only real, previously matched native Blender images; never modifies them."""
from pathlib import Path
import json,sys,hashlib
import numpy as np
from PIL import Image

def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(d):
 p=next(d/x for x in ('Optics.json','Witness.json')if (d/x).exists())
 x=json.loads(p.read_text());return x.get('rows',x.get('frames')),x
if __name__=='__main__':
 args=list(map(Path,sys.argv[1:]));roll=[]
 assert len(args)%2==1 and not args[0].exists()
 for old,new in zip(args[1::2],args[2::2],strict=True):
  a,aa=load(old);b,bb=load(new)
  assert len(a)==len(b)
  for x,y in zip(a,b,strict=True):
   name=x.get('name',x.get('image'));assert name==y.get('name',y.get('image'))
   exclude={'sha256','body_sha256'}
   assert {k:v for k,v in x.items()if k not in exclude}=={k:v for k,v in y.items()if k not in exclude},(x,y)
   A=old/name;B=new/name;assert sha(A)==x['sha256']and sha(B)==y['sha256']
   im=lambda p:np.array(Image.open(p).convert('RGB'),'i2');p=im(A);q=im(B);assert p.shape==q.shape
   M=np.max(abs(p-q),axis=2);off=int(np.count_nonzero(M>=16));g=p.shape[0];z=round(g*.91)
   is_pink=lambda f:(f[:,:,0]-f[:,:,1]>=17)&(f[:,:,2]-f[:,:,1]>=6)&(f[:,:,0]>=106)
   pink0=is_pink(p);pink1=is_pink(q)
   row=dict(stage=x.get('stage','diagnostic same corymb'),frame=x['frame'],file_name=name,pixel_canvas=[p.shape[1],p.shape[0]],strong_RGB_delta_ge_16=off,
     mean_absolute_RGB_channel_delta=float(np.mean(abs(p-q))),unchanged_pixels=int(np.count_nonzero(M==0)),strong_delta_in_bottom_9pct=int(np.count_nonzero(M[z:,:]>=16)),
     old_pink_sample_pixels=int(np.count_nonzero(pink0)),new_pink_sample_pixels=int(np.count_nonzero(pink1)),deterministic_exact_image_pair=bool(np.array_equal(p,q)),
     old_native_file_sha256=x['sha256'],new_native_file_sha256=y['sha256'],same_native_camera={k:x[k]for k in ('world','optics','camera','stage','native_donor','subdivision_preview_cap','samples','render_threads')if k in x})
   if 'native_donor' in x:
    assert aa['original_witness']==bb['original_witness'];row['same_registered_native_corymb']=x['native_donor']
   roll.append(row);print(name,off,'strongly changed',row['strong_delta_in_bottom_9pct'],'bottom band',row['mean_absolute_RGB_channel_delta'])
 out=dict(exact_matched_native_optics=True,render_note='Transient comparison settings and an optional isolated registered donor camera are not saved into either editable.',
      pixel_threshold='Max absolute difference of the original R, G and B channels at least 16/255; pink predicate is a rough photo diagnostic, not biological proof.',poses=roll)
 args[0].write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
