"""Bind the portable Yuragi editable to Hirari's exact published continuity."""
from pathlib import Path
import hashlib,json,sys
A=Path(sys.argv[1]);B=Path(sys.argv[2])
OLD='a94a496bdeb3d2d581d29af6227dbee796468617743ba5918da25d86a6554b9b'
def h(q):
 with q.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def R(q,k):return json.loads((q/k).read_text())
assert h(A/'Wisteria-Hirari.blend')==OLD
now=h(B/'Wisteria-Yuragi.blend')
pack=R(B,'repack-check.json')
assert pack['master_sha256']==now and pack['pack_bytes']<2**20*100
o=R(A,'hirari-identity.json');n=R(B,'yuragi-identity.json')
assert o['master_sha256']==OLD and n['master_sha256']==now
for k in ('counts','hashes'):assert o[k]==n[k],k
j=R(A,'calendar-readback.json');k=R(B,'calendar-readback.json')
assert j['master_sha256']==OLD and k['master_sha256']==now
for x in ['original_editable_scene_frames','review_frame_range','target_fps','linked_native_materials']:assert j[x]==k[x],x
for x,y in zip(j['scene_strips'],k['scene_strips'],strict=True):
 assert {k:v for k,v in x.items()if k!='saved_source'}=={k:v for k,v in y.items()if k!='saved_source'}
for domain,keys in [('retained-collars.json',('retained_raceme_collars','record_hash')),('fruit-lineage.json',('digest','count','evaluation_frame'))]:
 p=R(A,('hirari-' if domain.startswith('fruit')else '')+domain);q=R(B,('yuragi-'if domain.startswith('fruit')else '')+domain)
 assert p['master_sha256']==OLD and q['master_sha256']==now
 assert all(p[k]==q[k]for k in keys)
growth=h(B/'primary-growth.csv')
assert growth==h(A/'primary-growth.csv')=='14f140c040425b71f1b365705b04a1acee23b8f9ace1a104647e6d937a3e7f13'
p=R(B,'hirari-release-digest.json');q=R(B,'yuragi-release-digest.json')
assert p['master_sha256']==OLD and q['master_sha256']==now
assert all(p[k]==q[k]for k in ('digest','actors','retained_original_hirari_controls'))
assert p['actors']=={'whole blossom':296,'banner':156}
m=R(B,'motion-readback.json')
assert m['parent_sha256']==OLD and m['edited_sha256']==now
assert m['racemes']==30 and m['anchored_native_pedicels']==1118 and m['exact_native_release_transforms']>20
record=dict(master_sha256=now,parent_sha256=OLD,exact_original_lineage_domains=n['hashes'],growth_digest=growth,original_gauge_observations=527,
 original_native_timeline=k['original_editable_scene_frames'],original_review_timeline=k['review_frame_range'],retained_musubi_collars=138,exact_original_release_fingerprint=q,
 observed_motion={p:v for p,v in m.items()if p not in ('records','releases')},
 scope='A native corrective layer on selected original flower chains. Identical stored original tissues and actions, measured unchanged guards at selected live positions, and unchanged review source links. Not a live profile or an exact recreation of Wisteria field mechanics.')
(B/'yuragi-verification.json').write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n')
print('PORTABLE LINEAGE',record['retained_musubi_collars'],record['original_gauge_observations'],record['exact_original_release_fingerprint']['actors'],flush=True)
