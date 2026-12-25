"""Japanese Maple V9 candidate single visible continuous wood skin. Radius-aware ring transport and true rounded planted shoulder. Source geometry and topology only.
Keeps exact V7 mesh/pose/ancestry as hidden editable source; constructs shared
leader rings, actual side-graft patches, and one substrate-conforming root plate.
Never opens/saves/renders Blender."""
import math,json,hashlib,collections
import numpy as np
TAU=2*math.pi
def H(a):return hashlib.sha256(a).hexdigest()
def clamp(t):return max(0.,min(1.,float(t)))
def smooth(t):t=clamp(t);return t*t*(3-2*t)
def wrap(t):return (t+math.pi)%TAU-math.pi
def unit(v):
    n=float(np.linalg.norm(v));return v/max(1e-15,n)
def ring(L,V,i,j):
    off,n,s=L[i];assert 0<=j<n;return V[off+j*s:off+(j+1)*s]
def ids(L,i,j):
    off,n,s=L[i];return list(range(off+j*s,off+(j+1)*s))
def centers(L,V,i):
    off,n,s=L[i];return V[off:off+n*s].reshape(n,s,3).mean(axis=1)
def rad(q):return float(np.linalg.norm(q-q.mean(axis=0),axis=1).mean())
def chord(c):return float(np.linalg.norm(np.diff(c,axis=0),axis=1).sum())
def rescale(q,r):
    c=q.mean(axis=0);x=q-c;old=float(np.linalg.norm(x,axis=1).mean());return q if old<1e-10 else c+x*(r/old)
def zipper(A,B):
    """Join arbitrary ordered boundary counts with triangles and quads, no holes."""
    n,m=len(A),len(B);assert n>=3 and m>=3
    out=[];i=j=0
    while i<n or j<m:
        a=A[i%n];b=B[j%m];x=(i+1)*m if i<n else 10**9;y=(j+1)*n if j<m else 10**9
        if x==y:out.append((a,A[(i+1)%n],B[(j+1)%m],b));i+=1;j+=1
        elif x<y:out.append((a,A[(i+1)%n],b));i+=1
        else:out.append((a,B[(j+1)%m],b));j+=1
    assert all(len(set(f))==len(f)for f in out)
    return out
def interp_weights(loop,s,k):
    u=k*len(loop)/s;i=int(u)%len(loop);w=u-int(u);return [(loop[i],1-w),(loop[(i+1)%len(loop)],w)]
def at_weights(V,ws):
    return sum((V[i]*w for i,w in ws),np.zeros(3))
def mix_weights(a,b,t):
    q={}
    for i,w in a:q[i]=q.get(i,0.)+(1-t)*w
    for i,w in b:q[i]=q.get(i,0.)+t*w
    return sorted((i,w)for i,w in q.items()if w>1e-12)
def signed_hole(L,parent,j0,j1,k0,width):
    off,n,s=L[parent];assert 1<=j0<j1<=n-2 and 1<=width<s-1
    def v(j,k):return off+j*s+k%s
    return [v(j0,k)for k in range(k0,k0+width+1)]+[v(j,k0+width)for j in range(j0+1,j1+1)]+[v(j1,k)for k in range(k0+width-1,k0-1,-1)]+[v(j,k0)for j in range(j1-1,j0,-1)]
def hole_faces(parent,j0,j1,k0,width,s):return {(parent,j,k%s)for j in range(j0,j1)for k in range(k0,k0+width)}
def build_plan(L,A,ancestry,stations,V,D):
    assert len(L)==len(ancestry)==1040 and len(A)==980 and V.shape==(51512,3)
    for i,q in enumerate(ancestry[:980]):assert q==[A[i]['id'],A[i]['pa'],A[i]['attach']]
    kids=collections.defaultdict(list)
    for i,(_,p,t)in enumerate(ancestry):
        if p>=0:kids[p].append((i,t))
    C=[centers(L,V,i)for i in range(len(L))]
    welds={};parent_weld={};remap=np.arange(len(V),dtype=np.int32)
    mandatory=[i for i,a in enumerate(A)if a.get('leader')and a['pa']>=0 and A[a['pa']].get('leader')and abs(a['attach']-1.)<1e-8]
    assert len(mandatory)==65
    def weld(i,required):
        p=A[i]['pa'];n,s=L[i][1:];np0,sp=L[p][1:]
        if n<3 or np0<3 or s!=sp or p in parent_weld:return False
        if float(np.linalg.norm(C[i][0]-C[p][-1]))>4e-4:return False
        a=ring(L,V,p,np0-1);b=ring(L,V,i,0);pa=a-a.mean(axis=0);pb=b-b.mean(axis=0)
        shift=min(range(s),key=lambda k:float(np.sum((pa-np.roll(pb,k,axis=0))**2)))
        # Every actual child index maps to the cyclically aligned single parent rim.
        pidx=ids(L,p,np0-1);ci=ids(L,i,0)
        for k,j in enumerate(ci):remap[j]=pidx[(k+shift)%s]
        welds[i]=dict(parent=p,sides=s,shift=shift,required_leader=required);parent_weld[p]=i;return True
    for i in mandatory:assert weld(i,True),i
    for i,a in enumerate(A):
        if i in welds or i==0 or abs(a['attach']-1.)>1e-8:continue
        p=a['pa'];end_children=[j for j,t in kids[p]if abs(t-1.)<1e-8]
        if len(end_children)==1:weld(i,False)
    required=[i for i,a in enumerate(A)if a.get('leader')and a['pa']>=0 and A[a['pa']].get('leader')and abs(a['attach']-1.)>1e-8]
    assert len(required)==6
    used=set();grafts={};held=[];early={}
    for a in stations:early.setdefault(a['i'],[]).append(a['u'])
    for i,k in kids.items():early.setdefault(i,[]).extend(t for j,t in k)
    def graft(i,required):
        a=A[i];p=a['pa'];off,n,s=L[p];_,nc,sc=L[i]
        if i in welds or n<6 or nc<4 or s<4:return False
        # Keep every real distal support and leaf-mount attachment after the
        # replaced initial collar. Adult child0 remains exact in hidden V7.
        first=min(early.get(i,[1.]))
        cr=rad(ring(L,V,i,0));pr=rad(ring(L,V,p,max(0,min(n-1,int(round(a['attach']*(n-1)))))))
        reach=.32 if not required else max(.42,min(.76,1.05*pr/max(1e-9,chord(C[i]))))
        join=min(max(2,int(round((nc-1)*reach))),int(math.floor(first*(nc-1)-.02)))
        if join<1 or join>=nc-1 or any(x[0]==i and x[1]<join for x in used):return False
        jc=max(2,min(n-3,int(round(a['attach']*(n-1)))))
        direction=C[i][min(nc-1,max(join,2))]-C[i][0];u=unit(C[p][min(n-1,jc+1)]-C[p][max(0,jc-1)])
        side=direction-u*float(direction@u)
        if np.linalg.norm(side)<1e-8:side=direction
        if np.linalg.norm(side)<1e-8:return False
        pr=ring(L,V,p,jc);pc=pr.mean(axis=0);k=max(range(s),key=lambda j:float(unit((pr[j]+pr[(j+1)%s])*.5-pc)@unit(side)))
        widths=[min(4,s-2),min(3,s-2),2]if required else [min(2,s-2)]
        lower=max(1,grafts[p]['join']+1)if p in grafts else 1
        options=[]
        for width in widths:
            for j0,j1 in (((max(lower,jc-5),min(n-2,jc+3)),(max(lower,jc-4),min(n-2,jc+2)))if required else ())+((max(lower,jc-3),min(n-2,jc+2)),(max(lower,jc-2),min(n-2,jc+2)),(max(lower,jc-1),min(n-2,jc+1))):
                if not j0<j1:continue
                for dk in (0,-1,1):
                    k0=(k-(width-1)//2+dk)%s;patch=hole_faces(p,j0,j1,k0,width,s)
                    if patch&used:continue
                    boundary=signed_hole(L,p,j0,j1,k0,width);U=ids(L,i,join);hs=np.array([at_weights(V,interp_weights(boundary,sc,j))for j in range(sc)])
                    # Cyclic ordering preserves face orientation. Minimise actual mature attachment distance.
                    shift=min(range(sc),key=lambda j:float(np.sum((hs-V[np.roll(U,j)])**2)))
                    U=np.roll(U,shift).tolist()
                    options.append((j0,j1,k0,width,patch,boundary,U,join))
                if options:break
            if options:break
        if not options:return False
        j0,j1,k0,width,patch,boundary,U,join=options[0];used.update(patch)
        q=dict(parent=p,child=i,source_attach=a['attach'],required_leader_redirect=required,parent_j0=j0,parent_j1=j1,parent_k0=k0,parent_angular_faces=width,join=join,child_sides=sc,boundary=boundary,child_ring=U,first_original_child_attachment=first,adult_child_chord=chord(C[i]))
        grafts[i]=q;return True
    for i in required:assert graft(i,True),i
    optional=[]
    for i,a in enumerate(A):
        if i==0 or a.get('leader')or i in welds or i in grafts or a['attach']>=.94:continue
        p=a['pa']
        if p<0:continue
        r=rad(ring(L,V,i,0));j=max(0,min(L[p][1]-1,int(round(a['attach']*(L[p][1]-1)))));pr=rad(ring(L,V,p,j))
        if r>=.0038 and r/max(pr,1e-8)>=.075 and C[i][0][2]<1.65 and pr>=.008:
            optional.append((r,i))
    optional.sort(reverse=True)
    for r,i in optional[:32]:
        if not graft(i,False):held.append(i)
    # Original faces/indices stay unchanged except the declared weld/graft regions.
    F=[];appended=[]
    for i,(off,n,s)in enumerate(L):
        for j in range(n-1):
            if i==0 and j<4:continue # old lineage indices retained; visible root shoulder meets living bole at ring4
            if i in grafts and j<grafts[i]['join']:continue
            for k in range(s):
                if (i,j,k)in used:continue
                a=(off+j*s+k,off+j*s+(k+1)%s,off+(j+1)*s+(k+1)%s,off+(j+1)*s+k)
                z=tuple(int(remap[x])for x in a);assert len(set(z))==4
                F.append(z)
                if i>=980:assert a==z;appended.append(z)
    # Every remaining original tube rim is closed, with shared seams omitted.
    for i,(off,n,s)in enumerate(L):
        if i!=0 and i not in welds and i not in grafts:F.append(tuple(int(remap[x])for x in reversed(ids(L,i,0))))
        if i not in parent_weld:F.append(tuple(int(remap[x])for x in ids(L,i,n-1)))
    weights=[[(i,1.)]for i in range(len(V))];new_k=len(V)
    for i,q in grafts.items():
        A0=[int(remap[x])for x in q['boundary']];U=[int(remap[x])for x in q['child_ring']];sc=len(U)
        assert len(set(A0))==len(A0) and len(set(U))==len(U)
        q['boundary']=A0;q['child_ring']=U;q['loops']=[]
        q['loft_t']=(.22,.44,.67,.86) if q['required_leader_redirect'] else (.31,.67)
        for t in q['loft_t']:
            this=list(range(new_k,new_k+sc));new_k+=sc
            for j in range(sc):weights.append(mix_weights(interp_weights(A0,sc,j),[(U[j],1.)],t))
            q['loops'].append(this)
        for a,b in zip([A0]+q['loops'],q['loops']+[U]):F.extend(zipper(a,b))
    # Root plate is literally connected to the same primary bole bottom rim.
    base=list(reversed(ids(L,0,4)));S=64;N=22;loops=[]
    for j in range(N):
        r=list(range(new_k,new_k+S));new_k+=S;loops.append(r);weights.extend(interp_weights(base,S,k)for k in range(S))
    bottom=new_k;new_k+=1;weights.append([(i,1/len(base))for i in base])
    F.extend(zipper(base,loops[0]))
    for a,b in zip(loops,loops[1:]):F.extend(zipper(a,b))
    F.extend((loops[-1][k],loops[-1][(k+1)%S],bottom)for k in range(S))
    assert len(weights)==new_k
    edge=collections.Counter(tuple(sorted((a,b)))for f in F for a,b in zip(f,f[1:]+f[:1]));direction=collections.Counter((a,b)for f in F for a,b in zip(f,f[1:]+f[:1]))
    assert all(n==2 for n in edge.values()),collections.Counter(edge.values())
    assert all(direction[(a,b)]==direction[(b,a)]==1 for a,b in edge), 'surface winding mismatch'
    assert len(appended)==1800 # 60 original seven-ring five-sided axes' original faces
    plan=dict(welds=welds,parent_weld=parent_weld,grafts=grafts,held_optional=held,faces=F,weights=weights,root=dict(base=base,loops=loops,bottom=bottom,sides=S,rows=N,directions=D,shared_ring=4),vertex_count=new_k,edge_count=len(edge),original_appended_face_rows_sha256=H(np.asarray(appended,dtype='<u4').tobytes()),original_vertices=len(V),used_vertices=len({a for f in F for a in f}),no_surface_boundary_edges=True)
    return plan
def tangents(C,r):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
    def point(s):return np.asarray([np.interp(s,d,C[:,k])for k in range(3)])
    def U(v):
        n=np.linalg.norm(v);return v/max(1e-15,n)
    q=[]
    for j in range(len(C)):
        w=max(1e-6,2.6*r[j]);a=max(0.,d[j]-w);b=min(d[-1],d[j]+w)
        q.append(U(point(b)-point(a)))
    q=np.asarray(q)
    if d[-1]<1e-9:return d,q
    # Geometry-derived turning bound: adjacent ring-plane angular change is
    # at most a fraction of available real arclength / live cross-section radius.
    # This eliminates a folded inner cambial quad at old annual joins.
    # No centerline translation or station retiming.
    for z in range(4):
        seq=range(1,len(q))if z%2==0 else range(len(q)-2,-1,-1)
        for j in seq:
            i=j-1 if z%2==0 else j+1
            lim=.36*abs(d[j]-d[i])/max(1e-10,r[j],r[i]);co=np.clip(q[j]@q[i],-1.,1.);a=math.acos(co)
            if a>lim and a>1e-9:
                side=U(q[j]-co*q[i]);q[j]=U(math.cos(lim)*q[i]+math.sin(lim)*side)
    return d,q
def leader_chains(P,L,A):
    links={i:q['parent']for i,q in P['welds'].items()if q['required_leader']}
    children={p:i for i,p in links.items()};assert len(children)==len(links)==65
    starts=sorted(set(links.values())-set(links));out=[]
    for i in starts:
        c=[i]
        while i in children:i=children[i];c.append(i)
        out.append(c)
    assert sum(len(c)-1 for c in out)==65
    return out
def chainskin(P,L,A,V,Z):
    metrics=[];all_edges=[]
    for chain in leader_chains(P,L,A):
        # Canonical circumferential order carried across verified weld shifts.
        rows=[];shift=0
        for i in chain:
            n,s=L[i][1:];assert s==8
            if i!=chain[0]:shift=(shift-P['welds'][i]['shift'])%s
            for j in range(0 if i==chain[0] else 1,n):
                ids0=ids(L,i,j);ids0=ids0[shift:]+ids0[:shift];rows.append((i,j,ids0))
        Q=np.asarray([Z[v]for i,j,v in rows]);C=Q.mean(1);r0=np.asarray([rad(q)for q in Q])
        d,T=tangents(C,r0)
        if d[-1]<1e-10:continue
        # Absorb rapid radius step in a real length neighborhood. Arc weights
        # avoid nearly coincident attachment station rings biasing taper.
        wt=np.r_[d[1]-d[0],(d[2:]-d[:-2])*.5,d[-1]-d[-2]]
        rr=[]
        for j,s in enumerate(d):
            width=max(1e-7,.72*r0[j]);kernel=np.exp(-.5*((d-s)/width)**2)*wt
            v=float((kernel@r0)/max(1e-15,kernel.sum()));r=float(np.clip(v,.72*r0[j],1.42*r0[j]))
            # No first/last visible age discontinuity; preserve extreme end
            # taper only gradually over physical radius, not over ring index.
            end=min(1.,abs(s-d[0])/max(1e-9,.8*r0[0]),abs(s-d[-1])/max(1e-9,.8*r0[-1]))
            rr.append(r0[j]+smooth(end)*(r-r0[j]))
        rr=np.asarray(rr);axis=None;new=[]
        for j,(i,k,ids0)in enumerate(rows):
            t=T[j];c=C[j]
            if np.linalg.norm(t)<.5 or rr[j]<1e-10:
                q=Q[j].copy()
            else:
                if axis is None:
                    radial=Q[j][0]-c;axis=unit(radial-t*(radial@t))
                else:axis=unit(axis-t*(axis@t))
                if np.linalg.norm(axis)<.5:
                    v=np.asarray((1.,0.,0.))if abs(t[0])<.8 else np.asarray((0.,1.,0.));axis=unit(v-t*(v@t))
                y=unit(np.cross(t,axis));angles=np.arange(8)*math.pi/4
                # preserve real slight noncircularity, without carrying the old
                # discontinuous ring planes or spiky extrema along the cambium.
                radii=np.linalg.norm(Q[j]-c,axis=1)/max(1e-12,r0[j]);radii=np.clip(radii,.91,1.09)
                radii=.7*radii+.3
                q=c+rr[j]*radii[:,None]*(np.cos(angles)[:,None]*axis+np.sin(angles)[:,None]*y)
                q-=q.mean(0)-c
            Z[ids0]=q;new.append(q)
        new=np.asarray(new)
        for j in range(len(rows)-1):
            delta=C[j+1]-C[j];dist=float(np.linalg.norm(delta))
            if dist<1e-7:continue
            tt=unit(delta);before=(Q[j+1]-Q[j])@tt;after=(new[j+1]-new[j])@tt
            all_edges.append((rows[j][:2],rows[j+1][:2],dist,float(before.min()),float(after.min()),int(sum(before<0)),int(sum(after<0))))
        # Exact actual parent shared indices, not unused duplicate child0.
        for j,(i,k,v)in enumerate(rows[:-1]):
            n=L[i][1];next_i,next_k,_=rows[j+1]
            if next_i==i:continue
            assert k==n-1 and next_k==1
            delta=C[j+1]-C[j];tt=unit(delta)
            before=(Q[j+1]-Q[j])@tt;after=(new[j+1]-new[j])@tt
            if np.linalg.norm(delta)>1e-6:
                metrics.append(dict(child=next_i,parent=i,old_min=float(before.min()),old_negative=int(sum(before<0)),new_min=float(after.min()),new_negative=int(sum(after<0)),actual_center_gap=float(np.linalg.norm(delta))))
                # Keep the unused source child0 coordinates as immutable V8.1
                # source lineage; the actual weld uses parent rim indices.
        assert float(np.max(np.linalg.norm(new.mean(1)-C,axis=1)))<1e-9
    return metrics,all_edges

def grade_function(V,F):
    V=np.asarray(V,dtype=np.float64);x=np.unique(V[:,0]);y=np.unique(V[:,1]);n=len(x)
    assert n*len(y)==len(V) and len(F)==(n-1)*(len(y)-1)
    grid=V.reshape(len(y),n,3);assert np.all(grid[:,:,0]==x[None,:])and np.all(grid[:,:,1]==y[:,None])
    assert all(tuple(f)==(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i)for j in range(len(y)-1)for i in range(n-1)for f in (F[j*(n-1)+i],))
    def grade(a,b):
        i=max(0,min(n-2,int(np.searchsorted(x,a,'right')-1)));j=max(0,min(len(y)-2,int(np.searchsorted(y,b,'right')-1)))
        u=(a-x[i])/(x[i+1]-x[i]);v=(b-y[j])/(y[j+1]-y[j]);z0,z1,z2,z3=grid[j,i,2],grid[j,i+1,2],grid[j+1,i+1,2],grid[j+1,i,2]
        a0=z0*(1-u)+z1*(u-v)+z2*v if u>=v else z0*(1-v)+z2*u+z3*(v-u)
        b0=z0*(1-u-v)+z1*u+z3*v if u+v<=1 else z2*(u+v-1)+z1*(1-v)+z3*(1-u)
        return float(min(a0,b0))
    return grade
def pose(plan,L,A,V,adult,frame,grade):
    out=np.empty((plan['vertex_count'],3),np.float64);out[:len(V)]=V;age=clamp((frame-1)/347.)
    # Smooth the actual old radius on both sides of the now-welded seam,
    # leaving existing axis centres and all old source vertices in V7 intact.
    softened=0
    for i,q in plan['welds'].items():
        p=q['parent'];_,n,s=L[p];_,nc,sc=L[i]
        if min(n,nc)<6:continue
        u=centers(L,V,p);v=centers(L,V,i);old=chord(centers(L,adult,i));act=chord(v)
        if old<1e-8 or act<1e-8:continue
        g=smooth(act/max(1e-9,.5*old));seq=[(p,j)for j in range(n-3,n)]+[(i,j)for j in range(1,4)]
        pts=np.asarray([u[j]if k==p else v[j]for k,j in seq]);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
        if d[-1]<1e-8:continue
        ra=rad(ring(L,V,*seq[0]));rb=rad(ring(L,V,*seq[-1]))
        for h,(k,j)in enumerate(seq[1:-1],1):
            q0=ring(L,out,k,j);r0=rad(q0);r1=ra+(rb-ra)*d[h]/d[-1];target=r0*(1-g)+g*max(.64*r0,min(1.45*r0,r1))
            q0[:]=rescale(q0,target);softened+=1
    # Actual trunk forks: grow curved shoulders from existing parent cambium;
    # all original future child poses are retained in the hidden source.
    for i,q in plan['grafts'].items():
        p=q['parent'];j0=q['parent_j0'];j1=q['parent_j1'];join=q['join'];s=q['child_sides'];B=q['boundary'];U=q['child_ring']
        cc=centers(L,V,i);grown=chord(cc);alpha=smooth(grown/max(1e-9,.28*q['adult_child_chord']))
        # A rerouted leader's parent near the actual branch seat must thicken
        # into the fork, not remain as a thin cut tube with a huge open child.
        if q['required_leader_redirect'] and alpha>0:
            jmid=(j0+j1)*.5;n=L[p][1];cr=rad(ring(L,V,i,0))
            for j in range(j0,j1+1):
                a=ring(L,out,p,j);r0=rad(a);weight=math.sin(math.pi*(j-j0+1)/(j1-j0+2))**1.4
                target=r0+alpha*weight*max(0.,.78*cr-r0);a[:]=rescale(a,max(r0,min(2.1*r0+1e-10,target)))
    # Transport all 65 actual welded leader junctions as continuous curved
    # cambium before lofting new collar/root skins from their real rims.
    seam_metrics,ring_metrics=chainskin(plan,L,A,V,out)
    collar_obs=[]
    for i,q in plan['grafts'].items():
        p=q['parent'];j0=q['parent_j0'];j1=q['parent_j1'];join=q['join'];s=q['child_sides'];B=q['boundary'];U=q['child_ring']
        cc=centers(L,V,i);grown=chord(cc);alpha=smooth(grown/max(1e-9,.28*q['adult_child_chord']))
        # Before birth, this real source opening is a filled surface patch.
        # The future branch's unused/degenerated visible rings emerge from that
        # same patch; its original age pose remains exact in hidden V7.
        f0=L[p][0];ss=L[p][2];jm=(j0+j1-1)//2;km=(q['parent_k0']+q['parent_angular_faces']//2)%ss
        surface=out[[f0+jm*ss+km,f0+jm*ss+(km+1)%ss,f0+(jm+1)*ss+(km+1)%ss,f0+(jm+1)*ss+km]].mean(axis=0)
        # V8.1: the earlier V8 transient shift moved existing support rings
        # 2/3 of actual child88 and child195 at f88. Their first original
        # support is t=.43 (fractional ring 2.58). Never translate those
        # native source rings. Only the two newly created skin loops move.
        hs=np.asarray([at_weights(out,interp_weights(B,s,k))for k in range(s)]);target=out[U]
        tangent=unit(cc[min(len(cc)-1,max(2,join))]-cc[0]);r=rad(target)
        parent_centers=centers(L,out,p)
        for t,loop in zip(q['loft_t'],q['loops']):
            if q['required_leader_redirect']:
                # The old rectangular hole perimeter was swept directly
                # into a circular child ring and folded its inner surfaces.
                # Preserve a short transition from the actual parent boundary,
                # then use the true child's oriented circular cross-section
                # and a rounded local shoulder. Same continuous attached
                # center path, original child seating ring is untouched.
                hc=hs.mean(0);tc=target.mean(0);radial=target-tc
                normal=unit(np.sum(np.cross(radial,np.roll(radial,-1,axis=0)),axis=0))
                if np.linalg.norm(normal)<.5:normal=tangent
                x=unit(radial[0]-normal*float(radial[0]@normal));y=unit(np.cross(normal,x))
                if np.linalg.norm(x)<.5 or np.linalg.norm(y)<.5:
                    mature=hs*(1-t)+target*t
                else:
                    h=hs-hc;projection=h-np.outer(h@normal,normal)
                    ratio=clamp(float(np.linalg.norm(projection,axis=1).mean())/max(r,1e-12)/1.4)*1.4
                    ratio=max(.83,min(1.22,ratio))
                    rr=r*(1+(ratio-1)*(1-t)**1.65)
                    c=hc*(1-t)+tc*t
                    angles=np.arange(s)*TAU/s
                    circ=c+rr*(np.cos(angles)[:,None]*x+np.sin(angles)[:,None]*y)
                    lin=hs*(1-t)+target*t
                    w=.93+.07*smooth(t/.72);mature=lin*(1-w)+circ*w
            else:mature=hs*(1-t)+target*t+tangent*(.10*r*alpha*math.sin(math.pi*t))
            # At the dormant opening, the new collar rings coalesce into a
            # parent exterior point. Boundary-to-first-loop faces close the
            # parent patch; final compressed faces into the immutable
            # dormant child ring collapse. Growing child sweeps only new
            # loops outward without moving any original support vertices.
            out[loop]=surface*(1-alpha)+mature*alpha
        collar_obs.append(dict(child=i,parent=p,source_actual_growth_chord_m=grown,attachment_skin_alpha=alpha))
    # Planted smooth radial buttress shoulders: replace the visible basal
    # four annual ring sections only in the additive skin, share real ring4.
    # All previous original growth, hidden source faces and ages remain intact.
    root=plan['root'];dirs=root['directions'];g=smooth((frame-26)/322.);off,n,s=L[0]
    # Rounded asymmetric cambial ridges rise from the new root shoulder through
    # intervening LOWER bole, no broad flat pointy plates or detached cylinders.
    for j in range(root['shared_ring'],n):
        a=ring(L,out,0,j);c=a.mean(0);x=a-c;h=max(0.,float(c[2]-centers(L,V,0)[root['shared_ring']][2]));theta=np.arctan2(x[:,1],x[:,0])
        relief=np.zeros(len(x))
        for k,(turn,r)in enumerate(dirs):
            width=.29+.10*(.5+.5*math.sin(k*2.13));w=np.exp(-np.asarray([wrap(z-turn)for z in theta])**2/width**2)
            relief=np.maximum(relief,w*(.11+.11*r/.045))
        a[:]=c+x*(1+g*(1-smooth(h/.16))*relief[:,None]);a[:]-=a.mean(0)-c
    b=out[root['base']];C=b.mean(0);R=rad(b);S=root['sides'];rows=root['rows'];tips=[];max_visible=0.;visible_radii=[];height_profiles=[]
    for j,loop in enumerate(root['loops']):
        u=(j+1)/rows;zrel=[]
        for k,i in enumerate(loop):
            p=at_weights(out,interp_weights(root['base'],S,k));d=p-C;a=math.atan2(float(d[1]),float(d[0]));br=math.hypot(float(d[0]),float(d[1]))
            peaks=[];reach=[]
            for z,(theta,r)in enumerate(dirs):
                # Rounded radial skeletal rib narrows asymmetrically as it
                # enters real grade; broad buried support, no paper triangles.
                width=(.34+.09*(.5+.5*math.sin(z*1.91)))*(.81+.19*(1-u))
                bend=.07*math.sin(2.7*u+z*1.63)*u
                w=math.exp(-(wrap(a-theta-bend)/width)**2)
                peaks.append(w*(.72+.28*r/.045));reach.append(w*max(.016*R,R*g*(.35+1.55*r/.045)))
            ridge=max(peaks);dist=max(.10*R*g,.009*R,max(reach))*u
            x=float(C[0]+math.cos(a)*(br+dist));y=float(C[1]+math.sin(a)*(br+dist));soil=grade(x,y)
            start_grade=grade(float(p[0]),float(p[1]));start_raise=float(p[2])-start_grade
            # Near rim, actual bole section height dominates; actual rounded
            # root crest is about a quarter of its base radius, arches then
            # descends progressively below soil. No exposed cap or skirt edge.
            crest=(.48*R*g)*ridge*math.sin(math.pi*u)**1.1*(1-u)**1.65
            valley=(.10+.22*(1-ridge))*R*g*u**1.75
            z=soil+start_raise*(1-u)**2.1+crest-valley-.002*u
            z=float(p[2])*(1-smooth(u/.13))+z*smooth(u/.13)
            if j==rows-1:z=min(z,soil-max(.002,R*g*.16))
            out[i]=(x,y,z);dz=z-soil;zrel.append(dz);max_visible=max(max_visible,dz)
            if dz>.005:visible_radii.append(math.hypot(x-C[0],y-C[1]))
            if j==rows-1:tips.append(dz)
        height_profiles.append(dict(loop=j,above_fraction=float(np.mean(np.array(zrel)>0.)),maximum_above_grade_m=float(max(zrel))))
    out[root['bottom']]=(C[0],C[1],min(float(out[i,2])for i in root['loops'][-1])-max(.004,R*.24))
    assert max(tips)<-.0009 and np.isfinite(out).all()
    # Original 60 appended fan pose vertices remain byte-exact, and all original
    # axis/leaf ancestry remain in source. Added skin is entirely distinct.
    assert out[49412:51512].astype('<f4').tobytes()==V[49412:].astype('<f4').tobytes()
    return out,dict(frame=frame,smoothed_ring_weld_neighbourhoods=softened,actual_root_plate_tip_highest_above_grade_m=max(tips),actual_root_plate_highest_visible_shoulder_m=max_visible,root_height_profiles=height_profiles,root_max_visible_radius_m=max(visible_radii,default=0.),graft_loft_observations=collar_obs,leader_seam_metrics=seam_metrics,all_leader_ring_edge_metrics=ring_metrics,collars=collar_obs)
