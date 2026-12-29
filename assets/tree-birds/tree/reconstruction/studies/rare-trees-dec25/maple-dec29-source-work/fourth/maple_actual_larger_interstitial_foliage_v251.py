"""Distinct actual V251 natural fine canopy geometry after V219 cap. All
466 previous exact admitted physical source leaves remain obstacles. New
unoccupied true paired sites evaluated by direct physical gap ranking of
real donor size+yaw/pitch/roll; only top two exact tested candidates, same
original physical narrow cap, no repeat original search/cap or fake density.
"""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(x):return x/max(1e-14,np.linalg.norm(x))
def frame(u,r):
    u=unit(u);r=unit(r-u*(r@u));return np.stack((r,unit(np.cross(u,r)),u),1)
def main(original,oldwood,stage,payload,bank,juvenile,previous,previous2,out):
    root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root/'third'),str(root)]
    from maple_actual_decusssate_nodes_v196 import mesh,query,around
    from spruce_actual_linked_needle_surface_r577 import tri_hits
    b=(original/'source-geometry-plan.json').read_bytes();assert H(b)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';D=json.loads(b);A=D['axis_records'];source=D['source_leaf_actors'];V0=np.frombuffer(oldwood.read_bytes(),'<f8').reshape(-1,3);assert H(V0.astype('<f8').tobytes())=='6f9abea3b6397dabad83ae1b10ebed64f431bc27a7fc99decca71717abfa40c6'
    p=(stage/'maple-actual-interstitial-secondary-renewal-v247-proof.json').read_bytes();P=json.loads(p);b=(stage/'maple-actual-interstitial-secondary-renewal-v247-source.json').read_bytes();assert H(b)==P['actual_new_source_sha256'] and P['actual_full_closed_oriented'];branches=json.loads(b)['actual_fine_branchlets'];assert len(branches)==P['actual_admitted_fine_branchlets']
    w=(stage/'maple-v247-wood.f64').read_bytes();f=(stage/'maple-v247-wood-faces.json').read_bytes();assert H(w)==P['actual_new_wood_sha256']and H(f)==P['actual_new_faces_sha256'];V=np.frombuffer(w,'<f8').reshape(-1,3);F=[tuple(x)for x in json.loads(f)];owners=np.full(len(F),-1,'i4');nr=sum(len(x['actual_faces'])for x in branches);owners[-nr:]=[x['id']for x in branches for _ in x['actual_faces']];wood=mesh(V,F)
    pp=(payload/'maple-coherent-mature-payload-v245-proof.json').read_bytes();assert H(pp)=='3def4f5408862c46ecddc0ac3738a6ecbcd787317429f3fb64eba5491e0fc081';P0=json.loads(pp)
    for k,r in P0['source_files'].items():d=(payload/k).read_bytes();assert H(d)==r['sha256']
    rec=json.loads((payload/'leaf-actor-records.json').read_bytes());LP=np.fromfile(payload/'leaf-vertices.f32','<f4').reshape(-1,3);LI=np.fromfile(payload/'leaf-loops.i32','<i4');LS=np.fromfile(payload/'leaf-polygon-start.i32','<i4');LT=np.fromfile(payload/'leaf-polygon-total.i32','<i4');leaf=[];lo=[];hi=[];start=0
    for r in rec:
        i,n=r['first_vertex'],r['vertices'];v=LP[i:i+n].astype('f8');f=tuple(tuple(int(k)-i for k in LI[j:j+m])for j,m in zip(LS[start:start+r['faces']],LT[start:start+r['faces']]));leaf.append((v,f));lo.append(v.min(0));hi.append(v.max(0));start+=r['faces']
    assert len(leaf)==4268;PB=previous.read_bytes();assert H(PB)=='22def8096dde7e0d8c654b72cffbf63edf25a2904f51b94612c68276394606ff';P2=previous2.read_bytes();assert H(P2)=='661efa932960de75e0c7cb503a5f1be0c694507ca8280a505c88a7eb07751281';PRE=[json.loads(x)for x in PB.splitlines()+P2.splitlines()];assert len(PRE)==854;occupied=set()
    for q in PRE:
        i=q['id'];v=np.asarray(q['vertices'],'f8');f=[tuple(x)for x in q['faces']];assert H(v.astype('<f4').tobytes())==q['actual_source_world_f32_sha256'] and np.array_equal(v.astype('<f4'),leaf[i][0].astype('<f4'));leaf[i]=(v,f);lo[i]=v.min(0);hi[i]=v.max(0)
    assert len(leaf)==4268;by={(x['host_axis'],x['host_station'],x['host_source_side']):x['id']for x in source};lo=np.asarray(lo);hi=np.asarray(hi);lc={};new=[];held=[];tests=0;out.mkdir(exist_ok=False);ck=out/'actual-gap-ranked-fine-renewal-leaf-checkpoint.jsonl'; hc=out/'actual-held-pair-checkpoint.jsonl'; bp=(bank/'maple-actual-larger-juvenile-leaf-donor-bank-v2501-proof.json').read_bytes();B0=json.loads(bp);bd=(bank/'maple-actual-larger-juvenile-leaf-donor-bank-v2501-source.json').read_bytes();assert H(bd)==B0['actual_source_sha256'];BANK=json.loads(bd);assert len(BANK)>=16; BANK.sort(key=lambda r:(r['actual_original_blade_length_m'],r['id']));JB=juvenile.read_bytes();assert H(JB)=='9909eaa576afb2798c16544081fa0758e9f8829f59af89db7c5922b42a3719a9';J={x['id']:x for x in json.loads(JB)};assert all(x['id']in J for x in BANK)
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
    def donor_frame(direction,normal):
        u=unit(direction);n=unit(normal-u*(normal@u));return np.stack((u,unit(np.cross(n,u)),n),1)
    def score(w,local,newlo,newhi):
        # Geometric occupancy ranking only. All declared accepted bodies
        # retain unchanged original strict triangle predicates. Existing
        # prior physical leaves and earlier new bodies included.
        a=w[24:].min(0);b=w[24:].max(0);v=np.maximum(0,np.minimum(hi[local],b)-np.maximum(lo[local],a));p=float(np.prod(v,axis=1).sum())
        if len(newlo):u=np.maximum(0,np.minimum(newhi,b)-np.maximum(newlo,a));p+=float(np.prod(u,axis=1).sum())
        return p
    for r in branches:
        j=r['id'];v=np.asarray(r['actual_vertices'],'f8')[4:].reshape(-1,8,3);C=v.mean(1);nodes=r['actual_new_leaf_nodes'];assert len(nodes)==6
        for k in range(0,6,2):
            pair=nodes[k:k+2];
            if (j,pair[0]['row'])in occupied:continue
            localcenter=C[pair[0]['row']];local=np.flatnonzero(np.all(hi>=localcenter-.18,axis=1)&np.all(lo<=localcenter+.18,axis=1));newlo=np.asarray([z['mesh']['lo']for z in new]);newhi=np.asarray([z['mesh']['hi']for z in new]);ranked=[]
            # Distinct direct geometry ranking before any strict query: two
            # real source donor sizes and blade roll evaluated together; only
            # strongest two physical candidates enter unchanged exact tests.
            for donor_variant in (0,1):
                body=[]
                for i,x in enumerate(pair):
                    target=min(.057,max(.050,r['actual_source_shoot_length_m']*.31)) if donor_variant==0 else min(q['actual_original_blade_length_m']for q in BANK);options=sorted(BANK,key=lambda q:(abs(q['actual_original_blade_length_m']-target),(q['id']+j*17+i*13)%47));q=options[0];seat=r['actual_global_vertex_ids'][x['local_vertex']];rootp=np.asarray(x['source_root']);assert np.array_equal(V[seat],rootp);u=unit(C[x['row']+1]-C[x['row']-1]);rad=np.asarray(x['source_radial']);old=np.asarray(q['actual_vertices'],'f8').copy();ff=[tuple(f)for f in q['actual_faces']];rings=old[:24].reshape(4,6,3);centers=rings.mean(1);host_radius=float(np.linalg.norm(v[x['row']]-C[x['row']],axis=1).mean());radius=np.linalg.norm(rings[0]-centers[0],axis=1).mean();factor=min(1.,host_radius*.55/radius);blade=old[24:].copy();old[:24]=(centers[:,None,:]+(rings-centers[:,None,:])*factor).reshape(-1,3);assert np.array_equal(old[24:],blade);body.append((x,q,seat,rootp,rad,old,ff,u,factor))
                for yaw in (0.,20.,-20.,40.,-40.):
                    for pitch in (-.30,.16,.52):
                        world=[];dirs=[]
                        for x,q,seat,p0,rad,old,ff,u,factor in body:
                            direction=unit(around(u,math.radians(yaw))@rad+u*pitch+np.array([0,0,.10]));assert direction@rad>.50;normal=unit(np.array([0.,0.,1.])-direction*direction[2]);Q=donor_frame(direction,normal)@donor_frame(np.asarray(q['actual_source_direction']),np.asarray(q['actual_source_blade_normal'])).T;world.append(p0+old@Q.T);dirs.append(direction)
                        for roll in (0.,22.,-22.):
                            W=[];cost=0.
                            for z,w,dr in zip(body,world,dirs):
                                p0=z[3];p=p0+(w-p0)@around(dr,math.radians(roll)).T;W.append(p);cost+=score(p,local,newlo,newhi)
                            a,b=W;u=np.maximum(0,np.minimum(a[24:].max(0),b[24:].max(0))-np.maximum(a[24:].min(0),b[24:].min(0)));cost+=float(np.prod(u));ranked.append((cost,donor_variant,yaw,pitch,roll,W,dirs,body))
            ranked.sort(key=lambda q:(q[0],q[1],abs(q[2]),abs(q[3]-.16),abs(q[4])));accept=None;attempts=[];seen=set()
            for cost,donor_variant,yaw,pitch,roll,world,dirs,body in ranked:
                # Avoid duplicate identical source donor/posture candidate.
                sig=tuple(H(w.astype('<f8').tobytes())for w in world)
                if sig in seen:continue
                seen.add(sig)
                pairm=[];fail=[]
                for z,W,dr in zip(body,world,dirs):
                    x,q,seat,p0,rad,old,ff,u,factor=z;m=mesh(W,ff);h=check(m,j)
                    if h:fail=[x['side'],h];break
                    pairm.append(m)
                if len(pairm)==2:
                    n,h=hit(pairm[0],pairm[1]);tests+=n
                    if h:fail=['opposed',h]
                    else:accept=(yaw,pitch,roll,pairm,body);break
                attempts.append([donor_variant,yaw,pitch,roll,fail])
                if tests>20_000_000:raise RuntimeError('V251 distinct exact source cap held; accepted and held incremental records retained')
                if len(seen)>=2:break
            if accept is None:
                row=dict(actual_branchlet=j,actual_node_row=pair[0]['row'],actual_strict_attempts=attempts);held.append(row);hc.open('ab').write(raw(row));continue
            yaw,pitch,roll,ms,body=accept
            for z,m in zip(body,ms):
                x,q,seat,p0,rad,old,ff,u,factor=z;i=4268+len(new);row=dict(id=i,actual_host_branchlet=j,actual_host_vertex=seat,actual_source_root=p0.tolist(),actual_source_node_row=x['row'],actual_opposed_side=x['side'],actual_original_juvenile_donor_id=q['id'],actual_source_birth_age=float(r['actual_birth_age']+x['row']/12*.22+.03),source_day_offset=J[q['id']]['day_offset'],actual_original_blade_length_m=q['actual_original_blade_length_m'],actual_original_lamina_geometry_unscaled=True,actual_petiole_radius_factor=float(factor),actual_source_local_yaw_deg=yaw,actual_source_local_pitch=pitch,actual_source_roll_deg=roll,vertices=m['vertices'].tolist(),faces=ff,actual_roles=q['actual_roles'],actual_vein_mask=q['actual_vein_mask'],actual_source_world_f32_sha256=H(m['vertices'].astype('<f4').tobytes()));new.append(dict(row=row,mesh=m))
                with ck.open('ab')as z:z.write(raw(row));z.flush()
        if (j-3100)%10==0:print('actual gap-ranked new leaves',len(new),'held pairs',len(held),'narrow',tests,flush=True)
    assert len(new)//2+len(held)==len(branches)*3-len(occupied);data=[r['row']for r in new];b=raw(data);assert raw([json.loads(x)for x in ck.read_bytes().splitlines()])==b if data else not ck.exists();(out/'maple-actual-gap-directed-renewal-foliage-v251-source.json').write_bytes(b);q=dict(scope='Actual V247 new longer interstitial axillary branches with exact actual naturally larger original juvenile source leaves. Existing 4268 physical leaf bodies unchanged, current wood/old leaf/new peer checked. No generic scaled leaves, no native/global crown or full lifecycle art claim.',actual_old_leaf_count=4268,actual_previous_V219_source_sha256=H(PB),actual_previous_V234_source_sha256=H(P2),actual_previous_V219_unchanged=True,actual_new_source_branchlets=len(branches),actual_candidate_opposed_pairs=len(branches)*3-len(occupied),actual_admitted_opposed_pairs=len(new)//2,actual_new_leaf_count=len(new),actual_held_pairs=len(held),actual_held_rows=held,actual_source_narrow_candidates=tests,actual_source_sha256=H(b),actual_source_bytes=len(b),prior_full_crown_hold_unchanged=True)
    (out/'maple-actual-gap-directed-renewal-foliage-v251-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_held_rows'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('original','oldwood','stage','payload','bank','juvenile','previous','previous2','out')];a=p.parse_args();main(a.original,a.oldwood,a.stage,a.payload,a.bank,a.juvenile,a.previous,a.previous2,a.out)
