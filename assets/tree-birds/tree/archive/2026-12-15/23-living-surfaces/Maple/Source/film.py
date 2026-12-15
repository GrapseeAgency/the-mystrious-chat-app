"""Combine direct native Cycles poses with explicit source-frame provenance and verify decoded output."""
from pathlib import Path
import subprocess,sys,hashlib,json,tempfile,re
from PIL import Image
r=Path(__file__).resolve().parent.parent
files=sorted((r/'Proof'/'motion').glob('motion-*.png'))
assert len(files)==25
direct=set(files)
for shot in ('O3064','BC3083','F3089','F3120'):
    paths=list((r/'Proof'/'still').glob('*-'+shot+'.png'))
    assert len(paths)==1
    files.extend(paths)
assert len(files)==29
sha=lambda v:hashlib.sha256(v).hexdigest()
source=[]
with tempfile.TemporaryDirectory() as dr:
    d=Path(dr)
    for i,f in enumerate(files):
        m=json.loads(f.with_suffix('.json').read_text());m['index']=i
        m['png']=f.relative_to(r).as_posix();m['sha256']=sha(f.read_bytes())
        source.append(m)
        dst0=d/('%04d.png'%i)
        if f in direct:
            m['origin']='direct motion render'
            dst0.symlink_to(f)
        else:
            m['origin']='intact native still downsampled for film'
            m['output_resolution']=[480,360]
            Image.open(f).resize((480,360),Image.Resampling.LANCZOS).save(dst0)
    assert all(a['frame']<b['frame']for a,b in zip(source,source[1:]))
    dst=r/'Maple-Under-Silver-Wood.mp4'
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-framerate','6','-i',str(d/'%04d.png'),'-c:v','libx264',
        '-preset','slow','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(dst)],check=True)
    out=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-i',str(dst),'-f','framemd5','-']).decode().splitlines()
    hashes=[s.rsplit(', ',1)[1]for s in out if not s.startswith('#')]
    assert len(hashes)==len(set(hashes))==len(files)
    for m,h in zip(source,hashes):m['decoded_md5']=h
    (r/'checks'/'film.json').write_text(json.dumps(dict(file=dst.name,sha256=sha(dst.read_bytes()),
          decoded_frames=len(hashes),fps=6,seconds=len(hashes)/6.,source=source),indent=2))
