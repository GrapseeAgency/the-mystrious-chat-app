"""V1961 actual mature Acer new decussate opposite leaf pairs, typed durable source output.
Only previously unoccupied true existing twig ring vertices (3,5,7; sides3/7)
on actual V193 arch source. Original 1920 leaf identities/geometry/clocks stay.
New leaves use real same-twig V17 serrated original donor dimensions, closed
paired membranes and petiole. No resized generic scatter. Local/full woody
source and leaf-obstacle qualification is specific to this reconstructed stage,
not prior V185 exact stock or full lifecycle/native/art acceptance.
"""
import argparse,collections,hashlib,json,math,sys
from pathlib import Path
import numpy as np

def H(b):return hashlib.sha256(b).hexdigest()
def typed(v):
    if isinstance(v,np.integer):return int(v)
    if isinstance(v,np.floating):return float(v)
    if isinstance(v,np.bool_):return bool(v)
    if isinstance(v,np.ndarray):return v.tolist()
    raise TypeError(type(v))
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False,default=typed)+'\n').encode()
def unit(x):return x/max(np.linalg.norm(x),1e-14)
def frame(u,r):
    u=unit(u);r=unit(r-u*(r@u));return np.stack((r,unit(np.cross(u,r)),u),axis=1)
def rot(a,b):
    a=unit(a);b=unit(b);v=np.cross(a,b);c=np.clip(a@b,-1.,1.);s=np.linalg.norm(v)
    if s<1e-12:assert c>0;return np.eye(3)
    x,y,z=v/s;K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);return np.eye(3)+s*K+(1-c)*(K@K)
def around(u,angle):
    x,y,z=unit(u);K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);return np.eye(3)+math.sin(angle)*K+(1-math.cos(angle))*(K@K)

def close_donor(v,f):
    """Original exact V17 petiole and upper serrated membrane. Real second
    lower tissue surface follows the same local leaf normal; all edges close.
    This is a new leaf source, not a reconstruction claim for historical V185.
    """
    v=np.asarray(v,'f8');f=np.asarray(f,'i4');pet=v[:24].copy();pf=f[:44].copy();leaf=v[24:].copy();lf=f[44:]-24;assert np.min(lf)==0 and np.max(lf)==len(leaf)-1
    t=leaf[lf];n=unit(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]).sum(0));d=np.linalg.norm(leaf-leaf[0],axis=1);thick=.000075+.000025*np.exp(-(d/.018)**2);lower=leaf-thick[:,None]*n
    N=len(leaf);V=np.concatenate((pet,leaf,lower));F=[tuple(q)for q in pf]+[tuple(24+j for j in q)for q in lf]+[tuple(24+N+j for j in q[::-1])for q in lf]
    E=collections.Counter(tuple(sorted((a,b)))for q in lf for a,b in zip(q,np.roll(q,-1)))
    for q in lf:
        for a,b in zip(q,np.roll(q,-1)):
            if E[tuple(sorted((a,b)))]==1:F.append((24+int(b),24+int(a),24+N+int(a),24+N+int(b)))
    counts=collections.Counter(tuple(sorted((a,b)))for q in F for a,b in zip(q,q[1:]+q[:1]));assert set(counts.values())=={2} and len(V)-len(counts)+len(F)==4
    # Two closed shells (original stalk + paired blade). All old upper rim/tips
    # and original petiole exact. Root-contact face IDs explicit.
    assert np.array_equal(V[:len(v)],v);return V,F

def tri(F,d):
    T=[];face=[]
    for i,f in enumerate(F):
        if len(f)==4:
            a,b,c,e=f;T.extend(((a,b,c),(a,c,e))if d==0 else((a,b,e),(b,c,e)));face.extend((i,i))
        else:T.extend((f[0],f[j],f[j+1])for j in range(1,len(f)-1));face.extend([i]*(len(f)-2))
    return np.asarray(T,'i4'),np.asarray(face,'i4')

class BVH:
    __slots__=('lo','hi','child','idx')
    def __init__(self,lo,hi,idx,center):
        self.lo=lo[idx].min(0);self.hi=hi[idx].max(0);self.idx=None;self.child=None
        if len(idx)<=12:self.idx=idx;return
        axis=int(np.argmax(np.ptp(center[idx],axis=0)));j=len(idx)//2;order=idx[np.argpartition(center[idx,axis],j)];self.child=(BVH(lo,hi,order[:j],center),BVH(lo,hi,order[j:],center))

def mesh(V,F):
    Q=[]
    for d in (0,1):
        t,f=tri(F,d);T=V[t];lo=T.min(1);hi=T.max(1);assert np.min(np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1))>1e-13;Q.append(dict(T=T,face=f,lo=lo,hi=hi,tree=BVH(lo,hi,np.arange(len(T)),(lo+hi)*.5)))
    return dict(vertices=V,faces=F,lo=V.min(0),hi=V.max(0),Q=Q)

def overlap(a,b):return np.all(a['hi']>=b['lo']-1e-10)and np.all(b['hi']>=a['lo']-1e-10)
def query(A,B):
    """Exact BVH AABB candidates, no sphere proxy or skipped contacts."""
    pairs=[];stack=[(A['tree'],B['tree'])]
    while stack:
        a,b=stack.pop()
        if np.any(a.hi<b.lo-1e-10)or np.any(b.hi<a.lo-1e-10):continue
        if a.idx is not None and b.idx is not None:
            i,j=np.where(np.all(A['hi'][a.idx,None,:]>=B['lo'][b.idx][None,:,:]-1e-10,axis=2)&np.all(B['hi'][b.idx][None,:,:]>=A['lo'][a.idx,None,:]-1e-10,axis=2))
            if len(i):pairs.append((a.idx[i],b.idx[j]))
        elif b.idx is not None or (a.idx is None and np.prod(a.hi-a.lo)>=np.prod(b.hi-b.lo)):
            stack.extend((x,b)for x in a.child)
        else:stack.extend((a,x)for x in b.child)
    if not pairs:return np.zeros(0,'i4'),np.zeros(0,'i4')
    return np.concatenate([x[0]for x in pairs]),np.concatenate([x[1]for x in pairs])

def hits(a,b,sat,wood_owner=None,own=None):
    if not overlap(a,b):return [],0
    result=[];tests=0
    for d in (0,1):
        x=a['Q'][d];y=b['Q'][d];i,j=query(x,y);tests+=len(i)
        if not len(i):continue
        if wood_owner is not None:
            # Only literal root cap and first petiole segment may contact own
            # actual host; other wood and nonroot contacts never exempted.
            good=(wood_owner[y['face'][j]]==own)&np.isin(x['face'][i],list(range(12))+[36,38,40,42]);i=i[~good];j=j[~good]
        if len(i):
            z=sat(x['T'][i],y['T'][j]);
            if np.any(z):result.append([d,int(z.sum())])
    return result,tests

def main(src,cache,physical,arch,out):
    out.mkdir(exist_ok=False);checkpoint=out/'actual-accepted-new-pair-actors.jsonl';held_checkpoint=out/'actual-held-new-pairs.jsonl'
    def append_file(path,obj):
        with path.open('ab')as f:f.write(raw(obj));f.flush()
    sys.path.insert(0,str(src));sys.dont_write_bytecode=True
    from maple_source_live_closed_growth_front_v14 import lookup
    from maple_source_age_pose_and_organ_clock_v14 import inverse_smooth
    sys.path.insert(0,str(Path(__file__).resolve().parent.parent));from spruce_actual_linked_needle_surface_r577 import tri_hits
    rr=(cache/'source-geometry-plan.json').read_bytes();assert H(rr)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';D=json.loads(rr);A=D['axis_records'];old=D['source_leaf_actors'];P=np.asarray(D['wood_vertices'],'f8');L=lookup(D);wr=(arch/'maple-v193-mature-source-wood.f64').read_bytes();tr=(arch/'maple-v193-mature-actual-leaf-subtree-transforms.json').read_bytes();assert H(wr)=='4c4f056f41bd3517d7c77c456df9854d38dc92e2ecea9271b13ee0c496ae472b' and H(tr)=='92bbe93a9ea78a0f9840805554349430fc48991eafe1d71a97cd56dc478d19ea';V=np.frombuffer(wr,'<f8').reshape(-1,3);trans=json.loads(tr);assert len(old)==len(trans)==1920
    rs=(physical/'leaf-actor-records.json').read_bytes();assert H(rs)=='8ac42f21b66d52a2445bf7e26d2585a1254953a02550c4972dfa619d700db66b';rec=json.loads(rs);pv=np.fromfile(physical/'leaf-vertices.f32','<f4').reshape(-1,3);pf=np.fromfile(physical/'leaf-faces.u32','<u4').reshape(-1,3)
    base=[];oldV=[];oldF=[];lo=[];hi=[];oldcache={};by={}
    for i,x in enumerate(old):
        q=rec[i];a,n=q['actual_vertex_offset'],q['actual_vertex_count'];f,m=q['actual_face_offset'],q['actual_face_count'];p=pv[a:a+n];fs=pf[f:f+m];assert H(p.astype('<f4').tobytes())==q['actual_vertex_sha256']and H(fs.astype('<u4').tobytes())==q['actual_face_sha256'];donor,faces=close_donor(p,fs);base.append((donor,faces));r=trans[i];R=np.asarray(r['actual_leaf_rigid_subtree_rotation']);seat=r['actual_prior_corrected_host_vertex'];q=donor
        if i<8:
            a=A[x['host_axis']];j=x['host_station'];ids=np.asarray([L[a['id']][j,k]for k in range(a['sides'])]);r0=unit(P[x['host_mesh_index']]-P[ids].mean(0));r1=unit(P[seat]-P[ids].mean(0));q=q@rot(r0,r1).T
        Q=V[seat]+q@R.T;oldV.append(Q);oldF.append(faces);lo.append(Q.min(0));hi.append(Q.max(0));by[(x['host_axis'],x['host_station'],x['host_source_side'])]=i
    lo=np.asarray(lo);hi=np.asarray(hi);wood=mesh(V,[tuple(x)for x in D['wood_faces']]);owners=np.asarray(D['wood_face_owner'],'i4');new=[];newcache=[];newlo=[];newhi=[];holds=[];tests=0;attempts=0;accepted_pairs=0;minimum=math.inf
    for a in A:
        if a['role']!='young lateral twig':continue
        host=a['id'];source_u=np.asarray(a['source_U']);cent=np.asarray(a['source_centerline']);R=np.asarray(trans[by[host,2,1]]['actual_leaf_rigid_subtree_rotation']);assert len(cent)==9
        for j in (3,5,7):
            # Original old pairs at even rings are retained; true previously
            # unoccupied opposite ring vertices alternate quarter turn 3/7.
            pair=[]
            for side,srcside in ((3,1),(7,5)):
                oid=by[host,j-1,srcside];x=old[oid];seat=L[host][j,side];assert (host,j,side)not in by;origdonor,ff=base[oid];r0=unit(P[x['host_mesh_index']]-cent[j-1]);r1=unit(P[seat]-cent[j]);Q=frame(source_u[j],r1)@frame(source_u[j-1],r0).T;assert np.max(np.abs(Q@Q.T-np.eye(3)))<1e-12
                source_birth=float(a['birth']+a['extension']*inverse_smooth(np.asarray(a['source_station_fraction'][j]))+.12);root=V[seat];radial=unit((P[seat]-cent[j])@R.T);v0=origdonor@Q.T@R.T;pair.append(dict(host=host,station=j,side=side,host_vertex=seat,old_donor_id=oid,root=root,radial=radial,local=v0,faces=ff,source_birth=source_birth,day_offset=float(x['day_offset']+(j%3-1)*.4),old_blade_length_m=x['blade_length_m'],old_petiole_length_m=x['petiole_length_m']))
            accepted=None;initial=[];last=[]
            # Anatomically modest petiole articulation only, true source root
            # unchanged, paired quarter-turn node never moved/deleted. New
            # alternate pair posture considered against all old actual obstacles.
            for angle in (0.,12.,-12.,24.,-24.):
                cand=[];result=[];attempts+=1
                for z in pair:
                    v=z['root']+z['local']@around(z['radial'],math.radians(angle)).T;M=mesh(v,z['faces']);assert np.linalg.norm(v[:6].mean(0)-z['root'])<1e-10;rr,n=hits(M,wood,tri_hits,owners,host);tests+=n
                    if rr:result.append(('wood',z['side'],rr));break
                    ids=np.flatnonzero(np.all(hi>=M['lo'],axis=1)&np.all(lo<=M['hi'],axis=1));block=False
                    for i in ids:
                        i=int(i)
                        if i not in oldcache:oldcache[i]=mesh(oldV[i],oldF[i])
                        rr,n=hits(M,oldcache[i],tri_hits);tests+=n
                        if rr:result.append(('existing_leaf',z['side'],i,rr));block=True;break
                    if block:break
                    if newlo:
                        nl=np.asarray(newlo);nh=np.asarray(newhi);ids=np.flatnonzero(np.all(nh>=M['lo'],axis=1)&np.all(nl<=M['hi'],axis=1))
                        for i in ids:
                            rr,n=hits(M,newcache[i],tri_hits);tests+=n
                            if rr:result.append(('new_peer',z['side'],new[i]['id'],rr));block=True;break
                    if block:break
                    cand.append(M)
                if len(cand)==2 and not result:
                    rr,n=hits(cand[0],cand[1],tri_hits);tests+=n
                    if rr:result.append(('opposed_pair',rr))
                if not result and len(cand)==2:accepted=(angle,cand);break
                if angle==0:initial=result
                last=result
                # Explicit upper bound on exact source contacts; no rerun or
                # splitting if breached. Preserve all actual completed data.
                if tests>15_000_000:raise RuntimeError('V196 exact source cap15m breached; no partial source acceptance')
            if accepted is None:
                hold=dict(host=host,station=j,first_hold=initial,last_hold=last);holds.append(hold);append_file(held_checkpoint,hold);continue
            angle,cand=accepted;accepted_pairs+=1
            for z,M in zip(pair,cand):
                i=1920+len(new);source=dict(id=i,host_axis=host,host_station=j,host_source_side=z['side'],host_mesh_index=z['host_vertex'],original_donor_id=z['old_donor_id'],actual_mature_arch_root=z['root'].tolist(),source_birth_age=z['source_birth'],day_offset=z['day_offset'],same_original_blade_length_m=z['old_blade_length_m'],same_original_petiole_length_m=z['old_petiole_length_m'],petiole_roll_degrees=angle,vertices=(M['vertices']-z['root']).tolist(),faces=M['faces'])
                new.append(source);append_file(checkpoint,source);newcache.append(M);newlo.append(M['lo']);newhi.append(M['hi'])
        if host%20==0:print('host',host,'accepted pairs',accepted_pairs,'held',len(holds),'narrow',tests,flush=True)
    assert accepted_pairs+len(holds)==720 and len(new)==2*accepted_pairs
    # All accepted new pairs passed against actual full wood + all old closed
    # source obstacles and earlier new direct peers; no unaccepted actor hidden.
    source=raw(new);read=[json.loads(x)for x in checkpoint.read_bytes().splitlines()];assert raw(read)==source;assert raw([json.loads(x)for x in held_checkpoint.read_bytes().splitlines()])==raw(holds);(out/'maple-actual-decussate-nodes-v1961-source.json').write_bytes(source);q=dict(scope='actual new opposed decussate node pairs independently physically source-qualified against actual V193 woody and V17-derived closed needle/leaf obstacles. Old V185 exact compact contact not claimed, no lifecycle or native/art acceptance.',actual_prior_arch_wood_sha256=H(wr),actual_prior_arch_leaf_transform_sha256=H(tr),actual_old_adult_actors=1920,actual_original_twig_hosts=240,actual_new_opposite_pair_candidates=720,actual_new_opposite_pairs_accepted=accepted_pairs,actual_new_leaf_actors=len(new),actual_held_pair_count=len(holds),actual_held_rows=holds,actual_posture_attempts=attempts,actual_narrow_triangle_candidates=tests,actual_new_source_sha256=H(source),actual_new_source_bytes=len(source),durable_accepted_pair_checkpoint_sha256=H(checkpoint.read_bytes()),durable_held_pair_checkpoint_sha256=H(held_checkpoint.read_bytes()),prior_V196_final_typed_serializer_hold_preserved=True,original_adult_actors_unchanged=True,prior_V189_full_crown_hold_unchanged=True)
    (out/'maple-actual-decussate-nodes-v1961-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_held_rows'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('src','cache','physical','arch','out')];a=p.parse_args();main(a.src,a.cache,a.physical,a.arch,a.out)
