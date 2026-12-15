"""Bind selected exact unaffected Silver Skin views into the new proof album."""
from pathlib import Path
import sys
from hashlib import sha256
from shutil import copy2
import json
S=Path(sys.argv[1]).resolve()
T=Path(sys.argv[2]).resolve()
ledger=json.loads((S/'visual-proof.json').read_text())
manifest=dict((t.split('  ',1)[1],t.split('  ',1)[0])for t in (S/'SHA256SUMS').read_text().splitlines())
prior={}
for n in ('Pioneer','Year2','Year7','Year23','Summer','Autumn','Winter','Phone-Begin','Phone-Form','Phone-Winter','Verge-Front'):
 p='renders/'+n+'.png';src=S/p
 h=sha256(src.read_bytes()).hexdigest()
 assert manifest[p]==h
 f=None if n=='Verge-Front' else json.loads((S/'proof'/(n+'.json')).read_text())['frame']
 prior[n]=dict(method='The unchanged foreground Verge plate is independent of the flower revision.' if f is None else 'Exact unaffected Silver Skin native reference; these frames contain no tepal instances.',
     source_archive='assets/tree-birds/tree/archive/2026-12-15/23-living-surfaces/Magnolia',source_commit='646622b9367123fdf8075773e4ff0a7c476da80f',
     source_master_sha256=ledger['media_master_SHA256'],frame=f,digest=h)
 copy2(src,T/p)
(T/'proof'/'inherited-images.json').write_text(json.dumps(prior,indent=2)+'\n')
