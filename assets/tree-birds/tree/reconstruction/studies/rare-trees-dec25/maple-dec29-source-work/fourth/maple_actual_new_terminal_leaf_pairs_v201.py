"""Actual V200 new terminal decussate node leaves. Same original twig physical
closed source donor incl serrated blade and petiole; old 2926 V198 identities
and accepted woody geometry retained. Only independently source-clear pairs.
No old canopy enlarged, no skipped collisions or native/lifecycle claim.
"""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))
def frame(u,r):
    u=unit(u);r=unit(r-u*(r@u));return np.stack((r,unit(np.cross(u,r)),u),axis=1)
def main(original,pose,stage,payload,out):
    root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root),str(root/'third')]
    from maple_actual_decusssate_nodes_v196 import mesh,query,around
    from spruce_actual_linked_needle_surface_r577 import tri_hits
    b=(original/'source-geometry-plan.json').read_bytes();assert H(b)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';D=json.loads(b);A=D['axis_records'];old=D['source_leaf_actors'];assert len(old)==1920
    wr=pose.read_bytes();assert H(wr)=='6f9abea3b6397dabad83ae1b10ebed64f431bc27a7fc99decca71717abfa40c6';V0=np.frombuffer(wr,'<f8').reshape(-1,3)
    p=json.loads((stage/'maple-actual-terminal-renewal-v200-proof.json').read_bytes());raw0=(stage/'maple-actual-terminal-renewal-v200-source.json').read_bytes();assert H(raw0)==p['actual_new_source_sha256']=='7f5cec3508f6de63779852621b783a698dfc95fb4b63cf7963292c0eb5baa3ec' and p['actual_closed_oriented']and p['actual_admitted_tapered_welded_terminal_count']==61
    src=json.loads(raw0)['actual_new_terminal_source'];vb=(stage/'maple-v200-wood.f64').read_bytes();fb=(stage/'maple-v200-wood-faces.json').read_bytes();assert H(vb)==p['actual_new_wood_sha256']and H(fb)==p['actual_new_face_sha256'];V=np.frombuffer(vb,'<f8').reshape(-1,3);F=[tuple(x)for x in json.loads(fb)];assert np.array_equal(V[:len(V0)],V0);removed={r['prior_cap_face']for r in src};owners=[o for i,o in enumerate(D['wood_face_owner'])if i not in removed];owners.extend(r['host']for r in src for _ in r['actual_faces']);assert len(owners)==len(F)
    pp=(payload/'maple-coherent-mature-payload-v198-proof.json').read_bytes();assert H(pp)=='5fd592830222583df43263d84879ea3b04eb76142dbcc93f9d6330c6057b24f4';P=json.loads(pp)
    for k,r in P['source_files'].items():data=(payload/k).read_bytes();assert H(data)==r['sha256']
    rec=json.loads((payload/'leaf-actor-records.json').read_bytes());LP=np.fromfile(payload/'leaf-vertices.f32','<f4').reshape(-1,3);LI=np.fromfile(payload/'leaf-loops.i32','<i4');LS=np.fromfile(payload/'leaf-polygon-start.i32','<i4');LT=np.fromfile(payload/'leaf-polygon-total.i32','<i4');assert len(rec)==2926
    fol=[];lo=[];hi=[];of=0;by={}
    for r in rec:
        i,n=r['first_vertex'],r['vertices'];v=LP[i:i+n].astype('f8');f=tuple(tuple(int(k)-i for k in LI[j:j+m])for j,m in zip(LS[of:of+r['faces']],LT[of:of+r['faces']]));fol.append((v,f));lo.append(v.min(0));hi.append(v.max(0));of+=r['faces']
    for x in old:by[(x['host_axis'],x['host_station'],x['host_source_side'])]=x['id']
    lo=np.asarray(lo);hi=np.asarray(hi);wood=mesh(V,F);owners=np.asarray(owners,'i4');leafcache={};new=[];held=[];tests=0;out.mkdir(exist_ok=False);ck=out/'accepted-terminal-leaf-pairs.jsonl'
    def hit(a,b,host=None):
        n=0;h=[]
        for d in (0,1):
            X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y);n+=len(u)
            if host is not None:
                own=owners[Y['face'][v]]==host;allowed=np.isin(X['face'][u],list(range(12))+[36,38,40,42]);ok=~(own&allowed);u=u[ok];v=v[ok]
            if len(u):
                z=tri_hits(X['T'][u],Y['T'][v])
                if np.any(z):h.append([d,int(z.sum())])
        return n,h
    def sourcecheck(a,host):
        nonlocal tests
        n,h=hit(a,wood,host);tests+=n
        if h:return ['wood',h]
        for j in np.flatnonzero(np.all(hi>=a['lo'],axis=1)&np.all(lo<=a['hi'],axis=1)):
            j=int(j)
            if j not in leafcache:leafcache[j]=mesh(*fol[j])
            n,h=hit(a,leafcache[j]);tests+=n
            if h:return ['old_leaf',j,h]
        for x in new:
            b=x['mesh']
            if np.any(b['hi']<a['lo'])or np.any(a['hi']<b['lo']):continue
            n,h=hit(a,b);tests+=n
            if h:return ['new_peer',x['row']['id'],h]
        return []
    for r in src:
        j=r['host'];h=A[j];C=np.asarray(r['actual_new_centers']);T=np.asarray(r['actual_new_tangent']);local=np.asarray(r['actual_vertices']);a0=V0[h['mesh_rings'][-1]].mean(0);a1=V0[h['mesh_rings'][-2]].mean(0);u0=unit(a0-a1)
        pairs=r['new_true_opposite_nodes'];assert len(pairs)==6
        for k in range(0,6,2):
            row=pairs[k:k+2];assert row[0]['row']==row[1]['row'] and (row[1]['side']-row[0]['side'])%8==4;z=[]
            for i,x in enumerate(row):
                oid=by[j,8,1 if i==0 else 5];q=rec[oid];base,ff=fol[oid];oldseat=V0[q['actual_host_vertex']];rad0=unit(oldseat-a0);v=base-oldseat;rootp=np.asarray(x['source_root']);sid=r['actual_new_global_vertex_ids'][x['local_vertex']];assert np.array_equal(rootp,V[sid]);rad1=np.asarray(x['source_radial']);R=frame(T[x['row']],rad1)@frame(u0,rad0).T;assert np.max(np.abs(R@R.T-np.eye(3)))<1e-12;z.append((x,oid,sid,rootp,rad1,v@R.T,ff))
            accept=None;attempt=[]
            for ang in (0.,12.,-12.,24.,-24.):
                cand=[];fails=[]
                for x,oid,sid,rootp,rad1,v,ff in z:
                    world=rootp+v@around(rad1,math.radians(ang)).T;m=mesh(world,ff);h0=sourcecheck(m,j)
                    if h0:fails=[x['side'],h0];break
                    cand.append(m)
                if len(cand)==2:
                    n,h0=hit(cand[0],cand[1]);tests+=n
                    if h0:fails=['opposed',h0]
                    else:accept=(ang,cand);break
                attempt.append([ang,fails])
                if tests>20_000_000:raise RuntimeError('V201 source exact narrow cap held; no partial acceptance')
            if accept is None:held.append(dict(host=j,terminal_station=row[0]['row'],actual_attempts=attempt));continue
            ang,cand=accept
            for item,m in zip(z,cand):
                x,oid,sid,rootp,rad1,v,ff=item;i=2926+len(new);V1=m['vertices'];q=dict(id=i,actual_host_axis=j,actual_host_vertex=sid,actual_terminal_station=x['row'],actual_opposed_side=x['side'],actual_original_donor_id=oid,actual_source_root=rootp.tolist(),actual_original_own_node_birth_age=x['source_birth_age'],actual_original_donor_day_offset=rec[oid]['source_day_offset'],actual_source_petiole_roll_deg=ang,vertices=V1.tolist(),faces=ff,actual_source_world_f32_sha256=H(V1.astype('<f4').tobytes()));new.append(dict(row=q,mesh=m))
                with ck.open('ab')as f:f.write(raw(q));f.flush()
        if j%20==0:print('host',j,'new nodes',len(new),'held pairs',len(held),'narrow',tests,flush=True)
    assert len(new)//2+len(held)==183 and len(new)%2==0;data=[x['row']for x in new];b=raw(data);assert raw([json.loads(x)for x in ck.read_bytes().splitlines()])==b if data else not ck.exists();(out/'maple-actual-new-terminal-leaf-pairs-v201-source.json').write_bytes(b);q=dict(scope='Actual V200 terminal continuation new source node pairs. Old 2926 physical leaf actors exact; newly seated original donor leaf geometry on literal actual welded new nodes, full current wood/old leaf/peer contact checks. No native, full crown, continuous motion or artist claim.',actual_previous_V200_source_sha256=H(raw0),actual_old_V198_payload_sha256=H(pp),actual_old_leaf_count=2926,actual_new_terminal_candidates=183,actual_new_accepted_opposed_pairs=len(new)//2,actual_new_admitted_leaves=len(new),actual_held_opposed_pairs=len(held),actual_held_rows=held,actual_narrow_triangle_candidates=tests,actual_source_sha256=H(b),actual_source_bytes=len(b),prior_V189_full_crown_hold_preserved=True,prior_V1961_217_pairs_held=True)
    (out/'maple-actual-new-terminal-leaf-pairs-v201-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_held_rows'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('original','pose','stage','payload','out')];a=p.parse_args();main(a.original,a.pose,a.stage,a.payload,a.out)
