"""Staged: exact detached geometry interoperability only; no compound tree scene."""
import base64,hashlib,json,struct,sys
from pathlib import Path
import numpy as np
H=lambda b:hashlib.sha256(b).hexdigest()
folder,out=map(Path,sys.argv[1:3]);out.mkdir(exist_ok=False,parents=True)
R=np.array([[1,0,0],[0,0,1],[0,-1,0]],dtype=int);assert round(np.linalg.det(R))==1
raw=bytearray()
g=dict(asset=dict(version='2.0',generator='Maple detached GLB interop test',
    extras=dict(scope='Detached prototype only, no world seat or full scene',
                local_axis_conversion='Blender local (x,y,z) -> glTF (x,z,-y)',
                test_units='One stored coordinate unit per GLB metre by convention; physical leaf scale unknown')),
    scene=0, scenes=[],nodes=[],meshes=[],materials=[],buffers=[],bufferViews=[],accessors=[])
def acc(arr,component,kind,target,name,minmax=False):
    assert len(arr)>0 and np.isfinite(arr).all()
    raw.extend(b'\0'*((-len(raw))%4)); off=len(raw); b=arr.tobytes()
    raw.extend(b)
    vi=len(g['bufferViews']);g['bufferViews'].append(dict(buffer=0,byteOffset=off,byteLength=len(b),target=target))
    obj=dict(bufferView=vi,componentType=component,count=len(arr),type=kind,name=name)
    if minmax:obj.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
    idx=len(g['accessors']);g['accessors'].append(obj)
    return idx
def arrays(f):return {k:f[k] for k in f.files}
materials={}
side=dict(schema='maple-r11-detached-prototype-gltf-interop/1',local_axis_matrix=R.tolist(),
          range='Independent isolated scene for each variant; no shared mounting or physical scale',
          visual_materials_are_neutral_placeholders=True,
          preserves_original_index_order_via_primitive_face_ordinals=True,
          point_field_basis='Native Blender axes; uninterpreted original author data, not glTF directions or shader inputs',
          no_original_owner_seat_or_tree=True, slots={})
for slot,count,verts in ((4,4062,2493),(8,4062,2493),(15,3432,2178)):
    nb=(folder/f'slot{slot:02}.npz').read_bytes()
    m=json.loads((folder/f'slot{slot:02}.json').read_text());assert H(nb)==m['native_npz_sha256']
    with np.load(folder/f'slot{slot:02}.npz',allow_pickle=False)as z:x=arrays(z)
    p=x['xyz'];t=x['tri'];mi=x['mat'];sm=x['smooth']
    assert len(t)==count and len(p)==verts and t.min()>=0 and t.max()<len(p)<65535
    assert m['slot']==slot and m['local_origin']==[0,0,0] and m['source_owner_transform'] is None
    assert all(H(x[k].tobytes())==m['hashes'][k] for k in ('xyz','tri','mat','smooth'))
    y=np.column_stack((p[:,0],p[:,2],-p[:,1])).astype('<f4',copy=False)
    pos=acc(y,5126,'VEC3',34962,f'{slot:02}: POSITION',True)
    attrs={'POSITION':pos}
    semantics={}
    for k,(d,dt) in sorted(m['point_schema'].items()):
        w=x['point_'+k]
        assert d=='POINT' and dt in ('FLOAT_VECTOR','FLOAT') and H(w.tobytes())==m['point_hashes'][k]
        semantic='_MAPLE_'+k.upper()
        semantics[semantic]=k
        attrs[semantic]=acc(w.astype('<f4',copy=False),5126,'VEC3' if w.shape[1]==3 else 'SCALAR',34962,f'{slot:02}: {k}')
    primitives=[]; metadata=[]
    for mat in sorted(set(mi.tolist())):
        ids=np.flatnonzero(mi==mat); name=m['native_material_slots'][mat]
        fp=m['native_material_fingerprints'][name]
        if name in materials:assert materials[name][1]==fp
        else:
            materials[name]=(len(g['materials']),fp)
            g['materials'].append(dict(name=name,pbrMetallicRoughness=dict(baseColorFactor=[0.55,0.55,0.55,1.0],metallicFactor=0.0,roughnessFactor=1.0),
                extras=dict(source_graph_sha256=fp,native_shading_ported=False)))
        ix=acc(t[ids].reshape(-1).astype('<u2'),5123,'SCALAR',34963,f'{slot:02}: {mat}: triangle indices')
        primitives.append(dict(attributes=attrs,mode=4,indices=ix,material=materials[name][0]))
        metadata.append(dict(original_material_slot=int(mat), face_ordinals_u16_le=base64.b64encode(ids.astype('<u2').tobytes()).decode('ascii')))
    scene=len(g['scenes'])
    g['meshes'].append(dict(name=f'Japanese maple detached slot {slot:02}',primitives=primitives))
    g['nodes'].append(dict(mesh=scene,name=f'slot {slot:02} prototype-local zero',
                          translation=[0,0,0],extras=dict(slot=slot,source_inherited_id=m['source_inherited_id'])))
    g['scenes'].append(dict(name=f'Detached slot {slot:02} only',nodes=[scene]))
    side['slots'][str(slot)]=dict(**m, attributes=semantics,primitive_face_ordinals=metadata,
        original_smooth_bits=base64.b64encode(np.packbits(sm,bitorder='little').tobytes()).decode('ascii'),triangles=len(t),vertices=len(p))
raw.extend(b'\0'*((-len(raw))%4));g['buffers']=[dict(byteLength=len(raw))]
assert len(g['materials'])==3 and len(g['scenes'])==3
j=json.dumps(g,ensure_ascii=False,allow_nan=False,separators=(',',':'),sort_keys=True).encode()
j+=b' '*((-len(j))%4)
length=12+8+len(j)+8+len(raw)
b=struct.pack('<4sII',b'glTF',2,length)+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(raw),0x004e4942)+raw
f=out/'Maple-R11-Detached-04-08-15-Interoperability.glb'
f.write_bytes(b)
side['glb_sha256']=H(b);side['glb_bytes']=len(b);side['gltf_bin_bytes']=len(raw)
(out/'authored-provenance.json').write_text(json.dumps(side,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
