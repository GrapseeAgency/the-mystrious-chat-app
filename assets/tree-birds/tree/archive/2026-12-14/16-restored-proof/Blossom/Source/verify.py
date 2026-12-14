"""Validate the Winter Wood evidence package without running Blender."""
from pathlib import Path
import hashlib,subprocess,sys,json,struct,tempfile
base=Path(__file__).resolve().parent.parent;proof=base/'Proof'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda name:json.loads((proof/name).read_text())
r=read('Readback.json');p=read('Portrait-readback.json')
assert r['main']=='1478f3051fab09f2ac8391cddd7599f10ede77ed'
assert r['timeline']==[1,1702,24]
assert r['sha256']==sha(base/r['native']) and r['parent_sha256']=='27a61105d71e2bead3035d611fe31ab5720b758c534f477b4db22efd50048d2d'
assert p['sha256']['Yoshino-A-Flower-Opens-Profile.blend']=='687f76ac6a309bea655eb609d2b7d2d90c2f45a12ec108efaa4b784e078a6f79'
assert sorted(x.name for x in base.glob('*.blend'))==['Yoshino-Winter-Wood-Profile.blend','Yoshino-Winter-Wood.blend']
for x in base.glob('*.blend'):assert p['sha256'][x.name]==sha(x)
assert p['retained_geometry']['positions']==8511468 and p['retained_geometry']['objects']==1557
assert p['shared_geometry']['autumn_reference_slots']==50840 and p['working_flowers']['heads']==62
assert p['unchanged_layout']['external_libraries']==0
assert len(r['bud_forms'])==8 and sum(x['embedded_checks'] for x in r['bud_forms'])==480
assert all(a['vertices']==6036 and a['faces']==5994 for a in r['bud_forms'])
assert r['skin']==dict(rings=4727,leaf_positions=3973,first_year_leaf_positions=1957,two_year_seats=564,shape_controls=75)
assert [x['sites']for x in r['mapping']]==[282,754]
assert len(r['sections'])==6 and max(x['largest_pith_change_mm']for x in r['sections'])<.1
winter=next(x for x in r['sections']if x['frame']==1567);assert winter['old_neck_mm']<.14 and winter['new_neck_mm']>.76
t={x['frame']:x for x in r['timeline_samples']};assert len(t)==23
assert t[1327]['buds']==[282,0] and t[1567]['buds']==[0,754] and t[1627]['buds']==[0,754]
assert t[1702]['buds']==[0,0] and max(x['nearest_bud_socket_mm']for x in t.values())<.1
assert 185<t[1567]['first_mm']<213 and t[1567]['next_mm']<.01 and t[1702]['next_mm']>164
assert t[1382]['flowers']==71867 and t[1623]['flowers']==72404 and t[1403]['petals']>0
assert t[1456]['leaves']==46450 and t[1567]['leaves']==0 and t[1702]['leaves']>46450
assert p['winter_controls']['advancing_tip_positions']==1620
assert t[1567]['growing_tips']==0 and t[1654]['growing_tips']==282
assert max(x['tip_origin_error_mm']for x in t.values())<.025
print('Verified saved measurements, source projects and controls.')
if '--geometry' in sys.argv:sys.exit(0)
shots={
 'terminal':[1567,1607,1623,1627,1629,1632,1634,1636,1640,1654],
 'scar':[1522,1542,1567,1627],'axil':[1567,1627],'seam':[1645,1702],
 'tip':[1327,1391,1403,1456,1522,1567,1623,1702],
 'wall':[22,442,1072,1382,1522,1702],'profile':[489,1382,1702]}
compare={'terminal':[1567,1627],'scar':[1567],'axil':[1627]}
def check(f,size):
 content=f.read_bytes();assert content[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>II',content[16:24])==size
for k,v in shots.items():
 folder='Portrait'if k=='profile' else 'Studio';size=dict(profile=(390,844),wall=(500,600),tip=(540,405)).get(k,(720,540))
 for n in v:check(proof/f'{folder}/{k}-{n:04d}.png',size)
for k,v in compare.items():
 a=read('Before/'+k+'-lens.json')
 assert a['sha256'][r['native']]==r['sha256'] and a['sha256'][r['parent']]==r['parent_sha256']
 assert [row['frame'] for row in a['measurements']]==v and max(row['matrix_max_abs_delta']for row in a['measurements'])<.000001
 for frame in v:
  before=proof/f'Before/{k}-{frame:04d}.png';check(before,(720,540));assert sha(before)!=sha(proof/'Studio'/before.name)
assert len(list(proof.rglob('*.png')))==6+sum(map(len,shots.values()))+sum(map(len,compare.values()))
for k in ('terminal-1628','terminal-1636','scar-1567'):
 a,b=[proof/('Optics-'+kind)/(k+'.png')for kind in ('Draft','Refined')]
 check(a,(352,264));check(b,(352,264));assert sha(a)!=sha(b)
for n in ['Tip-Study','Winter-Wood','Difference','Leaf-Scar','Wood-Year','One-Tree','One-Branch','Portrait']:
 b=(proof/(n+'.jpg')).read_bytes();assert b[:2]==b'\xff\xd8' and b[-2:]==b'\xff\xd9'
m=read('Motion-readback.json');assert m['source_frame_count']==78
assert [a['frame']for a in m['projection']]==m['native_frames']
assert min(a['lens_mm']for a in m['projection'])<64 and m['projection'][-1]['lens_mm']==110
for a in m['projection']:
 for part in ('last_summer','new_tip'):
  assert all(.0<v<1.0 for v in a[part]),(a,part)
assert list(m['source_png_sha256'])==[f'terminal-{f:04d}.png'for f in m['native_frames']]
assert len(set(m['source_png_sha256'].values()))==len(set(m['decoded_yuv420p_md5']))==78
assert all(len(bytes.fromhex(v))==32 for v in m['source_png_sha256'].values())
with tempfile.TemporaryDirectory()as td:
 path=Path(td)/'recheck.json'
 subprocess.run([sys.executable,str(base/'Source'/'decode.py'),str(proof/'Yoshino-Winter-Wood.mp4'),str(path)],check=True)
 a=json.loads(path.read_text())
 assert all(a[k]==m[k]for k in a)
print('Verified native stills, comparisons and motion.')

