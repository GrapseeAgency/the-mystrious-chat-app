"""Native Cycles images only, with an exact decoded-frame ledger."""
from pathlib import Path
from PIL import Image
import json,subprocess,tempfile,hashlib
r=Path(__file__).resolve().parent.parent
motion=sorted((r/'Proof'/'motion').glob('motion-*.png'))
assert len(motion)==12
def still(s):
    q=list((r/'Proof'/'still').glob('*-'+s+'.png'));assert len(q)==1;return q[0]
imgs=[still('F1'),still('BE1'),still('F760'),still('F1801'),*motion[:11],still('AG3026'),motion[11],
      still('BB3029'),still('BF3039'),still('BC3044'),still('O3064'),still('F3098'),still('F3120')]
hashfile=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
movie=r/'Maple-Between-the-Lobes.mp4';rows=[]
with tempfile.TemporaryDirectory()as f:
    d=Path(f)
    for q,p in enumerate(imgs):
        k=json.loads(p.with_suffix('.json').read_text())
        k.update(index=q,png=p.relative_to(r).as_posix(),sha256=hashfile(p),
            source='direct native motion' if p in motion else 'full native still reduced intact for film')
        dest=d/('%03d.png'%q)
        if p in motion:dest.symlink_to(p)
        else:Image.open(p).resize((480,360),Image.Resampling.LANCZOS).save(dest)
        rows.append(k)
    assert all(a['frame']<b['frame'] or (a['frame']==b['frame'] and a['camera']!=b['camera'])for a,b in zip(rows,rows[1:]))
    subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-framerate','6','-i',str(d/'%03d.png'),'-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],check=True)
    decoded=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-i',str(movie),'-f','framemd5','-']).decode().splitlines()
    frames=[q.rsplit(', ',1)[1]for q in decoded if not q.startswith('#')]
    assert len(frames)==len(set(frames))==len(rows)==23
    for k,h in zip(rows,frames):k['decoded_md5']=h
    (r/'checks'/'film.json').write_text(json.dumps(dict(file=movie.name,sha256=hashfile(movie),fps=6,seconds=len(rows)/6,unique=len(set(frames)),source=rows),
        indent=2,ensure_ascii=False))
