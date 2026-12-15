"""An optional portrait review cut. Real native shots only, with still holds.
Usage: python3 Source/season_cut.py, or add --verify for a read-only check.
Images come directly from the archived studio frames and native motion take.
FFmpeg adds the page margins and labels; all framing lives outside the image.
"""
from pathlib import Path
import hashlib,json,subprocess,os,sys,struct,re
proof=Path(__file__).resolve().parent.parent/'Proof'
target=proof/'Yoshino-Through-the-Years.mp4'
ledger=proof/'Through-the-Years.json'
movie='Yoshino-A-Bud-Becomes-a-Branch.mp4'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
# Source, duration at 10 fps, title, observation. Only one shot is motion.
sequence=[
 ('wall-0022',18,'The first leaves','One Yoshino cherry, from its first season.'),
 ('swell-0173',18,'A bud at rest','The scales close over a future side branch.'),
 (movie,90,'A branch emerges','Watch the shoot push through the scales.'),
 ('swell-0391',18,'The join thickens','Bark now wraps the base of that same shoot.'),
 ('wall-0442',15,'A young crown','Some of the lower branches are temporary.'),
 ('wall-0736',15,'Higher forks','The tree extends beyond the nursery wood.'),
 ('wall-1072',15,'A wider crown','The trunk thickens under the longer branches.'),
 ('tip-1327',17,'An older branch','Follow this flowering tip through the seasons.'),
 ('wall-1382',17,'Blossom','The mature tree in its spring coat.'),
 ('face-1393.35',15,'After the peak','A closer look at one of the flowers.'),
 ('face-1397.5',15,'The petals leave','The flower cup remains on its stalk.'),
 ('tip-1456',16,'Summer','The older tip is now carrying leaves.'),
 ('tip-1522',15,'Changing color','The same leaves before they let go.'),
 ('wall-1522',15,'Across the crown','Turning color at different times.'),
 ('tip-1567',16,'Bare wood','The branch remains after the leaves fall.'),
 ('tip-1623',18,'Another spring','New flowers on the same older wood.'),
 ('wall-1702',21,'Back in leaf','The same cherry at the garden wall.'),
]
def resolve(k):return proof/k if k==movie else proof/'Studio'/(k+'.png')
def probe(p):
 cmd=['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,duration,nb_frames,r_frame_rate,pix_fmt','-of','json',str(p)]
 return json.loads(subprocess.check_output(cmd))['streams'][0]
def size(p):
 if p.suffix=='.mp4':
  b=probe(p);assert int(b['nb_frames'])==90 and b['r_frame_rate']=='10/1'
  return b['width'],b['height']
 with p.open('rb')as f:return struct.unpack('>II',f.read(24)[16:])
def offset(i):
 return sum(n for k,n,t,s in sequence[:i])
def rows():
 for i,(k,n,t,s) in enumerate(sequence):
  p=resolve(k);w,h=size(p);o=offset(i)
  yield dict(shot=i+1,source=str(p.relative_to(proof)),source_sha256=sha(p),source_px=[w,h],start_frame=o,frames=n,mode='motion' if k==movie else 'hold',title=t,note=s)
def frame_cmd(q):
 path=proof/q['source'];w,h=q['source_px'];H=round(h*500/w);y=(806-H)//2
 label='Y O S H I N O     /     '+('C L O S E    S T U D Y' if H<500 else 'G A R D E N')
 fr='168–307' if q['mode']=='motion' else path.stem.split('-')[-1]
 font=Path(os.environ.get('FONT_ROOT','/usr/share/fonts/truetype/artifacts'))
 title=os.environ.get('TITLE_FONT',str(font/'playfair-display/PlayfairDisplay_400Regular.ttf'))
 text=os.environ.get('CAPTION_FONT',str(font/'dm-sans/DMSans_400Regular.ttf'))
 bold=os.environ.get('CAPTION_FONT_BOLD',str(font/'dm-sans/DMSans_700Bold.ttf'))
 def dt(font,sz,x,y,color,s):
  assert not re.search(r"[':%]",s)
  return f"drawtext=fontfile='{font}':text='{s}':x={x}:y={y}:fontsize={sz}:fontcolor=0x{color}"
 filt=['format=rgb24','scale=500:-1:flags=lanczos','setsar=1','pad=540:806:20:(oh-ih)/2:0xf9f5ec',
       dt(bold,13,20,y-77,'84534a',label),dt(text,15,'520-text_w',y-80,'7b5b51','Frame '+fr),
       dt(title,37,18,y-53,'193b32',q['title']),
       dt(text,21,20,y+H+20,'2b493d',q['note']),
       'drawbox=x=20:y=%d:w=500:h=2:color=0xddd4c3:t=fill'%(y+H+66),
       'drawbox=x=20:y=%d:w=%d:h=2:color=0x825246:t=fill'%(y+H+66,round(500*q['shot']/len(sequence)))]
 if q['mode']=='hold':filt.append('loop=loop=%d:size=1:start=0'%(q['frames']-1))
 return ['ffmpeg','-hide_banner','-v','error','-xerror','-threads','1','-i',str(path),'-filter_threads','1','-vf',','.join(filt),'-frames:v',str(q['frames']),'-vsync','0','-pix_fmt','rgb24','-threads','1','-f','rawvideo','-']
def encode(seq):
 cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-y','-f','rawvideo','-s','540x806','-pix_fmt','rgb24','-framerate','10','-i','-','-an','-filter_threads','1','-pix_fmt','yuv420p','-c:v','libx264','-crf','14','-threads','1','-preset','medium','-movflags','+faststart',str(target)]
 with subprocess.Popen(cmd,stdin=subprocess.PIPE)as enc:
  for q in seq:
   with subprocess.Popen(frame_cmd(q),stdout=subprocess.PIPE)as dec:
    count=0
    while True:
     b=dec.stdout.read(65536)
     if not b:break
     count+=len(b);enc.stdin.write(b)
    assert dec.wait()==0 and count==q['frames']*540*806*3,(q['shot'],count)
  enc.stdin.close()
  assert enc.wait()==0
def verify(seq):
 fmt=probe(target)
 assert fmt['codec_name']=='h264' and fmt['r_frame_rate']=='10/1' and fmt['pix_fmt']=='yuv420p'
 assert fmt['width']==540 and fmt['height']==806 and int(fmt['nb_frames'])==offset(len(seq))
 lines=subprocess.check_output(['ffmpeg','-hide_banner','-v','error','-xerror','-threads','1','-i',str(target),'-threads','1','-map','0:v:0','-f','framemd5','-'])
 marks=[l.split(',')[-1].strip()for l in lines.decode().splitlines() if not l.startswith('#')]
 assert len(marks)==int(fmt['nb_frames'])
 for q in seq:
  k=q['start_frame'];n=q['frames']
  if q['mode']=='motion':assert len(set(marks[k:k+n]))==n
 return dict(file=target.name,sha256=sha(target),attributes=fmt,shots=seq,first_frame_index=0,
             decoded_md5=marks,scope='One 9-second native take, cut together with labeled holds on native studio photographs. No interpolation or digital camera motion.')
if __name__=='__main__':
 seq=list(rows())
 if '--verify' in sys.argv:
  assert json.loads(ledger.read_text())==verify(seq)
 else:
  encode(seq)
  ledger.write_text(json.dumps(verify(seq),ensure_ascii=False,indent=2))
 print('PASS',target.name,len(seq),'shots',offset(len(seq)),'frames')
