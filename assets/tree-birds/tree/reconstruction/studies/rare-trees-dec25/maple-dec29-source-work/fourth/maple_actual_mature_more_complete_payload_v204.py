"""Actual coherent fresh Maple mature source: V200 exact renewed wood, V201
304 newly admitted real leaf bodies, V1991 exposure on old 2926, V202 actual
extended terrain and 172 physical prior-year dry litter bodies. Source-only,
native/historical/whole crown artistic and detached flight claims held.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(old,stage,leafstage,habitat,exposure,out):
    pp=(old/'maple-coherent-mature-payload-v198-proof.json').read_bytes();assert H(pp)=='5fd592830222583df43263d84879ea3b04eb76142dbcc93f9d6330c6057b24f4';P=json.loads(pp)
    def get(name):b=(old/name).read_bytes();r=P['source_files'][name];assert H(b)==r['sha256']and len(b)==r['bytes'];return b
    p=json.loads((stage/'maple-actual-terminal-renewal-v200-proof.json').read_bytes());v=(stage/'maple-v200-wood.f64').read_bytes();f=(stage/'maple-v200-wood-faces.json').read_bytes();s=(stage/'maple-actual-terminal-renewal-v200-source.json').read_bytes();assert H(v)==p['actual_new_wood_sha256']and H(f)==p['actual_new_face_sha256']and H(s)==p['actual_new_source_sha256'] and p['actual_closed_oriented'];V=np.frombuffer(v,'<f8').reshape(-1,3);F=json.loads(f);S=json.loads(s)['actual_new_terminal_source'];oldV=np.frombuffer(get('wood-vertices.f32'),'<f4').reshape(-1,3);assert np.array_equal(V[:len(oldV)].astype('<f4'),oldV)
    woodowner=np.frombuffer(get('wood-owner.i32'),'<i4').tolist();age=np.frombuffer(get('wood-age.f32'),'<f4').tolist();radius=np.frombuffer(get('wood-radius.f32'),'<f4').tolist()
    for r in S:
        vertices=np.asarray(r['actual_vertices'],'f8').reshape(9,8,3);centers=np.asarray(r['actual_new_centers'],'f8');ids=r['actual_new_global_vertex_ids'];assert ids[8:]==list(range(len(woodowner),len(woodowner)+64))
        for k in range(1,9):
            q=np.linalg.norm(vertices[k]-centers[k],axis=1);age.extend([max(.02,27.5-r['source_birth_age']-(k/8)*.23)]*8);radius.extend(q.tolist());woodowner.extend([r['host']]*8)
    assert len(woodowner)==len(age)==len(radius)==len(V)
    # Exact all old actor geometry and source vein masks; compute whole old
    # canopy material fields from actual V1991 source, not artistic proof.
    e=exposure.read_bytes();assert H(e)=='aabdf16bc99e42b619e80d68348e8fc9e7373cd5526a17249ffe1a595bddce3d';E=json.loads(e);oldrecords=json.loads(get('leaf-actor-records.json'));assert len(oldrecords)==len(E)==2926
    LP=np.frombuffer(get('leaf-vertices.f32'),'<f4').reshape(-1,3);LV=np.frombuffer(get('leaf-loops.i32'),'<i4');LS=np.frombuffer(get('leaf-polygon-start.i32'),'<i4');LT=np.frombuffer(get('leaf-polygon-total.i32'),'<i4');LA=np.frombuffer(get('leaf-actor.i32'),'<i4');LF=np.frombuffer(get('leaf-face-actor.i32'),'<i4');LR=np.frombuffer(get('leaf-role.u8'),'u1');LM=np.frombuffer(get('leaf-real-vein-mask.f32'),'<f4')
    fields=np.asarray([x['source_material_factors']for x in E],'<f4');oldfield=fields[LA];ll=(leafstage/'maple-actual-new-terminal-leaf-pairs-v201-source.json').read_bytes();assert H(ll)=='8d615c36b4ab02f0a7cb027858208c555173cfa4865d7d1198967bb824a65a9a';new=json.loads(ll);assert len(new)==304
    vert=[LP];loop=[LV];start=[LS];total=[LT];roles=[LR];act=[LA];faceact=[LF];pig=[oldfield];vein=[LM];rows=list(oldrecords);offset=len(LP);loffset=len(LV)
    def idx(F,v0=0,l0=0):
        t=np.asarray([len(x)for x in F],'<i4');s=(np.r_[0,np.cumsum(t[:-1],dtype='i4')]+l0).astype('<i4');l=np.asarray([int(j)+v0 for f in F for j in f],'<i4');assert len(l)==int(t.sum());return l,s,t
    for r in new:
        i=r['id'];assert i==len(rows);v=np.asarray(r['vertices'],'<f4');F0=r['faces'];assert H(v.tobytes())==r['actual_source_world_f32_sha256'];oid=r['actual_original_donor_id'];d=oldrecords[oid];n=len(v);f=len(F0);assert n==d['vertices']and f==d['faces'];assert np.array_equal(V[r['actual_host_vertex']],np.asarray(r['actual_source_root']));l,s,t=idx(F0,offset,loffset);vert.append(v);loop.append(l);start.append(s);total.append(t);roles.append(np.asarray([0]*44+[1]*(f-44),'u1'));act.append(np.full(n,i,'<i4'));faceact.append(np.full(f,i,'<i4'));pig.append(np.tile(fields[oid],(n,1)));vein.append(LM[d['first_vertex']:d['first_vertex']+n]);rows.append(dict(id=i,actual_host_vertex=r['actual_host_vertex'],actual_host_axis=r['actual_host_axis'],actual_original_donor_id=oid,source_birth_age=r['actual_original_own_node_birth_age'],source_day_offset=r['actual_original_donor_day_offset'],first_vertex=offset,vertices=n,faces=f,source_vertex_sha256=r['actual_source_world_f32_sha256'],material_exposure='same-donor old source inherited; new whole geometry exposure pending'));offset+=n;loffset+=len(l)
    assert len(rows)==3230
    # Ground and old-year litter have distinct source identity. The old
    # central terrain is byte exact, current leaf geometry not changed.
    hb=(habitat/'maple-actual-mature-habitat-v202-proof.json').read_bytes();q=json.loads(hb);assert q['actual_old_central_grade_exact']and q['actual_litter_admitted']==172 and q['actual_wood_sha256']==H((stage/'maple-v200-wood.f64').read_bytes());tv=(habitat/'maple-v202-extended-grade.f32').read_bytes();tf=(habitat/'maple-v202-extended-grade-faces.json').read_bytes();lb=(habitat/'maple-v202-prior-year-litter-source.json').read_bytes();assert H(tv)==q['actual_terrain_vertex_sha256']and H(tf)==q['actual_terrain_face_sha256']and H(lb)==q['actual_litter_source_sha256'];litter=json.loads(lb);lvert=[];lloop=[];lstart=[];ltotal=[];lrole=[];ldry=[];lid=[];vo=0;io=0
    for r in litter:
        v=np.asarray(r['actual_vertices'],'<f4');assert H(v.tobytes())==r['actual_geometry_sha256'];F0=r['faces'];n=len(v);f=len(F0);l,s,t=idx(F0,vo,io);lvert.append(v);lloop.append(l);lstart.append(s);ltotal.append(t);lrole.append(np.asarray([0]*44+[1]*(f-44),'u1'));ldry.append(np.full(n,r['actual_model_dry_variation'],'<f4'));lid.append(np.full(n,r['id'],'<i4'));vo+=n;io+=len(l)
    out.mkdir(exist_ok=False);files={}
    def put(n,b):d=out/n;d.write_bytes(b);assert H(d.read_bytes())==H(b);files[n]=dict(bytes=len(b),sha256=H(b))
    def index(prefix,F):
        l,s,t=idx(F);put(prefix+'-loops.i32',l.tobytes());put(prefix+'-polygon-start.i32',s.tobytes());put(prefix+'-polygon-total.i32',t.tobytes())
    put('wood-vertices.f32',V.astype('<f4').tobytes());index('wood',F);put('wood-owner.i32',np.asarray(woodowner,'<i4').tobytes());put('wood-age.f32',np.asarray(age,'<f4').tobytes());put('wood-radius.f32',np.asarray(radius,'<f4').tobytes())
    for name,arrays in [('leaf-vertices.f32',vert),('leaf-loops.i32',loop),('leaf-polygon-start.i32',start),('leaf-polygon-total.i32',total),('leaf-role.u8',roles),('leaf-actor.i32',act),('leaf-face-actor.i32',faceact),('leaf-inherited-model-pigment.f32',pig),('leaf-real-vein-mask.f32',vein)]:put(name,np.concatenate(arrays).tobytes())
    put('leaf-actor-records.json',raw(rows));put('actual-terrain-vertices.f32',tv);index('actual-terrain',json.loads(tf))
    for name,arrays in [('litter-vertices.f32',lvert),('litter-loops.i32',lloop),('litter-polygon-start.i32',lstart),('litter-polygon-total.i32',ltotal),('litter-role.u8',lrole),('litter-dry.f32',ldry),('litter-actor.i32',lid)]:put(name,np.concatenate(arrays).tobytes())
    q=dict(scope='Actual fresh mature diagnostic V200/201/202 source compiler with 3230 physical leaves, renewed exact woody source, actual graded habitat and 172 separate modeled prior-year leaf bodies. Old V198 native remains untouched. Continuous lifecycle, global canopy contact, native acceptance and art held.',actual_prior_V198_source_sha256=H(pp),actual_V200_wood_sha256=p['actual_new_wood_sha256'],actual_V201_source_sha256=H(ll),actual_V202_habitat_proof_sha256=H(hb),actual_V1991_exposure_source_sha256=H(e),actual_old_wood_positions_exact=True,actual_old_2926_leaf_positions_exact=True,actual_total_leaves=3230,actual_new_leaves=304,actual_old_leaf_count=2926,actual_wood_vertices=len(V),actual_wood_faces=len(F),actual_leaf_vertices=offset,actual_leaf_faces=sum(len(x)for x in total),actual_habitat_litter_actors=172,actual_habitat_litter_vertices=vo,actual_terrain_vertices=files['actual-terrain-vertices.f32']['bytes']//12,source_files=files,prior_V189_full_crown_hold_unchanged=True)
    (out/'maple-coherent-mature-payload-v204-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='source_files'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('old','stage','leafstage','habitat','exposure','out')];a=p.parse_args();main(a.old,a.stage,a.leafstage,a.habitat,a.exposure,a.out)
