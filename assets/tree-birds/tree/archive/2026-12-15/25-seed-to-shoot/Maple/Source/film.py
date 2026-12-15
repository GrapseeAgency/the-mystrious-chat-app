"""A native evidence reel: origin poses followed by full-life plates."""
from pathlib import Path
from PIL import Image
import subprocess,json,tempfile,hashlib
R=Path(__file__).resolve().parent.parent
P=R/'Proof';format0=(480,360)
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def still(folder,tag):
    q=list((P/folder).glob('*-'+tag+'.png'));assert len(q)==1,(folder,tag);return q[0]
def FF(*q):
    subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error',*q],check=True)
def query(*q):
    return subprocess.check_output(['ffprobe','-v','error',*q],text=True)
spec=[]
for p in sorted((P/'motion').glob('motion-*.png')):
    if p.stem.endswith('OA036'):spec.append((still('origin','OC032'),3,'direct section plate','origin'))
    spec.append((p,2 if p.stem.endswith(('OA001','OA168','OA072')) else 1,'direct native motion','origin'))
for folder,tag,hold in [('whole','F001',3),('whole','F760',4),('whole','F1801',4),('whole','F2972',4),('whole','F3004',4),
                        ('whole','AG3026',4),('whole','O3064',4),('whole','F3098',6)]:
    spec.append((still(folder,tag),hold,'direct whole-life plate','existing master'))
dst=R/'Maple-Where-the-Wing-Fell.mp4'
assert not dst.exists()
assert len(spec)==25 and len(set(H(p)for p,*_ in spec))==25
out=[];n=0
with tempfile.TemporaryDirectory()as tmp:
    T=Path(tmp)
    for p,hold,kind,chapter in spec:
        m=json.loads(p.with_suffix('.json').read_text())
        with Image.open(p)as a:
            a=a.convert('RGB').resize(format0,Image.Resampling.LANCZOS)
            s=T/('F%04d.png'%n);a.save(s)
        for j in range(1,hold):(T/('F%04d.png'%(n+j))).hardlink_to(s)
        out.extend(dict(path=p.relative_to(R).as_posix(),chapter=chapter,source=kind,camera=m['camera'],frame=m['frame'],file_sha256=H(p),output_pose=n+j)for j in range(hold))
        n+=hold
    FF('-framerate','6','-start_number','0','-i',str(T/'F%04d.png'),'-threads','2','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(dst))
    grid=T/'grid'
    FF('-threads','2','-i',str(dst),'-f','framemd5',str(grid))
    hashes=[x.strip().split(',')[-1].strip() for x in grid.read_text().splitlines() if not x.startswith('#')]
    assert len(hashes)==n
    reduced=[x for i,x in enumerate(hashes) if i==0 or x!=hashes[i-1]]
    assert len(set(hashes))>=24
    probe=json.loads(query('-select_streams','v:0','-show_entries','stream=width,height,nb_frames,r_frame_rate,duration','-of','json',str(dst)))['streams'][0]
    assert [probe[k]for k in ('width','height')]==list(format0) and int(probe['nb_frames'])==n
    report=dict(file=dst.name,sha256=H(dst),unique=len(set(hashes)),distinct_native_views=len(spec),duration_seconds=float(probe['duration']),
                frames=n,fps=6,source=out,pose_hashes=hashes,resolution=format0)
    (R/'checks'/'film.json').write_text(json.dumps(report,indent=2))
    print(dst.name,n,len(set(hashes)),len(spec),probe['duration'])
