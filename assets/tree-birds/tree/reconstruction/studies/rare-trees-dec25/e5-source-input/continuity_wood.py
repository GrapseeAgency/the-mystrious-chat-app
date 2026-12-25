"""Source-only continuous living wood; never launches Blender or saves a scene."""
import math,random,collections,hashlib,json,bisect
TAU=2*math.pi
import bark_field_e5 as BF
import root_plate_e5 as RP
from root_ground import grade
import numpy as np
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,s):return tuple(x*s for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(a):return math.sqrt(dot(a,a))
def unit(a):return mul(a,1/max(1e-12,norm(a)))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def mix(a,b,t):return add(mul(a,1-t),mul(b,t))
def angdist(a,b):return abs((a-b+math.pi)%TAU-math.pi)
def step(x):x=max(0,min(1,x));return x*x*(3-2*x)
def digest(z):return hashlib.sha256(json.dumps(z,separators=(',',':')).encode()).hexdigest()

def blueprint(P,kind):
    """One wet/gum or cork/conifer bole, exact existing native leader center lines, zero internal caps."""
    trop=kind=='eucalyptus';S=64 if trop else 32;R=[];ss=0.
    for bidx,id0 in enumerate(P.main):
        b=P.axes[id0];origin=P.xyz(id0);N=max(6,math.ceil(sum(norm(sub(y,x))for x,y in zip(b.points,b.points[1:]))/(.085 if trop else .05)))
        for j in range(N+1):
            if bidx and j==0:continue
            t=j/N;p=add(origin,b.at(t))
            if not R:p=(p[0],p[1],-.035)
            if R:ss+=norm(sub(p,R[-1]['p']))
            rad=b.r0*(1-t)+b.r1*t
            R.append(dict(p=p,r=rad,s=ss,owner=id0,t=t,axis=id0))
    roots=[b for b in P.axes if b.role=='root'];angles=[b.azimuth for b in roots];root_witnesses=[RP.root_witness(P,b,.34)for b in roots];prev=None
    for i,r in enumerate(R):
        u=unit(sub(R[min(len(R)-1,i+1)]['p'],R[max(0,i-1)]['p']))
        v=unit(sub((1.,0.,0.),mul(u,u[0]))) if prev is None else unit(sub(prev,mul(u,dot(prev,u))))
        if norm(v)<.1:v=unit(cross(u,(0.,1.,0.)))
        w=unit(cross(u,v));r.update(v=v,w=w,u=u);prev=v
    def radial(r,theta):
        h=max(0.,r['p'][2]);w=(1-step(h/1.16))
        # Actual root-directed ridges are part of this one shared bole surface.
        # Their depths, angular spread and heights differ for each living root.
        ribs=0.
        for j,a in enumerate(angles):
            # The E5 lower bole has irregular load-bearing ribs aligned to the
            # actual curved root shoulders. A stronger root does not make
            # the same circular flare at another angular seat.
            direction,reach,_=root_witnesses[j]
            height=.48+.66*min(1.,reach/.85)+.19*math.sin(j*1.71+.4);fade=1-step(h/max(.36,height))
            width=.23+.13*(.5+.5*math.sin(j*1.94))+.10*w
            strength=.25+.24*(.5+.5*math.sin(j*2.29+.8))
            target=a+RP.wrap(direction-a)*(1-step(h/height))
            ribs+=strength*fade*math.exp(-(angdist(theta,target)/width)**2.)
        flare=1+.048*w+ribs
        # Stable continuous length/angle variation, NEVER annual ID phase or repeated cap rims.
        irregular=1+.029*math.sin(3*theta+.21*r['s'])+.015*math.sin(5*theta-.34*r['s'])+.008*math.sin(7*theta+.83*r['s'])*math.exp(-h/1.45)
        return mul(add(mul(r['v'],math.cos(theta)),mul(r['w'],math.sin(theta))),r['r']*flare*irregular)
    rng=random.Random(61052 if trop else 140929);patch=[]
    if trop:
        for j in range(max(4,int(R[-1]['s']/.66))):
            s=R[-1]['s']*(j+.40)/max(4,int(R[-1]['s']/.66))
            for k in range(5):
                patch.append(dict(s=s+rng.uniform(-.25,.25),theta=(k*TAU/5+j*1.17+rng.uniform(-.55,.55))%TAU,length=rng.uniform(.65,2.65),width=rng.uniform(.23,.60),phase=rng.random()))
    def phase(s,theta):
        if not patch:return .5
        return min(patch,key=lambda a:((s-a['s'])/a['length'])**2+(angdist(theta,a['theta'])/a['width'])**2)['phase']
    V=[];B=[];O=[];F=[];A=[]
    for r in R:
        for i in range(S):
            a=i*TAU/S;d=radial(r,a);V.append(add(r['p'],d));B.append(add(r['p'],mul(d,.018)));O.append(r['owner']);A.append(.5)
    for j in range(len(R)-1):
        for i in range(S):F.append((j*S+i,j*S+(i+1)%S,(j+1)*S+(i+1)%S,(j+1)*S+i))
    F.extend((tuple(range(S-1,-1,-1)),tuple((len(R)-1)*S+i for i in range(S))))
    # At every future annual boundary there is only one physical ring with one owner.
    edge=collections.Counter(tuple(sorted((a,z)))for f in F for a,z in zip(f,f[1:]+f[:1]))
    assert all(n==2 for n in edge.values()) and set(O)==set(P.main)
    assert len(R)>len(P.main)*5 and all(y['s']>x['s'] for x,y in zip(R,R[1:]))
    assert len(F)==S*(len(R)-1)+2
    arclens=[r['s']for r in R]
    def sample(s,theta):
        i=min(len(R)-2,max(0,bisect.bisect_right(arclens,s)-1));r,q=R[i],R[i+1];t=max(0.,min(1.,(s-r['s'])/(q['s']-r['s'])))
        pos=mix(r['p'],q['p'],t);d=mix(radial(r,theta),radial(q,theta),t);return pos,d,r['owner'] if t<.5 else q['owner']
    ribbons=[];field=None;atlas_check=None;pl=None
    if trop:
        seeds,sheets=BF.seed_plan(R[-1]['s'],patch)
        tex,tex2,labels,stat=BF.atlas4(R[-1]['s'],seeds,sheets)
        atlas_check=BF.field_proof(R[-1]['s'],seeds,sheets,tex,tex2,labels,stat)
        del labels
        sr=np.asarray([r['s']for r in R])[:,None];ang=np.arange(S)[None,:]*TAU/S
        _,p0,_,_,_=BF.classify(sr,ang,seeds,sheets);A=p0.reshape(-1).tolist()
        ribbons=BF.new_ribbons(R,V,S,seeds,sheets)
        field=dict(tex=tex,tex2=tex2,proof=atlas_check)
        pl=RP.integrated(P,R,V,B,F,O,A,S,grade,BF,seeds,sheets)
        V,B,F,O,A=pl['full'],pl['thin'],pl['faces'],pl['owner'],pl['phase']
        edge=collections.Counter(tuple(sorted((a,z)))for f in F for a,z in zip(f,f[1:]+f[:1]));assert all(n==2 for n in edge.values())
    result=dict(full=V,thin=B,faces=F,owner=O,phase=A,rings=R,ribbons=ribbons,report=dict(rings=len(R),vertices=len(V),faces=len(F),edges=len(edge),boundary_edges=0,internal_annual_caps=0,leader_axis_ids=len(set(O)),basal_root_dirs=len(roots),patches=atlas_check['actual_visible_patch_ids']if trop else 0,actual_peeling_mesh_count=len(ribbons),geometry_sha256=digest([V,F,O,A,pl['root_full']]if trop else [V,F,O,A]),existing_leader_chain=P.main.copy()))
    if trop:
        result['bark_field']=field;result['report']['irregular_bark_field']=atlas_check
        result.update(root_full=pl['root_full'],uv=pl['uv'],root_outer_ring=pl['root_outer_ring'],root_new_loops=pl['root_new_loops'])
        result['report']['actual_integrated_root_plate']=pl['root_plate']
    return result

def integrated_support(P,b):
    """Only actual principal roots and first two structural arm sections; no fine leaf-shoot replacement."""
    if b.role=='root':return True
    if b.parent<0 or b.role not in ('lateral scaffold','whorl arm'):return False
    a=P.axes[b.parent]
    if a.role=='leader':return True
    return a.role==b.role and a.parent>=0 and P.axes[a.parent].role=='leader' and abs(b.socket-1.)<1e-8

def branch_geometry(P,kind,B,b,previous=None):
    """One replacement tube from actual existing support origin to end. No layered collar sleeve."""
    S=16 if kind=='eucalyptus' else 14;L=sum(norm(sub(y,x))for x,y in zip(b.points,b.points[1:]))
    N=max(8,min(22,int(math.ceil(L/(.10 if kind=='eucalyptus' else .065)))+1))
    parent=P.axes[b.parent];continuation=parent.role==b.role and abs(b.socket-1.)<1e-8
    host=parent if parent.role=='leader' else P.axes[parent.parent]
    host_r=host.r0*(1-b.socket)+host.r1*b.socket if parent.role=='leader' else host.r0*(1-parent.socket)+host.r1*parent.socket
    H=[r for r in B['rings'] if r['owner']==host.id]
    if not H:H=B['rings']
    origin=P.xyz(b.id);V=[];T=[];Fa=[];phase=[];world=[];center=[];prev=None
    # Shared rest-space bark field using bilinear samples of the original same stem surface.
    RR=B['rings'];rs=64 if kind=='eucalyptus' else 32
    candidates=[k for k,q in enumerate(RR) if abs(P.main.index(q['owner'])-P.main.index(host.id))<=1]
    assert candidates
    def surface_phase(p):
        i=min(candidates,key=lambda k:norm(sub(p,RR[k]['p'])))
        j=min(len(RR)-2,max(0,i-1))
        if i+1<len(RR) and norm(sub(p,RR[i+1]['p']))<norm(sub(p,RR[j]['p'])):j=i
        j=min(j,len(RR)-2)
        r,q=RR[j],RR[j+1];d=sub(q['p'],r['p']);u=max(0.,min(1.,dot(sub(p,r['p']),d)/max(1e-12,dot(d,d))))
        def around(k,ref):
            z=sub(p,ref['p']);a=(math.atan2(dot(z,ref['w']),dot(z,ref['v']))%TAU)*rs/TAU
            h=int(a)%rs;t=a-int(a);return B['phase'][k*rs+h]*(1-t)+B['phase'][k*rs+(h+1)%rs]*t
        return around(j,r)*(1-u)+around(j+1,q)*u
    for j in range(N):
        t=j/(N-1);p=b.at(t);a=unit(sub(b.at(min(1,t+.01)),b.at(max(0,t-.01))))
        v=unit(cross(a,(0.,0.,1.)if abs(a[2])<.89 else (0.,1.,0.))) if prev is None else unit(sub(prev,mul(a,dot(prev,a))))
        if norm(v)<.1:v=unit(cross(a,(0.,1.,0.)))
        w=unit(cross(a,v));prev=v;center.append(p);P0=add(origin,p)
        r=(1-t)*b.r0+t*b.r1
        if b.role=='root':r=b.r0*(1-t)**1.42+t*b.r1
        if continuation:r+=(parent.r1-b.r0)*(1-step(t/.24))
        h=min(H,key=lambda q:norm(sub(P0,q['p'])));delta=sub(P0,h['p'])
        surface=norm(sub(delta,mul(h['u'],dot(delta,h['u']))))-h['r']
        collar=1+(.34 if b.role=='root' else .31)*math.exp(-(surface/max(.04,2.55*r))**2)*(1-step(t/.92))
        if continuation:collar=1+(collar-1)*step(t/.20)
        # Lower roots have gently raised shoulders over the same actual, buried original endpoints.
        if b.role=='root':collar*=1+.045*(1-step(t/.72))
        for k in range(S):
            th=k*TAU/S;d=mul(add(mul(v,math.cos(th)),mul(w,math.sin(th))),r*collar*(1+.045*math.sin(3*th+.31*b.id+.8*t)+.014*math.sin(5*th-2*t)))
            if b.role=='root':
                breadth=1+(.66+.22*math.sin(b.id*1.83))*(1-step(t/.52))
                d=(d[0]*breadth,d[1]*breadth,d[2]*(.61+.12*step(t/.75)))
            V.append(add(p,d));T.append(add(p,mul(d,.018)));wp=add(origin,V[-1]);world.append(wp);phase.append(surface_phase(wp))
    if continuation and previous is not None:
        assert previous['sides']==S
        parent_origin=P.xyz(parent.id)
        for k in range(S):
            # At the exact source continuation socket, use parent's SAME static endpoint ring.
            V[k]=sub(add(parent_origin,previous['full'][-S+k]),origin)
            T[k]=sub(add(parent_origin,previous['thin'][-S+k]),origin)
            world[k]=add(origin,V[k]);phase[k]=previous['phase'][-S+k]
    for j in range(N-1):
        for k in range(S):Fa.append((j*S+k,j*S+(k+1)%S,(j+1)*S+(k+1)%S,(j+1)*S+k))
    Fa.extend((tuple(range(S-1,-1,-1)),tuple((N-1)*S+k for k in range(S))))
    E=collections.Counter(tuple(sorted((a,b)))for f in Fa for a,b in zip(f,f[1:]+f[:1]))
    assert all(x==2 for x in E.values())
    assert max(norm(sub(tuple(sum(V[j*S+k][i]for k in range(S))/S for i in range(3)),center[j])) for j in range(N))<1e-7
    result=dict(full=V,thin=T,faces=Fa,phase=phase,world=world,centers=center,sides=S,rings=N,parent_surface_radius=host_r)
    if kind=='eucalyptus':
        uv=BF.projected_uv(RR,world,candidates)
        if continuation and previous is not None:uv[:S]=previous['uv'][-S:]
        result['uv']=uv
    return result

def install(P,kind,rigged,wood,C,BM,mesh,driver,floatattr,vecattr,material,ramp,expected):
    """Run only inside a separately authorized author. Existing rigs/crowns untouched."""
    import bpy
    from mathutils import Matrix,Vector
    trop=kind=='eucalyptus';assert trop and expected is not None;B=expected['blueprint'];VA=[('a',C,'["Years"]')];VD=[('d',C,'["Day"]')]
    mx=27.5 if trop else 34.2;x=f'min(1,max(0,a/{mx}))';radial_gain=f'{x}*(.60+.40*{x})'
    def hook(o,owners):
        buckets={}
        for i,k in enumerate(owners):buckets.setdefault(k,[]).append(i)
        assert sum(map(len,buckets.values()))==len(o.data.vertices)
        for k,indices in buckets.items():
            vg=o.vertex_groups.new(name=f'Existing axis {k}');vg.add(indices,1.,'REPLACE')
            mod=o.modifiers.new(f'Shared living rings follow {k}','HOOK');mod.object=rigged[k];mod.vertex_group=vg.name;mod.falloff_type='NONE';mod.matrix_inverse=Matrix.Translation(-Vector(P.xyz(k)))
    def shape(o,full,thin,curl=None,phase=None):
        # Basis is the true slim cambium mesh. Its centreline never changes; existing rig growth moves it.
        o.shape_key_add(name='Young continuous skin');mat=o.shape_key_add(name='Mature radial cambium')
        mat.data.foreach_set('co',[a for v in full for a in v]);driver(mat,'value',radial_gain,VA)
        if curl is not None:
            fl=o.shape_key_add(name='Local released bark curl');fl.relative_key=mat;fl.data.foreach_set('co',[a for v in curl for a in v])
            off=phase*365.;day=f'(d+{off:.8f}-365*(d+{off:.8f}>=365))'
            driver(fl,'value',f'min(1,max(0,({day}-299)/66))',VD)
            for k in ('hide_render','hide_viewport'):driver(o,k,f'max(a<7.8,{day}<299)',VA+VD)
    if trop:bm,flake=BF.material_field(bpy,B,material,ramp,driver,VA,VD)
    else:bm=BM;flake=None
    trunk=mesh('Wood continuous bole · shared annual rings',B['thin'],B['faces'],wood,bm)
    for f in trunk.data.polygons:f.use_smooth=len(f.vertices)==4
    floatattr(trunk.data,'bark_stage',[1.]*len(B['full']));floatattr(trunk.data,'local_bark_phase',B['phase']);vecattr(trunk.data,'bark_rest_position',B['root_full']if trop else B['full'])
    if trop:BF.uv_install(trunk.data,B['uv'])
    shape(trunk,B['full'],B['thin'])
    if trop:
        kamb=trunk.data.shape_keys.key_blocks[-1];rk=trunk.shape_key_add(name='Root plate follows real root extension');rk.relative_key=kamb;rk.data.foreach_set('co',[v for q in B['root_full']for v in q]);driver(rk,'value',RP.age_driver_expression(),VA)
        trunk['integrated_root_plate']=True;trunk['source_root_birth_year']=.8;trunk['source_root_extension_years']=3.6
    hook(trunk,B['owner']);trunk['continuous_bole_report']=json.dumps(B['report']);trunk['single_closed_trunk']=True
    for i,r in enumerate(B['ribbons']):
        o=mesh(f'Actual loose bark ribbon E {i:03d}',r['thin'],r['faces'],wood,flake);shape(o,r['full'],r['thin'],r['curl'],r['phase']);hook(o,r['owner']);o['strip_clock_offset']=r['phase']*365.;o['actual_longitudinal_peel']=True
        floatattr(o.data,'peel_lip',r['lip']);floatattr(o.data,'peel_phase',[r['phase']]*len(r['full']));vecattr(o.data,'bark_rest_position',r['full'])
        for f in o.data.polygons:f.use_smooth=True
    # Completely replace proximal native branch/root cylinders: one smooth taper from actual source socket,
    # no layered collar sleeve, no duplicated outer branch. Closed branch meshes overlap the central bole.
    # This is NOT a Boolean-fused animated union; material and shared seat are tested optically.
    count=0;previous={}
    for b in P.axes:
        if not integrated_support(P,b):continue
        Q=expected['branches'][str(b.id)];previous[b.id]=Q
        o=mesh(f'Wood seamless proximal support {b.id:04d}',Q['thin'],Q['faces'],wood,bm)
        o.parent=rigged[b.id];o['existing_parent_support_id']=b.parent;o['replacement_support_id']=b.id
        o['collar_sides']=Q['sides'];o['collar_rings']=Q['rings'];o['shared_rest_bark_field']=bool(trop)
        o.shape_key_add(name='Young shoulder');q=o.shape_key_add(name='Mature integrated shoulder')
        regular=Q['full']
        if b.parent in previous:
            # The proximal continuation's first radial ring matures with its actual parent.
            regular=Q['thin'][:Q['sides']]+Q['full'][Q['sides']:]
            j0=o.shape_key_add(name='Shared parent end ring');j0.data.foreach_set('co',[e for v in Q['full'][:Q['sides']]+Q['thin'][Q['sides']:] for e in v])
            parent=P.axes[b.parent];driver(j0,'value',f'.26+.74*min(1,max(0,(a-{parent.birth})/8))',VA)
        q.data.foreach_set('co',[e for v in regular for e in v])
        if b.role=='root':driver(q,'value',radial_gain,VA)
        else:driver(q,'value',f'.26+.74*min(1,max(0,(a-{b.birth})/8))',VA)
        for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
        floatattr(o.data,'bark_stage',[.72]*len(Q['full']));floatattr(o.data,'local_bark_phase',Q['phase'])
        vecattr(o.data,'bark_rest_position',Q['world'])
        if trop:BF.uv_install(o.data,Q['uv'])
        if b.retirement<80.:
            for k in ('hide_render','hide_viewport'):driver(o,k,f'a>={b.retirement}',VA)
        count+=1
    if trop:
        # A naturally retired young branch leaves the inherited actual stub; its texture must
        # use the same persistent trunk bark field instead of an unrelated brown annulus.
        for o in wood.objects:
            if not o.name.startswith('Wood scar '):continue
            i=int(o.parent['native_axis_id']);assert i in previous
            q=previous[i];origin=P.xyz(i)
            world=[add(origin,tuple(v.co))for v in o.data.shape_keys.key_blocks[-1].data]
            ph=[q['phase'][min(range(len(q['world'])),key=lambda k:norm(sub(p,q['world'][k])))]for p in world]
            o.data.materials[0]=bm;floatattr(o.data,'local_bark_phase',ph);vecattr(o.data,'bark_rest_position',world)
            BF.uv_install(o.data,BF.projected_uv(B['rings'],world))
    B['report']['actual_single_tube_proximal_supports']=count
    B['report']['proximal_union_style']='Actual oriented root plate shares bole ring and follows original root extension. Existing root tubes extend below soil; proximal branches remain embedded matching shafts, not Boolean-fused.'
    # Update stored native report, preserving exact analytic trunk topology/geometry values.
    trunk['continuous_bole_report']=json.dumps(B['report'])
    return B['report']
