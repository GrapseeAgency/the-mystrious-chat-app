"""Encode the observed native images as two quiet evidence reels; don't interpolate missing poses."""
import os,tempfile,subprocess,hashlib,json
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parent.parent;P=R/'Proof'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def still(group,tag):
    a=list((P/group).glob('*-'+tag+'.png'));assert len(a)==1,(group,tag,a);return a[0]
def F(*x):subprocess.run(['ffmpeg','-nostdin','-loglevel','error',*x],check=True)
def query(*x):return subprocess.check_output(['ffprobe','-v','error',*x],text=True)
def encode(name,spec,dims,fps):
    dst=R/(name+'.mp4');assert not dst.exists()
    frames=[];offset=0;unique=set()
    with tempfile.TemporaryDirectory()as d:
        T=Path(d)
        for pathway,hold,category in spec:
            data=json.loads(pathway.with_suffix('.json').read_text())
            digest=H(pathway);unique.add(digest)
            dest=T/('f%04d.png'%offset)
            with Image.open(pathway)as im:
                im.convert('RGB').resize(dims,Image.Resampling.LANCZOS).save(dest)
            for n in range(hold):
                if n:(T/('f%04d.png'%(offset+n))).hardlink_to(dest)
                frames.append(dict(path=pathway.relative_to(R).as_posix(),sha256=digest,kind=category,original_frame=data['frame'],camera=data['camera'],output_frame=offset+n))
            offset+=hold
        F('-framerate',str(fps),'-start_number','0','-i',str(T/'f%04d.png'),'-threads','2','-c:v','libx264',
          '-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(dst))
        F('-threads','2','-i',str(dst),'-f','framemd5',str(T/'hashes'))
        hashes=[q.split(',')[-1].strip()for q in (T/'hashes').read_text().splitlines()if not q.startswith('#')]
        data=json.loads(query('-select_streams','v:0','-show_entries','stream=width,height,nb_frames,duration,r_frame_rate','-of','json',str(dst)))['streams'][0]
        assert len(hashes)==offset==int(data['nb_frames'])and len(set(hashes))>=len(unique)
        assert (data['width'],data['height'])==dims
    return dict(file=dst.name,sha256=H(dst),resolution=dims,fps=fps,frames=offset,distinct_source_images=len(unique),distinct_decoded=len(set(hashes)),duration=float(data['duration']),ledger=frames)

stage=[]
for x in ('OA0001','OC0032','AP0066','LA0099','LB0124','VSE0167'):
    stage.append((still('retained',x),4,'sealed prior native developmental pose'))
def growth(tag):
    band=sorted((P/'motion').glob('motion-*-'+tag+'*.png'))
    assert len(band)==13
    for q in band:
        stage.append((q,1,'direct native emergence poses'))
def age(f):
    stage.append((still('ages',f),4,'retained mature native shape'if f in ('F2972','F3004','F3098')else'direct native age and season'))
growth('KA')
age('F0123')
growth('KB')
for f in ('F0220','F0365','F0760','F1801','F2972','F3004'):age(f)
for x in ('AG3026','O3064'):stage.append((still('retained',x),4,'sealed flower and wing native proof'))
age('F3098')
# The prior seed scene's clock maps into a distinct original native strip.
# Once it hands off, all inherited calendar frames must move forward.
clock=[json.loads(x.with_suffix('.json').read_text())['frame'] for x,_,_ in stage[6:]]
assert all(a<b for a,b in zip(clock,clock[1:])),clock
assert len(stage)==42 and sum(n=='direct native emergence poses'for q,j,n in stage)==26
g=encode('Maple-Finding-the-Crown',stage,(480,360),6)
portrait=[(still('retained',x),5,'sealed original young portrait')for x in ('PO0094','PO0116')]
portrait+=[(p,5,'direct native growth'if n<3 else'sealed unchanged mature portrait')for n,p in enumerate(sorted((P/'phone').glob('*.png')))]
assert len(portrait)==10
p=encode('Maple-Finding-the-Crown-in-Portrait',portrait,(390,844),6)
(R/'checks'/'films.json').write_text(json.dumps(dict(whole=g,portrait=p),indent=2))
print('CROWN FILMS',[(m['file'],m['frames'],m['duration'],m['distinct_source_images'])for m in (g,p)],flush=True)
