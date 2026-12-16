"""Reuse only the exact verified first-shoot and grass from Budwood."""
from pathlib import Path
from hashlib import sha256
from shutil import copy2
import sys,json
p,d=(Path(x).resolve()for x in sys.argv[1:])
manifest=dict(l.split('  ',1)[::-1] for l in (p/'SHA256SUMS').read_text().splitlines())
origin='96042095f7d9685d19d7ef55b5e44ddec526a638c0296aee92f39d95c13266a2'
ledger={}
for name,frame in (('Pioneer',978),('Phone-Begin',989),('Verge-Front',None)):
 key='renders/'+name+'.png';P=p/key;h=sha256(P.read_bytes()).hexdigest()
 assert h==manifest[key]
 copy2(P,d/key)
 ledger[name]=dict(frame=frame,exact_reference_SHA256=h,source_master_SHA256=origin,
   source_commit='4c3d1886f118de1e451346cc5fddfa7affdfe2dd',source_archive='assets/tree-birds/tree/archive/2026-12-15/26-reproductive-joins/Magnolia',
   scope='The inherited exact mature foreground grass for the phone illustration.'if frame is None else 'The exact, separately animated first-shoot stock plate.')
(d/'proof'/'prior-exact-views.json').write_text(json.dumps(ledger,indent=2,ensure_ascii=False)+'\n')
