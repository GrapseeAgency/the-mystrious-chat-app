"""Copy immutable Bearing Wood proof images for matched lenses and unchanged starts."""
import sys,json,hashlib
from pathlib import Path
from shutil import copy2
p,d=(Path(x).resolve()for x in sys.argv[1:])
m=dict(t.split('  ',1)[::-1]for t in (p/'SHA256SUMS').read_text().splitlines())
SRC='6551ffd62ea81d69d672016b1f989e5f124e9d9e10d03d967360b48f4f0fdfb5'
def pull(k,out):
 f=p/k;sha=hashlib.sha256(f.read_bytes()).hexdigest();assert sha==m[k]
 out.parent.mkdir(exist_ok=True,parents=True);copy2(f,out)
 return sha
for n in ('Winter-Bud','Bearing-Cup','Spent-Cup'):
 pull('renders/'+n+'.png',d/'baseline'/(n+'.png'))
 pull('proof/Photo-'+n+'.json',d/'proof'/('Photo-'+n+'-Bearing-Wood.json'))
record={}
for n,f in (('Pioneer',978),('Phone-Begin',989),('Verge-Front',None)):
 name=n+'.png'
 sha=pull('renders/'+name,d/'renders'/name)
 record[n]=dict(exact_reference_SHA256=sha,source_master_SHA256=SRC,frame=f,
   source_commit='6e1a9d7187015034c0202881bf8bdd548fea7802',
   source_archive='assets/tree-birds/tree/archive/2026-12-15/25-branch-support/Magnolia',
   scope='Unchanged, exact inherited grass illustration for the mock profile.'if f is None else 'Credited exact inherited unaffected juvenile plate.')
(d/'proof'/'prior-exact-views.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
