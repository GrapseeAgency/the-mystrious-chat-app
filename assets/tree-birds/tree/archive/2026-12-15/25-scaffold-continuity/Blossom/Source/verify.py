"""Check the delivered scene lineage, intact seasonal controls and decoded native proof."""
from pathlib import Path
import hashlib,json,struct,subprocess,sys
p=Path(__file__).resolve().parent.parent
out=p/'Proof';S=p/'Source'
get=lambda k:json.loads((out/k).read_text())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
names=['Yoshino-Living-Forks.blend','Yoshino-Living-Forks-Profile.blend']
old=['29b6d8b7a804c20baf5c41376d668a670bff006f6057a3f961d1a7adb25e58bc','9a3e87983787035992f9b821cdaf3acc2c53c8654d716ad732831fb324091f5a']
summ=[sha(p/k)for k in names]
sources=[get(k)for k in ('Studio-Source.json','Profile-Source.json')]
audit=[get(k)for k in ('Audit.json','Audit-Profile.json')]
branches=[f'B{i:02d}'for i in range(1,9)]
for k in ('members','guide_helpers','skipped','scope','base','host_modifier','shared_cork'):
 assert sources[0][k]==sources[1][k],k
assert sources[0]['base']=='7c5eff79817848ebec3f6b01451dea31e7901f28'
assert [q['id']for q in sources[0]['members']]==branches
assert len(sources[0]['guide_helpers'])==8
assert not sources[0]['skipped']
for i,r in enumerate(audit):
 assert r['inputs'][names[i]]==summ[i] and r['inputs'][sources[i]['source']]==old[i]==sources[i]['sha256']
 assert r['controls']['timeline']==[1,1702,24]
 assert r['branches']==branches and len(r['rows'])==25
 assert not r['lost_original_contact'] and not r['mature_without_contact']
 seen=[]
 for row in r['rows']:
  assert len(row['sites'])==8
  assert all(v['after_connected']for v in row['sites']if v['before_connected'])
  if row['frame']>=1072:assert all(v['contacts_after']>0 for v in row['sites'])
  for n,d in row['followed_collars']:assert n in ('TRUNK','Bole | living branch collars') and 0<=d<62.
  seen.append(sum(x['affected']for x in row['sites']))
 assert max(seen)>0
 assert r['rows'][-1]['frame']==1702
 print('PASS',names[i],len(r['rows']),'poses and',sum(v['before_connected']for q in r['rows']for v in q['sites']),'retained old contacts')
assert audit[1]['controls']['camera'][1:]==[780,1688,50]
assert audit[0]['rows']==audit[1]['rows']
term=get('Endpoints.json')
assert term['source'][names[0]]==summ[0] and old[0] in term['source'].values()
assert len(term['observations'])==128
assert all(x['terminal_surface_positions']>30 and x['max_distance_mm']==0. for x in term['observations'])
images=set();matrix={}
for j,mode in enumerate(('studio','before','portrait')):
 f=mode.title()
 r=get(f+'/'+mode+'.json')
 assert r['input']['sha256']==[summ[0],old[0],summ[1]][j]
 assert len(r['frames'])==[37,8,10][j]
 for row in r['frames']:
  a=out/f/row['file'];blob=a.read_bytes()
  assert hashlib.sha256(blob).hexdigest()==row['sha256']
  assert struct.unpack('>II',blob[16:24])==tuple(row['dimensions'])
  k=(row['frame'],row['view'])
  if mode=='studio':matrix[k]=row
  if mode=='before':
   new=matrix[k]
   assert all(row[s]==new[s] for s in ('frame','view','dimensions','samples','station','camera','lens')),k
   assert row['sha256']!=new['sha256'],k
  images.add(a)
assert len(images)==55 and images==set(out.rglob('*.png'))
for k in ('Branch-shoulder','Around-the-fork','One-crown','Portrait','Bloom-and-foliage'):
 assert (out/(k+'.jpg')).stat().st_size>25000
subprocess.run([sys.executable,str(S/'encode.py'),str(out),'--verify'],check=True)
print('PASS',len(images),'native PNGs, 8 matched close-ups and two verified native films')
