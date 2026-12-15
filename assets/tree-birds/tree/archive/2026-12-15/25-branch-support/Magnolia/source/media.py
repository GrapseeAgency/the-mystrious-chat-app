"""Proof sheets and short held native frame sequence. No synthetic retouching."""
import hashlib,json,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
D=Path(__file__).resolve().parents[1]
R=D/'renders'
SCOPE_CROPS={'Winter-Bud':(225,332,395,502),'Bearing-Cup':(220,371,390,541),'Spent-Cup':(242,383,412,553)}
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
   assert p.width in (592,640) and p.height==p.width
   p=p.crop(tuple(round(v*p.width/592)for v in crop[0]))
  x,y=34+(i%cols)*(w+18),148+(i//cols)*(h+60)
  a.paste(p.resize((w,h),Image.Resampling.LANCZOS),(x,y));d.text((x,y+h+9),tag,font=font('Inter',18),fill='#412d37')
 a.save(D/(name+'.png'))
def stills():
 board('A-Woody-Seat','The flower has a woody seat','MATCHED CYCLES VIEWS  /  The same twig and the same terminal bud and flower.',[(f'{d}/{n}',f'{t} · '+('Ivory Rims' if d=='baseline' else 'Bearing Wood'))for n,t in [('Winter-Bud','Winter bud'),('Bearing-Cup','Open flower'),('Spent-Cup','After tepal fall')]for d in ('baseline','renders')],2,490)
 board('Where-the-Twig-Holds','Where the twig holds','MATCHED NATIVE CROPS  /  Identical areas enlarged, not retouched.',[(f'{d}/{n}',f'{t} · '+('Ivory Rims' if d=='baseline' else 'Bearing Wood'),crop)for n,t,crop in [('Winter-Bud','Below the winter casing',(225,332,395,502)),('Bearing-Cup','Through full bloom',(220,371,390,541)),('Spent-Cup','The same supporting stem',(242,383,412,553))]for d in ('baseline','renders')],2,440)
 board('Living-Calendar','A tree and its seasons','ORCHARD   /   Unchanged early references and revised mature native views.',[('renders/'+n,t)for n,t in [('Pioneer','First shoot'),('Year2','Second summer'),('Early-Flower','Young spring bloom'),('Winter-Bud','A mature winter bud'),('Bloom','Flower before leaf'),('Summer','Full summer leaf'),('Autumn','Leaves in flight'),('Winter','Bare wood and buds')]],4,285)
 board('Bearing-Profile','A tree for a phone','NATIVE PORTRAIT ART  /  A mock profile, not live device evidence.',[('Magnolia-Profile-'+n,t)for n,t in [('First','First shoot'),('Framework','Young framework'),('Bloom','Before the leaves'),('Winter','Wood and resting buds')]],4,300,True)
def film(story):
 w,h,fps=540,624,12
 path=D/'Magnolia-Bearing-Wood.mp4'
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
  d.text((23,590),'BEARING WOOD    /    SAUCER MAGNOLIA'+('    /    LINEAGE'if item['source']=='Ivory Rims'else ''),font=small,fill='#79636b')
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
             newly_rendered=sum(q['source']!='Ivory Rims'for q in ledger),reused_exact_unchanged=sum(q['source']=='Ivory Rims'for q in ledger),shots=ledger)
def package():
 r=json.loads((D/'proof'/'wood-readback.json').read_text())
 lin=json.loads(next((D/'proof').glob('readback-*.json')).read_text())
 sha=digest(D/'Magnolia-Bearing-Wood.blend');assert sha==r['master_SHA256']==lin['output_SHA256']
 seen={p.stem:json.loads(p.read_text())for p in (D/'proof').glob('Photo-*.json')}
 new={k.removeprefix('Photo-'):p for k,p in seen.items()if not k.endswith('-Ivory-Rims')}
 matched={}
 for k in ('Winter-Bud','Bearing-Cup','Spent-Cup'):
  a=new[k];b=seen['Photo-'+k+'-Ivory-Rims'];assert a['file_sha256']==sha and b['file_sha256']==r['source_SHA256']
  assert {k:v for k,v in a.items()if k!='file_sha256'}=={k:v for k,v in b.items()if k!='file_sha256'},k
  e=abs(np.asarray(Image.open(D/'baseline'/(k+'.png')),dtype='f')-np.asarray(Image.open(R/(k+'.png')),dtype='f'))
  x,y,X,Y=[round(v*e.shape[1]/592)for v in SCOPE_CROPS[k]]
  roi=e[y:Y,x:X]
  matched[k]={'pixels_changed_over_4_255':int((e.max(2)>4).sum()),'mean_MAE_255':float(e.mean()),
              'seat_roi_xyxy':[x,y,X,Y],'seat_roi_changed_over_4_255':int((roi.max(2)>4).sum()),
              'seat_roi_mean_MAE_255':float(roi.mean())}
  assert matched[k]['pixels_changed_over_4_255']>400,k
 assert all(m['file_sha256']==sha for m in new.values())
 inherited=json.loads((D/'proof'/'prior-exact-views.json').read_text())
 exclusion=json.loads((D/'proof'/'prelude-render-exclusion.json').read_text())
 assert exclusion['master_SHA256']==sha
 protected={(z['pose'],z['frame']):z for z in exclusion['frames']}
 inherited_logic={}
 checks={}
 for name,m in inherited.items():
  assert digest(R/(name+'.png'))==m['exact_reference_SHA256']
  if m['frame'] is None:continue
  pose='04' if name.startswith('Phone-')else '01'
  q=next(x for x in r['cases']if x['pose']==pose and x['frame']==m['frame'])
  assert m['source_master_SHA256']==lin['pinned_parent_SHA256'],name
  if q['axes_with_added_support']!=0:
   mark=protected[(pose,m['frame'])]
   assert mark['selected_hidden_render'] and mark['count']==r['selected_counts'][pose]
   inherited_logic[name]='The independently rendered young model is active; all amended survey stock is hidden from the renderer.'
  else:inherited_logic[name]='No selected twig received thickness at this sample.'

 for p in sorted(R.glob('Phone-*.png')):
  q=np.asarray(Image.open(p));assert q.shape==(1482,752,4)
  a=np.argwhere(q[:,:,3]>16);left,right,top=int(a[:,1].min()),int(751-a[:,1].max()),int(a[:,0].min())
  assert min(left,right,top)>0
  checks[p.stem]=dict(left_px=left,right_px=right,top_px=top,alpha_threshold=16,source='New'if p.stem in new else 'Exact unaffected prior plate')
 assert len(checks)==4
 a=json.loads((D/'storyboard.json').read_text())
 assert all((z['image']in inherited) == (z['source']=='Ivory Rims')for z in a)
 assert all(z['image']in inherited or z['image']in new for z in a)
 proof=dict(matched_macro=matched,credited_early_plate_checks=inherited_logic,portrait_edges=checks,video=film(a),saved_SHA256=sha,mode='Selected held native views plus clearly credited unchanged underage Ivory Rims views; no live app or physical simulation.')
 (D/'media-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
 print('Media proof complete:',len(new),len(checks),proof['video']['frames'])
if __name__=='__main__':stills();package()
