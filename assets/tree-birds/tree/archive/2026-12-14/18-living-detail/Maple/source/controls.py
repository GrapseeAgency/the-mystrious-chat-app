"""Check integrity of the published Side Veins package and extract paired controls."""
from pathlib import Path
import hashlib,json,sys,shutil
prior=Path(sys.argv[1]).resolve()
base=Path(__file__).resolve().parent.parent
assert prior!=base
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        while q:=f.read(1048576):h.update(q)
    return h.hexdigest()
manifest=prior/'SHA256SUMS'
assert sha(manifest)=='5094b9d3391b4763e5e480b32cb3ee1bb5baf59ab48ff6e1afcb5b30a093d228'
signed={}
for line in manifest.read_text().splitlines():
    value,name=line.split('  ',1)
    p=(prior/name).resolve()
    assert p.is_relative_to(prior) and p.is_file() and sha(p)==value and name not in signed,name
    signed[name]=value
assert len(signed)==146 and len(signed)+1==147
path='assets/tree-birds/tree/archive/2026-12-14/17-close-up/Maple'
f='Maple-Side-Veins.blend'
assert signed[f]=='227c525ad42aa8ae96c049576b40e746db4fb2c3ff112e9fd09fccc46602bd23'
p=prior/f
h=hashlib.sha1(('blob %d\x00'%p.stat().st_size).encode())
with p.open('rb') as fp:
    while q:=fp.read(1048576):h.update(q)
assert h.hexdigest()=='283f2643dceff286a065fb497963efa60340a00c'
data=dict(repository='GrapseeAgency/the-mystrious-chat-app',
    main_commit='f3a32da8d23fbfb709ea8f8320df9ddbe3ada219',
    source_directory=path,manifest_sha256=sha(manifest),checked_files=len(signed),
    file=f,sha256=signed[f],blob=h.hexdigest(),bytes=p.stat().st_size,controls={})
sightlines=json.loads((prior/'checks/sightlines-photos.json').read_text())
before={}
for cam,t in [('AG',2486),('AL',2486),('AN',2687),('AN',2705),('AN',2720),('AN',2772),('AK',2720),('AF',2726)]:
    name='proof/Study-%s-%04d.png'%(cam,t);old=prior/name
    new=base/'proof'/('Earlier-%s-%04d.png'%(cam,t));shutil.copyfile(old,new)
    assert sha(new)==signed[name]
    before[new.stem]=sightlines[old.stem]
    data['controls'][new.name]=dict(original=name,sha256=sha(new),frame=t,camera=cam)
(base/'checks/sightlines-prior.json').write_text(json.dumps(before,indent=2,ensure_ascii=False))
(base/'checks/provenance.json').write_text(json.dumps(data,indent=2,ensure_ascii=False))
print('Verified',len(signed),'files and',len(before),'control images')

