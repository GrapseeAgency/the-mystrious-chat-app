"""Offline verification of the editable models and direct proof sets."""
from pathlib import Path
import sys,json,hashlib,subprocess as S,struct
sys.dont_write_bytecode=True
r=Path(__file__).resolve().parent.parent;P=r/'Proof';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();J=lambda p:json.loads(p.read_text())
model={}
for k in ('Studio','Profile'):
 q=J(P/(k+'-Source.json'));a=J(P/('Audit-'+k+'.json'));p=r/q['output'];v=H(p)
 assert q['output_sha256']==v==a['input'][p.name] and q['original_sha256']==a['input'][q['original_model']]
 assert a['controls']['lattice_dependents']==dict(Studio=1570,Profile=1566)[k] and len(a['rows'])==40 and len(q['native_modes'])==7
 k0=a['checks'];assert not k0['lost_original_contacts'] and k0['root_change_mm']<.2 and k0['ground_change_mm']<.005
 assert p.stat().st_size<100*1024*1024, p.name
 model[k]=(v,q['original_sha256'])
for group,z,sha in [('whole',38,model['Studio'][0]),('phone',16,model['Profile'][0]),('detail',21,model['Studio'][0]),
                    ('before',8,model['Studio'][1]),('phone-before',3,model['Profile'][1])]:
 F=P/group;x=J(F/(group+'.json'));assert x['source_sha256']==sha and len(x['frames'])==z==len(list(F.glob('*.png')))
 for i,q in enumerate(x['frames']):
  p=F/q['file'];b=p.read_bytes();assert b.startswith(b'\x89PNG\r\n\x1a\n')and q['index']==i and H(p)==q['sha256']
  assert struct.unpack('>II',b[16:24])==(q['width'],q['height']) and b'tEXtFile\x00' not in b
for op in ('optics','encode'):
 S.run([sys.executable,str(r/'Source'/(op+'.py')),str(P),'--verify'],check=True)
print('PASS both editable models, root and season continuity, and all native proof assets')
