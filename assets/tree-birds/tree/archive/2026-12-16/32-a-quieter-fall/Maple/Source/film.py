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



def held(n,t,p=5):
    return (still(n,t),p,'real native hold')
def series(folder,count):
    r=sorted((P/folder).glob('*.png'));assert len(r)==count
    return [(x,1,'consecutive native flight') for x in r]
whole=[held('retained',t,6)for t in ('MO0001','MO0066','MC0001','MC0365','MC0900','MC2400')]
whole+=([held('mature-fall',t)for t in ('MC2609','MC2792')]+series('motion',12))
whole +=[held('match',t,4)for t in ('MC2990','MC2994','MC2998','MC3002')]
whole +=[held('outcome','MC3004'),held('outcome','MC3026'),held('retained','MC3098')]
ts=[]
for p,q,j in whole:
    v=json.loads(p.with_suffix('.json').read_text())
    ts.append(v['frame']+(167 if v['camera']=='MC'else 0))
assert all(a<b for a,b in zip(ts,ts[1:])),ts
portrait=encode('Maple-A-Quieter-Fall',whole,(390,844),8)
under=series('close-motion',12)
under[0]=(under[0][0],4,under[0][2]);under[-1]=(under[-1][0],4,under[-1][2])
close=encode('Maple-At-the-Leaf-Bed',under,(480,360),8)
(R/'checks'/'films.json').write_text(json.dumps(dict(portrait=portrait,close=close),indent=2))
print('QUIET NATIVE FILMS',[(r['file'],r['frames'],r['duration'],r['distinct_source_images'])for r in (portrait,close)],flush=True)
