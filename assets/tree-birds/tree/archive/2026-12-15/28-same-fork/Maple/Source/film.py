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
for tag,n in [('OA0001',4),('OC0032',4),('AP0066',4)]:
    stage.append((still('retained',tag),n,'unchanged signed opening pose'))
for p in sorted((P/'motion').glob('motion-*.png')):
    stage.append((p,1,'direct native first fork motion'))
for g,tag,n in [('sequence','VSE0167',4),('sequence','VSE0168',4),('season','JA0365',4),('season','JB0760',4),('season','JC1260',4),
                ('season','F1801',4),('season','F2972',4),('season','F3004',4),('retained','AG3026',4),('retained','O3064',4),('retained','F3098',5)]:
    stage.append((still(g,tag),n,'signed mature details'if g=='retained'else'native continuation witness'))
assert len(stage)==31 and len(set(p for p,h,k in stage if k=='direct native first fork motion'))==17
g=encode('Maple-The-Same-Fork',stage,(480,360),6)
ph=[(still('phone',x),h,'native phone framing')for x,h in [
    ('PO0094',6),('PO0116',6),('PL0001',6),('PL0760',6),('PL2972',6),('PL3004',6)]]
ph.append((still('retained','PL3098'),6,'unchanged signed green return'))
p=encode('Maple-The-Same-Fork-in-Portrait',ph,(390,844),6)
(R/'checks'/'films.json').write_text(json.dumps(dict(whole=g,portrait=p),indent=2))
print('SAME FORK FILMS',[(m['file'],m['frames'],m['duration'],m['distinct_source_images'])for m in (g,p)],flush=True)
