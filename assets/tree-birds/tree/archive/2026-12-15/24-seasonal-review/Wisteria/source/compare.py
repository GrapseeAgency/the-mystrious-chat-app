"""Independent verification of unchanged authored lineage and the linked view."""
from pathlib import Path
import sys,json,hashlib,re,numpy as np
from PIL import Image
P=Path('.')
A=Path(sys.argv[1])
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(d,k):return json.loads((d/k).read_text())
master=sha(P/'Wisteria-Hibiki.blend')
prev=sha(A/'Wisteria-Clasp.blend')
assert prev=='c31d468afcd42dbfe55fc70ba56ba14fbe9a19e8fab102890eb8c56e60a2299a'
x,y=read(A,'clasp-identity.json'),read(P,'hibiki-identity.json')
assert [x['master_sha256'],y['master_sha256']]==[prev,master]
for k in ('counts','hashes'):assert x[k]==y[k],k
a,b=read(A,'verified.json'),read(P,'verified.json')
assert [a['sha256'],b['sha256']]==[prev,master]
for k in ('frames','phone_cameras','active_mesh_objects','v10_objects','arm_births','plant_objects','native_frame_range'):
 assert a[k]==b[k],k
assert len(b['frames'])==155
for f in ('primary-growth.csv',):assert sha(A/f)==sha(P/f)
c=read(P,'calendar-readback.json')
assert c['master_sha256']==master and c['original_editable_scene_frames']==[1,1092] and c['review_frame_range']==[1,1815]
def array(tag):
 q=P/(tag+'.png')
 with Image.open(q)as im:
    assert im.format=='PNG' and im.info.get('File','')=='',(tag,im.info)
    return np.asarray(im.convert('RGB'),dtype=np.int16),im.size,im.info,sha(q)
proofs={}
for before,after in [('source-0886','calendar-1248'),('calendar-1090','calendar-1091'),('calendar-1451','calendar-1452')]:
 s,n,j,z=array(before);t,m,k,p=array(after)
 for name,info in [(before,j),(after,k)]:
    assert int(info['Frame'])==int(name[-4:])
    assert info['Scene'].startswith('Hibiki |'if name.startswith('calendar')else 'Hibiki ')
 assert n==m==(384,683)
 diff=np.abs(s-t)
 proofs[after]=dict(prior=before,old_sha256=z,new_sha256=p,mean_rgb_8bit_difference=float(diff.mean()),pixels_differing_at_least_20=int((diff.max(2)>=20).sum()))
 if before.startswith('source'):
    assert diff.mean()<.4,proofs[after]
 else:
    assert diff.mean()<7.5,proofs[after]
specs=re.findall(r'([0-9]+):([0-9]+):([0-9]+):([0-9]+):([A-Za-z0-9-]+)',(P/'source/proofs.sh').read_text())
plates={}
for cam,fr,samples,_,label in specs:
 x,n,j,z=array(label)
 assert j['Scene'].startswith('Hibiki ')and int(j['Frame'])==int(fr) and j['Camera'].startswith(cam+' ')
 assert int(j['cycles.ViewLayer.samples'])==int(samples)
 assert x.std()>6
 plates[label]={'frame':int(fr),'camera':int(cam),'size':list(n),'samples':int(samples),'sha256':z}
pairs={}
for old in ('Hardening','Flowers','Blade','Margin','Cast'):
 s,n,j,z=array('Clasp-'+old);t,m,k,p=array('Hibiki-'+old)
 assert n==m
 for label in ('Frame','Camera','cycles.ViewLayer.samples'):
    assert j.get(label)==k.get(label),(old,label,j.get(label),k.get(label))
 diff=np.abs(s-t)
 pairs[old]={'mean_native_rgb_8bit_difference':float(diff.mean()),'pixels_differing_at_least_8':int((diff.max(2)>=8).sum()),'size':list(n),
 'before_sha256':z,'after_sha256':p}
assert pairs['Blade']['pixels_differing_at_least_8']>500
result=dict(master_sha256=master,parent_sha256=prev,same_lineage_domains=y['hashes'],growth_csv_sha256=sha(P/'primary-growth.csv'),
    same_authored_frame_measurements=len(b['frames']),review_frames=c['review_frame_range'],review_strips=c['scene_strips'],
    colour_control_pairs=pairs,linked_projection_candidates=proofs,native_stills=plates,
    scope='Geometry/control lineage and layout vs prior. Two short editorial joins and one direct/source frame pair, measured after native rendering. Lighting variance can contribute to still differences. Repeating the scene is not new annual growth.')
(P/'hibiki-verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(proofs,pairs)
