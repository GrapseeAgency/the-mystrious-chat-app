"""Probe the drawing geometry on all the stored leaf morphs, not just one large leaf."""
import bpy,numpy as np,hashlib,json
from pathlib import Path
D=bpy.data;s=bpy.context.scene
plant=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
leaves=[o for o in plant.all_objects if 'Leaflets' in o]
meshes={o.data:o for o in leaves}
assert len(leaves)==815 and len(meshes)==717
def coords(seq):
 a=np.empty(len(seq)*3,dtype='f');seq.foreach_get('co',a);return a.reshape(-1,3)
stats=[];errors=[];magnitudes=[];offsets=[];gaps=[]
for m,o in meshes.items():
 n=o['Leaflets'];assert n in (15,17,19)
 assert 'Mizue · blade' in m.attributes
 for k in m.shape_keys.key_blocks:
  a=coords(k.data);base=a[:-n*61].reshape(-1,5,3).mean(1)
  b=a[-n*61:].reshape(n,61,3)
  r=b[:,40:].reshape(n,7,3,3).mean(2)
  tip=b[:,:40].reshape(n,8,5,3)[:,:,2]
  dist=np.linalg.norm((r[:,0]-base[np.arange(n)//2+3])*1.e3,axis=1)
  errors.extend(dist.tolist())
  more=np.linalg.norm((tip[:,1:7]-r[:,1:])*1.e3,axis=2)
  gaps.append(float(more.max()))
  if k==m.shape_keys.reference_key:
   magnitudes.extend(np.linalg.norm((r[:,0]-tip[:,0])*1.e3,axis=1).tolist())
   v=r[:,1]-r[:,0];p=tip[:,0]-r[:,0]
   u=(v*p).sum(axis=1)/np.maximum((v*v).sum(axis=1),1e-16)
   offsets.extend((np.linalg.norm(p-v*u[:,None],axis=1)*1.e3).tolist())
   assert min(u)>0 and max(u)<1.01,(o.name,u)
assert max(errors)<.01,max(errors)
assert max(gaps)<.01,max(gaps)
assert len(magnitudes)==12333 and min(magnitudes)>=3.14 and max(magnitudes)<5.86
assert max(offsets)<.002
res={'master':hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),'compound_leaf_objects':len(leaves),'unique_meshes':len(meshes),'unique_blades':len(magnitudes),'total_leaflets_across_all_leaf_objects':sum(o['Leaflets'] for o in leaves),'petiolule_control_length_before_instance_scale_mm':[min(magnitudes),float(np.median(magnitudes)),max(magnitudes)],'stalk_socket_checks_all_keys':len(errors),'largest_stalk_socket_gap_mm':max(errors),'largest_off_centre_gap_on_rachis_segment_basis_mm':max(offsets),'largest_blade_vein_centre_gap_mm':max(gaps),'scope':'Local millimetres at stored mesh scale, not final plant size. Every stored shape including air and landing, before render-only subdivision. The normal open basis is additionally checked for pinna length and whether the blade actually starts along the exposed petiolule.'}
print('Blade tests',res,flush=True)
Path('blade-checks.json').write_text(json.dumps(res,indent=2))

