"""Real fine axillary renewal at V1961 currently unoccupied true opposite
nodes. Each tiny source aperture is cut into a literal actual twig side face
and welded to parent annulus, actual old corner vertices unchanged.
Two opposite short tapered branchlets per admitted source node; actual current
wood/same shell/4268 old physical leaves/new peers screened. No generic crown
scaling, no native/global lifecycle/art claim.
"""
import argparse,collections,hashlib,json,math,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))
def rotate(a,b):
    a=unit(a);b=unit(b);v=np.cross(a,b);s=np.linalg.norm(v);c=float(np.clip(a@b,-1,1));K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]])
    if s<1e-12:assert c>0;return np.eye(3)
    return np.eye(3)+K+K@K*((1-c)/(s*s))
def main(src,original,oldproof,stage,payload,out):
    root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(src),str(root/'third'),str(root)]
    from maple_source_live_closed_growth_front_v14 import lookup
    from maple_source_age_pose_and_organ_clock_v14 import ordered_polar_rows
    from maple_actual_decusssate_nodes_v196 import mesh,query
    from spruce_actual_linked_needle_surface_r577 import tri_hits
    b=(original/'source-geometry-plan.json').read_bytes();assert H(b)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';D=json.loads(b);AX=D['axis_records'];L=lookup(D)
    p=oldproof.read_bytes();assert H(p)=='aaf5b6c6bc6fe9c723f4e8dce7f1d6c94c4490de32c9e23223baafe699ccc7b5';q=json.loads(p);assert q['actual_admitted_fine_branchlets']==380
    candidates=[]
    # New biologically authored opposite renewal nodes (not historical leaf nodes)
    # between existing true child seats on each real mature secondary axis.
    for a in AX:
        if a['order']!=2:continue
        host=a['id'];occupied={int(cell[0]) for k in a['children'] for cell in AX[k]['seat']['removed_parent_cells']}
        stations=[j for j in range(3,len(a['mesh_rings'])-3,2) if not any(abs(j-k)<=1 for k in occupied)]
        for j in stations:candidates.append(dict(host=host,station=j))
    assert candidates
    w=(stage/'maple-v210-wood.f64').read_bytes();fb=(stage/'maple-v210-wood-faces.json').read_bytes();assert H(w)=='f9227f77f6e94bce66c1aee622475d89dcca67b8f705650f6b26b43dac890997'and H(fb)=='94cd334881a5b71c1b39ee03c70415d959eb5d19d8453de5e54e03dd997e8cd4';V=np.frombuffer(w,'<f8').reshape(-1,3);F=[tuple(x)for x in json.loads(fb)];wood=mesh(V,F);byface={frozenset(f):i for i,f in enumerate(F)};assert len(byface)==len(F)
    pp=(payload/'maple-coherent-mature-payload-v245-proof.json').read_bytes();assert H(pp)=='3def4f5408862c46ecddc0ac3738a6ecbcd787317429f3fb64eba5491e0fc081';P=json.loads(pp)
    for k,r in P['source_files'].items():b=(payload/k).read_bytes();assert H(b)==r['sha256']
    rec=json.loads((payload/'leaf-actor-records.json').read_bytes());lp=np.fromfile(payload/'leaf-vertices.f32','<f4').reshape(-1,3);li=np.fromfile(payload/'leaf-loops.i32','<i4');ls=np.fromfile(payload/'leaf-polygon-start.i32','<i4');lt=np.fromfile(payload/'leaf-polygon-total.i32','<i4');leaf=[];lo=[];hi=[];start=0
    for r in rec:
        i,n=r['first_vertex'],r['vertices'];v=lp[i:i+n].astype('f8');f=tuple(tuple(int(k)-i for k in li[j:j+m])for j,m in zip(ls[start:start+r['faces']],lt[start:start+r['faces']]));leaf.append((v,f));lo.append(v.min(0));hi.append(v.max(0));start+=r['faces']
    assert len(leaf)==4268;lo=np.asarray(lo);hi=np.asarray(hi);lc={};accepted=[];held=[];used=set();tests=0;out.mkdir(exist_ok=False)
    def hit(a,b,exclude=None):
        n=0;h=[]
        for d in (0,1):
            X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y);n+=len(u)
            if exclude is not None:
                k=Y['face'][v]!=exclude;u=u[k];v=v[k];k=~np.any(np.all(X['T'][u,:,None,:]==Y['T'][v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k]
            if len(u):
                z=tri_hits(X['T'][u],Y['T'][v]);
                if np.any(z):h.append([d,int(z.sum())])
        return n,h
    def selfcheck(a):
        n=0;rr=[]
        for d in (0,1):
            X=a['Q'][d];u,v=query(X,X);k=u<v;u=u[k];v=v[k];T=X['T'];k=~np.any(np.all(T[u,:,None,:]==T[v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k];n+=len(u)
            if len(u):
                z=tri_hits(T[u],T[v]);
                if np.any(z):rr.append([d,int(z.sum())])
        return n,rr
    def make(host,station,side,tilt):
        ids=[L[host][station,side%8],L[host][station,(side+1)%8],L[host][station+1,(side+1)%8],L[host][station+1,side%8]];i=byface.get(frozenset(ids))
        if i is None or i in used:return None
        oldids=list(F[i]);C=V[ids];O=V[oldids];a=AX[host];rc=V[[L[host][station,j]for j in range(8)]].mean(0);rn=V[[L[host][station+1,j]for j in range(8)]].mean(0);axis=unit(rn-rc);rad=unit(C[0]-rc);radius=float(np.linalg.norm(C[0]-rc));axlen=float(np.linalg.norm(rn-rc));width=float(np.linalg.norm(C[1]-C[0]))
        if min(radius,width,axlen)<1e-5:return None
        # Physically sized aperture at real currently unused axillary socket.
        # New local stem diameter proportional to actual parent radius; old
        # old woody side skin around hole retained as a literal annulus.
        r=min(.0030,max(.00046,radius*.19));du=min(.66,2.2*r/width);dv=min(.33,2.8*r/axlen);cu=min(.75,max(.25,du*.6));cv=min(.48,max(.16,dv*.7));u0=cu-du/2;u1=cu+du/2;v0=cv-dv/2;v1=cv+dv/2
        def xy(u,v):return C[0]*(1-u)*(1-v)+C[1]*u*(1-v)+C[2]*u*v+C[3]*(1-u)*v
        B=np.asarray([xy(u0,v0),xy(u1,v0),xy(u1,v1),xy(u0,v1)]);B=B[[ids.index(x)for x in oldids]];root=B.mean(0);d=unit(rad*.93+axis*tilt+np.array([0,0,.12]));BB=np.asarray([x for i,b in enumerate(B)for x in (b,(b+B[(i+1)%4])*.5)]);proj=BB-root;proj-=(proj@d)[:,None]*d;u=unit(proj[0]);n=unit(np.cross(d,u));theta=np.unwrap(np.arctan2(proj@n,proj@u));sign=1 if theta[-1]>theta[0]else -1
        if np.min(sign*np.diff(theta))<=0:return None
        ring=root+d*max(.0022,radius*.82)+r*(np.cos(theta)[:,None]*u+np.sin(theta)[:,None]*n);pol=ordered_polar_rows(BB,ring,d)
        if pol is None:return None
        rr=[BB,*pol,ring];center=ring.mean(0);length=min(.340,max(.125,axlen*3.15));target=unit(d*.88+np.array([0.,0.,.17]));prev=d
        for j in range(1,9):
            t=j/8;T=unit(d*(1-t)+target*t);center+=unit(prev+T)*length/8;R=rotate(d,T);rr.append(center+(ring-ring.mean(0))@R.T*(.18+.82*(1-t)**.85));prev=T
        rr=np.asarray(rr);v=np.concatenate((O,rr.reshape(-1,3)));F0=[(i,(i+1)%4,4+(2*i+2)%8,4+(2*i+1)%8,4+2*i)for i in range(4)];F0.extend((4+8*j+k,4+8*j+(k+1)%8,4+8*(j+1)+(k+1)%8,4+8*(j+1)+k)for j in range(len(rr)-1)for k in range(8));F0.append(tuple(range(4+8*(len(rr)-1),4+8*len(rr))));return i,oldids,v,F0,rr,r,length,[[u0,v0],[u1,v1]]
    for c in candidates:
        host=c['host'];station=c['station'];result=None;attempt=[]
        for side in ((3 if station%4==3 else 1),(2 if station%4==3 else 0),(4 if station%4==3 else 2)):
            for tilt in (.38,.68):
                pair=[];fail=[]
                for i,s in enumerate((side,(side+4)%8)):
                    q=make(host,station,s,tilt)
                    if q is None:fail=[i,'physical_axil_chart_or_aperture_held'];break
                    oldface,ids,v,f,rr,radius,length,uv=q;m=mesh(v,f);n,h=hit(m,wood,oldface);tests+=n;n,h2=selfcheck(m);tests+=n
                    if h or h2:fail=[i,'wood_self',h,h2];break
                    block=False
                    for k in np.flatnonzero(np.all(hi>=m['lo'],axis=1)&np.all(lo<=m['hi'],axis=1)):
                        k=int(k)
                        if k not in lc:lc[k]=mesh(*leaf[k])
                        n,z=hit(m,lc[k]);tests+=n
                        if z:fail=[i,'physical_leaf',k,z];block=True;break
                    if block:break
                    for a in accepted:
                        x=a['mesh']
                        if np.any(x['hi']<m['lo'])or np.any(m['hi']<x['lo']):continue
                        n,z=hit(m,x);tests+=n
                        if z:fail=[i,'new_peer_branch',a['row']['id'],z];block=True;break
                    if block:break
                    pair.append((q,m))
                if len(pair)==2:
                    n,h=hit(pair[0][1],pair[1][1]);tests+=n
                    if h:fail=['opposed_peer',h]
                    else:result=(side,tilt,pair);break
                attempt.append(dict(side=side,tilt=tilt,hold=fail))
                if tests>15_000_000:raise RuntimeError('V210 exact current source cap held')
            if result:break
        if result is None:held.append(dict(host=host,station=station,attempts=attempt));continue
        side,tilt,pair=result
        for i,(q,m) in enumerate(pair):
            oldface,ids,v,f,rr,radius,length,uv=q;row=dict(id=3100+len(accepted),host=host,actual_source_node=station,actual_new_axil_side=(side+4*i)%8,actual_old_parent_face_removed=oldface,actual_shared_parent_original_corner_ids=ids,actual_source_aperture_uv=uv,actual_source_shoot_radius_m=radius,actual_source_shoot_length_m=length,actual_vertices=v.tolist(),actual_faces=f,actual_new_leaf_nodes=[],actual_birth_age=float(AX[host]['birth']+AX[host]['extension']+4.2))
            for k,j in enumerate((6,8,10)):
                for z in (1,5)if k%2==0 else (3,7):
                    idx=4+j*8+z;pos=v[idx];row['actual_new_leaf_nodes'].append(dict(local_vertex=idx,row=j,side=z,source_root=pos.tolist(),source_radial=unit(pos-rr[j].mean(0)).tolist()))
            used.add(oldface);accepted.append(dict(row=row,mesh=m))
        if len(accepted)%20==0:print('actual new fine axillary branchlets',len(accepted),'held',len(held),'narrow',tests,flush=True)
    assert len(accepted)//2+len(held)==len(candidates)
    V1=V.tolist();F1=[f for i,f in enumerate(F)if i not in used];rows=[]
    for q in accepted:
        r=q['row'];v=r['actual_vertices'];I=r['actual_shared_parent_original_corner_ids']+list(range(len(V1),len(V1)+len(v)-4));assert np.array_equal(V[I[:4]],np.asarray(v[:4]));V1.extend(v[4:]);F1.extend(tuple(I[k]for k in f)for f in r['actual_faces']);r['actual_global_vertex_ids']=I;rows.append(r)
    V1=np.asarray(V1,'f8');assert np.array_equal(V1[:len(V)],V);ed=collections.Counter(tuple(sorted((a,b)))for f in F1 for a,b in zip(f,f[1:]+f[:1]));assert set(ed.values())=={2};d=collections.Counter((a,b)for f in F1 for a,b in zip(f,f[1:]+f[:1]));assert all(d[a,b]==d[b,a]for a,b in ed)
    data=raw(dict(actual_fine_branchlets=rows,actual_held_nodes=held));vv=V1.astype('<f8').tobytes();ff=raw(F1);(out/'maple-actual-interstitial-secondary-renewal-v247-source.json').write_bytes(data);(out/'maple-v247-wood.f64').write_bytes(vv);(out/'maple-v247-wood-faces.json').write_bytes(ff);q=dict(scope='New explicitly authored small opposite renewal nodes between actual original secondary branch child seats. Physically welded tapering new lateral shoots on literal unoccupied parent faces; exact previous V210 wood and 4268 current leaf bodies unchanged. Current wood/self/leaf/peer geometries checked; no historical node identity or native/global biological/art claim.',actual_prior_v210_proof_sha256=H(p),actual_prior_V210_wood_sha256=H(w),actual_candidate_opposite_nodes=len(candidates),actual_admitted_opposite_fine_branch_pairs=len(rows)//2,actual_admitted_fine_branchlets=len(rows),actual_held_node_pairs=len(held),actual_new_true_leaf_nodes=sum(len(x['actual_new_leaf_nodes'])for x in rows),actual_source_narrow_candidates=tests,actual_original_wood_positions_exact=True,actual_full_closed_oriented=True,actual_full_wood_vertices=len(V1),actual_full_wood_faces=len(F1),actual_new_source_sha256=H(data),actual_new_wood_sha256=H(vv),actual_new_faces_sha256=H(ff),prior_full_crown_hold_unchanged=True)
    (out/'maple-actual-interstitial-secondary-renewal-v247-proof.json').write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('src','original','oldproof','stage','payload','out')];a=p.parse_args();main(a.src,a.original,a.oldproof,a.stage,a.payload,a.out)
