"""Actual V2031/V2032 new secondary branchlet foliage at true local node IDs.
Original same-parent young twig physical serrated closed source body re-seated
without resizing. Admit only whole opposite pair against all existing current
wood, 3230 older leaf bodies and newly admitted peers. Source only.
"""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(x):return x/max(1e-14,np.linalg.norm(x))
def frame(u,r):
    u=unit(u);r=unit(r-u*(r@u));return np.stack((r,unit(np.cross(u,r)),u),1)
def main(original,oldwood,stage0,leafstage,stage1,stage2,payload,out):
    root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root/'third'),str(root)]
    from maple_actual_decusssate_nodes_v196 import mesh,query,around
    from spruce_actual_linked_needle_surface_r577 import tri_hits
    b=(original/'source-geometry-plan.json').read_bytes();assert H(b)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';D=json.loads(b);A=D['axis_records'];source=D['source_leaf_actors'];V0=np.frombuffer(oldwood.read_bytes(),'<f8').reshape(-1,3);assert H(V0.astype('<f8').tobytes())=='6f9abea3b6397dabad83ae1b10ebed64f431bc27a7fc99decca71717abfa40c6'
    p0=json.loads((stage0/'maple-actual-terminal-renewal-v200-source.json').read_bytes());p1=(stage1/'maple-actual-opposed-secondary-branchlets-v203-source.json').read_bytes();p2=(stage2/'maple-actual-polar-collared-opposed-branchlets-v2032-source.json').read_bytes();assert H(p1)=='206e7684389f052491d27937a6f58d2888e517b0290d87aab389f3db42dbb075'and H(p2)=='704be0187e72b70765a6ddec4aab7007fb744519d9e0fdfb7e5d5afe2150b9d9';b1=json.loads(p1)['actual_branchlets'];b2=json.loads(p2)['actual_branchlets'];branches=b1+b2;assert len(branches)==48
    w=(stage2/'maple-v2032-wood.f64').read_bytes();f=(stage2/'maple-v2032-wood-faces.json').read_bytes();assert H(w)=='aa2c09dd088ad80b5258f244b6e65812f22a1b33fb85f884ddc2ee70a6f16e41'and H(f)=='0660aa982a4e6ce50f0793b87f154e8f30d0e0924e6f377b9975a48054514f7a';V=np.frombuffer(w,'<f8').reshape(-1,3);F=[tuple(x)for x in json.loads(f)]
    removed={r['prior_cap_face']for r in p0['actual_new_terminal_source']};owners=[x for i,x in enumerate(D['wood_face_owner'])if i not in removed];owners += [r['host']for r in p0['actual_new_terminal_source']for _ in r['actual_faces']]
    for z in (b1,b2):
        remove={i for r in z for i in r['actual_parent_cells_removed']};owners=[x for i,x in enumerate(owners)if i not in remove];owners += [r['id']for r in z for _ in r['actual_rod_faces']]
    assert len(owners)==len(F);owners=np.asarray(owners,'i4');wood=mesh(V,F);pp=(payload/'maple-coherent-mature-payload-v198-proof.json').read_bytes();assert H(pp)=='5fd592830222583df43263d84879ea3b04eb76142dbcc93f9d6330c6057b24f4';P=json.loads(pp)
    for k,r in P['source_files'].items():b=(payload/k).read_bytes();assert H(b)==r['sha256']
    rec=json.loads((payload/'leaf-actor-records.json').read_bytes());LP=np.fromfile(payload/'leaf-vertices.f32','<f4').reshape(-1,3);LI=np.fromfile(payload/'leaf-loops.i32','<i4');LS=np.fromfile(payload/'leaf-polygon-start.i32','<i4');LT=np.fromfile(payload/'leaf-polygon-total.i32','<i4');leaf=[];lo=[];hi=[];start=0
    def add(v,f):leaf.append((v,f));lo.append(v.min(0));hi.append(v.max(0))
    for r in rec:
        i,n=r['first_vertex'],r['vertices'];v=LP[i:i+n].astype('f8');f=tuple(tuple(int(k)-i for k in LI[j:j+m])for j,m in zip(LS[start:start+r['faces']],LT[start:start+r['faces']]));add(v,f);start+=r['faces']
    q=(leafstage/'maple-actual-new-terminal-leaf-pairs-v201-source.json').read_bytes();assert H(q)=='8d615c36b4ab02f0a7cb027858208c555173cfa4865d7d1198967bb824a65a9a'
    for r in json.loads(q):add(np.asarray(r['vertices'],'f8'),[tuple(f)for f in r['faces']])
    assert len(leaf)==3230;by={(x['host_axis'],x['host_station'],x['host_source_side']):x['id']for x in source};lo=np.asarray(lo);hi=np.asarray(hi);lc={};new=[];held=[];tests=0;out.mkdir(exist_ok=False);ck=out/'actual-opposed-branchlet-leaf-checkpoint.jsonl'
    def hit(a,b,host=None):
        n=0;rr=[]
        for d in (0,1):
            X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y);n+=len(u)
            if host is not None:
                own=owners[Y['face'][v]]==host;allowed=np.isin(X['face'][u],list(range(12))+[36,38,40,42]);k=~(own&allowed);u=u[k];v=v[k]
            if len(u):
                z=tri_hits(X['T'][u],Y['T'][v])
                if np.any(z):rr.append([d,int(z.sum())])
        return n,rr
    def check(a,host):
        nonlocal tests
        n,z=hit(a,wood,host);tests+=n
        if z:return ['wood',z]
        for i in np.flatnonzero(np.all(hi>=a['lo'],axis=1)&np.all(lo<=a['hi'],axis=1)):
            i=int(i)
            if i not in lc:lc[i]=mesh(*leaf[i])
            n,z=hit(a,lc[i]);tests+=n
            if z:return ['existing_leaf',i,z]
        for q in new:
            b=q['mesh']
            if np.any(b['hi']<a['lo'])or np.any(a['hi']<b['lo']):continue
            n,z=hit(a,b);tests+=n
            if z:return ['new_peer',q['row']['id'],z]
        return []
    for r in branches:
        j=r['id'];parent=A[r['host']];v=np.asarray(r['actual_rod_vertices'],'f8').reshape(-1,8,3);C=v.mean(1);u=unit(C[-1]-C[4]);child=min(parent['children'],key=lambda x:-unit(V0[A[x]['mesh_rings'][-1]].mean(0)-V0[A[x]['mesh_rings'][0]].mean(0))@u);h=A[child];c0=V0[h['mesh_rings'][-1]].mean(0);c1=V0[h['mesh_rings'][-2]].mean(0);u0=unit(c0-c1);nodes=r['actual_live_nodes'];assert len(nodes)==6
        for k in range(0,6,2):
            pair=nodes[k:k+2];assert pair[0]['row']==pair[1]['row']and (pair[1]['side']-pair[0]['side'])%8==4;body=[]
            for i,x in enumerate(pair):
                oid=by[child,8,1 if i==0 else 5];rec0=rec[oid];base,ff=leaf[oid];seat0=V0[rec0['actual_host_vertex']];rad0=unit(seat0-c0);actual_root=np.asarray(x['source_root']);seat=r['actual_global_vertex_ids'][x['local_vertex']];assert np.array_equal(V[seat],actual_root);u1=unit(C[x['row']+1]-C[x['row']-1]);rad=np.asarray(x['source_radial']);R=frame(u1,rad)@frame(u0,rad0).T;assert np.max(np.abs(R@R.T-np.eye(3)))<1e-12;body.append((x,oid,seat,actual_root,rad,(base-seat0)@R.T,ff))
            accept=None;attempts=[]
            for ang in (0.,12.,-12.,24.,-24.):
                pairm=[];fail=[]
                for x,oid,seat,rootp,rad,v,f in body:
                    world=rootp+v@around(rad,math.radians(ang)).T;m=mesh(world,f);z=check(m,j)
                    if z:fail=[x['side'],z];break
                    pairm.append(m)
                if len(pairm)==2:
                    n,z=hit(pairm[0],pairm[1]);tests+=n
                    if z:fail=['opposed',z]
                    else:accept=(ang,pairm);break
                attempts.append([ang,fail])
                if tests>20_000_000:raise RuntimeError('V205 actual narrow source cap held; no partial proof')
            if accept is None:held.append(dict(actual_branchlet=j,actual_node_row=pair[0]['row'],attempts=attempts));continue
            ang,ms=accept
            for z,m in zip(body,ms):
                x,oid,seat,rootp,rad,v,f=z;i=3230+len(new);q=dict(id=i,actual_host_branchlet=j,actual_host_vertex=seat,actual_source_root=rootp.tolist(),actual_source_node_row=x['row'],actual_opposed_side=x['side'],actual_original_donor_id=oid,actual_source_birth_age=float(r['actual_birth_age']+x['row']/12*.22+.03),source_day_offset=rec[oid]['source_day_offset'],actual_source_roll_deg=ang,vertices=m['vertices'].tolist(),faces=f,actual_source_world_f32_sha256=H(m['vertices'].astype('<f4').tobytes()));new.append(dict(row=q,mesh=m))
                with ck.open('ab')as z:z.write(raw(q));z.flush()
        if len(new)%20==0:print('actual new leaves',len(new),'held pairs',len(held),flush=True)
    assert len(new)//2+len(held)==144;data=[r['row']for r in new];b=raw(data);assert raw([json.loads(x)for x in ck.read_bytes().splitlines()])==b if data else not ck.exists();(out/'maple-actual-opposed-branchlet-foliage-v205-source.json').write_bytes(b);q=dict(scope='Actual V2031/V2032 48 newly rooted secondary branchlets with real node-placed source physical same-parent serrated closed donor leaf bodies. Existing 3230 physical leaves unchanged, current wood/old leaf/new peer checked. No generic scaled leaves, no native/global crown or full lifecycle art claim.',actual_old_leaf_count=3230,actual_new_source_branchlets=48,actual_candidate_opposed_pairs=144,actual_admitted_opposed_pairs=len(new)//2,actual_new_leaf_count=len(new),actual_held_pairs=len(held),actual_held_rows=held,actual_source_narrow_candidates=tests,actual_source_sha256=H(b),actual_source_bytes=len(b),prior_full_crown_hold_unchanged=True)
    (out/'maple-actual-opposed-branchlet-foliage-v205-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_held_rows'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('original','oldwood','stage0','leafstage','stage1','stage2','payload','out')];a=p.parse_args();main(a.original,a.oldwood,a.stage0,a.leafstage,a.stage1,a.stage2,a.payload,a.out)
