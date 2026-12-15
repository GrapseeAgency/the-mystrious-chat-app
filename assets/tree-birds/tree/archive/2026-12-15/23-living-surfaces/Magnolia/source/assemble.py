"""Assemble viewer fractions of rendered art; no retouching of native proof."""
import json,subprocess,sys,hashlib
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
import numpy as np
D=Path(__file__).resolve().parents[1]
def font(f,s):
 p=subprocess.check_output(['fc-match','-f','%{file}',f]).decode()
 return ImageFont.truetype(p,s)
def paper(w,h,title,strap):
 a=Image.new('RGB',(w,h),'#eaece3')
 c=ImageDraw.Draw(a)
 c.text((33,24),title,font=font('Cormorant Garamond',60),fill='#233b34')
 c.text((38,104),strap,font=font('Inter',20),fill='#536961')
 return a,c
def board(name,title,strap,images,cols=3,sz=400,portrait=False):
 w=cols*(sz+14)+63
 height=int(sz*1482/752.)if portrait else sz
 h=135+((len(images)+cols-1)//cols)*(height+62)+4
 a,c=paper(w,h,title,strap)
 for i,(fn,label) in enumerate(images):
  path=D/(fn+'.png');s=Image.open(path).convert('RGB')
  p=(38+i%cols*(sz+14),149+i//cols*(height+62))
  a.paste(s.resize((sz,height),Image.Resampling.LANCZOS),p)
  c.text((p[0]+1,p[1]+height+9),label,font=font('Inter',19),fill='#233b34')
 a.save(D/(name+'.png'))
read=lambda n:digest((D/n).read_bytes())
def digest(x):return hashlib.sha256(x).hexdigest()
def stills():
 board('Cork-and-Silver','The bark of the same tree','MATCHED NATIVE VIEWS   /   Same poses, wood, timing, lenses and light. Only the bark changes.',[(d+'/'+x,l+' · '+('First Wood' if d=='baseline' else 'Silver Skin'))for x,l in [('Soft','Newly growing'),('Young-Fork','First winter of the low fork'),('Silver-Fork','That fork at year twenty-five')]for d in ('baseline','renders')],2,480)
 board('From-Shoot-to-Shade','From shoot to shade','ORCHARD FORM   /   The camera moves with the same plant. Images are not at a common scale.',[('renders/'+x,l)for x,l in [('Pioneer','01 / First shoot'),('Sapling','01 / First summer'),('Year2','02 / Second summer'),('Year4','04 / Leading stem'),('Year7','07 / Young crown'),('Year12','12 / Established framework'),('Year16','16 / Spreading arms'),('Year23','23 / Filling the clearing'),('Bloom','25 / Flowering crown')]],3,405)
 board('Blossom-Leaf-Rest','Blossom, leaf, and rest','YEAR TWENTY-FIVE   /   Showy cup-shaped flowers first, then full leaf, fall colour, and winter buds.',[('renders/'+x,l)for x,l in [('Bloom','Spring'),('Summer','Summer'),('Autumn','Autumn'),('Winter','Winter')]],2,537)
 board('Grove-Profile','A season in the grove','NATIVE PORTRAIT ART   /   A mock profile, not a screenshot or app integration.',[('Magnolia-Profile-'+x,l)for x,l in [('First','First shoots'),('Framework','A young framework'),('Bloom','Flowers before leaves'),('Winter','Winter buds')]],4,301,True)
def film():
 items=json.loads((D/'storyboard.json').read_text())
 width,height,rate=560,644,12
 destination=D/'Magnolia-Silver-Skin.mp4'
 args=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-video_size',f'{width}x{height}','-r',str(rate),'-i','-','-an','-c:v','libx264','-threads','2','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(destination)]
 fp=subprocess.Popen(args,stdin=subprocess.PIPE)
 f,t=font('Cormorant Garamond',32),font('Inter',15)
 def block(entry):
  source=D/'renders'/(entry['image']+'.png')
  with Image.open(source)as im:
   q=im.convert('RGB').resize((width,width),Image.Resampling.LANCZOS)
  return q
 for i,e in enumerate(items):
  im=Image.new('RGB',(width,height),'#eaece3')
  c=ImageDraw.Draw(im)
  im.paste(block(e),(0,0))
  c.text((24,567),e['caption'],font=f,fill='#233b34')
  c.text((25,612),'SILVER SKIN    /    SAUCER MAGNOLIA',font=t,fill='#536961')
  c.text((534,612),f'{i+1:02d}  /  {len(items):02d}',anchor='ra',font=t,fill='#536961')
  b=im.tobytes()
  for j in range(e['hold']):fp.stdin.write(b)
 fp.stdin.close();assert fp.wait()==0
 raw=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(destination)]))['streams'][0]
 assert raw['r_frame_rate']==str(rate)+'/1' and int(raw['nb_frames'])==sum(e['hold'] for e in items)
 p=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',str(destination),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
 h=set();ledger=[]
 for e in items:
  q=np.asarray(block(e),dtype='f')
  b=read('renders/'+e['image']+'.png');assert b not in h;h.add(b);worst=0
  for i in range(e['hold']):
   x=np.frombuffer(p.stdout.read(width*height*3),'u1').reshape(height,width,3)[:width]
   worst=max(worst,float(abs(x-q).mean()))
  assert worst<11
  ledger.append({**e,'digest':b,'worst_mean_pixel_error':worst})
 assert not p.stdout.read(1) and p.wait()==0
 return dict(film_SHA256=read(destination.name),distinct_new_native_poses=len(items),decoded_frames=int(raw['nb_frames']),seconds=float(raw['duration']),shots=ledger)
def proof():
 expected=read('Magnolia-Silver-Skin.blend')
 raw={}
 sources={p.stem:json.loads(p.read_text())['source'] for p in (D/'proof').glob('*.json') if p.stem not in {x.stem for x in (D/'proof').glob('readback-*')}}
 assert {n for n in sources if not n.endswith('-First-Wood')}=={p.stem for p in (D/'renders').glob('*.png') if p.stem!='Verge-Front'}
 assert all(h==('040983f04a3ecd8ccc7fbdb573403c2a3648868d41e832914bc5247f161ab707' if n.endswith('-First-Wood') else expected)for n,h in sources.items()),sources
 for p in sorted((D/'renders').glob('Phone-*.png')):
  a=np.asarray(Image.open(p));assert a.shape==(1482,752,4)
  q=a[:,:,3]>16;r=np.argwhere(q)
  assert not any([q[:,0].any(),q[:,-1].any(),q[0].any()]),p
  raw[p.stem]=dict(alpha_threshold=16,extent_yx=[r.min(0).tolist(),r.max(0).tolist()],edge_clear=True,margin_pixels=dict(left=int(r[:,1].min()),right=int(751-r[:,1].max()),top=int(r[:,0].min())))
 assert len(raw)==7
 pairs={}
 for p in sorted((D/'baseline').glob('*.png')):
  L=json.loads((D/'proof'/(p.stem+'.json')).read_text());R=json.loads((D/'proof'/(p.stem+'-First-Wood.json')).read_text())
  assert all(L[k]==R[k]for k in ['scene','frame','width','height','matrix','lens','shift','ortho_scale','focus_m','dof','samples','seed','transparent']),(p,L,R)
  q=np.asarray(Image.open(p),dtype='f');r=np.asarray(Image.open(D/'renders'/p.name),dtype='f')
  z=abs(q-r);pairs[p.stem]={'max':float(z.max()),'mean':float(z.mean()),'pixels_over_4':int((z.max(axis=2)>4).sum())}
  assert pairs[p.stem]['pixels_over_4']>40,(p,pairs[p.stem])
 assert len(pairs)==5
 f={'matched_native_before_after':pairs,'phone_clearance':raw,'film':film(),'media_master_SHA256':expected,'native_image_source_count':sum(not n.endswith('-First-Wood')for n in sources), 'baseline_pinned_SHA256':next(h for n,h in sources.items()if n.endswith('-First-Wood'))}
 (D/'visual-proof.json').write_text(json.dumps(f,indent=2)+'\n')
 print('Proof',len(raw),len(pairs),f['film']['distinct_new_native_poses'])
if __name__=='__main__':stills();proof()
