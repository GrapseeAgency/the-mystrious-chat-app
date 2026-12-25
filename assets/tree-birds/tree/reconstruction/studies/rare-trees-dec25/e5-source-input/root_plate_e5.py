"""E5 integrated ground-seated buttress collar tied to the original E4
basal leader ring and all eight existing physical root directions.
No native execution. Original trunk centerline, source axis clocks preserved.
"""
import math,collections,hashlib,json
import numpy as np
TAU=math.tau
def clamp(q):return max(0.,min(1.,float(q)))
def smooth(q):
    q=clamp(q);return q*q*(3-2*q)
def wrap(a):return (a+math.pi)%TAU-math.pi
def blend(a,b,u):return tuple(x*(1-u)+y*u for x,y in zip(a,b))
def age_gain(a):
    x=clamp(a/27.5);return x*(.60+.40*x)
def root_progress(a):return smooth((a-.80)/3.60)
def age_driver_expression():
    x='min(1,max(0,a/27.5))';u='min(1,max(0,(a-.8)/3.6))'
    return f'({x}*(.60+.40*{x}))*({u}*{u}*(3-2*{u}))'
def grade_lower(grade):
    # Same exact terrain XY grid as actual root_ground.terrain_blueprint;
    # conservative lower of its two possible quad triangulations.
    xy=[-100.,-40.,-20.,-12.,-8.,-6.,-4.8,-4.0]+[i*.09 for i in range(-43,44)]+[4.,4.8,6.,8.,12.,20.,40.,100.]
    import bisect
    def q(x,y):
        i=max(0,min(len(xy)-2,bisect.bisect_right(xy,x)-1));j=max(0,min(len(xy)-2,bisect.bisect_right(xy,y)-1))
        a,b=(x-xy[i])/(xy[i+1]-xy[i]),(y-xy[j])/(xy[j+1]-xy[j]);z=[grade(xy[k],xy[l])for k,l in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
        h1=z[0]*(1-a)+z[1]*(a-b)+z[2]*b if a>=b else z[0]*(1-b)+z[2]*a+z[3]*(b-a)
        h2=z[0]*(1-a-b)+z[1]*a+z[3]*b if a+b<=1 else z[2]*(a+b-1)+z[1]*(1-b)+z[3]*(1-a)
        return min(h1,h2)
    return q
def root_witness(P,root,u):
    a=root.at(clamp(u));o=P.xyz(root.id);x,y,z=(v+w for v,w in zip(a,o))
    return math.atan2(y,x),math.hypot(x,y),z
def integrated(P,R,V,B,F,O,A,S,grade,barkfield,seeds,sheets):
    assert S==64 and len(V)==len(B)==len(O)==len(A)==len(R)*S
    roots=[r for r in P.axes if r.role=='root'];assert [r.id for r in roots]==list(range(26,34)) and all(abs(r.birth-.80)<1e-10 and abs(r.extension-3.60)<1e-10 for r in roots)
    # Existing first real ring above ground, still part of axis 0, and below
    # every actual physical peel. No visible detached root/toe connection.
    join=3;assert R[join]['owner']==0 and .10<R[join]['p'][2]<.18 and all(a['s']-a['length']/2>R[join]['s'] for a in sheets)
    oldN=len(V);assert all(O[j*S+k]==0 for j in range(join+1)for k in range(S))
    # Preserve every original vertex and all original mapped upper faces.
    # The original low rings become unused lineage vertices; the lower cap
    # is replaced by a continuous skirt sharing the actual join ring.
    f=[tuple(q)for q in F if len(q)==4 and min(q)>=join*S]
    f.append(tuple(F[-1]));assert len(f)==S*(len(R)-1-join)+1
    base=list(reversed(range(join*S,(join+1)*S)));loops=[];new_full=list(V);new_thin=list(B);root_full=list(V);owners=list(O);phase=list(A)
    # Use original join ring vertices as exact new physical shared rim.
    C=np.mean(np.asarray([V[i]for i in base]),axis=0);rows=22;soil=grade_lower(grade)
    root_tips=[root_witness(P,a,1.)for a in roots]
    for j in range(rows):
        u=(j+1)/rows;loop=[];row_witnesses=[root_witness(P,a,.24+.62*u)for a in roots]
        for k,idx in enumerate(base):
            v0=np.asarray(V[idx]);d=v0-C;theta=math.atan2(float(d[1]),float(d[0]));r0=math.hypot(float(d[0]),float(d[1]))
            original_k=idx%S
            # The old young/mature basal shaft is intact until true original
            # roots extend; old first three original radial rings sampled
            # in exactly the same world coordinates, no handoff jump.
            ring=(1-u)*join;j0=int(ring);j1=min(join,j0+1);t=ring-j0
            vf=blend(V[j0*S+original_k],V[j1*S+original_k],t)
            vt=blend(B[j0*S+original_k],B[j1*S+original_k],t)
            feels=[];reach=[]
            for n,a in enumerate(roots):
                ang,rr,z=row_witnesses[n]
                _,tip,_=root_tips[n]
                width=.15+.13*(.5+.5*math.sin(n*1.91+.7))+.08*(1-u)
                ridge=math.exp(-(wrap(theta-ang)/width)**2.0)
                rrmax=tip*(.75+.085*math.sin(n*1.43+.34))
                feels.append(ridge);reach.append(ridge*max(.035,rrmax-r0))
            g=max(feels);ext=max(.036,max(reach));radius=r0+ext*u
            x=float(C[0]+math.cos(theta)*radius);y=float(C[1]+math.sin(theta)*radius)
            ground=soil(x,y);start_grade=soil(float(v0[0]),float(v0[1]))
            # Continuous buttress shoulder starts *above* the soil at the same
            # actual living bole rim. Ridges gently taper into the moist loam;
            # valleys descend quickly instead of a circular pedestal.
            h0=max(.035,float(v0[2])-start_grade)
            raised=h0*(1-u)**(1.23+2.1*(1-g)) + .055*g*smooth(u/.18)*(1-u)**1.38
            pz=ground+raised-.067*u**2.75
            # Blend the first short annulus continuously into the exact
            # existing join ring, no abrupt lip or fake lower trunk seam.
            pz=float(v0[2])*(1-smooth(u/.105))+pz*smooth(u/.105)
            if j==rows-1:pz=min(pz,ground-.035)
            ii=len(new_full);loop.append(ii);new_full.append(vf);new_thin.append(vt);root_full.append((x,y,pz));owners.append(0)
            phase.append(A[j0*S+original_k]*(1-t)+A[j1*S+original_k]*t)
        loops.append(loop)
    # Outer ring ends wholly below the actual ground; buried cap completes
    # the same oriented continuous surface, not a separate exposed disc.
    center=len(new_full);old0=np.mean(np.asarray([V[i]for i in range(S)]),axis=0);young0=np.mean(np.asarray([B[i]for i in range(S)]),axis=0)
    new_full.append(tuple(old0));new_thin.append(tuple(young0))
    root_full.append((float(C[0]),float(C[1]),min(root_full[i][2]for i in loops[-1])-.11));owners.append(0);phase.append(.5)
    for lower,upper in zip([base]+loops[:-1],loops):
        for k in range(S):f.append((lower[k],lower[(k+1)%S],upper[(k+1)%S],upper[k]))
    for k in range(S):f.append((loops[-1][k],loops[-1][(k+1)%S],center))
    e=collections.Counter(tuple(sorted((a,b)))for q in f for a,b in zip(q,q[1:]+q[:1]));d=collections.Counter((a,b)for q in f for a,b in zip(q,q[1:]+q[:1]))
    assert all(n==2 for n in e.values())and all(d[(a,b)]==d[(b,a)]==1 for a,b in e)
    assert len(new_full)==len(new_thin)==len(root_full)==len(owners)==len(phase)==oldN+rows*S+1
    rootuv=barkfield.projected_uv(R,root_full[oldN:]);uv=barkfield.source_uv(R,S,R[-1]['s'])+rootuv
    assert len(uv)==len(new_full)
   # Root plate color phase attributes are exact same projected living field.
    ss=np.asarray([z*R[-1]['s']for a,z in rootuv]);aa=np.asarray([a*TAU for a,z in rootuv]);_,ph,_,_,_=barkfield.classify(ss,aa,seeds,sheets);phase[oldN:]=ph.tolist()
    tips=[root_full[i]for i in loops[-1]];gaps=[z-soil(x,y)for x,y,z in tips];assert max(gaps)<=-.0349
    outward=[math.hypot(x-C[0],y-C[1])for x,y,z in tips]
    shoulder=max(root_full[i][2]-soil(root_full[i][0],root_full[i][1])for q in loops[:-1]for i in q)
    assert shoulder>.045 and max(outward)-min(outward)>.22
    # Native source's actual existing root extension law, unchanged root age.
    # Evaluate in source geometric coordinates for these pure age witnesses.
    ages=[]
    for a in (.85,2.8,6.2,13.2,27.5):
        gg=age_gain(a);rg=root_progress(a);w0=smooth((a-P.axes[0].birth)/P.axes[0].extension)
        pp=[]
        for i in loops[-1]:
            u=new_thin[i];v=new_full[i];q=root_full[i]
            pp.append(tuple((x+(y-x)*gg+(z-y)*gg*rg)*w0 for x,y,z in zip(u,v,q)))
        g0=[z-soil(x,y)for x,y,z in pp];assert max(g0)<.006,(a,max(g0))
        ages.append(dict(age_years=a,existing_root_extension_fraction=rg,actual_outer_plate_radius_m=max(math.hypot(x,y)for x,y,z in pp),max_outer_tip_above_grade_m=max(g0)))
    proof=dict(shared_original_bole_ring_index=join,shared_original_bole_vertex_indices=base,plate_rows=rows,plate_sides=S,added_surface_vertices=rows*S+1,actual_original_root_ids=[a.id for a in roots],source_root_birth_year=.8,source_root_extension_years=3.6,root_plate_driver=age_driver_expression(),max_mature_outer_tip_above_grade_m=max(gaps),actual_mature_shoulder_above_grade_m=shoulder,actual_mature_outer_radius_range_m=[min(outward),max(outward)],actual_source_pose_witnesses=ages,closed_oriented_actual_whole_bole_skin=True,old_annual_caps_added=0)
    return dict(full=new_full,thin=new_thin,root_full=root_full,faces=f,owner=owners,phase=phase,uv=uv,root_plate=proof,root_outer_ring=loops[-1],root_new_loops=loops)
