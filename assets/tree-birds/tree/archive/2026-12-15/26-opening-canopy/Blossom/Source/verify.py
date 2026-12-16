"""Offline Opening Canopy release verification; no credentials, Blender or network."""
from pathlib import Path
import hashlib,json,subprocess as sub,sys,struct
R=Path(__file__).resolve().parent.parent
P=R/'Proof'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
get=lambda p:json.loads(p.read_text())
studio=R/'Yoshino-Opening-Canopy.blend'
portrait=R/'Yoshino-Opening-Canopy-Profile.blend'
def check_model(kind,model):
    s=get(P/f'{kind}-Source.json');a=get(P/f'Audit-{kind}.json')
    assert a['source'][model.name]==sha(model)==s['output_sha256']
    assert s['parent']=='9375e793e63374d1f21918620391f65692b41cc9'
    assert a['source'][s['source']]==s['source_sha256']
    assert len(s['templates'])==22 and len(s['schedule'])==14
    assert 0<model.stat().st_size<=100*1024*1024
    for r in a['samples']:
        assert len(r['templates'])==22
        assert all(t['max_petiole_motion']==0 for t in r['templates'])
        assert all(t['relative_width']>0 and t['max_normalized_vertex_motion']>=0 for t in r['templates'])
    return s,a
s,x=check_model('Studio',studio);p,y=check_model('Profile',portrait)
assert s['schedule']==p['schedule']
assert [v['name']for v in s['templates']]==[v['name']for v in p['templates']]
modes=[('Before','pair',s['source_sha256']),('Studio','still',sha(studio)),
       ('Portrait','portrait',sha(portrait)),('Portrait-Before','profile-pair',p['source_sha256'])]
paired={}
for folder,mode,h in modes:
    F=P/folder
    r=get(F/(mode+'.json'));assert r['source_sha256']==h
    items={}
    for v in r['frames']:
        f=F/v['file'];data=f.read_bytes()
        assert sha(f)==v['sha256'] and data.startswith(b'\x89PNG\r\n\x1a\n')
        assert struct.unpack('>II',data[16:24])==(v['width'],v['height'])
        assert b'tEXtFile\x00' not in data
        items[(v['view'],v['frame'])]=v
    assert len(items)==len(r['frames'])==len(list(F.glob('*.png')))
    paired[folder]=items
for old,new in [('Before','Studio'),('Portrait-Before','Portrait')]:
    for k,v in paired[old].items():
        f=paired[new][k]
        assert all(f[j]==v[j]for j in ['camera','optics','width','height','samples']),k
assert len(paired['Before'])==12 and len(paired['Portrait-Before'])==3
for f in ['The-new-blade.jpg','The-crown-fills.jpg','An-older-spring.jpg','Portrait.jpg','Phone-comparison.jpg']:
    assert (P/f).read_bytes().startswith(b'\xff\xd8\xff')
sub.run([sys.executable,str(R/'Source'/'optics.py'),str(P),'--verify'],check=True)
sub.run([sys.executable,str(R/'Source'/'encode.py'),str(P),'--verify'],check=True)
print('PASS exact model hashes, focused petiole invariance, registered stills and portable release')
