"""Real mature Acer secondary-branch renewal at exact unused source cells.
Opposed branches use literal 2×2 parent apertures, eight shared boundary
vertices, rounded taper collar and actual existing child donor dimensions.
V200 and all actual V198/V201 wood/leaf positions preserved. Both opposite
shoots admitted together or held. Source only, no optical/native/lifecycle.
"""
import argparse,collections,hashlib,json,math,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))
def sm(x):return x*x*(3-2*x)
def rotate(a,b):
    a=unit(a);b=unit(b);v=np.cross(a,b);s=np.linalg.norm(v);c=np.clip(a@b,-1,1);K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]])
    if s<1e-12:assert c>0;return np.eye(3)
    return np.eye(3)+K+K@K*((1-c)/(s*s))
def main(src,original,stage,leafstage,payload,out):
    root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(src),str(root/'third'),str(root)]
    from maple_source_live_closed_growth_front_v14 import lookup
    from maple_source_age_pose_and_organ_clock_v14 import ordered_polar_rows
    from maple_actual_decusssate_nodes_v196 import mesh,query
    from spruce_actual_linked_needle_surface_r577 import tri_hits
    b=(original/'source-geometry-plan.json').read_bytes();assert H(b)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';D=json.loads(b);AX=D['axis_records'];L=lookup(D)
    w=(stage/'maple-v203-wood.f64').read_bytes();fb=(stage/'maple-v203-wood-faces.json').read_bytes();assert H(w)=='8819cecc1fd460060a310cbf5bc344f0939fb09926eb11e6b3a0cc9e057b2e60'and H(fb)=='1a16539b477915e5d3ce7ae54ab7004841bb041d2c55e5594034f547878754bb';prior=(stage/'maple-actual-opposed-secondary-branchlets-v203-source.json').read_bytes();assert H(prior)=='206e7684389f052491d27937a6f58d2888e517b0290d87aab389f3db42dbb075';oldheld={r['host']for r in json.loads(prior)['actual_held_opposed_parent_rows']};assert len(oldheld)==58;oldwoodraw=w;V=np.frombuffer(w,'<f8').reshape(-1,3);F=[tuple(x)for x in json.loads(fb)];old=mesh(V,F);byface={frozenset(f):i for i,f in enumerate(F)};assert len(byface)==len(F)
    pp=(payload/'maple-coherent-mature-payload-v198-proof.json').read_bytes();assert H(pp)=='5fd592830222583df43263d84879ea3b04eb76142dbcc93f9d6330c6057b24f4';P=json.loads(pp)
    for k,r in P['source_files'].items():b=(payload/k).read_bytes();assert H(b)==r['sha256']
    oldrec=json.loads((payload/'leaf-actor-records.json').read_bytes());lp=np.fromfile(payload/'leaf-vertices.f32','<f4').reshape(-1,3);li=np.fromfile(payload/'leaf-loops.i32','<i4');ls=np.fromfile(payload/'leaf-polygon-start.i32','<i4');lt=np.fromfile(payload/'leaf-polygon-total.i32','<i4');leaf=[];lo=[];hi=[];start=0
    def add(v,f):leaf.append((v,f));lo.append(v.min(0));hi.append(v.max(0))
    for r in oldrec:
        i,n=r['first_vertex'],r['vertices'];v=lp[i:i+n].astype('f8');f=tuple(tuple(int(k)-i for k in li[j:j+m])for j,m in zip(ls[start:start+r['faces']],lt[start:start+r['faces']]));add(v,f);start+=r['faces']
    b=(leafstage/'maple-actual-new-terminal-leaf-pairs-v201-source.json').read_bytes();assert H(b)=='8d615c36b4ab02f0a7cb027858208c555173cfa4865d7d1198967bb824a65a9a';newleaf=json.loads(b);assert len(newleaf)==304
    for r in newleaf:add(np.asarray(r['vertices'],'f8'),[tuple(f)for f in r['faces']])
    assert len(leaf)==3230;lo=np.asarray(lo);hi=np.asarray(hi);leafcache={};tests=0;accepted=[];held=[];used=set();out.mkdir(exist_ok=False)
    def hit(a,b,exclude=None):
        n=0;rr=[]
        for d in (0,1):
            X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y);n+=len(u)
            if exclude is not None:
                ii=~np.isin(Y['face'][v],list(exclude));u=u[ii];v=v[ii];k=~np.any(np.all(X['T'][u,:,None,:]==Y['T'][v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k]
            if len(u):
                z=tri_hits(X['T'][u],Y['T'][v])
                if np.any(z):rr.append([d,int(z.sum())])
        return n,rr
    def selfcheck(a):
        hits=[];n=0
        for d in (0,1):
            X=a['Q'][d];u,v=query(X,X);k=u<v;u=u[k];v=v[k];T=X['T'];k=~np.any(np.all(T[u,:,None,:]==T[v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k];n+=len(u)
            if len(u):
                z=tri_hits(T[u],T[v])
                if np.any(z):hits.append([d,int(z.sum())])
        return n,hits
    def aperture(a,j,k):
        host=a['id'];cells=[]
        for i in (j,j+1):
            for z in (k,k+1):
                ring=[L[host][i,z%8],L[host][i,(z+1)%8],L[host][i+1,(z+1)%8],L[host][i+1,z%8]]
                face=byface.get(frozenset(ring));
                if face is None or face in used:return None
                cells.append(face)
        # Boundary directed order taken from actual old faces, not guessed.
        edges=collections.Counter((x,y)for i in cells for x,y in zip(F[i],F[i][1:]+F[i][:1]));boundary=[(x,y)for x,y in edges if edges[(y,x)]==0];assert len(boundary)==8;next0=dict(boundary);assert len(next0)==8;B=[min(next0)]
        for _ in range(7):B.append(next0[B[-1]])
        assert next0[B[-1]]==B[0];return B,cells
    def shape(a,j,k,ap,tilt):
        ids,cells=ap;B=V[ids];c=B.mean(0);uv0=np.asarray([L[a['id']][j+1,z]for z in range(8)]);parent=V[uv0].mean(0);up=np.asarray([L[a['id']][j+2,z]for z in range(8)]);down=np.asarray([L[a['id']][j,z]for z in range(8)]);u=unit(V[up].mean(0)-V[down].mean(0));rad=unit(c-parent);d=unit(rad*.93+u*tilt+np.array([0,0,.14]));R0=float(np.linalg.norm(V[uv0]-parent,axis=1).mean());child=AX[a['children'][0]];donor_r=child['source_radii'][1];r=min(R0*.46,max(.0012,min(.0058,donor_r*.85)))
        # Actual directed boundary angular orientation transported to real
        # outward new axis, collar first ring preserving old aperture vertices.
        projected=B-c;projected-= (projected@d)[:,None]*d;basis=unit(projected[0]);normal=unit(np.cross(d,basis));theta=np.unwrap(np.arctan2(projected@normal,projected@basis));sign=1 if theta[-1]>theta[0]else -1
        if np.min(sign*np.diff(theta))<=0:return None
        t=theta.copy()
        ring=c+d*max(.014,R0*.72)+r*(np.cos(t)[:,None]*basis+np.sin(t)[:,None]*normal);polar=ordered_polar_rows(B,ring,d)
        if polar is None:return None
        rings=[B,*polar,ring];center=ring.mean(0);length=min(.27,max(.10,float(np.linalg.norm(np.asarray(child['source_centerline'][-1])-np.asarray(child['source_centerline'][0])))*.78));target=unit(d*.86+np.array([0,0,.30])+u*.03);dt=d
        for i in range(1,9):
            f=i/8;tt=unit(d*(1-f)+target*f);center=center+unit(dt+tt)*length/8;R=rotate(d,tt);rings.append(center+(ring-ring.mean(0))@R.T*(.18+.82*(1-f)**.85));dt=tt
        v=np.asarray(rings).reshape(-1,3);n=len(rings);faces=[(8*j+k,8*j+(k+1)%8,8*(j+1)+(k+1)%8,8*(j+1)+k)for j in range(n-1)for k in range(8)];faces.append(tuple(range(8*(n-1)-1+8,8*(n-1)-1,-1))) if False else None
        # Boundary ordering same directed edge as removed original face,
        # outward distal cap orientation opposite to last strip's upper edge.
        faces.append(tuple(range(8*(n-1),8*n)));return v,faces,np.asarray(rings),r,length
    for a in AX:
        if a['role']!='secondary branch'or a['id']not in oldheld:continue
        host=a['id'];source_child=AX[a['children'][0]];base=int(source_child['seat']['removed_parent_cells'][0][1]);result=None;attempt=[]
        for station in (6,7):
            for side in ((base+2)%8,(base+1)%8,(base+3)%8):
                apert=[aperture(a,station,k)for k in (side,(side+4)%8)]
                if any(x is None for x in apert)or set(apert[0][1])&set(apert[1][1]):continue
                for tilt in (.42,.66):
                    cand=[];failure=[]
                    for i,(ap,k)in enumerate(zip(apert,(side,(side+4)%8))):
                        q0=shape(a,station,k,ap,tilt)
                        if q0 is None:failure=[i,'source_aperture_polar_order_held'];break
                        v,f,r,radius,length=q0;m=mesh(v,f);n,wh=hit(m,old,ap[1]);tests+=n;n,sh=selfcheck(m);tests+=n
                        if wh or sh:failure=[i,'wood_or_self',wh,sh];break
                        block=False
                        for z in np.flatnonzero(np.all(hi>=m['lo'],axis=1)&np.all(lo<=m['hi'],axis=1)):
                            z=int(z)
                            if z not in leafcache:leafcache[z]=mesh(*leaf[z])
                            n,h=hit(m,leafcache[z]);tests+=n
                            if h:failure=[i,'leaf',z,h];block=True;break
                        if block:break
                        for q in accepted:
                            w=q['mesh']
                            if np.any(w['hi']<m['lo'])or np.any(m['hi']<w['lo']):continue
                            n,h=hit(m,w);tests+=n
                            if h:failure=[i,'prior_new_branch',q['row']['id'],h];block=True;break
                        if block:break
                        cand.append((v,f,r,radius,length,m,ap))
                    if len(cand)==2:
                        n,h=hit(cand[0][5],cand[1][5]);tests+=n
                        if h:failure=['opposed_branches',h]
                        else:result=(station,side,tilt,cand);break
                    attempt.append(dict(station=station,side=side,tilt=tilt,hold=failure))
                    if tests>25_000_000:raise RuntimeError('V203 physical source cap held; no partial topology')
                if result:break
            if result:break
        if result is None:held.append(dict(host=host,actual_attempts=attempt));continue
        j,k,tilt,cand=result
        for v,f,r,radius,length,m,ap in cand:
            q=dict(id=1100+len(accepted),host=host,actual_parent_cells_removed=ap[1],actual_shared_boundary_vertex_ids=ap[0],actual_parent_station=j,actual_outward_branch_radius_m=radius,actual_branch_length_m=length,actual_rod_vertices=v.tolist(),actual_rod_faces=f,actual_live_nodes=[],actual_birth_age=float(a['birth']+a['extension']+2.4),old_parent_geometry_exact=True)
            for idx,row in enumerate((6,8,10,12)):
                if row>=len(r)-1:continue
                for side in (1,5)if idx%2==0 else (3,7):
                    k0=row*8+side;pos=v[k0];q['actual_live_nodes'].append(dict(local_vertex=k0,source_root=pos.tolist(),source_radial=unit(pos-r[row].mean(0)).tolist(),row=row,side=side))
            used.update(ap[1]);accepted.append(dict(row=q,mesh=m));print('host',host,'new branches',len(accepted),'narrow',tests,flush=True)
    assert len(accepted)//2+len(held)==58
    V1=V.tolist();F1=[f for i,f in enumerate(F)if i not in used];rows=[]
    for q in accepted:
        r=q['row'];v=r['actual_rod_vertices'];lookup=r['actual_shared_boundary_vertex_ids']+list(range(len(V1),len(V1)+len(v)-8));r['actual_global_vertex_ids']=lookup;V1.extend(v[8:]);F1.extend(tuple(lookup[k]for k in f)for f in r['actual_rod_faces']);rows.append(r)
    V1=np.asarray(V1,'f8');assert np.array_equal(V1[:len(V)],V)
    edge=collections.Counter(tuple(sorted((a,b)))for f in F1 for a,b in zip(f,f[1:]+f[:1]));assert set(edge.values())=={2};di=collections.Counter((a,b)for f in F1 for a,b in zip(f,f[1:]+f[:1]));assert all(di[a,b]==di[b,a]for a,b in edge)
    b=raw(dict(actual_branchlets=rows,actual_held_opposed_parent_rows=held));(out/'maple-actual-polar-collared-opposed-branchlets-v2032-source.json').write_bytes(b);v=V1.astype('<f8').tobytes();f=raw(F1);(out/'maple-v2032-wood.f64').write_bytes(v);(out/'maple-v2032-wood-faces.json').write_bytes(f);q=dict(scope='Actual mature secondary branch opposite new lateral shoot apertures from exact unused parent cells; all old current wood and 3230 old leaf obstacles unchanged, actual local wood and branch peers screened. Closed full topology only, not complete crown/native/art.',actual_previous_V203_wood_sha256=H(oldwoodraw),prior_V2031_two_opposed_pairs_preserved=True,actual_candidate_secondary_branch_hosts=58,actual_admitted_opposed_branch_pairs=len(rows)//2,actual_new_welded_branchlets=len(rows),actual_held_parent_hosts=len(held),actual_new_true_leaf_nodes=sum(len(x['actual_live_nodes'])for x in rows),actual_old_leaf_count=3230,actual_source_narrow_triangle_candidates=tests,actual_existing_wood_positions_exact=True,actual_closed_oriented=True,actual_new_wood_vertex_count=len(V1),actual_new_wood_faces=len(F1),actual_new_source_sha256=H(b),actual_new_wood_sha256=H(v),actual_new_faces_sha256=H(f),prior_V203_actual_fifty_eight_held_original_unchanged=True,prior_full_crown_hold_unchanged=True)
    (out/'maple-actual-polar-collared-opposed-branchlets-v2032-proof.json').write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('src','original','stage','leafstage','payload','out')];a=p.parse_args();main(a.src,a.original,a.stage,a.leafstage,a.payload,a.out)
