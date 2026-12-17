"""Bind the previous Musubi collars to their original named woody seats."""
import bpy,json,hashlib,numpy as np
from pathlib import Path
D=bpy.data;s=bpy.context.scene
assert s.name.startswith('Nokori R2 •')
plan=json.loads(Path(__file__).with_name('parent-collars.json').read_text())['chosen']
present={o.name for o in s.objects if 'Musubi · wood seat'in o}
assert set(plan)==present
z=hashlib.sha256()
for n,a in sorted(plan.items()):
    o=D.objects[n]
    assert o['Musubi · wood seat']==a['host'] and o['Musubi · native shoulder']==a['site']
    assert len(o.modifiers)==1 and o.modifiers[0].node_group.name.startswith('Musubi · a living collar')
    g=np.empty(195,dtype='f');o.data.attributes['Musubi · living ring displacement'].data.foreach_get('vector',g)
    e=np.zeros((65,3),dtype='f');e[:15]=a['arr']
    assert np.array_equal(g.reshape(-1,3),e)
    z.update(n.encode('utf-8'));z.update(g.tobytes())
with open(D.filepath,'rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
q=dict(master_sha256=sha,retained_raceme_collars=len(plan),record_hash=z.hexdigest(),scope='Original 138 Musubi stalk roots, local offset vectors, modifier group and named wood seats preserved.')
Path('retained-collars.json').write_text(json.dumps(q,indent=2)+'\n')
print(q,flush=True)
