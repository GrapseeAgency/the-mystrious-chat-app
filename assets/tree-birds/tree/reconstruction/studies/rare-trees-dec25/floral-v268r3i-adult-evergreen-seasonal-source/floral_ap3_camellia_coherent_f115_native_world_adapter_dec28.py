"""Source only. Exact current f115 source geometry adapter on an already
independently authenticated root23 native master. No Blender launch here,
no older guard change, no destructive source modification. Prior root23
scene identity must be pinned by the coordinating native guard.
"""
import hashlib,json
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
PROOF=D/'floral-ap3-camellia-coherent-young-stage-f115-v4-dec28-proof.json'
PROOF_SHA='e9d221c05dc83c597a5686ed156c2494a2d4a90952374c5631b9a315dd391306'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def source():
 from floral_ap3_camellia_coherent_stage_final_assembly_dec28 import stage,phash,fhash
 assert sha(PROOF)==PROOF_SHA
 skin,O,W,F,old,new,affected,target,proof=stage(115)
 assert proof['pass_local'] and len(old)==len(new)==57 and not target
 assert phash(O)==proof['actual_old_wood_sha256'] and phash(W)==proof['actual_new_wood_sha256'] and fhash(F)==proof['actual_faces_sha256']
 assert all(r['pass_local']for r in proof['checks'])
 return O,W,F,old,new,proof
def read_world(o):
 return np.asarray([tuple(o.matrix_world@v.co)for v in o.data.vertices],dtype=np.float64)
def read_local(o):
 return np.asarray([tuple(v.co)for v in o.data.vertices],dtype=np.float64)
def faces(o):return [tuple(p.vertices)for p in o.data.polygons]
def err(A,B):
 assert A.shape==B.shape
 return float(np.linalg.norm(A-B,axis=1).max())
def attributes(o):
 # Preserve actual original per-point attributes, material slots, and
 # modifier stack. Mesh positions are the only modified domain.
 m=o.data
 return dict(materials=[(x.name if x else None)for x in m.materials],poly_materials=[p.material_index for p in m.polygons],attributes=[(a.name,a.domain,a.data_type,len(a.data))for a in m.attributes if a.name!='position'],modifiers=[(x.name,x.type)for x in o.modifiers])
def lookup(scene,key):
 if key=='seed':return scene.objects['Exact source initial juvenile true leaves']
 if key=='main-meristem':return scene.objects['Exact source advancing apical vegetative bud']
 assert key.startswith('leaf-');i=int(key[5:]);rows=[o for o in scene.objects if o.name.startswith('Exact visible source ')and o.name.endswith(' %04d'%i)];assert len(rows)==1;return rows[0]
def apply_existing(scene,bpy):
 from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
 O,W,F,old,new,p=source()
 assert scene['not_whole_tree_master']and scene['not_animated_lifecycle']and scene.frame_current==115
 core=scene.objects['Exact f115 connected living cambial source']
 assert phash(read_local(core))==p['actual_old_wood_sha256'] and fhash(faces(core))==p['actual_faces_sha256']
 staged=[]
 for key in sorted(old):
  o=lookup(scene,key);a,b=old[key],new[key]
  assert fhash(faces(o))==fhash(a['faces'])==fhash(b['faces'])
  prior=read_world(o);e=err(prior,np.asarray(a['points']));assert e<=1e-6,(key,e)
  staged.append((key,o,a,b,e,attributes(o)))
 # All prior source identities checked before any in-memory mutation.
 coreattrs=attributes(core);core.data.vertices.foreach_set('co',np.asarray(W,dtype='<f4').ravel());core.data.update()
 assert phash(read_local(core))==p['actual_new_wood_sha256']and attributes(core)==coreattrs
 rows=[]
 from mathutils import Vector
 for key,o,a,b,e,before in staged:
  changed=phash(a['points'])!=phash(b['points'])
  if changed:
   o.data=o.data.copy();inv=o.matrix_world.inverted()
   L=np.asarray([tuple(inv@Vector(tuple(q)))for q in b['points']],dtype='<f4')
   o.data.vertices.foreach_set('co',L.ravel());o.data.update()
  observed=err(read_world(o),np.asarray(b['points']));assert observed<=1e-6,(key,observed)
  assert attributes(o)==before and fhash(faces(o))==fhash(b['faces'])
  rows.append(dict(name=key,actual_original_world_error_m=e,actual_new_world_error_m=observed,exact_faces_sha256=fhash(b['faces']),source_world_sha256=phash(b['points']),changed=changed))
 assert len(rows)==57 and sum(r['changed']for r in rows)==sum(phash(old[n]['points'])!=phash(new[n]['points'])for n in old)
 return rows
def verify_existing(scene):
 from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
 O,W,F,old,new,p=source();core=scene.objects['Exact f115 connected living cambial source']
 assert phash(read_local(core))==p['actual_new_wood_sha256']and fhash(faces(core))==p['actual_faces_sha256']
 rows=[]
 for key,b in sorted(new.items()):
  o=lookup(scene,key);assert fhash(faces(o))==fhash(b['faces']);e=err(read_world(o),np.asarray(b['points']));assert e<=1e-6,(key,e)
  rows.append(dict(name=key,actual_world_error_m=e,source_world_sha256=phash(b['points']),exact_faces_sha256=fhash(b['faces'])))
 return rows
