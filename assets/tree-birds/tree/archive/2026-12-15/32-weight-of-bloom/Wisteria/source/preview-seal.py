"""Digest and check a temporary side-by-side; do not copy media to the source ZIP."""
from pathlib import Path
import hashlib,subprocess,sys,json
from PIL import Image,ImageDraw,ImageFont
import numpy as np
src=Path(sys.argv[1]);v=json.loads(Path(sys.argv[2]).read_text())
seq=[int(p)for p in sys.argv[3:]]if len(sys.argv)>3 else list(v['case']['frames'])
boards=src/'pairs';boards.mkdir(exist_ok=True)
rows=[]
def h(f):
 with f.open('rb')as z:return hashlib.file_digest(z,'sha256').hexdigest()
for i,f in enumerate(seq):
 a=src/('Hirari-Flex-%04d.png'%f);b=src/('Yuragi-Flex-%04d.png'%f)
 A=Image.open(a).convert('RGB');B=Image.open(b).convert('RGB')
 assert A.size==B.size
 free=np.maximum(np.max(np.abs(np.array(A,dtype=np.int16)-np.array(B,dtype=np.int16)),axis=2),0)
 w,h1=A.size
 pic=Image.new('RGB',(w*2+12,h1+84),'#171915');pic.paste(A,(0,49));pic.paste(B,(w+12,49))
 label=ImageDraw.Draw(pic)
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
 label.text((18,12),'HIRARI  /  original',font=font,fill='#d8ded0')
 label.text((w+32,12),'YURAGI  /  delayed lower stem',font=font,fill='#d8ded0')
 label.text((18,h1+58),'Same trained vine, same fixed optical angle',font=font,fill='#a5ad9e')
 label.text((w+32,h1+58),f'Original Blender pose  {f:04d}',font=font,fill='#a5ad9e')
 pic.save(boards/(f'{i:03d}.png'))
 rows.append(dict(frame=f,hirari_sha=h(a),yuragi_sha=h(b),pixels_over_15=int(np.count_nonzero(free>15)),max_pixel_delta=int(free.max())))
assert any(r['frame']==726 and r['pixels_over_15']>200 for r in rows),rows
z=src/'Yuragi-Raceme-Paired.mp4'
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-n','-framerate','8','-start_number','0','-i',str(boards/'%03d.png'),'-vf','scale=1280:-2','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(z)],check=True)
dec=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-i',str(z),'-f','framemd5','-'],text=True)
hashes=[p.rsplit(',',1)[-1].strip()for p in dec.splitlines()if p and not p.startswith('#')]
assert len(hashes)==len(set(hashes))==len(seq),hashes
q=dict(view='Temporary exact same view on a single whole raceme. The H.264 clip is a slowed paired view, not the live app.',exact_decoded_preview_frames=len(hashes),claused_source_case=v['case']['axis'],native_fps_for_capture=30,display_fps=8,
 counted_rgb_source_pairs=rows,bytes=z.stat().st_size,sha256=h(z))
(src/'preview-receipt.json').write_text(json.dumps(q,indent=2,ensure_ascii=False)+'\n');print(q)
