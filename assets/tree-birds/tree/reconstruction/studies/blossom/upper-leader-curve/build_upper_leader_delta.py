"""An additive upper-leader curve edit from the exact stored Yoshino scion.
python build_upper_leader_delta.py EXACT.blend audit_first_leader.py
No bpy, network, or files written. Output is an unapplied source recipe.
"""
import contextlib,hashlib,io,json,sys
from pathlib import Path
import numpy as np

PIN="6da83c65b8a51899390d22fe9359759983420f75cd4201e7fce17c3e9c166235"
if sys.flags.optimize or len(sys.argv)!=3:raise SystemExit(__doc__)
def sha(b):return hashlib.sha256(b).hexdigest()
src=Path(sys.argv[2]).read_bytes()
assert sha(src)==PIN
g={}
with contextlib.redirect_stdout(io.StringIO()) as stdout:
    exec(compile(src,"<exact-original-cage-reader>","exec"),g)
previous=json.loads(stdout.getvalue())
tree=g["records"]
name=g["SCION"]
_,mesh,points,edges,faces,*_=tree[name]
assert points.shape==(66,3)
edge_set={tuple(sorted(map(int,e))) for e in edges}
assert all((i,i+11) in edge_set for i in range(55))
rings=points.reshape(6,11,3)
c=rings.mean(1)
ds=np.linalg.norm(np.diff(c,axis=0),axis=1)
assert (ds>0).all()
# Do not straighten the original bend: only soften the change between the
# last two intermediate rings while leaving heel, lower sweep and tip exact.
D=np.zeros((4,6),float)
for i in range(4):
    D[i,i]=1/ds[i]
    D[i,i+1]=-1/ds[i]-1/ds[i+1]
    D[i,i+2]=1/ds[i+1]
mov=np.array([3,4])
Z=D[:,mov]
motion=np.linalg.lstsq(Z,-D@c,rcond=None)[0]
scale=min(.25,.00070/np.linalg.norm(motion,axis=1).max())
assert 0<scale<=.25
delta=motion*scale
candidate=points.copy()
for idx,v in zip(mov,delta):
    sl=slice(idx*11,(idx+1)*11)
    candidate[sl]=(candidate[sl]+v).astype("<f4").astype("<f8")
changed=np.flatnonzero(np.any(candidate!=points,axis=1))
assert changed.tolist()==list(range(33,55))
c1=candidate.reshape(6,11,3).mean(1)
assert np.array_equal(c[[0,1,2,5]],c1[[0,1,2,5]])
def energy(q):return float(np.sum((D@q)**2))
assert 0<energy(c1)<energy(c)
rel0=rings-c[:,None,:]
rel1=candidate.reshape(6,11,3)-c1[:,None,:]
assert np.max(np.abs(rel0-rel1))<5e-9
def normals(P):
    ids=np.array([f for f in faces if len(f)==4],dtype=int)
    q=P[ids]
    return np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])+np.cross(q[:,2]-q[:,0],q[:,3]-q[:,0])
n0,n1=normals(points),normals(candidate)
assert (np.einsum("ij,ij->i",n0,n1)>0).all()
def paired(A,E,B,F):
    x=g["alignments"](A,E,B,F,0)
    y=g["alignments"](A,E,B,F,1)
    return sorted((i,j,x[i,j],y[i,j]) for i,j in x.keys()&y.keys())
contacts={}
for donor in (g["COLLAR"],g["ROOT"]):
    _,_,p,e,f,*_=tree[donor]
    a=paired(p,e,points,faces)
    b=paired(p,e,candidate,faces)
    aa=paired(points,edges,p,f)
    bb=paired(candidate,edges,p,f)
    assert a==b and aa==bb and a and aa
    contacts[donor]={"strict_edge_face_pairs_donor_to_scion":len(a),
                     "strict_edge_face_pairs_scion_to_donor":len(aa),"both_directions_all_hit_parameters_identical":True}
    contact_face_vertices={int(v) for _,j,*_ in a for v in faces[j]}
    assert set(changed).isdisjoint(contact_face_vertices)
channels={}
for key,dim in (("first_leader_bark_transition",1),("first_leader_rest_fibres",3)):
    x,domain=g["raw_attribute"](mesh,key,66*dim,"<f4")
    assert domain=="vdata"
    channels[key]=sha(x.tobytes())
def xyz_sha(v):return sha(v.astype("<f4").tobytes())
out={"scope":"Unapplied additive stored scion coordinate delta; no Blender, rendering, evaluated motion or attachment claim",
     "source_commit":previous["master_commit"],"source_master_sha256":previous["master_sha256"],
     "exact_source_object":name,"exact_stored_source_xyz_f32_sha256":xyz_sha(points),
     "candidate_stored_xyz_f32_sha256":xyz_sha(candidate),"same_mesh_vertex_edge_face_counts":[66,len(edges),len(faces)],
     "changed_vertex_count":len(changed),"protected_lower_rings_and_terminal_ring_exact":True,
     "protected_point_channels_not_modified_sha256":channels,"contact_controls_unchanged":contacts,
     "max_point_displacement_scene_units":float(np.linalg.norm(candidate-points,axis=1).max()),
     "bend_energy_before_after":[energy(c),energy(c1)],"ring_radius_preservation_max_component_error_scene_units":
         float(np.max(np.abs(rel0-rel1))),
     "position_delta":[{"index":int(i),"original_xyz":points[i].tolist(),"candidate_xyz":candidate[i].tolist()}
                       for i in changed]}
print(json.dumps(out,indent=2,sort_keys=True,allow_nan=False))
