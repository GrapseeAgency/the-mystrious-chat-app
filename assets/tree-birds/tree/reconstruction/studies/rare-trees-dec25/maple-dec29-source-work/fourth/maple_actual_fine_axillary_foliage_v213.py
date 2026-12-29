"""Actual V210 new fine axillary branchlet nodes with original unscaled same-parent physical Acer donors, opposite pair retained. Current wood, 3414 preceding leaves, and new peers checked. No generic crowns or native/art claim."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(x):return x/max(1e-14,np.linalg.norm(x))
def frame(u,r):
    u=unit(u);r=unit(r-u*(r@u));return np.stack((r,unit(np.cross(u,r)),u),1)
def main(original,oldwood,stage,payload,out):
    root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root/'third'),str(root)]
    from maple_actual_decusssate_nodes_v196 import mesh,query,around
    from spruce_actual_linked_needle_surface_r577 import tri_hits
    b=(original/'source-geometry-plan.json').read_bytes();assert H(b)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';D=json.loads(b);A=D['axis_records'];source=D['source_leaf_actors'];V0=np.frombuffer(oldwood.read_bytes(),'<f8').reshape(-1,3);assert H(V0.astype('<f8').tobytes())=='6f9abea3b6397dabad83ae1b10ebed64f431bc27a7fc99decca71717abfa40c6'
    p=(stage/'maple-actual-fine-axillary-branchlets-v210-proof.json').read_bytes();P=json.loads(p);b=(stage/'maple-actual-fine-axillary-branchlets-v210-source.json').read_bytes();assert H(b)==P['actual_new_source_sha256'] and P['actual_full_closed_oriented'];branches=json.loads(b)['actual_fine_branchlets'];assert len(branches)==P['actual_admitted_fine_branchlets']
    w=(stage/'maple-v210-wood.f64').read_bytes();f=(stage/'maple-v210-wood-faces.json').read_bytes();assert H(w)==P['actual_new_wood_sha256']and H(f)==P['actual_new_faces_sha256'];V=np.frombuffer(w,'<f8').reshape(-1,3);F=[tuple(x)for x in json.loads(f)];owners=np.full(len(F),-1,'i4');nr=sum(len(x['actual_faces'])for x in branches);owners[-nr:]=[x['id']for x in branches for _ in x['actual_faces']];wood=mesh(V,F)
    pp=(payload/'maple-coherent-mature-payload-v208-proof.json').read_bytes();assert H(pp)=='899615ec14003e2ec8d36af33650b662e8e5b39e3a9d8925acf1f3386db29f40';P0=json.loads(pp)
    for k,r in P0['source_files'].items():d=(payload/k).read_bytes();assert H(d)==r['sha256']
    rec=json.loads((payload/'leaf-actor-records.json').read_bytes());LP=np.fromfile(payload/'leaf-vertices.f32','<f4').reshape(-1,3);LI=np.fromfile(payload/'leaf-loops.i32','<i4');LS=np.fromfile(payload/'leaf-polygon-start.i32','<i4');LT=np.fromfile(payload/'leaf-polygon-total.i32','<i4');leaf=[];lo=[];hi=[];start=0
    for r in rec:
        i,n=r['first_vertex'],r['vertices'];v=LP[i:i+n].astype('f8');f=tuple(tuple(int(k)-i for k in LI[j:j+m])for j,m in zip(LS[start:start+r['faces']],LT[start:start+r['faces']]));leaf.append((v,f));lo.append(v.min(0));hi.append(v.max(0));start+=r['faces']
    assert len(leaf)==3414;by={(x['host_axis'],x['host_station'],x['host_source_side']):x['id']for x in source};lo=np.asarray(lo);hi=np.asarray(hi);lc={};new=[];held=[];tests=0;out.mkdir(exist_ok=False);ck=out/'actual-opposed-fine-leaf-checkpoint.jsonl'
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
        j=r['id'];child=r['host'];h=A[child];v=np.asarray(r['actual_vertices'],'f8')[4:].reshape(-1,8,3);C=v.mean(1);u=unit(C[-1]-C[4]);c0=V0[h['mesh_rings'][-1]].mean(0);c1=V0[h['mesh_rings'][-2]].mean(0);u0=unit(c0-c1);nodes=r['actual_new_leaf_nodes'];assert len(nodes)==6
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
                if tests>20_000_000:raise RuntimeError('V213 actual narrow source cap held; no partial proof')
            if accept is None:held.append(dict(actual_branchlet=j,actual_node_row=pair[0]['row'],attempts=attempts));continue
            ang,ms=accept
            for z,m in zip(body,ms):
                x,oid,seat,rootp,rad,v,f=z;i=3414+len(new);q=dict(id=i,actual_host_branchlet=j,actual_host_vertex=seat,actual_source_root=rootp.tolist(),actual_source_node_row=x['row'],actual_opposed_side=x['side'],actual_original_donor_id=oid,actual_source_birth_age=float(r['actual_birth_age']+x['row']/12*.22+.03),source_day_offset=rec[oid]['source_day_offset'],actual_source_roll_deg=ang,vertices=m['vertices'].tolist(),faces=f,actual_source_world_f32_sha256=H(m['vertices'].astype('<f4').tobytes()));new.append(dict(row=q,mesh=m))
                with ck.open('ab')as z:z.write(raw(q));z.flush()
        if len(new)%20==0:print('actual new leaves',len(new),'held pairs',len(held),flush=True)
    assert len(new)//2+len(held)==len(branches)*3;data=[r['row']for r in new];b=raw(data);assert raw([json.loads(x)for x in ck.read_bytes().splitlines()])==b if data else not ck.exists();(out/'maple-actual-opposed-branchlet-foliage-v213-source.json').write_bytes(b);q=dict(scope='Actual V210 newly rooted fine axillary branchlets with real node-placed source physical same-parent serrated closed donor leaf bodies. Existing 3414 physical leaves unchanged, current wood/old leaf/new peer checked. No generic scaled leaves, no native/global crown or full lifecycle art claim.',actual_old_leaf_count=3414,actual_new_source_branchlets=len(branches),actual_candidate_opposed_pairs=len(branches)*3,actual_admitted_opposed_pairs=len(new)//2,actual_new_leaf_count=len(new),actual_held_pairs=len(held),actual_held_rows=held,actual_source_narrow_candidates=tests,actual_source_sha256=H(b),actual_source_bytes=len(b),prior_full_crown_hold_unchanged=True)
    (out/'maple-actual-opposed-branchlet-foliage-v213-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_held_rows'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('original','oldwood','stage','payload','out')];a=p.parse_args();main(a.original,a.oldwood,a.stage,a.payload,a.out)
