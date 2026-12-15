"""Copy intact, verified unmodified early poses from Ivory Rims."""
import sys,json
from pathlib import Path
from hashlib import sha256
from shutil import copy2
S,D=(Path(q).resolve()for q in sys.argv[1:])
manifest=dict((t.split('  ',1)[1],t.split('  ',1)[0])for t in (S/'SHA256SUMS').read_text().splitlines())
prior={}
for n in ('Pioneer','Year2','Early-Flower','Phone-Begin','Phone-Form','Verge-Front'):
 src=S/'renders'/(n+'.png')
 h=sha256(src.read_bytes()).hexdigest()
 assert manifest['renders/'+src.name]==h
 pp=S/'proof'/('Photo-'+src.stem+'.json')
 m=json.loads(pp.read_text())if pp.exists()else json.loads((S/'proof'/'inherited-images.json').read_text())[n]
 f=m['frame']
 prior[n]=dict(source_commit='322418a11ef27629c7730e46c0b30118d3ed78bb',source_archive='assets/tree-birds/tree/archive/2026-12-15/24-flower-architecture/Magnolia',
  source_master_SHA256='6bee3f551cb7571cb361d754d0aafa58e9bc808371ec8717d41220f5dbe077fe',exact_reference_SHA256=h,frame=f,
  scope='Original unchanged early stage from the pinned archive.'if f is not None else'The inherited approved Verge foreground, not part of the branch refinement.')
 copy2(src,D/'renders'/src.name)
(D/'proof'/'prior-exact-views.json').write_text(json.dumps(prior,indent=2)+'\n')
