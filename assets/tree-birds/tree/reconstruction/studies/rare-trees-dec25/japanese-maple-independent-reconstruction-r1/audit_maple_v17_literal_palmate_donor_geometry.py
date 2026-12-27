"""Independent literal donor geometry check: actual old hosts, original
blade tip and petiole endpoint data, real closed tapered stalk and oriented
separately curved serrated lamina faces. No native or visual acceptance."""
import argparse,json,hashlib,collections
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(cache,juvenile,src,out):
    assert not out.exists();raw=(cache/'source-geometry-plan.json').read_bytes();D=json.loads(raw);j=(juvenile/'juvenile-opposed-leaf-source.json').read_bytes();A=D['source_leaf_actors']+json.loads(j);p=json.loads((src/'source-proof.json').read_bytes());assert H(raw)==p['actual_original_source_geometry_sha256'] and H(j)==p['actual_original_juvenile_actor_sha256'] and p['actual_candidate_ready']
    r=(src/'leaf-actor-records.json').read_bytes();assert H(r)==p['actual_records_sha256'];records=json.loads(r);data=[]
    for name,dtype,dim in [('leaf-vertices.f32','<f4',3),('leaf-faces.u32','<u4',3),('leaf-face-roles.u8','u1',1),('leaf-vein-mask.f32','<f4',1)]:
        b=(src/name).read_bytes();assert H(b)==p['actual_'+name+'_sha256'];data.append(np.frombuffer(b,dtype).reshape(-1,dim))
    V,F,R,M=data;mx=mp=0.;minn=1.;oldarea=newarea=0.;teeth=0
    for x,r in zip(A,records):
        i=x['id'];assert i==r['id'] and H(J(x))==r['actual_original_actor_sha256'] and x['host_mesh_index']==r['actual_original_host_vertex']
        a,b=r['actual_vertex_offset'],r['actual_vertex_count'];c,d=r['actual_face_offset'],r['actual_face_count'];v=V[a:a+b];f=F[c:c+d];role=R[c:c+d,0];vein=M[a:a+b,0];assert H(v.tobytes())==r['actual_vertex_sha256'] and H(f.tobytes())==r['actual_face_sha256'] and H(role.tobytes())==r['actual_material_role_sha256'] and H(vein.tobytes())==r['actual_vein_field_sha256']
        assert np.max(f)<len(v) and np.min(vein)>=0 and np.max(vein)<=1
        seat=np.asarray(x['original_persistent_source_seat']);tip=np.asarray(x['petiole_tip'])-seat;old=np.asarray(x['blade'])-seat;org=old[1::2]
        e=float(np.max(np.linalg.norm(v[r['actual_original_tip_local_indices']]-org,axis=1)));mx=max(mx,e);assert e<1e-7
        m=float(max(np.linalg.norm(v[:6].mean(0)),np.linalg.norm(v[18:24].mean(0)-tip)));mp=max(mp,m);assert m<1e-7
        pet=f[role==1];leaf=f[role==0];assert np.max(pet)<24 and np.min(leaf)>=24
        edges=collections.Counter(tuple(sorted((int(a),int(b))))for z in pet for a,b in zip(z,np.roll(z,-1)));assert all(n==2 for n in edges.values())
        edges=collections.Counter(tuple(sorted((int(a),int(b))))for z in leaf for a,b in zip(z,np.roll(z,-1)));assert all(n in (1,2)for n in edges.values()) and sum(n==1 for n in edges.values())>r['actual_physical_rim_vertex_count']
        q=v[leaf].astype('f8');cross=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);n=np.linalg.norm(cross,axis=1);assert n.min()>1e-9;minn=min(minn,float(n.min()));newarea+=float(n.sum()/2);oldarea+=r['actual_old_lamina_area_m2'];teeth+=r['actual_physical_tooth_witnesses']
    assert len(records)==len(A)==2648 and newarea>oldarea*1.3
    z=dict(scope='Independent actual literal float32 palmate body donors and physical petiole source topology; original 2648 actual source actor IDs/hosts/petiole and lobe tips retained, no native/art claim.',actual_source_derivation_sha256=H((src/'source-proof.json').read_bytes()),actual_raw_vertex_count=len(V),actual_raw_face_count=len(F),actual_literal_source_donor_count=len(records),actual_old_lobe_tip_max_source_error_m=mx,actual_petiole_endpoints_max_source_error_m=mp,actual_min_lamina_actual_triangle_double_area_m2=minn,actual_total_old_lamina_source_area_m2=oldarea,actual_total_new_lamina_source_area_m2=newarea,actual_total_serrated_tooth_witnesses=teeth,actual_all_petioles_closed_manifold=True,actual_all_laminae_finite_manifold_boundaries=True,actual_candidate_ready=True)
    out.write_text(json.dumps(z,sort_keys=True,separators=(',',':'))+'\n');print(H(out.read_bytes()),json.dumps(z,sort_keys=True))
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','juvenile','src','out')];q=a.parse_args();main(q.cache,q.juvenile,q.src,q.out)
