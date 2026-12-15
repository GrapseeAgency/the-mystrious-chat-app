"""Proof sheets and short held native frame sequence. No synthetic retouching."""
import hashlib,json,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
D=Path(__file__).resolve().parents[1]
R=D/'renders'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def font(name,size):
 return ImageFont.truetype(subprocess.check_output(['fc-match','-f','%{file}',name]).decode(),size)
def board(name,title,strap,cells,cols=3,w=364,portrait=False):
 h=int(w*(1482/752))if portrait else w
 W=cols*w+18*(cols-1)+68;H=140+((len(cells)+cols-1)//cols)*(h+60)+10
 a=Image.new('RGB',(W,H),'#f4eee5');d=ImageDraw.Draw(a)
 d.text((34,27),title,font=font('Cormorant Garamond',58),fill='#412d37')
 d.text((36,106),strap,font=font('Inter',19),fill='#79636b')
 for i,cell in enumerate(cells):
  img,tag,*crop=cell
  p=Image.open(D/(img+'.png')).convert('RGB')
  if crop:
   assert p.size==(640,640)
   p=p.crop(crop[0])
  x,y=34+(i%cols)*(w+18),148+(i//cols)*(h+60)
  a.paste(p.resize((w,h),Image.Resampling.LANCZOS),(x,y));d.text((x,y+h+9),tag,font=font('Inter',18),fill='#412d37')
 a.save(D/(name+'.png'))
def stills():
 board('At-the-Rim','At the rim of the same cup','MATCHED CYCLES VIEWS  /  Same flower tip, camera, focus, light and dates.',[(f'{d}/{n}',f'{tag} · '+('Silver Skin' if d=='baseline' else 'Ivory Rims'))for n,tag in [('April-475','Early opening'),('April-481','An open cup'),('April-489','As tepals shed')]for d in ('baseline','renders')],2,490)
 board('Margin-Detail','A thinner rim','MATCHED NATIVE CROPS  /  Same regions enlarged, not retouched.',[(f'{d}/{n}',f'{t} · '+('Silver Skin' if d=='baseline' else 'Ivory Rims'),crop) for n,t,crop in [('April-475','Outer shoulder',(350,48,510,208)),('April-481','Curl at the front lip',(203,203,363,363)),('April-489','The last soft shoulder',(360,280,520,440))] for d in ('baseline','renders')],2,440)
 board('The-Cup-Opens','The cup opens','ORCHARD TIP 558  /  Same nine-part bloom, from silvery scales to exposed flower and release.',[('renders/'+n,t)for n,t in [('Winter-Coat','Silvery bud casing'),('April-472','The first opening'),('April-477','Widening rim'),('April-481','Voids open between tepals'),('April-486','The same narrow heel'),('April-489','A later flowering pose')]],3,381)
 board('Once-Around-the-Orchard','Once around the orchard','YEARS ONE THROUGH TWENTY-FIVE  /  Only the bloom is revised; other poses are exact Silver Skin references.',[('renders/'+n,t)for n,t in [('Pioneer','First shoot'),('Year2','Second summer'),('Early-Flower','Young spring bloom'),('Year7','Young scaffold'),('Orchard-Bloom','Bloom before leaves'),('Summer','Mature summer'),('Autumn','Leaves in flight'),('Winter','A bare crown')]],4,285)
 board('Grove-Profile','Cases for a phone','NATIVE PORTRAIT ART  /  A mock profile, not a live app. The bloom plate is the new render.',[('Magnolia-Profile-'+n,t)for n,t in [('First','First shoots'),('Framework','A young framework'),('Bloom','Bloom before leaves'),('Winter','Resting buds')]],4,299,True)
def film(story):
 w,h,fps=540,624,12
 path=D/'Magnolia-Ivory-Rims.mp4'
 proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-video_size',f'{w}x{h}','-r',str(fps),'-i','-','-an','-c:v','libx264','-threads','2','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
 f=font('Cormorant Garamond',31);small=font('Inter',14)
 seen=set()
 def still(item):
  p=R/(item['image']+'.png')
  a=Image.open(p).convert('RGB')
  assert a.width==a.height
  return a.resize((w,w),Image.Resampling.LANCZOS),p
 for i,item in enumerate(story):
  p,path0=still(item);meta=item['caption']
  assert digest(path0)not in seen;seen.add(digest(path0))
  a=Image.new('RGB',(w,h),'#f4eee5');a.paste(p,(0,0))
  d=ImageDraw.Draw(a);d.text((21,550),meta,font=f,fill='#412d37')
  d.text((23,590),'IVORY RIMS    /    SAUCER MAGNOLIA'+('    /    LINEAGE'if item['source']=='Silver Skin'else ''),font=small,fill='#79636b')
  d.text((516,590),f'{i+1:02d} / {len(story):02d}',anchor='ra',font=small,fill='#79636b')
  q=a.tobytes()
  for j in range(item['hold']):proc.stdin.write(q)
 proc.stdin.close();assert proc.wait()==0
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams'][0]
 assert info['r_frame_rate']=='12/1' and int(info['nb_frames'])==sum(s['hold']for s in story)
 dec=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',str(path),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
 ledger=[]
 for item in story:
  im,p=still(item);t=np.asarray(im,dtype='f');max_error=0.
  for j in range(item['hold']):
   g=np.frombuffer(dec.stdout.read(w*h*3),'u1').reshape(h,w,3)[:w]
   max_error=max(max_error,float(np.mean(abs(t-g))))
  assert max_error<10.
  ledger.append({**item,'source_SHA256':digest(p),'max_MAE':max_error})
 assert not dec.stdout.read(1) and dec.wait()==0
 return dict(video_SHA256=digest(path),width=w,height=h,frames=int(info['nb_frames']),seconds=float(info['duration']),unique_native_images=len(ledger),
             newly_rendered=sum(q['source']!='Silver Skin'for q in ledger),reused_exact_unchanged=sum(q['source']=='Silver Skin'for q in ledger),shots=ledger)
def package():
 r=json.loads((D/'proof'/'rim-readback.json').read_text())
 lin=json.loads(next((D/'proof').glob('readback-*.json')).read_text())
 sha=digest(D/'Magnolia-Ivory-Rims.blend');assert sha==r['saved_SHA256']==lin['output_SHA256']
 seen={p.stem:json.loads(p.read_text())for p in (D/'proof').glob('Photo-*.json')}
 new={k.removeprefix('Photo-'):p for k,p in seen.items()if not k.endswith('-Silver-Skin')}
 matched={}
 for k in ('April-475','April-481','April-489'):
  a=new[k];b=seen['Photo-'+k+'-Silver-Skin'];assert a['file_sha256']==sha and b['file_sha256']==r['pinned_SHA256']
  assert {k:v for k,v in a.items()if k!='file_sha256'}=={k:v for k,v in b.items()if k!='file_sha256'},k
  e=abs(np.asarray(Image.open(D/'baseline'/(k+'.png')),dtype='f')-np.asarray(Image.open(R/(k+'.png')),dtype='f'))
  matched[k]={'pixels_changed_over_4_255':int((e.max(2)>4).sum()),'mean_MAE_255':float(e.mean())}
  assert matched[k]['pixels_changed_over_4_255']>500,k
 assert all(m['file_sha256']==sha for m in new.values())
 inherited=json.loads((D/'proof'/'inherited-images.json').read_text())
 checks={}
 for name,m in inherited.items():
  assert digest(R/(name+'.png'))==m['digest']
  if m['frame'] is None:continue
  pose='04' if name.startswith('Phone-')else '01'
  o=next(x for x in lin['native_cases']if x['pose']==pose and x['frame']==m['frame'])
  assert o['instance_counts'].get('Tepal',0)==0 and m['source_master_sha256']==lin['pinned_parent_SHA256']
 for p in sorted(R.glob('Phone-*.png')):
  q=np.asarray(Image.open(p));assert q.shape==(1482,752,4)
  a=np.argwhere(q[:,:,3]>16);left,right,top=int(a[:,1].min()),int(751-a[:,1].max()),int(a[:,0].min())
  assert min(left,right,top)>0
  checks[p.stem]=dict(left_px=left,right_px=right,top_px=top,alpha_threshold=16,source='New'if p.stem in new else 'Exact unaffected prior plate')
 assert len(checks)==4
 a=json.loads((D/'storyboard.json').read_text())
 assert all((s['image']in inherited) == (s['source']=='Silver Skin') for s in a)
 assert all(s['image']in inherited or s['image']in new for s in a)
 proof=dict(matched_macro=matched,portrait_edges=checks,video=film(a),saved_SHA256=sha,mode='Selected held native positions plus explicitly credited unchanged Silver Skin views; no realtime renderer or physical simulation.')
 (D/'media-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
 print('Media proof complete:',len(new),len(checks),proof['video']['frames'])
if __name__=='__main__':stills();package()
