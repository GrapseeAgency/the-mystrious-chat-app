"""Offline integrity verifier for the sealed The Quiet Fall archive."""
from pathlib import Path
import json,subprocess as sp,sys,hashlib,struct
sys.dont_write_bytecode=True
r=Path(__file__).resolve().parent.parent;P=r/'Proof'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
hashes={}
for k in ('Studio','Profile'):
    v=read(P/f'{k}-Source.json');audit=read(P/f'Audit-{k}.json');file=r/v['output']
    assert H(file)==v['output_sha256']==audit['input'][file.name]
    assert audit['input'][v['source']]==v['source_sha256'] and len(audit['poses'])>=30
    assert file.stat().st_size<100*1024*1024
    assert audit['stats']['unchanged_release_membership']
    assert all(row['unchanged_socket_max_m']<1e-6 and row['unchanged_late_endpoint_max_m']<1e-6
               for p in audit['poses'] for row in p['banks'].values())
    hashes[k]=(v['source_sha256'],v['output_sha256'])
for folder,mode,n,h in [('Before','before',9,hashes['Studio'][0]),('Phone-Before','phone-before',4,hashes['Profile'][0]),
                         ('Studio','still',27,hashes['Studio'][1]),('Portrait','portrait',14,hashes['Profile'][1])]:
    F=P/folder;q=read(F/(mode+'.json'));assert q['source_sha256']==h
    assert len(q['frames'])==len(list(F.glob('*.png')))==n,(folder,len(q['frames']))
    for i,a in enumerate(q['frames']):
        f=F/a['file'];p=f.read_bytes();assert a['index']==i and p.startswith(b'\x89PNG\r\n\x1a\n')
        assert struct.unpack('>II',p[16:24])==(a['width'],a['height'])
        assert hashlib.sha256(p).hexdigest()==a['sha256'] and b'tEXtFile\x00'not in p
sp.run([sys.executable,str(r/'Source'/'optics.py'),str(P),'--verify'],check=True)
sp.run([sys.executable,str(r/'Source'/'encode.py'),str(P),'--verify'],check=True)
sp.run([sys.executable,str(r/'Source'/'weather_optics.py'),str(P),'--verify'],check=True)
for f in ['An-autumn-window.jpg','In-the-phone-crop.jpg','Under-the-crown.jpg','The-same-Yoshino.jpg']:
    assert (P/f).read_bytes().startswith(b'\xff\xd8\xff')
print('PASS native models, original leaf-seat timing, footage, matched cameras and archive proofs')
