"""Actual mature source V204 plus V2031/V2032 real branchlet wood and V205
184 newly qualified physical leaf bodies. Existing old full donor geometry,
actual extended grade and root/litter untouched. No native/whole crown/art.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(prior,stage1,stage2,newleaf,out):
    pp=(prior/'maple-coherent-mature-payload-v204-proof.json').read_bytes();assert H(pp)=='fa21c4fffba9a7a5ffdde429e07bdf374784f56e49e3148d065bb11b6b0c01c6';P=json.loads(pp)
    def get(name):b=(prior/name).read_bytes();r=P['source_files'][name];assert H(b)==r['sha256']and len(b)==r['bytes'];return b
    # Old stage exact fresh source (incl habitat) and only new rooted branches.
    a=(stage1/'maple-actual-opposed-secondary-branchlets-v203-source.json').read_bytes();b=(stage2/'maple-actual-polar-collared-opposed-branchlets-v2032-source.json').read_bytes();assert H(a)=='206e7684389f052491d27937a6f58d2888e517b0290d87aab389f3db42dbb075'and H(b)=='704be0187e72b70765a6ddec4aab7007fb744519d9e0fdfb7e5d5afe2150b9d9';branches=json.loads(a)['actual_branchlets']+json.loads(b)['actual_branchlets'];assert len(branches)==48
    w=(stage2/'maple-v2032-wood.f64').read_bytes();f=(stage2/'maple-v2032-wood-faces.json').read_bytes();assert H(w)=='aa2c09dd088ad80b5258f244b6e65812f22a1b33fb85f884ddc2ee70a6f16e41'and H(f)=='0660aa982a4e6ce50f0793b87f154e8f30d0e0924e6f377b9975a48054514f7a';V=np.frombuffer(w,'<f8').reshape(-1,3);F=json.loads(f);oldV=np.frombuffer(get('wood-vertices.f32'),'<f4').reshape(-1,3);assert np.array_equal(V[:len(oldV)].astype('<f4'),oldV)
    owner=np.frombuffer(get('wood-owner.i32'),'<i4').tolist();age=np.frombuffer(get('wood-age.f32'),'<f4').tolist();radius=np.frombuffer(get('wood-radius.f32'),'<f4').tolist()
    for r in branches:
        v=np.asarray(r['actual_rod_vertices'],'f8').reshape(-1,8,3);c=v.mean(1);ids=r['actual_global_vertex_ids'];assert ids[8:]==list(range(len(owner),len(owner)+len(v)*8-8));assert np.array_equal(V[ids],v.reshape(-1,3))
        for j in range(1,len(v)):
            q=np.linalg.norm(v[j]-c[j],axis=1);owner.extend([r['id']]*8);age.extend([max(.02,27.5-r['actual_birth_age']-(j/len(v))*.26)]*8);radius.extend(q.tolist())
    assert len(owner)==len(age)==len(radius)==len(V)
    # New upper crown wood separated from exact existing substrate/litter;
    # no base geometry replaced or hidden. Source all previous litter check
    # still valid against unchanged lower actual wood, upper added far away.
    litter=np.frombuffer(get('litter-vertices.f32'),'<f4').reshape(-1,3);zmin=float(V[len(oldV):,2].min());zmax=float(litter[:,2].max());assert zmin-zmax>.25
    LP=np.frombuffer(get('leaf-vertices.f32'),'<f4').reshape(-1,3);LV=np.frombuffer(get('leaf-loops.i32'),'<i4');LS=np.frombuffer(get('leaf-polygon-start.i32'),'<i4');LT=np.frombuffer(get('leaf-polygon-total.i32'),'<i4');LA=np.frombuffer(get('leaf-actor.i32'),'<i4');LF=np.frombuffer(get('leaf-face-actor.i32'),'<i4');LR=np.frombuffer(get('leaf-role.u8'),'u1');LM=np.frombuffer(get('leaf-real-vein-mask.f32'),'<f4');Lfield=np.frombuffer(get('leaf-inherited-model-pigment.f32'),'<f4').reshape(-1,4);oldrecords=json.loads(get('leaf-actor-records.json'));assert len(oldrecords)==3230
    s=(newleaf/'maple-actual-opposed-branchlet-foliage-v205-source.json').read_bytes();assert H(s)=='162da088e026cfce9a9cbda32a06aa13238dcda4fa534e702ed591d8103951ef';nl=json.loads(s);assert len(nl)==184
    def idx(F,v0=0,l0=0):
        t=np.asarray([len(f)for f in F],'<i4');s=(np.r_[0,np.cumsum(t[:-1],dtype='i4')]+l0).astype('<i4');l=np.asarray([int(j)+v0 for f in F for j in f],'<i4');assert len(l)==int(t.sum());return l,s,t
    vert=[LP];loop=[LV];start=[LS];total=[LT];roles=[LR];act=[LA];faceact=[LF];vein=[LM];pig=[Lfield];rows=list(oldrecords);off=len(LP);loff=len(LV)
    for r in nl:
        i=r['id'];assert i==len(rows);v=np.asarray(r['vertices'],'<f4');f=r['faces'];assert H(v.tobytes())==r['actual_source_world_f32_sha256'];oid=r['actual_original_donor_id'];d=oldrecords[oid];n=len(v);m=len(f);assert n==d['vertices']and m==d['faces'];assert np.array_equal(V[r['actual_host_vertex']],np.asarray(r['actual_source_root']));l,s,t=idx(f,off,loff);vert.append(v);loop.append(l);start.append(s);total.append(t);roles.append(np.asarray([0]*44+[1]*(m-44),'u1'));act.append(np.full(n,i,'<i4'));faceact.append(np.full(m,i,'<i4'));pig.append(Lfield[d['first_vertex']:d['first_vertex']+n].copy());vein.append(LM[d['first_vertex']:d['first_vertex']+n]);rows.append(dict(id=i,actual_host_vertex=r['actual_host_vertex'],actual_host_axis=r['actual_host_branchlet'],actual_original_donor_id=oid,source_birth_age=r['actual_source_birth_age'],source_day_offset=r['source_day_offset'],first_vertex=off,vertices=n,faces=m,source_vertex_sha256=r['actual_source_world_f32_sha256'],material_exposure='same-donor actual prior source inherited; new full canopy exposure pending'));off+=n;loff+=len(l)
    assert len(rows)==3414
    out.mkdir(exist_ok=False);files={}
    def put(n,b):p=out/n;p.write_bytes(b);assert H(p.read_bytes())==H(b);files[n]=dict(bytes=len(b),sha256=H(b))
    def index(prefix,F):
        l,s,t=idx(F);put(prefix+'-loops.i32',l.tobytes());put(prefix+'-polygon-start.i32',s.tobytes());put(prefix+'-polygon-total.i32',t.tobytes())
    put('wood-vertices.f32',V.astype('<f4').tobytes());index('wood',F);put('wood-owner.i32',np.asarray(owner,'<i4').tobytes());put('wood-age.f32',np.asarray(age,'<f4').tobytes());put('wood-radius.f32',np.asarray(radius,'<f4').tobytes())
    for name,x in [('leaf-vertices.f32',vert),('leaf-loops.i32',loop),('leaf-polygon-start.i32',start),('leaf-polygon-total.i32',total),('leaf-role.u8',roles),('leaf-actor.i32',act),('leaf-face-actor.i32',faceact),('leaf-inherited-model-pigment.f32',pig),('leaf-real-vein-mask.f32',vein)]:put(name,np.concatenate(x).tobytes())
    put('leaf-actor-records.json',raw(rows))
    for name in P['source_files']:
        if name.startswith('actual-terrain')or name.startswith('litter-'):put(name,get(name))
    q=dict(scope='Actual V206 coherent mature deeper crown source: V204 exact existing 3230 leaf bodies and graded habitat, V2031/V2032 48 new true secondary branchlets + V205 184 new real leaf bodies. Current new source locally qualified. Old full crown/continuous/native/art held.',actual_V204_payload_sha256=H(pp),actual_V2032_wood_sha256=H(w),actual_V205_source_sha256=H((newleaf/'maple-actual-opposed-branchlet-foliage-v205-source.json').read_bytes()),actual_existing_wood_positions_exact=True,actual_existing_3230_leaf_positions_exact=True,actual_existing_grade_litter_exact=True,actual_new_upper_wood_ground_litter_z_separation_m=zmin-zmax,actual_total_leaves=3414,actual_new_leaves=184,actual_old_leaf_count=3230,actual_wood_vertices=len(V),actual_wood_faces=len(F),actual_leaf_vertices=off,actual_leaf_faces=sum(len(a)for a in total),actual_habitat_litter_actors=P['actual_habitat_litter_actors'],actual_terrain_vertices=P['actual_terrain_vertices'],actual_new_secondary_branchlet_count=48,source_files=files,prior_V189_full_crown_hold_unchanged=True)
    (out/'maple-coherent-mature-payload-v206-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='source_files'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('prior','stage1','stage2','newleaf','out')];a=p.parse_args();main(a.prior,a.stage1,a.stage2,a.newleaf,a.out)
