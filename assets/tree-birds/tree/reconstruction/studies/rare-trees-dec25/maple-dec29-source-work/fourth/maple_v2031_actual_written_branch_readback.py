"""Independent exact readback of actual V203 written source and topology.
Prior final receipt raw-variable shadowing held, no rerun or mutation.
Four physically admitted literal aperture branchlets verified anew.
"""
import argparse,collections,hashlib,json,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(stage,leafstage,payload,actual,out):
    root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root/'third'),str(root)]
    from maple_actual_decusssate_nodes_v196 import mesh,query
    from spruce_actual_linked_needle_surface_r577 import tri_hits
    a=(stage/'maple-v200-wood.f64').read_bytes();f=(stage/'maple-v200-wood-faces.json').read_bytes();assert H(a)=='5b45e732f20839423baff91b7c7e1ca0fe263ddc90ee10e8a89ad3f72f62ab9c'and H(f)=='65a51e3892a0e9467ac784183b9ede8f1986ba48e78df13c0f329e8a67fdb55e';V=np.frombuffer(a,'<f8').reshape(-1,3);F=[tuple(x)for x in json.loads(f)];old=mesh(V,F)
    b=(actual/'maple-actual-opposed-secondary-branchlets-v203-source.json').read_bytes();v=(actual/'maple-v203-wood.f64').read_bytes();g=(actual/'maple-v203-wood-faces.json').read_bytes();assert H(b)=='206e7684389f052491d27937a6f58d2888e517b0290d87aab389f3db42dbb075'and H(v)=='8819cecc1fd460060a310cbf5bc344f0939fb09926eb11e6b3a0cc9e057b2e60'and H(g)=='1a16539b477915e5d3ce7ae54ab7004841bb041d2c55e5594034f547878754bb';S=json.loads(b);rows=S['actual_branchlets'];held=S['actual_held_opposed_parent_rows'];assert len(rows)==4 and len(held)==58;V1=np.frombuffer(v,'<f8').reshape(-1,3);F1=[tuple(x)for x in json.loads(g)];assert np.array_equal(V1[:len(V)],V)
    used=set(i for r in rows for i in r['actual_parent_cells_removed']);assert len(used)==16;expectedF=[x for i,x in enumerate(F)if i not in used];seen=[]
    for r in rows:
        i=r['actual_global_vertex_ids'];assert np.array_equal(V1[i],np.asarray(r['actual_rod_vertices'],'f8'));assert i[:8]==r['actual_shared_boundary_vertex_ids'];seen.extend(i[8:]);expectedF.extend(tuple(i[k]for k in z)for z in r['actual_rod_faces'])
    assert expectedF==F1 and seen==list(range(len(V),len(V1)));edge=collections.Counter(tuple(sorted((a,b)))for f in F1 for a,b in zip(f,f[1:]+f[:1]));assert set(edge.values())=={2};di=collections.Counter((a,b)for f in F1 for a,b in zip(f,f[1:]+f[:1]));assert all(di[a,b]==di[b,a]for a,b in edge)
    p=(payload/'maple-coherent-mature-payload-v198-proof.json').read_bytes();assert H(p)=='5fd592830222583df43263d84879ea3b04eb76142dbcc93f9d6330c6057b24f4';P=json.loads(p)
    for k,r in P['source_files'].items():x=(payload/k).read_bytes();assert H(x)==r['sha256']
    oldrec=json.loads((payload/'leaf-actor-records.json').read_bytes());lp=np.fromfile(payload/'leaf-vertices.f32','<f4').reshape(-1,3);li=np.fromfile(payload/'leaf-loops.i32','<i4');ls=np.fromfile(payload/'leaf-polygon-start.i32','<i4');lt=np.fromfile(payload/'leaf-polygon-total.i32','<i4');leaf=[];lo=[];hi=[];start=0
    def add(v,f):leaf.append((v,f));lo.append(v.min(0));hi.append(v.max(0))
    for r in oldrec:
        i,n=r['first_vertex'],r['vertices'];v=lp[i:i+n].astype('f8');f=tuple(tuple(int(k)-i for k in li[j:j+m])for j,m in zip(ls[start:start+r['faces']],lt[start:start+r['faces']]));add(v,f);start+=r['faces']
    q=(leafstage/'maple-actual-new-terminal-leaf-pairs-v201-source.json').read_bytes();assert H(q)=='8d615c36b4ab02f0a7cb027858208c555173cfa4865d7d1198967bb824a65a9a'
    for r in json.loads(q):add(np.asarray(r['vertices'],'f8'),[tuple(f)for f in r['faces']])
    assert len(leaf)==3230;lo=np.asarray(lo);hi=np.asarray(hi);lc={};meshes=[mesh(np.asarray(r['actual_rod_vertices'],'f8'),[tuple(f)for f in r['actual_rod_faces']])for r in rows];reports=[]
    def hit(a,b,exclude=None):
        n=0;rr=[]
        for d in (0,1):
            X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y);n+=len(u)
            if exclude is not None:
                k=~np.isin(Y['face'][v],list(exclude));u=u[k];v=v[k];k=~np.any(np.all(X['T'][u,:,None,:]==Y['T'][v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k]
            if len(u):
                h=tri_hits(X['T'][u],Y['T'][v]);
                if np.any(h):rr.append([d,int(h.sum())])
        return n,rr
    for k,(a,r)in enumerate(zip(meshes,rows)):
        n,h=hit(a,old,r['actual_parent_cells_removed']);assert not h;count=n
        for d in (0,1):
            X=a['Q'][d];u,v=query(X,X);i=u<v;u=u[i];v=v[i];T=X['T'];i=~np.any(np.all(T[u,:,None,:]==T[v,None,:,:],axis=-1),axis=(1,2));u=u[i];v=v[i];count+=len(u);assert not len(u)or not np.any(tri_hits(T[u],T[v]))
        ids=np.flatnonzero(np.all(hi>=a['lo'],axis=1)&np.all(lo<=a['hi'],axis=1))
        for i in ids:
            i=int(i)
            if i not in lc:lc[i]=mesh(*leaf[i])
            n,h=hit(a,lc[i]);count+=n;assert not h
        for i,b0 in enumerate(meshes):
            if i<=k:continue
            n,h=hit(a,b0);count+=n;assert not h
        reports.append(dict(actual_id=r['id'],actual_original_host=r['host'],actual_narrow_candidates=count,actual_existing_wood_self_leaf_peer_contacts_zero=True,actual_new_node_count=len(r['actual_live_nodes'])))
    out.mkdir(exist_ok=False);q=dict(scope='Exact independent readback actual V203 four source admitted branchlets, two real opposite branch pairs, 58 held. Prior original serializer failed after writing complete source/geometry, no rerun. New independent actual old wood/self/all3230 current leaf/new peer physical source clearance and full welded oriented topology. Not native or production.',prior_V203_final_receipt_shadow_failure_preserved=True,actual_new_source_sha256=H(b),actual_new_wood_sha256=H((actual/'maple-v203-wood.f64').read_bytes()),actual_new_faces_sha256=H(g),actual_existing_positions_exact=True,actual_full_closed_oriented=True,actual_source_branches=4,actual_source_opposed_pairs=2,actual_held_parent_hosts=58,actual_new_leaf_nodes=sum(r['actual_new_node_count']for r in reports),actual_total_wood_vertices=len(V1),actual_total_wood_faces=len(F1),actual_independent_rows=reports,actual_independent_narrow_candidates=sum(r['actual_narrow_candidates']for r in reports),prior_full_crown_hold=True)
    (out/'maple-v2031-actual-written-branch-readback-proof.json').write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('stage','leafstage','payload','actual','out')];a=p.parse_args();main(a.stage,a.leafstage,a.payload,a.actual,a.out)
