"""Staged independent library decoder. No imports from export/capture code."""
import base64,hashlib,json,sys
from importlib.metadata import version
from pathlib import Path
from pygltflib import GLTF2
import numpy as np
root,native=map(Path,sys.argv[1:3])
assert version('pygltflib')=='1.16.5'
glb=root/'Maple-R11-Detached-04-08-15-Interoperability.glb'
mf=root/'authored-provenance.json'
H=lambda b:hashlib.sha256(b).hexdigest()
m=json.loads(mf.read_text());b=glb.read_bytes();assert len(b)==m['glb_bytes'] and m['glb_sha256']==H(b)
d=GLTF2().load_binary(str(glb));buf=d.binary_blob()
assert len(buf)==d.buffers[0].byteLength==m['gltf_bin_bytes'] and len(d.buffers)==1 and d.buffers[0].uri is None
assert d.asset.version=='2.0' and len(d.nodes)==len(d.scenes)==len(d.meshes)==3 and len(d.materials)==3
assert not d.animations and not d.skins and not d.cameras and not d.images and not d.textures
A=set();row=[]
def read(i,typ,comp,tar,limit):
    a=d.accessors[i];v=d.bufferViews[a.bufferView]
    assert a.type==typ and a.componentType==comp and v.target==tar and v.buffer==0
    assert a.sparse is None and not a.normalized and not v.byteStride and not a.byteOffset
    assert 0<a.count<=limit and (v.byteOffset or 0)%4==0
    w=3 if typ=='VEC3' else 1; dtype=np.dtype('<f4' if comp==5126 else '<u2')
    start=v.byteOffset or 0
    assert a.count*w*dtype.itemsize==v.byteLength and 0<=start<=len(buf)-v.byteLength
    A.add(a.bufferView)
    return np.frombuffer(buf,dtype,count=a.count*w,offset=start).reshape(a.count,w)
def edges(t):
    a=np.sort(np.vstack((t[:,[0,1]],t[:,[0,2]],t[:,[1,2]])),axis=1)
    e,n=np.unique(a,axis=0,return_counts=True);return e[n==1]
basis=np.asarray(m['local_axis_matrix'])
assert np.array_equal(basis,np.array([[1,0,0],[0,0,1],[0,-1,0]])) and np.array_equal(np.cross(basis[:,0],basis[:,1]),basis[:,2])
for j,slot in enumerate((4,8,15)):
    pr=m['slots'][str(slot)]
    source=json.loads((native/f'slot{slot:02}.json').read_text())
    for k in ('source_frame','source_master_sha256','native_npz_sha256','hashes','point_hashes','point_schema','native_material_fingerprints',
              'native_material_slots','source_inherited_id','source_owner_transform','source_world_link','local_origin'):
        assert source[k]==pr[k],k
    assert pr['source_frame']==2897 and pr['source_owner_transform'] is None and pr['source_world_link'] is None
    f=native/f'slot{slot:02}.npz';assert H(f.read_bytes())==pr['native_npz_sha256']
    with np.load(f,allow_pickle=False) as z:
        xyz=np.array(z['xyz']); orig=np.array(z['tri']);mat=np.array(z['mat']); sm=np.array(z['smooth'])
    assert len(xyz)==pr['vertices'] and len(orig)==pr['triangles']
    assert d.scenes[j].nodes==[j]
    node=d.nodes[j]
    assert node.mesh==j and node.translation==[0,0,0] and not node.matrix and not node.rotation and not node.scale and not node.children
    assert node.extras['slot']==slot and node.extras['source_inherited_id']==pr['source_inherited_id']
    primitives=d.meshes[j].primitives
    assert len(primitives)==len(pr['primitive_face_ordinals'])==3
    idx=np.empty_like(orig);face_mat=np.full(len(orig),-1,np.int32)
    rgeom=None
    for p,mp in zip(primitives,pr['primitive_face_ordinals']):
        assert p.mode==4 and not p.targets
        ac=p.attributes.POSITION
        actual={k for k,v in vars(p.attributes).items()if v is not None}
        assert actual=={'POSITION'}|set(pr['attributes'])
        glp=read(ac,'VEC3',5126,34962,len(xyz))
        assert np.array_equal(glp.min(0),d.accessors[ac].min) and np.array_equal(glp.max(0),d.accessors[ac].max)
        # Inverse right-handed transform, preserving IEEE-754 bytes including signed zeros.
        inv=np.column_stack((glp[:,0],-glp[:,2],glp[:,1])).astype('<f4',copy=False)
        assert H(inv.tobytes())==pr['hashes']['xyz']==H(xyz.tobytes())
        rgeom=glp
        for name,k in pr['attributes'].items():
            typ='VEC3' if pr['point_schema'][k][1]=='FLOAT_VECTOR' else 'SCALAR'
            raw=read(getattr(p.attributes,name),typ,5126,34962,len(xyz))
            assert len(raw)==len(xyz) and H(raw.tobytes())==pr['point_hashes'][k]
        mid=mp['original_material_slot'];name=pr['native_material_slots'][mid]
        ma=d.materials[p.material]
        assert ma.name==name and ma.extras['source_graph_sha256']==pr['native_material_fingerprints'][name]
        assert ma.extras['native_shading_ported'] is False
        ids=np.frombuffer(base64.b64decode(mp['face_ordinals_u16_le'],validate=True),dtype='<u2')
        ar=read(p.indices,'SCALAR',5123,34963,3*len(orig)).reshape(-1,3)
        assert len(ar)==len(ids) and ids.max()<len(orig) and np.all(np.diff(ids.astype('i8'))>0) and np.all(face_mat[ids]==-1)
        idx[ids]=ar;face_mat[ids]=mid
    assert np.array_equal(idx,orig) and np.array_equal(face_mat,mat)
    assert H(idx.tobytes())==pr['hashes']['tri'] and H(face_mat.tobytes())==pr['hashes']['mat']
    bits=np.unpackbits(np.frombuffer(base64.b64decode(pr['original_smooth_bits'],validate=True),dtype='u1'),bitorder='little')[:len(sm)].astype(bool)
    assert np.array_equal(bits,sm) and H(bits.tobytes())==pr['hashes']['smooth']
    assert np.array_equal(edges(idx),edges(orig)) and len(edges(idx))==pr['source_boundary_edges']==876
    # Same oriented nondegenerate faces after a proper basis rotation.
    xyz0=xyz[orig]; xyz1=rgeom[idx]
    nz0=np.cross(xyz0[:,1]-xyz0[:,0],xyz0[:,2]-xyz0[:,0]); nz1=np.cross(xyz1[:,1]-xyz1[:,0],xyz1[:,2]-xyz1[:,0])
    assert np.array_equal(nz1,np.column_stack((nz0[:,0],nz0[:,2],-nz0[:,1])))
    rows_bytes={'positions':len(xyz)*12,'indices':len(orig)*6,'authored_point_fields':len(xyz)*136}
    row.append(dict(slot=slot,triangle_rows=len(orig),vertex_rows=len(xyz),open_edges=876,
        anchor_is_detached_local_zero=True,original_world_seat_verified=False,source_fields=12,
        neutral_material_mapping_and_winding_exact=True,decoded_payload_bytes=rows_bytes))
assert len(A)==len(d.bufferViews)
r=dict(schema='maple-r11-detached-glb-independent-decode/1',decoder='pygltflib '+version('pygltflib'),
       glb_bytes=len(b),glb_sha256=H(b),binary_buffer_bytes=len(buf),provenance_bytes=mf.stat().st_size,
       provenance_sha256=H(mf.read_bytes()),slots=row,
       limitation='Exact prototype data decode only; no actual tree, site/chord scale, mobile rendering, material appearance, motion or original seat.'
)
with (root/'independent-decode.receipt.json').open('x') as f:
    f.write(json.dumps(r,indent=2,sort_keys=True)+'\n')
