"""Actual local 10 rooted new grass blade direction correction from complete
V5 litter source, old ecological mesh archived exact. Original old grass/
soil untouched; existing new ecological actor and both actual clocks retained.
Native author/stock only when root coordinates."""
from pathlib import Path
import sys,json,hashlib
import numpy as np,bpy
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from verify_reauthored_v1_native_editable_stock_v1 import coords
from author_reconstructed_supported_emergence_v1 import readfc
from native_actual_silk_root_cortex_and_ground_ecology_v3 import NAME,BASIS,PRESS,GROW,ATTR,GRASS,fc_sig
from actual_silk_artist_shader_signature_v1 import material_graph
NEW='Actual Silk understory | rooted litter-safe blades'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def source():
 p=D/'actual-silk-ecological-groundcover-source-v1/actual-silk-ecological-groundcover-source-receipt-v1.json';assert sha(p)=='adc9be9918318f44d911e8f20126a023abcb7236667bd5808079b4b9cce86f79';P=json.loads(p.read_bytes());n=p.parent/'actual-silk-ecological-groundcover-source-v1.npz';assert sha(n)==P['actual_source_numeric_archive_sha256']
 c=D/'actual-silk-ecological-grass-litter-clearance-source-v1/actual-silk-ecological-grass-litter-clearance-receipt-v1.json';assert sha(c)=='a189ec37312bf73e62ee711910856cf63bd345623b776981aeb3ceec036b6c06';C=json.loads(c.read_bytes());assert C['actual_local_reoriented_blades']==10 and C['actual_all_root_triplets_and_vertex_heights_exact'];cn=c.parent/'actual-silk-ecological-grass-litter-clearance-v1.npz';assert sha(cn)==C['actual_new_numeric_sha256']
 r=D/'actual-silk-twig-litter-landing-route-source-v2/actual-silk-twig-litter-landing-route-receipt-v2.json';assert sha(r)=='3b2e92aae3149ac1f3bd701239a6d243b6fc54be28d8a0b48854675836221ee3';R=json.loads(r.read_bytes());assert R['actual_all_grass_and_mineral_candidate_disjoint']and R['actual_local_candidate_grass_source_sha256']==sha(c)
 b=np.load(n);z=np.load(cn);ids=[w['blade']for w in C['actual_rows']];mask=np.ones(len(z['basis']),dtype=bool)
 for i in ids:mask[i*18:i*18+18]=False
 assert all(np.array_equal(b[k],z[k])for k in ('faces','foliar_attribute','base_vertex_indices'))
 for k in ('basis','pressure','growth'):assert np.array_equal(b[k][mask],z[k][mask])and np.array_equal(b[k][:,2],z[k][:,2])and np.array_equal(b[k][z['base_vertex_indices']],z[k][z['base_vertex_indices']])
 return P,b,z,ids

def meshcheck(m,z,P):
 assert np.array_equal(coords(m.vertices,'co',3),z['basis'])and [tuple(x.vertices)for x in m.polygons]==[tuple(x)for x in z['faces']]and np.array_equal(coords(m.attributes[ATTR].data,'vector',3),z['foliar_attribute'])and len(m.materials)==1 and m.materials[0].name==GRASS
 k=m.shape_keys;assert [x.name for x in k.key_blocks]==[BASIS,PRESS,GROW]and all(np.array_equal(coords(x.data,'co',3),z[key])for x,key in zip(k.key_blocks,('basis','pressure','growth')));a=k.animation_data.action;assert len(a.fcurves)==2 and np.array_equal(readfc(a.fcurves.find(f'key_blocks["{GROW}"].value'),'LINEAR'),np.asarray(P['actual_growth_weight_source_clock'],dtype='f4'))
 return dict(actual_original_pressure_curve=fc_sig(a.fcurves.find(f'key_blocks["{PRESS}"].value')),actual_growth_curve=fc_sig(a.fcurves.find(f'key_blocks["{GROW}"].value')),actual_grass_graph=material_graph(m.materials[0]))
def author():
 P,b,z,ids=source();g=bpy.data.objects[NAME];old=g.data;assert old.name==NAME and NEW not in bpy.data.meshes;old_sig=meshcheck(old,b,P);old.use_fake_user=True;new=old.copy();new.name=NEW;new.use_fake_user=False;assert new.name==NEW and new.shape_keys!=old.shape_keys;g.data=new
 if new.shape_keys.animation_data is None:new.shape_keys.animation_data_create()
 if new.shape_keys.animation_data.action is None:new.shape_keys.animation_data.action=old.shape_keys.animation_data.action
 for k,key in zip(new.shape_keys.key_blocks,('basis','pressure','growth')):k.data.foreach_set('co',z[key].reshape(-1))
 new.vertices.foreach_set('co',z['basis'].reshape(-1));new.update();assert meshcheck(new,z,P)==old_sig==meshcheck(old,b,P);return verify()
def verify():
 P,b,z,ids=source();g=bpy.data.objects[NAME];old=bpy.data.meshes[NAME];new=g.data;assert old.use_fake_user and new.name==NEW and old!=new and old.shape_keys!=new.shape_keys and g.parent is None and not g.modifiers;sig=meshcheck(old,b,P);assert meshcheck(new,z,P)==sig
 return dict(actual_original_new_ecology_mesh_archived=old.name,actual_litter_safe_ecological_mesh=new.name,actual_local_reoriented_blade_ids=ids,actual_unchanged_original_base_and_height=True,actual_original_and_new_clock_material_signatures=sig,actual_all_other_blades_exact=True)
