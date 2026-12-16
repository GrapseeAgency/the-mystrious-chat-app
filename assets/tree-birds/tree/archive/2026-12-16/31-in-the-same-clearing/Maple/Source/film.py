"""Encode the observed native images as two quiet evidence reels; don't interpolate missing poses."""
import os,tempfile,subprocess,hashlib,json
from pathlib import Path
from PIL import Image
import sys;sys.dont_write_bytecode=True
from motion_evidence import audit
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


def section(name,hold,label):
    images=sorted((P/name).glob('*.png'))
    assert len(images)==(6 if name=='fall' else 8)
    return [(x,hold,label)for x in images]
def s(a,t,k=5):return (still(a,t),k,'observed native growth or season pose')
def motion(n):return section(n,1,'consecutive original native motion with the optional portrait')
whole=[s('rank','MO0001'),s('rank','MO0066')]+motion('wind-o')+[s('rank','MO0142'),s('compare-new','MO0168'),s('compare-new','MC0001'),
       s('rank','MC0027'),s('rank','MC0123')]+motion('wind-y')+[s('rank','MC0365'),s('compare-new','MC0610'),s('compare-new','MC0760'),s('rank','MC0900'),
       s('compare-new','MC1801'),s('rank','MC2400'),s('compare-new','MC2972')]+motion('wind-autumn')+section('fall',2,'native original seasonal leaf-fall brackets')+motion('wind-winter')+motion('wind-spring')+motion('wind-summer')+[s('compare-new','MC3098')]
clock=[json.loads(x.with_suffix('.json').read_text())for x,_,_ in whole]
def global_frame(q):return q['frame'] if q['camera']=='MO'else q['frame']+167
ts=[global_frame(z)for z in clock]
assert all(a<b or a==b==168 for a,b in zip(ts,ts[1:])) and sum(a==b for a,b in zip(ts,ts[1:]))==1,ts
same=list(sum((motion(x)for x in ('wind-spring','wind-summer','wind-autumn','wind-winter')),[]))
audit()
m=encode('Maple-In-the-Same-Clearing',whole,(390,844),8)
w=encode('Maple-Crown-through-the-Seasons',same,(390,844),8)
(R/'checks'/'films.json').write_text(json.dumps(dict(portrait=m,steady_native_weather=w),indent=2))
print('CLEARING FILMS',[(e['file'],e['frames'],e['duration'],e['distinct_source_images'])for e in (m,w)],flush=True)
