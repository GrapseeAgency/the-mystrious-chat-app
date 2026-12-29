"""Coherent source actual V210 fine wood and immutable V219 complete paired
leaf snapshot plus exact V212 continuous ground. Source diagnostic only."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(prior,fine,snapshot,receipt,out):
    pp=(prior/'maple-coherent-mature-payload-v212-proof.json').read_bytes();assert H(pp)=='1c586018b7cd72324460a1d8057a7fbf8518347ed835d59997ec9afcb3303b25';P=json.loads(pp)
    def get(name):b=(prior/name).read_bytes();r=P['source_files'][name];assert H(b)==r['sha256']and len(b)==r['bytes'];return b
    p=(fine/'maple-actual-fine-axillary-branchlets-v210-proof.json').read_bytes();Q=json.loads(p);b=(fine/'maple-actual-fine-axillary-branchlets-v210-source.json').read_bytes();assert H(b)=='d5992f9914ecf24e0201808e4ed0f16787d48123b13da9b9f6c692b4e0a8b14b'and H(b)==Q['actual_new_source_sha256']and Q['actual_full_closed_oriented'];branches=json.loads(b)['actual_fine_branchlets'];assert len(branches)==380
    w=(fine/'maple-v210-wood.f64').read_bytes();f=(fine/'maple-v210-wood-faces.json').read_bytes();assert H(w)==Q['actual_new_wood_sha256']and H(f)==Q['actual_new_faces_sha256'];V=np.frombuffer(w,'<f8').reshape(-1,3);F=json.loads(f);oldV=np.frombuffer(get('wood-vertices.f32'),'<f4').reshape(-1,3);assert np.array_equal(V[:len(oldV)].astype('<f4'),oldV)
    owner=np.frombuffer(get('wood-owner.i32'),'<i4').tolist();age=np.frombuffer(get('wood-age.f32'),'<f4').tolist();radius=np.frombuffer(get('wood-radius.f32'),'<f4').tolist()
    for r in branches:
        v=np.asarray(r['actual_vertices'],'f8')[4:].reshape(-1,8,3);c=v.mean(1);ids=r['actual_global_vertex_ids'];assert ids[4:]==list(range(len(owner),len(owner)+len(v)*8));assert np.array_equal(V[ids],np.asarray(r['actual_vertices']))
        for j in range(len(v)):
            q=np.linalg.norm(v[j]-c[j],axis=1);owner.extend([r['id']]*8);age.extend([max(.02,27.5-r['actual_birth_age']-(j/len(v))*.24)]*8);radius.extend(q.tolist())
    assert len(owner)==len(age)==len(radius)==len(V)
    # New upper crown wood separated from exact existing substrate/litter;
    # no base geometry replaced or hidden. Source all previous litter check
    # still valid against unchanged lower actual wood, upper added far away.
    litter=np.frombuffer(get('litter-vertices.f32'),'<f4').reshape(-1,3);zmin=float(V[len(oldV):,2].min());zmax=float(litter[:,2].max());assert zmin-zmax>.25
    LP=np.frombuffer(get('leaf-vertices.f32'),'<f4').reshape(-1,3);LV=np.frombuffer(get('leaf-loops.i32'),'<i4');LS=np.frombuffer(get('leaf-polygon-start.i32'),'<i4');LT=np.frombuffer(get('leaf-polygon-total.i32'),'<i4');LA=np.frombuffer(get('leaf-actor.i32'),'<i4');LF=np.frombuffer(get('leaf-face-actor.i32'),'<i4');LR=np.frombuffer(get('leaf-role.u8'),'u1');LM=np.frombuffer(get('leaf-real-vein-mask.f32'),'<f4');Lfield=np.frombuffer(get('leaf-inherited-model-pigment.f32'),'<f4').reshape(-1,4);oldrecords=json.loads(get('leaf-actor-records.json'));assert len(oldrecords)==3414
    proof=receipt.read_bytes();R=json.loads(proof);data=snapshot.read_bytes();assert H(data)==R['actual_snapshot_sha256']and len(data)==R['actual_snapshot_bytes'];nl=[json.loads(x)for x in data.splitlines()];assert len(nl)==R['actual_source_actors'] and len(nl)%2==0
    assert all(nl[i]['actual_host_branchlet']==nl[i+1]['actual_host_branchlet']and nl[i]['actual_source_node_row']==nl[i+1]['actual_source_node_row']and (nl[i+1]['actual_opposed_side']-nl[i]['actual_opposed_side'])%8==4 for i in range(0,len(nl),2));by={r['id']:r for r in branches}
    def idx(F,v0=0,l0=0):
        t=np.asarray([len(f)for f in F],'<i4');s=(np.r_[0,np.cumsum(t[:-1],dtype='i4')]+l0).astype('<i4');l=np.asarray([int(j)+v0 for f in F for j in f],'<i4');assert len(l)==int(t.sum());return l,s,t
    vert=[LP];loop=[LV];start=[LS];total=[LT];roles=[LR];act=[LA];faceact=[LF];vein=[LM];pig=[Lfield];rows=list(oldrecords);off=len(LP);loff=len(LV)
    for r in nl:
        i=r['id'];assert i==len(rows);v=np.asarray(r['vertices'],'<f4');f=r['faces'];assert H(v.tobytes())==r['actual_source_world_f32_sha256'];oid=r['actual_original_juvenile_donor_id'];n=len(v);m=len(f);assert np.array_equal(V[r['actual_host_vertex']],np.asarray(r['actual_source_root']));l,s,t=idx(f,off,loff);vert.append(v);loop.append(l);start.append(s);total.append(t);roles.append(1-np.asarray(r['actual_roles'],'u1'));act.append(np.full(n,i,'<i4'));faceact.append(np.full(m,i,'<i4'));parent=by[r['actual_host_branchlet']]['host'];donor=min((x for x in oldrecords[:1920] if x['actual_host_axis']==parent),key=lambda x:abs(x['source_day_offset']-r['source_day_offset']));field=Lfield[donor['first_vertex']:donor['first_vertex']+donor['vertices']].mean(0);pig.append(np.repeat(field[None,:],n,axis=0).astype('<f4'));vein.append(np.asarray(r['actual_vein_mask'],'<f4'));rows.append(dict(id=i,actual_host_vertex=r['actual_host_vertex'],actual_host_axis=r['actual_host_branchlet'],actual_original_juvenile_donor_id=oid,actual_original_donor_id=donor['id'],source_birth_age=r['actual_source_birth_age'],source_day_offset=r['source_day_offset'],first_vertex=off,vertices=n,faces=m,source_vertex_sha256=r['actual_source_world_f32_sha256'],material_exposure='actual parent host old source inherited modeled field; independent new whole crown exposure pending'));off+=n;loff+=len(l)
    assert len(rows)==3414+len(nl)
    out.mkdir(exist_ok=False);files={}
    def put(n,b):p=out/n;p.write_bytes(b);assert H(p.read_bytes())==H(b);files[n]=dict(bytes=len(b),sha256=H(b))
    def index(prefix,F):
        l,s,t=idx(F);put(prefix+'-loops.i32',l.tobytes());put(prefix+'-polygon-start.i32',s.tobytes());put(prefix+'-polygon-total.i32',t.tobytes())
    put('wood-vertices.f32',V.astype('<f4').tobytes());index('wood',F);put('wood-owner.i32',np.asarray(owner,'<i4').tobytes());put('wood-age.f32',np.asarray(age,'<f4').tobytes());put('wood-radius.f32',np.asarray(radius,'<f4').tobytes())
    for name,x in [('leaf-vertices.f32',vert),('leaf-loops.i32',loop),('leaf-polygon-start.i32',start),('leaf-polygon-total.i32',total),('leaf-role.u8',roles),('leaf-actor.i32',act),('leaf-face-actor.i32',faceact),('leaf-inherited-model-pigment.f32',pig),('leaf-real-vein-mask.f32',vein)]:put(name,np.concatenate(x).tobytes())
    put('leaf-actor-records.json',raw(rows))
    for name in P['source_files']:
        if name.startswith('actual-terrain')or name.startswith('litter-'):put(name,get(name))
    q=dict(scope='Actual V220 coherent mature diagnostic source V212 grade/litter/3414 leaves exact plus V210 380 physical fine branchlets and immutable complete opposite paired V219 actual small source bodies. New local canopy pigment inherited from actual parent model, not recomputed whole crown. Incomplete candidate checkpoint, not native/art/full lifecycle.',actual_prior_V212_payload_sha256=H(pp),actual_V210_wood_sha256=H(w),actual_V219_checkpoint_sha256=H(data),actual_V219_checkpoint_receipt_sha256=H(proof),actual_existing_wood_positions_exact=True,actual_existing_3414_leaf_positions_exact=True,actual_existing_grade_litter_exact=True,actual_new_upper_wood_ground_litter_z_separation_m=zmin-zmax,actual_total_leaves=len(rows),actual_new_leaves=len(nl),actual_old_leaf_count=3414,actual_wood_vertices=len(V),actual_wood_faces=len(F),actual_leaf_vertices=off,actual_leaf_faces=sum(len(a)for a in total),actual_habitat_litter_actors=P['actual_habitat_litter_actors'],actual_terrain_vertices=P['actual_terrain_vertices'],actual_terrain_faces=P['actual_terrain_faces'],actual_new_fine_branchlet_count=380,actual_current_source_full_crown_exposure_pending=True,source_files=files,prior_V189_full_crown_hold_unchanged=True)
    (out/'maple-coherent-mature-payload-v220-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='source_files'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('prior','fine','snapshot','receipt','out')];a=p.parse_args();main(a.prior,a.fine,a.snapshot,a.receipt,a.out)
