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
    stage.append((still('retained',x),4,'unchanged signed early maple'))
stage.append((still('sequence','VSE0168'),4,'native inherited handoff'))
for x in sorted((P/'motion').glob('motion-*.png')):
    stage.append((x,1,'direct native age poses on the same lens'))
for x in ('GB1801','GB2972','GB3004','F2972','F3004'):
    stage.append((still('older',x),4,'new direct native age or seasonal angle'))
for x in ('AG3026','O3064'):
    stage.append((still('retained',x),4,'retained spring flower and wing'))
stage.append((still('older','F3098'),5,'same green crown'))
assert len(stage)==28
g=encode('Maple-Through-the-Grain',stage,(480,360),6)
portrait=[(still('retained',x),6,'unchanged previous native portrait')for x in ('PO0094','PO0116')]
portrait+=[(still('phone',x),6,'same native portrait at the later age')for x in ('PL0760','PL1801','PL2972','PL3004','PL3098')]
p=encode('Maple-Through-the-Grain-in-Portrait',portrait,(390,844),6)
(R/'checks'/'films.json').write_text(json.dumps(dict(whole=g,portrait=p),indent=2))
print('GRAIN FILMS',[(m['file'],m['frames'],m['duration'],m['distinct_source_images'])for m in (g,p)],flush=True)
