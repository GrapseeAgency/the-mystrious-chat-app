"""Check integrity of the published First Green package and extract paired controls."""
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
assert sha(manifest)=='1b66906eb196d28c95f14f77d8d1869369fc6095a2739bf93368efea573c1cf6'
signed={}
for line in manifest.read_text().splitlines():
    value,name=line.split('  ',1)
    p=(prior/name).resolve()
    assert p.is_relative_to(prior) and p.is_file() and sha(p)==value and name not in signed,name
    signed[name]=value
assert len(signed)==136
path='assets/tree-birds/tree/archive/2026-12-14/16-restored-proof/Maple'
f='Maple-First-Green.blend'
assert signed[f]=='6c2b50dff3ea0b6ea130e0942e434aa3840f21e2fc12de4acb335b43b7dfad0c'
p=prior/f
h=hashlib.sha1(('blob %d\x00'%p.stat().st_size).encode())
with p.open('rb') as fp:
    while q:=fp.read(1048576):h.update(q)
assert h.hexdigest()=='33bbb9e445e93cf28031abbe69748085687e9531'
data=dict(repository='GrapseeAgency/the-mystrious-chat-app',
    main_commit='c4071cea0ba63260de63aff84a58130097e63391',
    source_directory=path,manifest_sha256=sha(manifest),checked_files=len(signed),
    file=f,sha256=signed[f],blob=h.hexdigest(),bytes=p.stat().st_size,controls={})
sightlines=json.loads((prior/'checks/sightlines-photos.json').read_text())
before={}
for cam,t in [('AG',2486),('AI',2546),('AH',2561),('AH',2596),('AD',2671),('AE',2720)]:
    name='proof/Study-%s-%04d.png'%(cam,t);old=prior/name
    new=base/'proof'/('Earlier-%s-%04d.png'%(cam,t));shutil.copyfile(old,new)
    assert sha(new)==signed[name]
    before[new.stem]=sightlines[old.stem]
    data['controls'][new.name]=dict(original=name,sha256=sha(new),frame=t,camera=cam)
(base/'checks/sightlines-prior.json').write_text(json.dumps(before,indent=2,ensure_ascii=False))
(base/'checks/provenance.json').write_text(json.dumps(data,indent=2,ensure_ascii=False))
print('Verified',len(signed),'files and',len(before),'control images')
