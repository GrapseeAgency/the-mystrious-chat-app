
"""Independent GLTF decoder and plane-orientation contact check."""
import hashlib,json,sys
import numpy as np
from pygltflib import GLTF2
data=sys.stdin.buffer.read()
def sha(a):return hashlib.sha256(a).hexdigest()
assert len(data)==1361912 and sha(data)=='e8c212d77c370a6b2cd89782438cc9ac79ce55b9a709e8d78392dfd2a18d1bc7'
doc=GLTF2().load_from_bytes(data);bin=doc.binary_blob()
assert len(doc.meshes)==len(doc.nodes)==5 and len(doc.scenes)==1 and doc.scene==0 and len(doc.animations)==0
assert doc.scenes[0].extras["authored_frame"]==160 and doc.scenes[0].extras["nonhost_zero_controls"]==12
assert [node.extras["instance_pid"] for node in doc.nodes[3:]]==[[7,2147483647],[6,2147483647]]
expected=[[144,284,"64f9755affeb5c7c03b41ce5f08fc0c9042e2bdb59a5db1ff7398abe126ebf48","e807adb873b676fb433c1bd137d34ed1b30cef583ff852821259c9d0735152a5",[[0,284,"3b7b283d7b4c041b38fee0d38dec667426e136e4c8b63f9454e1c9e272c4fdff"]]],[192,380,"6aab6441d4f82d0e263d87cf8263c27e5981d7a3326c54ad1499057787fdd718","88b7780765d4c08171a1a145ea9557dc9284b3f37e7345ed99bb62c2587161c9",[[0,380,"1cdd300c2b4291da11dfe8cb4afadffdb3db71d76973a1762a3073de4f16453d"]]],[192,380,"96cc12bd0a579222c99b3ad8ae74c8bf61b9b37ec516843acee58b732fb1c676","5d21635bcf5ca8687319286e5f2cff833948c3e8d4b7a28801db8437cad58b8b",[[0,380,"1cdd300c2b4291da11dfe8cb4afadffdb3db71d76973a1762a3073de4f16453d"]]],[3965,7006,"5333018bb6cbe8255484ba992b8b9f2abe4251fc01acfbf61da55273778f157f","d3c81d23f451c454cc7e388318efdf2579113aa90b4ab59caa00dd01a8cd0fd1",[[0,294,"83c69667d96ab4a31b7d04a7aff73d83b909a9b160a0e21a710da46765d68488"],[1,6624,"e95daf3120304236524eab2d9df76b0b530d381586de43e1db89a018a5d11fbe"],[3,88,"e7bbbd71cc0b13bb5b39fe7eadc64438664c4022120b1adebf7e683750123083"]]],[3965,7006,"1b4be2b4ff2d76392df65e78d7e84f3a9f93d8dc3de62fb2ca572d2185f7650f","41fccdbf1a5d7430dd3864139a216e066dc7a2a8171beb33967f563e488d0c6d",[[0,294,"83c69667d96ab4a31b7d04a7aff73d83b909a9b160a0e21a710da46765d68488"],[1,6624,"e95daf3120304236524eab2d9df76b0b530d381586de43e1db89a018a5d11fbe"],[3,88,"e7bbbd71cc0b13bb5b39fe7eadc64438664c4022120b1adebf7e683750123083"]]]]
def pull(i):
    a=doc.accessors[i];v=doc.bufferViews[a.bufferView]
    assert a.byteOffset==0 and not v.byteStride and v.buffer==0
    d=bin[v.byteOffset:v.byteOffset+v.byteLength]
    w={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}[a.type]
    y=np.frombuffer(d,{5126:'<f4',5123:'<u2'}[a.componentType]).reshape(a.count,w)
    assert len(d)==y.size*y.itemsize
    if a.min: assert y.min(axis=0).tolist()==a.min and y.max(axis=0).tolist()==a.max
    return y,sha(d)
positions=[];faces=[];counts=[]
for i,(node,expect) in enumerate(zip(doc.nodes,expected)):
    assert node.mesh==i and not any((node.translation,node.rotation,node.scale,node.matrix,node.children))
    mesh=doc.meshes[node.mesh]
    vi,nt,hp,hn,ps=expect
    assert len(mesh.primitives)==len(ps)
    attrs=vars(mesh.primitives[0].attributes)
    pos,h=pull(attrs['POSITION']);assert h==hp and len(pos)==vi
    nor,h=pull(attrs['NORMAL']);assert h==hn and len(nor)==vi
    assert np.max(abs(np.linalg.norm(nor,axis=1)-1.0))<=1.2e-7
    field=node.extras["geometry_field_provenance"]
    assert len(field)==(11 if i>=3 else 0)
    for name,c in field.items():
        y,h=pull(attrs[name])
        if len(c['source_shape'])==1:y=y.reshape(-1)
        assert h==c['export_sha256'] and list(y.shape)==c['source_shape']
        assert sha(y.astype(c['source_storage']).tobytes())==c['source_sha256']
    fine=[]
    for prim,item in zip(mesh.primitives,ps):
        ids,digest=pull(prim.indices);ids=ids.reshape(-1,3)
        assert [prim.extras['source_slot'],len(ids),digest]==item and int(ids.max())<vi
        assert vars(prim.attributes)==attrs and prim.mode==4
        fine.append(ids)
    F=np.concatenate(fine);assert len(F)==nt
    positions.append(pos.astype(np.float64));faces.append(F)
    counts.append([vi,nt,len(field)])
# Geometric readback using plane-crossing and three oriented boundaries.
# It independently counts strict crossings on triangulated GLB edges, not original BHead edge IDs.
def crossing(A,B):
    P=positions[A];T=faces[A];X=positions[B][faces[B]]
    e=np.unique(np.sort(np.concatenate((T[:,[0,1]],T[:,[1,2]],T[:,[2,0]])),axis=1),axis=0)
    mn=X.min(axis=(0,1));mx=X.max(axis=(0,1))
    e=e[np.all((P[e].min(axis=1)<=mx)&(P[e].max(axis=1)>=mn),axis=1)]
    aa,bb,cc=X.transpose(1,0,2);N=np.cross(bb-aa,cc-aa);dot=lambda a,b:np.einsum('ij,ij->i',a,b)
    n2=dot(N,N);hits=0
    for i,j in e:
        u=P[i];v=P[j]
        d0=dot(u-aa,N);d1=dot(v-aa,N);possible=(d0*d1<0.)
        if not possible.any():continue
        sa,sb,sc,n=d0[possible],d1[possible],n2[possible],N[possible]
        factor=sa/(sa-sb)
        pt=u+factor[:,None]*(v-u)
        a=aa[possible];b=bb[possible];c=cc[possible]
        checks=[dot(np.cross(y-x,pt-x),n)>=-1e-8*sc for x,y in ((a,b),(b,c),(c,a))]
        if np.any((factor>1e-6)&(factor<1.-1e-6)&np.logical_and.reduce(checks)):hits+=1
    return int(hits)
pairs=[[3,2],[4,2],[2,1],[1,0]]
measured=[[x,y,crossing(x,y),crossing(y,x)] for x,y in pairs]
assert all(e0+e1>=1 for _,_,e0,e1 in measured)
assert measured[0][2]>=10 and measured[1][2]>=8
assert crossing(3,1)==crossing(4,1)==0
print(json.dumps(dict(check="Independent pygltflib plus decoded strict geometry crossings",glb_bytes=len(data),glb_sha256=sha(data),counts_vertices_triangles_fields=counts,triangulated_edges_strict_forward_reverse=measured),separators=(',',':')))
