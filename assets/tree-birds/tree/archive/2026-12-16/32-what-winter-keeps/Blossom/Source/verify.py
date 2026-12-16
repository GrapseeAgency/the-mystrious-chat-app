"""Offline verification of portable native models, traced litter, and proofs."""
from pathlib import Path
import json,hashlib,struct,sys,subprocess as S
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent.parent;R=P/'Proof';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();J=lambda p:json.loads(p.read_text())
source={};membership=[]
for k in ('Studio','Profile'):
 d=J(R/(k+'-Source.json'));a=J(R/('Audit-'+k+'.json'));v=J(R/(k+'-Leaf-Seats.json'));model=P/d['output']
 current=H(model);prior=d['source_sha256']
 assert d['output_sha256']==current==a['input'][model.name] and prior==a['input'][d['previous']]==v['source_sha256']
 assert len(a['poses'])==39 and v['frame']==1549 and len(v['records'])==5850
 assert a['checks']['actual_prior_instances_handed_off']==5850 and a['checks']['exact_protected_tree_wind_and_growth']
 assert model.stat().st_size<100*1024*1024
 assert a['checks']['max_actual_matrix_component_difference']<.00002 and a['checks']['max_ground_drift_m']<.000011
 membership.append({(z['bank'],z['id'],z['template'])for z in v['records']})
 source[k]=(current,prior)
assert len(membership[0])==5850 and membership[0]==membership[1]
for mode,n,sha in [('whole',18,source['Studio'][0]),('phone',14,source['Profile'][0]),
                   ('floor',12,source['Studio'][0]),('detail',7,source['Studio'][0]),
                   ('old-wall',7,source['Studio'][1]),('old-phone',7,source['Profile'][1]),
                   ('old-floor',5,source['Studio'][1]),('old-detail',3,source['Studio'][1])]:
 g=R/mode;m=J(g/(mode+'.json'));assert m['source_sha256']==sha and len(m['frames'])==n==len(list(g.glob('*.png')))
 for i,row in enumerate(m['frames']):
  q=g/row['file'];p=q.read_bytes();assert H(q)==row['sha256'] and row['index']==i
  assert p.startswith(b'\x89PNG\r\n\x1a\n') and struct.unpack('>II',p[16:24])==(row['width'],row['height']) and b'tEXtFile\0'not in p
for mode in ('optics','encode'):S.run([sys.executable,str(P/'Source'/(mode+'.py')),str(R),'--verify'],check=True)
for n in ('One-life-two-springs','After-the-fall','At-the-grass-line','Through-the-phone'):
 assert (R/(n+'.jpg')).read_bytes().startswith(b'\xff\xd8\xff')
print('PASS exact prior editable, same leaf identities across studio and phone, and native all-season proof')
