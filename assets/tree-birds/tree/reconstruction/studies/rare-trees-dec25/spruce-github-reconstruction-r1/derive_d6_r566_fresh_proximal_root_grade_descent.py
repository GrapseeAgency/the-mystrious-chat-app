"""Fresh root-only correction after R562 local source loss, not recovered R562.
Uses actual original D6 and any separately certified evaluated R541 root
geometry. Refines only the initial root segment with seven real intermediate
cross sections; original first/second rings, every old vertex, distal tip,
source actor identity and clocks remain exact. A smooth physical lowering of
the whole cross section shortens aerial root spokes without a fake skirt or
changing exact living root seat. No native installation or contact acceptance.
"""
from pathlib import Path
import argparse,bisect,collections,hashlib,json,math,sys
import numpy as np

HERE=Path(__file__).resolve().parent;SRC=HERE.parent/'colorado-blue-spruce/revision-d6/Source'
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def J(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def smooth(x):x=float(np.clip(x,0.,1.));return x*x*(3.-2.*x)
def edges(faces):
    out=collections.defaultdict(list)
    for f in faces:
        for a,b in zip(f,f[1:]+f[:1]):out[tuple(sorted((a,b)))].append((a,b))
    return out
def signed_volume(v,f):
    return float(sum(np.dot(v[a],np.cross(v[b],v[c]))/6. for row in f for a,b,c in [(row[0],row[j],row[j+1])for j in range(1,len(row)-1)]))
def refine(v,faces,sides,grade_interval,age,axis):
    v=np.asarray(v,'f8');F=[tuple(f)for f in faces]
    assert axis in range(32,39) and sides==14 and len(v)%sides==0
    n=len(v);e=edges(F);assert all(len(x)==2 and x[0]==x[1][::-1]for x in e.values())
    assert n-len(e)+len(F)==2
    # Age-exact original bypass: no old mature geometry or topology
    # changed, and no division on closed-clock microscopic root actors.
    if age<=.73 or age>=19.5:return v.copy(),F,{'axis':axis,'status':'exact_closed_or_mature_bypass','old_vertex_count':n,'new_vertex_count':n}
    v0,v1=v[:sides],v[sides:2*sides];c0=v0.mean(0);c1=v1.mean(0);span=float(np.linalg.norm(c1-c0))
    radius=float(min(np.mean(np.linalg.norm(v0-c0,axis=1)),np.mean(np.linalg.norm(v1-c1,axis=1))))
    if span<.001 or radius<.0001:return v.copy(),F,{'axis':axis,'status':'exact_microscopic_bypass'}
    def gap(row):
        return np.array([float(z-grade_interval(float(x),float(y))[0])for x,y,z in row])
    first=float(max(gap(v0)));second=float(max(gap(v1)));old=[];new=[];delta=[]
    if first<=0.:return v.copy(),F,{'axis':axis,'status':'exact_inherited_buried_bypass'}
    # Smoothly retire the juvenile correction with age; old adult output
    # restored exactly. Duration and source growth are not retimed.
    gate=1.-smooth((age-8.)/(19.5-8.))
    for t in np.arange(1,8)/8:
        q=(1-t)*v0+t*v1;g=gap(q)
        # Proximal host crest remains, but the free root dives sooner.
        # Cross section is translated uniformly; ring shape/area and
        # thickness preserved. The lower endpoint remains exact.
        desired=max(second,0.,first*(1.-smooth(t/.42)))
        need=max(0.,g.max()-desired)
        cap=min(.16*span,2.2*radius,.012)
        d=min(need,cap*math.sin(math.pi*t)**2)*gate
        r=q.copy();r[:,2]-=d;old.append(q);new.append(r);delta.append(d)
    if max(delta)<.00005:return v.copy(),F,{'axis':axis,'status':'exact_small_or_no_descent_bypass','max_possible_descent_m':float(max(delta))}
    origbridges={(k,(k+1)%sides,sides+(k+1)%sides,sides+k)for k in range(sides)}
    assert sum(f in origbridges for f in F)==sides
    remain=[f for f in F if f not in origbridges]
    rows=[list(range(sides))]+[list(range(n+j*sides,n+(j+1)*sides))for j in range(7)]+[list(range(sides,2*sides))]
    newf=[tuple((a[k],a[(k+1)%sides],b[(k+1)%sides],b[k]))for a,b in zip(rows,rows[1:])for k in range(sides)]
    candidate=np.concatenate((v,np.concatenate(new)));linear=np.concatenate((v,np.concatenate(old)));G=remain+newf
    assert np.array_equal(candidate[:n],v) and np.array_equal(candidate[:sides],v0) and np.array_equal(candidate[sides:2*sides],v1)
    assert np.array_equal(candidate[n:,:2],linear[n:,:2]) and np.all(candidate[n:,2]<=linear[n:,2]+1e-14)
    E=edges(G);assert all(len(x)==2 and x[0]==x[1][::-1]for x in E.values()) and len(candidate)-len(E)+len(G)==2
    dots=[];ratios=[]
    for a,b,c,d in newf:
        for x,y,z in ((a,b,c),(a,c,d),(a,b,d),(b,c,d)):
            p=np.cross(linear[y]-linear[x],linear[z]-linear[x]);q=np.cross(candidate[y]-candidate[x],candidate[z]-candidate[x])
            p0=np.linalg.norm(p);q0=np.linalg.norm(q)
            assert min(p0,q0)>1e-14
            dots.append(float(np.dot(p,q)/(p0*q0)));ratios.append(float(q0/p0))
    oldvol=signed_volume(linear,G);newvol=signed_volume(candidate,G)
    # Reject folded/degenerate geometry. This checks local physical
    # surface only, not body/terrain collision at the root's inner collar.
    if min(dots)<.65 or min(ratios)<.35 or max(ratios)>1.9 or oldvol*newvol<=0:
        return v.copy(),F,{'axis':axis,'status':'held_local_surface','min_normal_dot':min(dots),'min_area_ratio':min(ratios),'max_area_ratio':max(ratios)}
    og=np.concatenate([gap(x)for x in old]);ng=np.concatenate([gap(x)for x in new])
    origin=c0[:2];oldr=np.linalg.norm(linear[n:,:2]-origin,axis=1);newr=np.linalg.norm(candidate[n:,:2]-origin,axis=1)
    maxrad=lambda g,r,level:float(np.max(r[g>level],initial=0.))
    report={'axis':axis,'status':'local_root_geometry_candidate_only','old_vertex_count':n,'new_vertex_count':len(candidate),
            'old_root_first_segment_length_m':span,'actual_mean_section_radius_m':radius,
            'actual_original_first_ring_max_grade_exposure_m':first,'actual_original_second_ring_max_grade_exposure_m':second,
            'actual_max_inserted_section_descent_m':float(max(delta)),'old_linear_inserted_max_grade_exposure_m':float(max(og)),
            'new_inserted_max_grade_exposure_m':float(max(ng)),
            'old_linear_inserted_exposed_radius_at_2mm_m':maxrad(og,oldr,.002),'new_inserted_exposed_radius_at_2mm_m':maxrad(ng,newr,.002),
            'old_linear_inserted_exposed_radius_at_quarter_mm_m':maxrad(og,oldr,.00025),'new_inserted_exposed_radius_at_quarter_mm_m':maxrad(ng,newr,.00025),
            'actual_local_both_diagonal_normal_dot_min':min(dots),'actual_local_triangle_area_ratio_min':min(ratios),
            'actual_local_triangle_area_ratio_max':max(ratios),'old_vertices_exact':True,'old_faces_outside_first_segment_exact':True,
            'old_and_new_closed_euler_2':True}
    return candidate,G,report

def actual_original_d6_rest_source_probe():
    # Independent factual probe from exact surviving original D6 species
    # source. No historical R541 local packed geometry or native binary
    # asserted. The fresh kernel may later accept that actual evaluated
    # geometry once rebuilt and independently checked.
    sys.path.insert(0,str(SRC))
    from architecture import build
    from continuity_wood import blueprint,branch_geometry
    from root_ground import grade
    P=build('spruce');B=blueprint(P,'spruce');rows=[]
    xs=[-100.,-40.,-20.,-12.,-8.,-6.,-4.8,-4.0]+[i*.12 for i in range(-32,33)]+[4.,4.8,6.,8.,12.,20.,40.,100.]
    def grade_interval(x,y):
        i=max(0,min(len(xs)-2,bisect.bisect_right(xs,x)-1));j=max(0,min(len(xs)-2,bisect.bisect_right(xs,y)-1));u=(x-xs[i])/(xs[i+1]-xs[i]);w=(y-xs[j])/(xs[j+1]-xs[j]);z=[grade(xs[i],xs[j]),grade(xs[i+1],xs[j]),grade(xs[i+1],xs[j+1]),grade(xs[i],xs[j+1])]
        d0=z[0]*(1-u)+z[1]*(u-w)+z[2]*w if u>=w else z[0]*(1-w)+z[2]*u+z[3]*(w-u)
        d1=z[0]*(1-u-w)+z[1]*u+z[3]*w if u+w<=1 else z[2]*(u+w-1)+z[1]*(1-w)+z[3]*(1-u)
        return min(d0,d1),max(d0,d1)
    roots=[b for b in P.axes if b.role=='root'];assert [b.id for b in roots]==list(range(32,39))
    for b in roots:
        Q=branch_geometry(P,'spruce',B,b);V0=np.asarray(Q['thin']);V1=np.asarray(Q['full']);F=Q['faces'];o=np.asarray(P.xyz(b.id))
        for age in (.73,.85,2.8,6.2,34.2):
            # Exact original D6 source driver math, rest (zero wind);
            # parent leader scale is 1 at the actual root birth age.
            pa=P.axes[b.parent];ps=max(.000035,smooth((age-pa.birth)/pa.extension));scale=max(.000035,smooth((age-b.birth)/b.extension));x=np.clip(age/34.2,0,1);g=x*(.60+.40*x)
            v=(V0+(V1-V0)*g)*scale*ps+o*ps
            W,G,r=refine(v,F,Q['sides'],grade_interval,age,b.id)
            assert np.array_equal(W[:len(v)],v)
            if age<=.73 or age>=19.5:assert np.array_equal(W,v) and G==[tuple(f) for f in F]
            r['age_years']=age;rows.append(r)
    return {'scope':'Actual original D6 source-rest root mesh probe; not R541 geometry/native or historical R562 recovery. Actual first segment replaced only when local correction passes; no all-age/contact/native acceptance.',
            'actual_original_source_pins':{n:H(SRC/n)for n in ('architecture.py','continuity_wood.py','root_ground.py','spruce_bark_maturity.py')},
            'source_age_poses':len(rows),'original_root_count':len(roots),'actual_eligible_local_candidates':sum(x['status']=='local_root_geometry_candidate_only'for x in rows),
            'actual_source_held_local_surface_count':sum(x['status']=='held_local_surface'for x in rows),'native_eligible':False,'actual_original_d6_pose_rows':rows,
            'required_next':['recover/rebuild exact R541 packed source','full actual age/wind donor and root contact','native actual paired field and matched optical']}
if __name__=='__main__':
    q=argparse.ArgumentParser();q.add_argument('out',type=Path);a=q.parse_args();assert not a.out.exists();r=actual_original_d6_rest_source_probe();a.out.write_bytes(J(r));print(json.dumps({k:v for k,v in r.items()if k!='actual_original_d6_pose_rows'},sort_keys=True))
