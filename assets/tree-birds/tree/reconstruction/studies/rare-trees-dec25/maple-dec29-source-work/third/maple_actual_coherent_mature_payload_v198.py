"""V198 actual coherent distinct Acer mature diagnostic source compiler.
V193 physical arch + V197 four root crop + V1961 actual qualified new
opposite nodes; old 1920 real V17-derived paired donor stock and actual
first-eight V1873 root seats. Not an old V17522/V185 native recovery.
No full crown/seasonal/native claim. Exact source inputs checked before any
payload; no partial checkpoint treated as completed stock.
"""
import argparse,hashlib,json,sys,math
from pathlib import Path
import numpy as np

def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))

def main(src,cache,physical,arch,roots,decussate,exposure,out):
    sys.path.insert(0,str(src));sys.dont_write_bytecode=True
    from maple_source_live_closed_growth_front_v14 import lookup
    from maple_source_age_pose_and_organ_clock_v14 import grade,inverse_smooth
    from maple_actual_decusssate_nodes_v196 import close_donor,rot
    raw0=(cache/'source-geometry-plan.json').read_bytes();assert H(raw0)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';D=json.loads(raw0);P=np.asarray(D['wood_vertices'],'f8');A=D['axis_records'];L=lookup(D);old=D['source_leaf_actors'];assert len(old)==1920
    priorarch=(arch/'maple-v193-mature-source-wood.f64').read_bytes();rr=(roots/'maple-v197-mature-arch-root-source-wood.f64').read_bytes();tr=(arch/'maple-v193-mature-actual-leaf-subtree-transforms.json').read_bytes();assert H(priorarch)=='4c4f056f41bd3517d7c77c456df9854d38dc92e2ecea9271b13ee0c496ae472b'and H(rr)=='6f9abea3b6397dabad83ae1b10ebed64f431bc27a7fc99decca71717abfa40c6'and H(tr)=='92bbe93a9ea78a0f9840805554349430fc48991eafe1d71a97cd56dc478d19ea';V=np.frombuffer(rr,'<f8').reshape(-1,3);archive=np.frombuffer(priorarch,'<f8').reshape(-1,3);T=json.loads(tr);changed=np.flatnonzero(np.any(V!=archive,axis=1));assert len(changed)==256 and set(np.asarray(D['wood_owner'])[changed])=={1,2,3,4}
    nraw=(decussate/'maple-actual-decussate-nodes-v1961-source.json').read_bytes();p=json.loads((decussate/'maple-actual-decussate-nodes-v1961-proof.json').read_bytes());assert H(nraw)==p['actual_new_source_sha256']and p['actual_prior_arch_wood_sha256']==H(priorarch)and p['actual_prior_arch_leaf_transform_sha256']==H(tr)and p['prior_V196_final_typed_serializer_hold_preserved'] and p['actual_new_opposite_pairs_accepted']+p['actual_held_pair_count']==720 and p['original_adult_actors_unchanged'];new=json.loads(nraw);assert len(new)==2*p['actual_new_opposite_pairs_accepted']and [x['id']for x in new]==list(range(1920,1920+len(new)))
    pr=(physical/'leaf-actor-records.json').read_bytes();assert H(pr)=='8ac42f21b66d52a2445bf7e26d2585a1254953a02550c4972dfa619d700db66b';R=json.loads(pr);pv=np.fromfile(physical/'leaf-vertices.f32','<f4').reshape(-1,3);pf=np.fromfile(physical/'leaf-faces.u32','<u4').reshape(-1,3);vm=np.fromfile(physical/'leaf-vein-mask.f32','<f4');assert H(vm.astype('<f4').tobytes())=='9625b874f48c3d39438fa7aca0469942bc4c585cafa790bd9d842661739dd27e';ex=exposure.read_bytes();assert H(ex)=='bca850e4166bf6f8fef52e2f4f8bc79cec2e0031b8b24a3991eff44c07c7545d';E=json.loads(ex);assert len(E)==1920
    # Actual prior source-derived compact closed body, identical physical obstacle
    # stock used by V1961. Explicitly separate from unavailable old V185 exact
    # compact master. Preserve actor ID, root, local date and old donor shape.
    verts=[];faces=[];roles=[];face_actor=[];actor=[];row=[];offset=0;minz=math.inf;weights=[];vein=[]
    def append(i,world,F,oid,host,seat,birth,day):
        nonlocal offset,minz
        assert i==len(row);assert np.isfinite(world).all();minz=min(minz,float(world[:,2].min()));k=len(world);f=[tuple(offset+int(j)for j in z)for z in F];verts.append(world.astype('<f4'));faces.extend(f);role=[0]*44+[1]*(len(F)-44);roles.extend(role);face_actor.extend([i]*len(F));actor.extend([i]*k);factors=E[oid]['model_pigment_source_factors'];weights.append(np.tile(np.asarray([factors['chlorophyll_intensity'],factors['anthocyanin_capacity'],factors['carotenoid_capacity'],factors['cuticle_roughness_scale']],'f4'),(k,1)));src=R[oid];j,n=src['actual_vertex_offset'],src['actual_vertex_count'];mask=vm[j:j+n];z=np.r_[mask,mask[24:]].astype('<f4');assert len(z)==k;vein.append(z)
        row.append(dict(id=i,actual_host_vertex=int(seat),actual_host_axis=host,actual_original_donor_id=oid,source_birth_age=birth,source_day_offset=day,first_vertex=offset,vertices=k,faces=len(F),source_vertex_sha256=H(world.astype('<f4').tobytes())));offset+=k
    for i,x in enumerate(old):
        q=R[i];j,n=q['actual_vertex_offset'],q['actual_vertex_count'];k,m=q['actual_face_offset'],q['actual_face_count'];v=pv[j:j+n];f=pf[k:k+m];assert H(v.astype('<f4').tobytes())==q['actual_vertex_sha256']and H(f.astype('<u4').tobytes())==q['actual_face_sha256'];v,F=close_donor(v,f);t=T[i];seat=t['actual_prior_corrected_host_vertex'];rot0=np.asarray(t['actual_leaf_rigid_subtree_rotation'])
        if i<8:
            a=A[x['host_axis']];s=x['host_station'];ids=np.asarray([L[a['id']][s,k]for k in range(a['sides'])]);r0=unit(P[x['host_mesh_index']]-P[ids].mean(0));r1=unit(P[seat]-P[ids].mean(0));v=v@rot(r0,r1).T
        assert np.array_equal(V[seat],archive[seat]);world=V[seat]+v@rot0.T;append(i,world,F,i,x['host_axis'],seat,x['source_birth_age'],x['day_offset'])
    oldverts=offset
    for x in new:
        i=x['id'];seat=x['host_mesh_index'];root=np.asarray(x['actual_mature_arch_root']);assert np.array_equal(root,V[seat]) and np.array_equal(V[seat],archive[seat]);v=root+np.asarray(x['vertices'],'f8');append(i,v,[tuple(f)for f in x['faces']],x['original_donor_id'],x['host_axis'],seat,x['source_birth_age'],x['day_offset'])
    assert minz>max(float(V[changed,2].max()),float(archive[changed,2].max()))+.05,('actual new root changed region unexpectedly near source foliage',minz)
    VV=np.concatenate(verts);field=np.concatenate(weights);assert len(VV)==len(actor)==len(field);assert len(faces)==len(roles)==len(face_actor)
    # Actual terrain from original source grade, not masking or clipping roots
    # with a flat plane. Root crest correction keeps real distal tips buried.
    grid=np.arange(-5.0,5.0001,.08);xx,yy=np.meshgrid(grid,grid);terrain=np.c_[xx.ravel(),yy.ravel(),grade(np.c_[xx.ravel(),yy.ravel()])].astype('<f4');N=len(grid);terrainF=[(j*N+i,j*N+i+1,(j+1)*N+i+1,(j+1)*N+i)for j in range(N-1)for i in range(N-1)]
    # Local biological age and physical radius on each actual woody point;
    # root collars/branch crests remain original source geometry.
    owners=np.asarray(D['wood_owner'],'i4');age=np.zeros(len(V),'<f4');radius=np.zeros(len(V),'<f4')
    for a in A:
        j=a['id'];start=0 if j==0 else 1;idx=np.flatnonzero(owners==j);age[idx]=27.5-a['birth'];radius[idx]=np.float32(a['source_radii'][0]);st=np.asarray(a['source_station_fraction'],'f8')
        for k,r in enumerate(a['mesh_rings'],start):
            r=np.asarray(r,'i4');c=V[r].mean(0);age[r]=27.5-(a['birth']+a['extension']*float(inverse_smooth(np.asarray(st[k]))));radius[r]=np.linalg.norm(V[r]-c,axis=1).astype('<f4')
    assert np.all(age>0)and np.all(radius>0)
    out.mkdir(exist_ok=False);files={}
    def put(n,b):p=out/n;p.write_bytes(b);files[n]=dict(bytes=len(b),sha256=H(b));assert H(p.read_bytes())==H(b)
    def index_buffers(prefix,F):
        totals=np.asarray([len(f)for f in F],'<i4');starts=np.r_[0,np.cumsum(totals[:-1],dtype='i4')].astype('<i4');loops=np.asarray([k for f in F for k in f],'<i4');assert len(loops)==int(totals.sum());put(prefix+'-loops.i32',loops.tobytes());put(prefix+'-polygon-start.i32',starts.tobytes());put(prefix+'-polygon-total.i32',totals.tobytes())
    put('wood-vertices.f32',V.astype('<f4').tobytes());index_buffers('wood',D['wood_faces']);put('wood-owner.i32',owners.astype('<i4').tobytes());put('wood-age.f32',age.tobytes());put('wood-radius.f32',radius.tobytes());put('leaf-vertices.f32',VV.astype('<f4').tobytes());index_buffers('leaf',faces);put('leaf-role.u8',np.asarray(roles,'u1').tobytes());put('leaf-actor.i32',np.asarray(actor,'<i4').tobytes());put('leaf-face-actor.i32',np.asarray(face_actor,'<i4').tobytes());put('leaf-inherited-model-pigment.f32',field.astype('<f4').tobytes());put('leaf-real-vein-mask.f32',np.concatenate(vein).astype('<f4').tobytes());put('leaf-actor-records.json',raw(row));put('actual-terrain-vertices.f32',terrain.tobytes());index_buffers('actual-terrain',terrainF)
    proof=dict(scope='Coherent fresh mature distinct Japanese Maple native diagnostic payload, real V193+V197 wood and actual V1961 locally qualified new pairs; old physical V17-derived paired obstacle body retained. Original V194 material factors inherited as source, new whole canopy light not recomputed yet. No old V185 compact recovery, no full native/optical/whole lifecycle acceptance.',actual_wood_sha256=H(rr),actual_old_arch_sha256=H(priorarch),actual_accepted_new_pair_sha256=H(nraw),actual_old_adult_count=1920,actual_accepted_new_pair_count=p['actual_new_opposite_pairs_accepted'],actual_new_leaf_count=len(new),actual_total_leaves=len(row),actual_total_leaf_vertices=len(VV),actual_original_leaf_vertices=oldverts,actual_total_leaf_faces=len(faces),actual_wood_vertices=len(V),actual_wood_faces=len(D['wood_faces']),actual_terrain_vertices=len(terrain),actual_terrain_faces=len(terrainF),actual_root_changed_region_max_z_m=float(V[changed,2].max()),minimum_actual_leaf_world_z_m=minz,actual_root_and_foliage_separation_m=minz-max(float(V[changed,2].max()),float(archive[changed,2].max())),source_files=files,prior_V189_full_crown_hold_unchanged=True)
    (out/'maple-coherent-mature-payload-v198-proof.json').write_bytes(raw(proof));print(json.dumps(proof,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('src','cache','physical','arch','roots','decussate','exposure','out')];a=p.parse_args();main(a.src,a.cache,a.physical,a.arch,a.roots,a.decussate,a.exposure,a.out)
