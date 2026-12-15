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
q=[]
for tag in ('OA0001','OC0032','OA0066','OA0091'):
    q.append((still('ground',tag),4 if tag=='OA0001'else 3,'native fixed witness'))
for p in sorted((P/'motion').glob('motion-*.png')):q.append((p,1,'native wind motion'))
for tag in ('OA0136','OA0145','OA0153','OA0168'):
    q.append((still('ground',tag),3 if not tag.endswith('168')else 4,'native clearing and join'))
for tag in ('F1801','F2972','F3004','AG3026','O3064','F3098'):
    q.append((still('signed',tag),4 if tag!='F3098'else 5,'signed mature native witness'))
assert len(q)==26 and len([o for o in q if o[-1]=='native wind motion'])==12
g=encode('Maple-Still-Under-the-Sky',q,(480,360),6)
capt=[('PO0001',5),('PO0067',4),('PO0168',4),('PL0001',4),('PL0760',5),('PL1801',5),('PL2972',5),('PL3004',5),('PL3098',6)]
p=encode('Maple-The-Whole-Crown',[(still('portrait',tag),n,'native portrait hold')for tag,n in capt],(390,844),6)
(R/'checks'/'films.json').write_text(json.dumps(dict(clearing=g,portrait=p),indent=2))
print('SKY FILMS',[(m['file'],m['frames'],m['duration'],m['distinct_source_images'])for m in (g,p)],flush=True)
