"""V11 Japanese Maple: actual V10 source-supported fork/root/ground anatomy.
Only generated visible cambium and existing grass source rendering geometry
change. All 51,512 donor vertices, rooted source attachments, real clocks and
old V10 source remain intact. Source-only functions, no Blender launch.
"""
import math,hashlib,json,collections,random
import numpy as np
FORK=6;TS=(.13,.30,.50,.71,.88)
def H(b):return hashlib.sha256(b).hexdigest()
def f32(x):return np.asarray(x,dtype='<f4').tobytes()
def topology(P,skin):
    g=P['grafts'][FORK];B=g['boundary'];U=g['child_ring'];Q=P['V10_fork_contour']
    assert len(B)==22 and len(U)==8 and len(Q)==22 and len(g['loops'])==4 and g['required_leader_redirect'] and g['parent']==5
    oldrings=[B,Q]+g['loops']+[U];oldstrip=sum([skin.zipper(a,b)for a,b in zip(oldrings[:-1],oldrings[1:])],[]);oldset=set(oldstrip);assert oldset<=set(P['faces'])
    kept=[f for f in P['faces']if f not in oldset];N=P['vertex_count'];newrings=[B]+[list(range(N+j*22,N+(j+1)*22))for j in range(len(TS))]+[U]
    newstrip=sum([skin.zipper(a,b)for a,b in zip(newrings[:-1],newrings[1:])],[]);F=kept+newstrip
    edge=collections.Counter(tuple(sorted((a,b)))for f in F for a,b in zip(f,f[1:]+f[:1]));dire=collections.Counter((a,b)for f in F for a,b in zip(f,f[1:]+f[:1]))
    assert len(set(F))==len(F)and all(v==2 for v in edge.values())and all(dire[(a,b)]==dire[(b,a)]==1 for a,b in edge)
    # Only old generated collar faces disappear. The original parent boundary
    # and actual child original ring/after-join faces are identical.
    old_generated=set(Q+sum(g['loops'],[]))
    assert all(set(f)&old_generated for f in oldstrip) and not any(set(f)&old_generated for f in F)
    W=list(P['weights'])
    for t,r in zip(TS,newrings[1:-1]):
        for k in range(22):
            a=P['weights'][B[k]];b=collections.defaultdict(float)
            for v,z in skin.interp_weights(U,22,k):
                for src,w in P['weights'][v]:b[src]+=z*w
            W.append(skin.mix_weights(a,list(b.items()),t))
    assert len(W)==N+110 and all(abs(sum(w for i,w in x)-1)<1e-9 for x in W)
    return dict(P,faces=F,weights=W,vertex_count=len(W),edge_count=len(edge),V11_old_fork_rings=oldrings,V11_new_fork_rings=newrings,V11_old_fork_faces=oldstrip,V11_new_fork_faces=newstrip,V11_old_generated_fork_vertices=sorted(old_generated),V11_original_parent_boundary_and_actual_child_join_unchanged=True,V11_same_original_donor_vertices=51512)
def fork_pose(P,L,V,frame,skin):
    g=P['grafts'][FORK];B=g['boundary'];U=g['child_ring'];off,n,s=L[g['parent']];j0,j1,k0,w=g['parent_j0'],g['parent_j1'],g['parent_k0'],g['parent_angular_faces']
    uv=np.asarray([(j0,k)for k in range(k0,k0+w+1)]+[(j,k0+w)for j in range(j0+1,j1+1)]+[(j1,k)for k in range(k0+w-1,k0-1,-1)]+[(j,k0)for j in range(j1-1,j0,-1)],'f8');assert uv.shape==(22,2)
    def patch(j,k):
        a=min(n-2,max(0,int(math.floor(j))));u=j-a;b=int(math.floor(k));t=k-b
        return V[off+a*s+b%s]*(1-u)*(1-t)+V[off+a*s+(b+1)%s]*(1-u)*t+V[off+(a+1)*s+b%s]*u*(1-t)+V[off+(a+1)*s+(b+1)%s]*u*t
    pa=V[B];pb=np.array([skin.at_weights(V,skin.interp_weights(U,22,k))for k in range(22)])
    Uc=[i+L[FORK][2]for i in U];assert g['join']+1<L[FORK][1]
    pc=np.array([skin.at_weights(V,skin.interp_weights(Uc,22,k))for k in range(22)])
    t0=np.array([patch(*(uv[i]*.93+np.mean(uv,axis=0)*.07))-pa[i]for i in range(22)]);t1=pc-pb;dist=np.linalg.norm(pb-pa,axis=1)
    unit=lambda x:x/np.maximum(1e-15,np.linalg.norm(x,axis=1))[:,None]
    M0=unit(t0)*dist[:,None]*.45;M1=unit(t1)*dist[:,None]*.45
    def herm(t):return (2*t**3-3*t**2+1)*pa+(t**3-2*t**2+t)*M0+(-2*t**3+3*t**2)*pb+(t**3-t**2)*M1
    # At initial real sprout, progressively reparameterize the existing V10
    # collar. Its tiny prebirth shape is retained instead of generating an
    # adult saddle abruptly. Once the actual growing branch takes over,
    # the smooth parent/child tangents dominate. All five rows remain same IDs.
    gain=skin.smooth((frame-26)/38.)
    prior=[np.array([skin.at_weights(V,skin.interp_weights(r,22,k))for k in range(22)])for r in P['V11_old_fork_rings'][1:-1]]
    out=np.vstack([a*(1-gain)+herm(t)*gain for a,t in zip(prior,TS)])
    assert out.shape==(110,3) and np.isfinite(out).all()
    return out,gain
def rootshape(P,V,frame,grade,skin):
    root=P['root'];X=V.copy();B=V[root['base']];C=B.mean(0);R=skin.rad(B);outer=V[root['loops'][-1]];bottom=V[root['bottom']];grown=skin.smooth((frame-26)/322.)
    bs=np.stack([skin.at_weights(V,skin.interp_weights(root['base'],64,k))for k in range(64)])
    for j,loop in enumerate(root['loops']):
        u=(j+1)/root['rows']
        if u==1 or grown==0:continue
        for k,i in enumerate(loop):
            p=V[i];rad=math.hypot(p[0]-C[0],p[1]-C[1]);angle=math.atan2(p[1]-C[1],p[0]-C[0]);peaks=[]
            for h,(th,r)in enumerate(root['directions']):
                bend=.07*math.sin(2.7*u+h*1.63)*u;width=.22+.055*(.5+.5*math.sin(h*1.91))
                peaks.append(math.exp(-(skin.wrap(angle-th-bend)/width)**2)*(.76+.24*r/.045))
            winner=int(np.argmax(peaks));ridge=min(1.,max(peaks));curve=.04*grown*ridge*math.sin(math.pi*u)**1.7*math.sin(1.91*winner+.5)
            nx=C[0]+rad*math.cos(angle+curve);ny=C[1]+rad*math.sin(angle+curve);soil=grade(nx,ny)
            h0=float(bs[k,2]-grade(bs[k,0],bs[k,1]));hend=float(outer[k,2]-grade(outer[k,0],outer[k,1]));h=h0*(1-u)**(1.35+3.1*(1-ridge))+hend*u**1.45
            h+=.019*R*grown*ridge*math.sin(math.pi*u)*(1-u)**1.8
            blend=.90*grown*skin.smooth(u/.14)*(1-skin.smooth((u-.88)/.12));target=soil+h
            ratio=rad/max(1e-12,np.linalg.norm(outer[k,:2]-C[:2]));ratio=min(1.,max(0.,float(ratio)));floor=float(bottom[2]*(1-ratio)+outer[k,2]*ratio)
            lower=min(float(p[2]),floor+min(max(0.,float(p[2])-floor),max(.001,.07*R*(1-ratio))))
            X[i]=(nx,ny,max(p[2]*(1-blend)+target*blend,lower))
    assert f32(X[:51512])==f32(V[:51512]) and f32(X[root['base']])==f32(B) and f32(X[root['loops'][-1]])==f32(outer) and f32(X[root['bottom']])==f32(bottom)
    return X
def root_metrics(P,X,grade):
    root=P['root'];a=X[sum(root['loops'],[])];C=X[root['base']].mean(0);h=np.array([z-grade(x,y)for x,y,z in a]);r=np.linalg.norm(a[:,:2]-C[:2],axis=1)
    return dict(above5mm=int((h>.005).sum()),above20mm=int((h>.02).sum()),actual_shoulder_m=float(max(h)),highest_buried_tip_m=float(max(h[-64:])),actual_visible_radius_m=float(max(r[h>.005],default=0.)),ring_highest_above_grade_m=[float(x)for x in h.reshape(root['rows'],root['sides']).max(axis=1)])
def pose(P,L,V,frame,grade,skin):
    X=rootshape(P,V,frame,grade,skin);R,gain=fork_pose(P,L,V,frame,skin);Q=np.vstack([X,R]).astype('<f4')
    assert Q.shape==(P['vertex_count'],3)and f32(Q[:51512])==f32(V[:51512]) and f32(Q[P['grafts'][FORK]['child_ring']])==f32(V[P['grafts'][FORK]['child_ring']]) and np.isfinite(Q).all()
    # All prior V10 generated non-root/collar vertices remain exact.
    assert all(f32(Q[q])==f32(V[q])for q in P['V11_old_fork_rings'][1:-1])
    return Q,gain
def local_faces(F,strip):
    e=collections.defaultdict(list)
    for i,f in enumerate(F):
        for a,b in zip(f,f[1:]+f[:1]):e[tuple(sorted((a,b)))].append(i)
    ids={i for f in strip for i in f};q=[tuple(ff)for (a,b),ff in e.items()if a in ids and b in ids and len(ff)==2]
    needed=sorted(set(i for ff in q for i in ff))
    return q,needed
def joint_metrics(V,F,local):
    pairs,ids=local;norm={}
    for i in ids:
        x=V[list(F[i])];z=np.sum(np.cross(x,np.roll(x,-1,axis=0)),axis=0);norm[i]=z/max(1e-15,np.linalg.norm(z))
    angles=[math.degrees(math.acos(float(np.clip(norm[i]@norm[j],-1,1))))for i,j in pairs]
    return dict(mean_deg=float(np.mean(angles)),p90_deg=float(np.percentile(angles,90)),max_deg=float(max(angles)),actual_edges_over_90=sum(x>90 for x in angles),actual_edges_over_150=sum(x>150 for x in angles),actual_joint_edge_count=len(angles))
def grass(G,F,cam,grade):
    G=np.asarray(G,'<f4');assert G.shape==(41949,3)and len(F)==14365
    base=G[:34500].reshape(11500,3,3)[:,:2].mean(1);r=np.linalg.norm(base[:,:2],axis=1);M=np.asarray(cam['matrix']);q=(base-M[:3,3])@M[:3,:3];xy=np.c_[(.5+q[:,0]/cam['ortho_scale'])*432,(.5-q[:,1]/cam['ortho_scale'])*432]
    visible=(xy[:,0]>-10)&(xy[:,0]<442)&(xy[:,1]>-10)&(xy[:,1]<442)&(q[:,2]<0);selected=np.flatnonzero(visible&(r>=1.75)).tolist()
    assert len(selected)==536 and int((r<1.75).sum())==573
    select=set(selected);found={};kept=[];source=[];variant=[];V=G.tolist();tipfield=[0.]*len(G);newF=[];newS=[];newC=[];details=[]
    for j,f in enumerate(F):
        i=f[0]//3
        if len(f)==3 and i in select and set(f)==set(range(3*i,3*i+3)):
            assert i not in found;found[i]=j
        else:kept.append(f);source.append(j);variant.append(-1)
    assert set(found)==select
    def add(v,u=0.):V.append([float(a)for a in v]);tipfield.append(float(u));return len(V)-1
    def strip(i,a,b,h,hor,bend,k0,k1,col,face_source,basecenter):
        width=float(np.linalg.norm(b-a));axis=(b-a)/max(1e-15,width);idx=[k0,k1]
        for k in range(1,6):
            u=k/6.;center=basecenter+hor*u**1.25+bend*u**2.4+np.array((0.,0.,h*(u+.11*math.sin(math.pi*u))))
            w=width*(1-u)**.69;z=add(center-axis*w/2,u);zz=add(center+axis*w/2,u)
            newF.append((idx[0],idx[1],zz,z));newS.append(face_source);newC.append(col);idx=[z,zz]
        tip=add(basecenter+hor+bend+np.array((0.,0.,h)),1.);newF.append((idx[0],idx[1],tip));newS.append(face_source);newC.append(col)
    for i in selected:
        a,b,tip=G[3*i:3*i+3].astype('f8');c=(a+b)*.5;W=float(np.linalg.norm(b-a));axis=(b-a)/max(1e-15,W);h0=float(tip[2]-c[2]);assert W>0 and h0>0
        rng=random.Random(987207+i*80591);patch=skin_clamp(.54+.24*math.sin(c[0]*3.1+c[1]*1.9)+.2*math.cos(c[1]*4.7-c[0]*2.8));seed=rng.random()
        h=h0*(.48+.36*patch+.11*seed);hor=tip-c;hor[2]=0.;turn=skin_clamp(seed*1.6);side=np.array((-axis[1],axis[0],0.))*(-1. if rng.random()<.5 else 1.);bend=side*h*(.15+.28*turn)+axis*h*.08*math.sin(i*1.11)
        col=0 if patch>.64 else 1 if seed>.20 else 2;face=found[i]
        strip(i,a,b,h,hor,bend,3*i,3*i+1,col,face,c)
        # Physically attached tiny partner blade at the same real tuft root,
        # never a floating separate flat green spike. Only naturally clumped
        # subset gets the second normal-sized leaf, with independent curvature.
        partner=patch>.66 and seed>.43
        if partner:
            angle=(.68+.43*rng.random())*(-1 if rng.random()<.5 else 1)
            rot=np.array((axis[0]*math.cos(angle)-axis[1]*math.sin(angle),axis[0]*math.sin(angle)+axis[1]*math.cos(angle),0.));rot/=max(1e-15,np.linalg.norm(rot))
            c2=c+side*min(.0018,W*.18);c2[2]=grade(c2[0],c2[1])+min(.001,max(-.002,float(c[2]-grade(c[0],c[1]))))
            W2=W*(.44+.18*rng.random());a2=c2-rot*W2*.5;b2=c2+rot*W2*.5;k0=add(a2);k1=add(b2)
            h2=h*(.54+.25*rng.random());hor2=side*h2*(.18+.23*rng.random());bend2=rot*h2*.24*(-1 if seed<.7 else 1)
            strip(i,a2,b2,h2,hor2,bend2,k0,k1,0,face,c2)
        details.append(dict(site=i,original_face_index=face,old_height_m=h0,new_primary_height_m=h,actual_same_original_base=True,actual_partner_from_same_root=partner))
    X=np.asarray(V,dtype='<f4');FF=kept+newF;source+=newS;variant+=newC
    assert len(FF)==len(source)==len(variant) and f32(X[:len(G)])==f32(G) and all(d['new_primary_height_m']<d['old_height_m']for d in details)
    assert len(kept)==len(F)-536 and len(FF)>len(F)
    assert len(tipfield)==len(X) and all(0.<=v<=1. for v in tipfield)
    return X,FF,source,variant,np.asarray(tipfield,dtype='<f4'),dict(actual_same_536_camera_visible_old_spear_root_seats=True,old_573_curved_blade_geometry_unchanged=True,other_original_far_triangles_unchanged=10927-536,actual_partner_blades_from_same_real_root=sum(d['actual_partner_from_same_root']for d in details),actual_new_curved_faces=len(newF),actual_prior_41949_vertices_exact=True,actual_original_height_range_m=[min(d['old_height_m']for d in details),max(d['old_height_m']for d in details)],actual_new_primary_height_range_m=[min(d['new_primary_height_m']for d in details),max(d['new_primary_height_m']for d in details)],source_base_indices_and_material_face_map_exact=True)
def skin_clamp(x):return max(0.,min(1.,float(x)))
def bark_chart(P,L,anc,V,skin):
    # Metric chart on every exact original woody tube: axial arclength follows
    # genuine bent branches, welded leader seam phase continues from parent.
    # Circular coordinates have no wrap seam. All generated collar/root data
    # use actual source-derived weights, not arbitrary world-axis streaks.
    C=np.empty((51512,3),'f8');start={};phase={};lengths={}
    for i,(off,n,s)in enumerate(L):
        centers=skin.centers(L,V,i);dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(centers,axis=0),axis=1))];lengths[i]=dist
        _,parent,socket=anc[i]
        if parent<0:start[i]=0.;phase[i]=0.
        else:
            ds=lengths[parent];start[i]=start[parent]+float(np.interp(float(socket),np.linspace(0.,1.,len(ds)),ds));phase[i]=phase[parent]+(P['welds'][i]['shift']*math.tau/s if i in P['welds']else 0.)
        for j in range(n):
            pts=skin.ring(L,V,i,j);rad=np.linalg.norm(pts-centers[j],axis=1);th=np.arange(s)*math.tau/s+phase[i];a=off+j*s
            C[a:a+s]=np.c_[rad*np.cos(th),rad*np.sin(th),np.full(s,start[i]+dist[j])]
    out=np.asarray([sum((C[i]*w for i,w in row),np.zeros(3))for row in P['weights']],'f8')
    root=P['root'];base=V[root['base']];center=base.mean(0)
    for loop in root['loops']:
        for k,i in enumerate(loop):
            ref=skin.at_weights(V,skin.interp_weights(root['base'],64,k));p=V[i];d=p-center
            # Follow the real root-rib longitudinal path away from its actual
            # shared original ring, rather than texture stretching at grade.
            out[i,2]-=float(np.linalg.norm(p[:2]-ref[:2]))
            out[i,:2]*=max(.6,1.-.7*float(np.linalg.norm(p[:2]-ref[:2])))
    assert out.shape==(P['vertex_count'],3) and np.isfinite(out).all()
    return out.astype('<f4')
