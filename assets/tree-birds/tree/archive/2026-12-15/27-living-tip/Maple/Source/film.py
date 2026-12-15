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
for tag in ('OA0001','OC0032'):
    stage.append((still('retained',tag),4,'retained signed opening pose'))
for tag in ('OA0056','OA0066','AP0066','OA0078','OA0091'):
    stage.append((still('early',tag),3 if tag=='AP0066'else 2,'native tip and fixed node'))
for p in sorted((P/'motion').glob('motion-*.png')):stage.append((p,1,'native release motion'))
for tag in ('VSE0167','VSE0168'):
    stage.append((still('sequence',tag),4,'native live-strip handoff'))
for tag in ('F1801','F2972','F3004','AG3026','O3064','F3098'):
    stage.append((still('retained',tag),4 if tag!='F3098'else 5,'retained signed mature native witness'))
assert len(stage)==31 and len([q for q in stage if q[-1]=='native release motion'])==16
g=encode('Maple-The-Living-Tip',stage,(480,360),6)
p0=[('PO0067',5),('PO0135',4),('PO0168',4),('PL0001',4),('PL0012',4)]
p1=[('PL0760',5),('PL1801',5),('PL2972',5),('PL3004',5),('PL3098',6)]
p=encode('Maple-One-Life-in-Portrait',[(still('phone',tag),n,'new native continuity portrait')for tag,n in p0]+
    [(still('retained-portrait',tag),n,'retained signed whole crown portrait')for tag,n in p1],(390,844),6)
(R/'checks'/'films.json').write_text(json.dumps(dict(whole=g,portrait=p),indent=2))
print('TIP FILMS',[(m['file'],m['frames'],m['duration'],m['distinct_source_images'])for m in (g,p)],flush=True)
