"""Compare the authored graphics and grass before and after the new tree.
Usage: python3 source/registration.py PRIOR_PROFILES Profiles checks/registration.json"""
from pathlib import Path
import re,json,sys,hashlib,base64
prior,current,out=map(Path,sys.argv[1:])
def sha(raw):return hashlib.sha256(raw).hexdigest()
def decode(folder,stem):
    p=folder/(stem+'.svg');s=p.read_bytes()
    px=re.findall(rb'data:image/png;base64,([a-zA-Z0-9+/=]+)',s)
    assert len(px)==3 and px[0]==px[2]
    return dict(name=stem,sha256=sha(s),layout_and_grass_without_tree_sha256=sha(s.replace(px[1],b'TREE')),
                tree_sha256=sha(base64.b64decode(px[1])),grass_sha256=sha(base64.b64decode(px[0])))
report=[]
for item in json.loads((current/'layout-checks.json').read_text()):
    a=decode(prior,item['name']);b=decode(current,item['name'])
    assert a['layout_and_grass_without_tree_sha256']==b['layout_and_grass_without_tree_sha256']
    assert a['grass_sha256']==b['grass_sha256']==item['verge_sha256']
    assert a['tree_sha256']!=b['tree_sha256']==item['tree_sha256']
    report.append(dict(prior=a,current=b,only_tree_bitmap_changed=True))
assert len(report)==5
out.write_text(json.dumps(report,indent=2))
print('Verified 5 layouts: all vector commands and both grass layers preserved; every tree is a new render.')
