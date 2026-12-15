"""Verify immutable editable data, proof images and films without rendering."""
import hashlib,json,struct,subprocess,sys,statistics
from pathlib import Path
p=Path(__file__).resolve().parent.parent
P=p/'Proof';S=p/'Source'
get=lambda k:json.loads((P/k).read_text())
sha=lambda k:hashlib.sha256(k.read_bytes()).hexdigest()
old=['060c434bdef60e8256958695790fba829eb94ef2af6c24fcc01b2e2a9b8b54a5','1321fe991f9d44ded4760fb358ddb98baee1cf27c8a269d99e9e10dcc58446bb']
names=['Yoshino-Rootflare.blend','Yoshino-Rootflare-Profile.blend']
N=[sha(p/k)for k in names]
w=[get(k)for k in ('studio-Source.json','Profile-Source.json')]
for k in ('base','target','shoulders','attached_to_main','touched_stem_vertices','original_creases_softened','juvenile_preservation_frames','activation_window','early_tip_transition','early_root_soil_plane_m'):
 assert w[0][k]==w[1][k],k
assert len(w[0]['shoulders'])==6 and w[0]['attached_to_main']==264 and w[0]['original_creases_softened']==22
assert [v['source_sha256']for v in w]==old and [v['output']for v in w]==names
assert w[0]['base']=='a07ab638ae0033548570f8ad7b4151ed712b773f'
a,b=[get(k)for k in ('Contacts.json','Contacts-Profile.json')]
solid=[get(k)for k in ('Solid.json','Solid-Profile.json')]
E=lambda f,key,a:next(r for r in a['frames']if r['frame']==f)[key]
for n,c in enumerate([a,b]):
 assert c['hashes'][names[n]]==N[n] and old[n] in c['hashes'].values()
 assert c['frames'][0]['max_trunk_delta_mm']<.001
 assert solid[n]['sha256']==N[n] and solid[n]['model']==names[n]
 previous={ (r['frame'],root)for r in c['frames']for root in r['new_losses']}
 enclosed={(r['frame'],r['shoulder'])for r in solid[n]['tests'] if r['fully_inside']==r['vertices'] and sum(r['votes'])>=2*r['vertices'] and r['min_solid_depth_mm']>0.}
 assert previous==enclosed=={(173,'Collar tongue 04')}
 assert len(c['frames'])==27 and c['frames'][0]['frame']==1 and c['frames'][-1]['frame']==1702
 for r in c['frames']:
  assert r['before']['unchanged_positions']==r['after']['unchanged_positions']
  assert r['before']['trunk_vertices']==r['after']['trunk_vertices']
  assert all(k=='Bole | living branch collars' for k,s in r['followed_wood_fields'])
  assert all(r['before']['field_controls'][k]==r['after']['field_controls'][k]for k in c['studied_organs']if k!='Bole | living branch collars')
  if r['frame']<=204:
   assert r['max_trunk_delta_mm']<.001
  if r['frame']<=127:
   assert r['prior_contacts']==r['new_contacts'] and r['largest_tip_shift_mm']<.01
  if r['frame']>=234:
   assert len(r['prior_contacts'])==len(r['new_contacts'])==6 and not r['new_losses'],r['frame']
  assert r['above_1p25m_max_mm']<.45
  assert r['max_horizontal_tip_shift_mm']<.01
  if r['frame']>=862:assert r['largest_tip_shift_mm']<.75
  if r['frame']>=234:
   assert max(s['tip_m'][2] for s in r['after']['native_contacts'])<=.0005,r['frame']
 pre=statistics.median(E(1567,'before',c)['lower_neck_increase_mm'])
 after=statistics.median(E(1567,'after',c)['lower_neck_increase_mm'])
 assert pre>6 and after<pre*.60
 print('PASS',names[n],len(c['frames']),'native comparisons, old/new winter necking',pre,after)
assert b['summary']['layout'][1:]==[780,1688,50]
matrix={};images=set()
for i,kind in enumerate(('studio','portrait','before')):
 folder=kind.title();d=get(folder+'/'+kind+'.json')
 assert d['input']['sha256']==[N[0],N[1],old[0]][i]
 assert len(d['frames'])==[33,10,9][i]
 for r in d['frames']:
  img=P/folder/r['file'];f=img.read_bytes();assert hashlib.sha256(f).hexdigest()==r['sha256']
  assert list(struct.unpack('>II',f[16:24]))==r['size']
  k=r['view'],r['frame']
  if kind=='studio':matrix[k]=r
  if kind=='before':
   peer=matrix[k]
   for v in ('matrix','size','station','frame','optics','samples'):assert r[v]==peer[v],(k,v)
   if r['view']!='junction' and r['frame']>337:assert r['sha256']!=peer['sha256'],k
  images.add(img)
assert len(images)==52 and images==set(P.rglob('*.png'))
for k in ('The-same-graft','In-the-round','Portrait','One-crown','Flower-and-leaf'):
 assert (P/(k+'.jpg')).stat().st_size>30000
subprocess.run([sys.executable,str(S/'encode.py'),str(P),'--verify'],check=True)
print('PASS exact root and layout lineage,',len(images),'native stills, two native films')
