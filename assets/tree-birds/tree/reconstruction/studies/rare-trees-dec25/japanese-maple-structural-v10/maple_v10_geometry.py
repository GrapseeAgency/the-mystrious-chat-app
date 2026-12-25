"""Maple V10 source-only cambium seat/contour/root/understory refinement.
Exact V9.1 stored poses remain the authority. Restore only the two actual
mature engulfed optional side shoots; keep their original rooted juvenile tubes.
Add a real 22-station contour at the measured required fork, with all original
support vertices and the existing four interior loft loops untouched.
"""
import math,hashlib,json,collections
import numpy as np
def H(x):return hashlib.sha256(x).hexdigest()
def f32(x):return np.asarray(x,dtype='<f4').tobytes()
RESTORE=(35,89);FORK=6
def topology(P,L,skin):
    F=P['faces'];gone={v for i in RESTORE for loop in P['grafts'][i]['loops']for v in loop}
    oldstrip=skin.zipper(P['grafts'][FORK]['boundary'],P['grafts'][FORK]['loops'][0]);assert len(oldstrip)==28 and set(oldstrip)<=set(F)
    kept=[f for f in F if not set(f)&gone and f not in set(oldstrip)]
    removed=len(F)-len(kept);added=[];notes={}
    for i in RESTORE:
        g=P['grafts'][i];assert not g['required_leader_redirect']and i not in P['welds'];p=g['parent'];po,n,s=L[p];off,nc,sc=L[i]
        faces=[]
        for j in range(g['parent_j0'],g['parent_j1']):
            for k in range(g['parent_k0'],g['parent_k0']+g['parent_angular_faces']):
                a,b=k%s,(k+1)%s;faces.append((po+j*s+a,po+j*s+b,po+(j+1)*s+b,po+(j+1)*s+a))
        outer=len(faces)
        for j in range(g['join']):
            for k in range(sc):
                l=(k+1)%sc;faces.append((off+j*sc+k,off+j*sc+l,off+(j+1)*sc+l,off+(j+1)*sc+k))
        faces.append(tuple(reversed(range(off,off+sc))))
        assert set(faces).isdisjoint(F)and len(set(faces))==len(faces)
        notes[i]=dict(parent=p,actual_restored_parent_cells=outer,actual_original_proximal_child_cells=g['join']*sc,actual_original_inner_cap_sides=sc,source_old_loft_vertex_indices=sorted(v for loop in g['loops']for v in loop),replacement_faces=faces)
        added+=faces
    g=P['grafts'][FORK];B=g['boundary'];U=g['loops'][0];assert len(B)==22 and len(U)==8
    Q=list(range(P['vertex_count'],P['vertex_count']+len(B)));added+=skin.zipper(B,Q)+skin.zipper(Q,U)
    R=kept+added
    edge=collections.Counter(tuple(sorted((a,b)))for f in R for a,b in zip(f,f[1:]+f[:1]));direction=collections.Counter((a,b)for f in R for a,b in zip(f,f[1:]+f[:1]))
    assert len(set(R))==len(R) and all(x==2 for x in edge.values())and all(direction[(a,b)]==direction[(b,a)]==1 for a,b in edge)
    assert removed==76 and len(added)==110 and len(R)==49915 and len(edge)==99685
    W=list(P['weights'])
    for k,v in enumerate(B):
        terms=collections.defaultdict(float)
        for x,a in P['weights'][v]:terms[x]+=.55*a
        for h,ww in skin.interp_weights(U,len(B),k):
            for x,a in P['weights'][h]:terms[x]+=.45*ww*a
        W.append(sorted((i,z)for i,z in terms.items()if z>1e-12));assert abs(sum(z for i,z in W[-1])-1)<1e-9
    assert len(W)==P['vertex_count']+22
    return dict(P,faces=R,weights=W,vertex_count=len(W),edge_count=len(edge),V10_restore=notes,V10_fork_contour=Q,V10_removed_faces=removed,V10_added_faces=len(added),V10_all_old_interior_fork_lofts_exact=True,V10_no_surface_boundary_edges=True)
def fork_contour(P,L,V,skin):
    g=P['grafts'][FORK];p=g['parent'];off,n,s=L[p];j0,j1,k0,w=g['parent_j0'],g['parent_j1'],g['parent_k0'],g['parent_angular_faces']
    uv=[(j0,k)for k in range(k0,k0+w+1)]+[(j,k0+w)for j in range(j0+1,j1+1)]+[(j1,k)for k in range(k0+w-1,k0-1,-1)]+[(j,k0)for j in range(j1-1,j0,-1)]
    uv=np.asarray(uv,'f8');assert uv.shape==(22,2)
    U=uv*.75+np.array(((j0+j1)/2,k0+w/2))*.25
    def patch(j,k):
        a=min(n-2,max(0,int(math.floor(j))));u=j-a;b=int(math.floor(k));t=k-b
        return V[off+a*s+b%s]*(1-u)*(1-t)+V[off+a*s+(b+1)%s]*(1-u)*t+V[off+(a+1)*s+b%s]*u*(1-t)+V[off+(a+1)*s+(b+1)%s]*u*t
    rim=np.asarray([patch(*v)for v in U]);target=np.asarray([skin.at_weights(V,skin.interp_weights(g['loops'][0],22,k))for k in range(22)])
    return .55*rim+.45*target
def root_surface(P,V,frame,grade,skin):
    root=P['root'];out=V.copy();base=V[root['base']];C=base.mean(0);R=skin.rad(base);grown=skin.smooth((frame-26)/322.);bottom=V[root['bottom']];outer=V[root['loops'][-1]]
    for j,loop in enumerate(root['loops']):
        u=(j+1)/root['rows']
        fade=skin.smooth(u/.20)*(1-skin.smooth((u-.85)/.15))
        if fade==0 or grown==0:continue
        for k,i in enumerate(loop):
            x,y,z=V[i];angle=math.atan2(y-C[1],x-C[0]);ridges=[]
            for h,(th,r) in enumerate(root['directions']):
                wid=.19+.055*(.5+.5*math.sin(h*1.91));bend=.07*math.sin(2.7*u+h*1.63)*u
                ridges.append(math.exp(-(skin.wrap(angle-th-bend)/wid)**2)*(.76+.24*r/.045))
            ridge=min(1.,max(ridges));curve=math.sin(math.pi*u)**1.3*(1-u)**1.4
            dz=R*grown*fade*(.25*ridge*curve-(.56*(1-ridge)**.85+.20*u)*u**.75)
            # A physical root plate retains positive thickness above the actual
            # existing lower closure. Narrow flanks enter soil, never invert
            # the buried volume. Root rim and outer tip coordinates are exact.
            ratio=np.linalg.norm(V[i,:2]-C[:2])/max(1e-12,np.linalg.norm(outer[k,:2]-C[:2]))
            ratio=min(1.,max(0.,float(ratio)));floor=float(bottom[2]*(1-ratio)+outer[k,2]*ratio)
            lower=min(float(z),floor+min(max(0.,float(z)-floor),max(.001, .07*R*(1-ratio))))
            out[i,2]=max(z+dz,lower)
    rootids=sum(root['loops'],[]);assert f32(out[:,0:2])==f32(V[:,0:2]) and f32(out[root['base']])==f32(V[root['base']]) and f32(out[root['loops'][-1]])==f32(V[root['loops'][-1]]) and f32(out[root['bottom']])==f32(V[root['bottom']])
    assert f32(out[:51512])==f32(V[:51512])
    def metrics(v):
        q=v[rootids];r=np.linalg.norm(q[:,:2]-C[None,:2],axis=1);h=np.asarray([z-grade(x,y)for x,y,z in q])
        lift=h>.005
        return dict(visible_above_5mm_count=int(np.sum(lift)),visible_above_20mm_count=int(np.sum(h>.02)),maximum_raised_root_shoulder_m=float(max(h)),maximum_visible_radius_m=float(max(r[lift],default=0.)),highest_outer_tip_above_grade_m=float(max(h[-64:])))
    old,new=metrics(V),metrics(out);assert new['highest_outer_tip_above_grade_m']==old['highest_outer_tip_above_grade_m'] and new['highest_outer_tip_above_grade_m']<-.0009
    if frame==366:
        assert old['visible_above_5mm_count']==716 and 390<=new['visible_above_5mm_count']<=470
        assert .075<new['maximum_raised_root_shoulder_m']<.10 and new['maximum_raised_root_shoulder_m']>old['maximum_raised_root_shoulder_m']
    return out,dict(old=old,new=new,maximum_local_root_Z_adjustment_m=float(np.max(np.abs(out-V))),original_shared_and_outer_ring_xyz_exact=True)
def pose(P,L,V,frame,grade,skin):
    old=V.copy();x,root=root_surface(P,V,frame,grade,skin);contour=fork_contour(P,L,V,skin);X=np.vstack([x,contour]).astype('<f4')
    assert X.shape==(P['vertex_count'],3)and np.isfinite(X).all()and f32(X[:51512])==f32(old[:51512])and f32(X[P['grafts'][FORK]['child_ring']])==f32(old[P['grafts'][FORK]['child_ring']])
    for g in P['grafts'].values():
        for loop in g['loops']:assert f32(X[loop])==f32(old[loop])
    return X,root
def grass(G,F,grade,oldgrass):
    # Original source bases and far blades stay real and persistent. Change
    # only the nearby 573 old spear-shaped laminae into younger, varied curved
    # leaves with a natural bent tip and the existing physical width/seat.
    G=np.asarray(G,dtype='<f4');assert G.shape==(41949,3) and len(F)==14365
    X=G.copy();selected=[];details=[];idx=34500
    for i in range(11500):
        p0,p1,tip=G[3*i:3*i+3].astype('f8');base=(p0+p1)*.5
        if np.linalg.norm(base[:2])>=1.75:continue
        selected.append(i);a=G[idx].astype('f8');b=G[idx+1].astype('f8');axis=skin_unit(b-a);W=np.linalg.norm(b-a)
        near=(a+b)*.5;assert np.linalg.norm(near-base)<1e-7
        h=tip[2]-base[2];seed=(i*.7548776662466927)%1.;local=.5+.24*math.sin(5.6*base[0]+3.7*base[1])+.20*math.sin(3.4*base[1]-1.6*base[0])
        ratio=np.clip(.57+.42*local+.20*(seed-.5),.48,.97)
        newh=h*ratio;horizontal=tip-base;horizontal[2]=0
        d=np.array((-axis[1],axis[0],0.));d*=1 if math.sin(i*1.73)>=0 else -1
        bend=d*(.22+.18*seed)*newh+axis*(.10*math.sin(i*2.1))*newh
        begin=idx
        for j in range(6):
            if j==0:continue
            u=j/6.;mid=base+horizontal*u**1.35+bend*u**2.4+np.array((0.,0.,newh*(u+.14*math.sin(math.pi*u))))
            width=W*(1-u)**.58
            X[begin+2*j]=mid-axis*width*.5;X[begin+2*j+1]=mid+axis*width*.5
        X[begin+12]=base+horizontal+bend+np.array((0.,0.,newh))
        assert f32(X[begin:begin+2])==f32(G[begin:begin+2])
        details.append(dict(i=i,old_h=float(h),new_h=float(newh),actual_bent_tip_m=float(np.linalg.norm(bend)),same_actual_root_seat=True))
        idx+=13
    assert len(selected)==573 and idx==len(G)and f32(X[:34500])==f32(G[:34500])
    assert all(q['new_h']<q['old_h']for q in details)
    return X,dict(actual_same_original_573_near_base_stations=True,actual_unchanged_far_source_triangles=10927,actual_unchanged_face_index_sha256=oldgrass.faces_hash(F),actual_old_vertices_sha256=H(f32(G)),actual_new_vertices_sha256=H(f32(X)),actual_height_old_range_m=[min(x['old_h']for x in details),max(x['old_h']for x in details)],actual_height_new_range_m=[min(x['new_h']for x in details),max(x['new_h']for x in details)],actual_max_new_tip_bend_m=max(x['actual_bent_tip_m']for x in details),source_ground_and_root_seats_untouched=True)
def skin_unit(v):
    return v/max(1e-15,float(np.linalg.norm(v)))
