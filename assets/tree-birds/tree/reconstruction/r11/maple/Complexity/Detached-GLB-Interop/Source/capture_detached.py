"""Later, signed Blender: authenticate and read only isolated published prototypes."""
import hashlib,json,sys
from pathlib import Path
import bpy
import numpy as np
H=lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
D=lambda a: hashlib.sha256(a.tobytes()).hexdigest()
EXPECTED={
'pair':('f66fb2b75fa9a27525f35b638ba8d850838ebc0ccdd9ded705c6ef2c73824e33',
        'dc8ccf8351f2985ad030ce1d2fa4e3f9201ba230f4a8dc7176e408a85d518400',
        '9ee01c66cc77c70858fa4964b6847319524c8960a33c89d9392d2c4cc4b833aa',[4,8],381375),
'slot15':('be6d5e3c4c9df4cd15ccfd5a5413de95667927c5995e9787809abfee4593aa41',
        'b640df2e9ee20f10dbaa105186eca9a396a936ae6fd0acb7d4739d0b47c3a234',
        '41cc5560fff371e73c76bf9dd8df48d9d6b4f34b7cfea68907902e8ec7fbc5b6',[15],266084)}
ROOT='9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1'
kind,*paths=sys.argv[sys.argv.index('--')+1:]
blend,assembly,cold,helpers,out=map(Path,paths); spec=EXPECTED[kind]
assert bpy.app.version==(4,3,2) and H(bpy.app.binary_path)=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
assert (H(blend),H(assembly),H(cold))==spec[:3] and blend.stat().st_size==spec[4]
assert H(helpers)=='ba05222c9a405b7c9e2def5631e7cea83b5b7d1ba0997f275d3aba97d213a443' and helpers.name=='native_helpers.py'
sys.path.insert(0,str(helpers.parent))
from native_helpers import coords,tris,public_attrs,point_arrays,material_record,bmesh_boundary
A=json.loads(assembly.read_text()); C=json.loads(cold.read_text())
R=A['objects']; names=[r['asset_object'] for r in R]
assert A['source_sha256']==ROOT and C['bytes_sha256']==spec[0] and C['assembly_receipt_sha256']==spec[1]
assert [r['slot'] for r in R]==spec[3] == [r['slot'] for r in C['objects']]
with bpy.data.libraries.load(str(blend),link=False) as (src,dst):
    assert sorted(src.objects)==sorted(names) and not src.scenes and len(src.meshes)==len(names)
    dst.objects=names
out.mkdir(exist_ok=True,parents=True)
for o,r in zip(dst.objects,R):
    m=o.data; sr=r['source_record']; slot=r['slot']
    assert o.name==r['asset_object'] and o.type=='MESH' and not o.modifiers and m.shape_keys is None
    assert o.get('inherited_from')==sr['source_object_semantic_keys']['inherited_from']
    assert [list(x) for x in o.matrix_world]==r['basis']==np.eye(4).tolist()
    assert sr['source_frozen_frame']==2897 and sr['source_sha256']==ROOT and bmesh_boundary(m)==876
    p=coords(m);t,mat=tris(m);sm=np.empty(len(m.polygons),dtype=np.bool_)
    m.polygons.foreach_get('use_smooth',sm)
    pix=np.empty(len(t),np.int32);m.loop_triangles.foreach_get('polygon_index',pix)
    buffers=dict(xyz=p,tri=t,mat=mat,smooth=sm[pix])
    assert {k:D(v)for k,v in buffers.items()}==r['coordinates_triangles_material_smooth']
    live=public_attrs(m)
    assert {k:list(v)for k,v in live.items()}==sr['field_schema'] and len(live)==12
    fields=point_arrays(m,live)
    assert {k:D(v)for k,v in fields.items()}==r['fields']
    assert [x.name for x in m.materials]==sr['material_names'] and material_record(m.materials)==sr['source_material_definitions']
    assert p.dtype==np.float32 and t.dtype==np.int32 and mat.dtype==np.int32 and set(np.unique(mat))=={0,1,3}
    path=out/f'slot{slot:02}.npz'; exact=out/f'slot{slot:02}.json'
    assert not path.exists() and not exact.exists()
    np.savez_compressed(path,**buffers,**{'point_'+k:v for k,v in fields.items()})
    exact.write_text(json.dumps(dict(
       slot=slot,lobes=sr['lobes'],local_origin=[0,0,0],source_matrix=r['basis'],
       source_world_link=None,source_master_sha256=ROOT,source_blend_sha256=spec[0],source_frame=2897,
       source_owner_transform=None,source_prototype_name=sr['prototype_name'],
       source_inherited_id=o['inherited_from'],source_file_bytes=spec[4],native_npz_sha256=H(path),
       hashes=r['coordinates_triangles_material_smooth'],point_hashes=r['fields'],point_schema=sr['field_schema'],
       native_material_slots=sr['material_names'],native_material_fingerprints=sr['source_material_params_and_clock_digest'],
       native_graph_definitions=sr['source_material_definitions'],native_verified_seat_count=r['accepted_geometry']['exact_locked_source_faces'],
       source_boundary_edges=876),indent=2,sort_keys=True,ensure_ascii=False)+'\n')
