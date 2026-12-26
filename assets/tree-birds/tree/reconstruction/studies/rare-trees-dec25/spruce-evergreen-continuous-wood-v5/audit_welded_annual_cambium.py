"""Independent continuous distal cohort source morphology, no native launch.
The V2 physical source and V4 annual clocks stay immutable. Repair measured
4.66x old terminal/renewal radius jumps and every 1.43x annual radius reset.
Use the actual old six-vertex terminal rings (their exact native vertex IDs)
and remove only their old end caps once a true new shoot forms. Consecutive
annual segments share the same physical end/start ring. A real opening in the
parent tube is bridged to the lateral tube; neither side has an internal cap.
Old original needles unchanged. New young needles retain identity/physical
length, source chronology and true support by actual mesh triangle coordinates.
Source rest + exact per-stage barycentric points, not an optical claim.
"""
import sys,json,math,hashlib,collections,importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;V2='572d62a43cbd75b98c47110db12986b90cb91e436c7e5f78bd08289cb90d867a';V4='d6f0242a5f58632399936d92b2a233854ed0d382f51c8fad82cdb346600606d3';V4SRC='ced8cfcd5bc62fa1f47ea0f9f9d1e35f9c062f5c051b38d17bbd27ed58c6b3eb';AGE=34.20000076293945
def H(x):return hashlib.sha256(x).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(n,p,h=None):
    if h:assert disk(p)==h
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def unit(p):
    a=np.asarray(p,'f8');n=np.linalg.norm(a);assert n>1e-12;return a/n
def frame(t,ref):
    t=unit(t);u=ref-t*np.dot(ref,t);assert np.linalg.norm(u)>1e-9;u=unit(u);v=unit(np.cross(t,u));return u,v
def normals(v):
    n=np.cross(v[1]-v[0],v[2]-v[0]);return unit(n)
def rad_turn(v,t,a):return v*math.cos(a)+np.cross(t,v)*math.sin(a)+t*np.dot(t,v)*(1.-math.cos(a))
def smooth(a):c=np.clip(a,0.,1.);return c*c*(3.-2.*c)
def edges(F):
    d=collections.Counter();orientation=collections.Counter()
    for f in F:
        for a,b in zip(f,f[1:]+f[:1]):
            k=tuple(sorted((a,b)));d[k]+=1;orientation[k]+=1 if a<b else -1
    return d,orientation
def boundary(F):
    d,o=edges(F);assert all(n in (1,2)and (n==1 or o[k]==0)for k,n in d.items());return {k for k,n in d.items()if n==1}
def ringedge(r):return {tuple(sorted((a,b)))for a,b in zip(r,r[1:]+r[:1])}
def triangle_ids(F):return [(f[0],f[i],f[i+1])for f in F for i in range(1,len(f)-1)]
def ray(c,d,V,T):
    tri=V[T];e1=tri[:,1]-tri[:,0];e2=tri[:,2]-tri[:,0];p=np.cross(d,e2);det=np.einsum('ij,ij->i',e1,p);ok=np.abs(det)>1.e-16;inv=np.divide(1.,det,out=np.zeros_like(det),where=ok);s=c-tri[:,0];u=np.einsum('ij,ij->i',s,p)*inv;q=np.cross(s,e1);v=np.einsum('ij,j->i',q,d)*inv;z=np.einsum('ij,ij->i',e2,q)*inv
    ids=np.flatnonzero(ok&(u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8)&(z>1e-8))
    if not len(ids):return None
    k=ids[np.argmin(z[ids])];w=np.array([1-u[k]-v[k],u[k],v[k]]);pts=tri[k];assert np.linalg.norm(w@pts-(c+z[k]*d))<1e-10
    return T[k],w,float(z[k]),w@pts
def sidefaces(a,b):return [tuple((a[i],a[(i+1)%len(a)],b[(i+1)%len(a)],b[i]))for i in range(len(a))]

def build(T,source):
    # Original native template exact source authority, actual old 12 stems.
    old_v=np.asarray(source.vertices,'<f4');old_faces=[tuple(f)for f,m in zip(source.faces,source.material)if m==0]
    assert len(old_faces)==240 and len(old_v)>=288
    V=[v.astype('f8')for v in old_v[:288]];A=[v.copy()for v in V];O=[None]*len(V);F=list(old_faces);removed=[];tip_rows=[];jumps=[];first_j=[];max_peg=0.;max_delta=0.;max_angle=0.;needles=[];cap_events=[];source_face_barys=0
    def add_ring(c,t,r,n,ref,anchor):
        u,v=frame(t,ref);ids=[]
        for k in range(n):
            p=c+r*(u*math.cos(k*math.tau/n)+v*math.sin(k*math.tau/n));ids.append(len(V));V.append(p);A.append(np.asarray(anchor[k],'f8'))
        return ids
    for tip in T['actual_distinct_native_original_tip_renewal_recipes']:
        old=tip['actual_native_original_tip'];idx=old['old_true_stem_index'];r0=list(old['exact_original_stem_terminal_ring_vertex_ids']);assert tuple(r0)in F and len(r0)==6
        F.remove(tuple(r0));removed.append(tuple(r0));root_ring=np.asarray([V[i]for i in r0]);c0=root_ring.mean(0);assert np.linalg.norm(c0-np.asarray(old['exact_true_native_stem_terminal_m']))<1e-9
        R0=float(np.mean(np.linalg.norm(root_ring-c0,axis=1)));assert R0>0.
        parts=tip['actual_persistent_new_annual_segments'];segments=[x['actual_real_new_annual_woody_segments'][0]for x in parts];starts=np.asarray([x['actual_native_source_parent_terminal_tip_m']for x in segments],'f8');ends=np.asarray([x['actual_new_persistent_woody_terminal_tip_m']for x in segments],'f8');lengths=np.linalg.norm(ends-starts,axis=1);assert np.linalg.norm(starts[0]-c0)<1e-8 and np.max(np.linalg.norm(starts[1:]-ends[:-1],axis=1))<1e-12
        dirs=np.asarray([unit(v)for v in ends-starts]);total=float(np.sum(lengths));cum=np.r_[0,np.cumsum(lengths)];prev=r0;phase=root_ring[0]-c0;prevradius=R0;tip_rec=[]
        first_j.append(segments[0]['actual_taper_radius0_module_m']/R0)
        for k,p in enumerate(parts):
            yr=p['relative_actual_growth_year'];primary=segments[k];sameRoot=prev.copy();parent_anchor=np.asarray([V[i]for i in sameRoot]);span=lengths[k];lat=p['actual_real_new_annual_woody_segments'][1:] 
            assert len(lat)<=1
            frac=[0.,.34,.62,.78,1.] if lat else [0.,.34,.70,1.]
            rings=[sameRoot];radius=[prevradius];parent_edges=[];local_faces=[];branch_faces=[];shift_index=None
            for u in frac[1:]:
                c=starts[k]+(ends[k]-starts[k])*u;t=unit(dirs[k]+dirs[k+1])if u==1. and k+1<len(dirs)else dirs[k]
                r=R0*(.28+.72*math.exp(-(cum[k]+u*span)/(.38*total+.018)))
                assert 0<r<=radius[-1]+1e-12
                ring=add_ring(c,t,r,6,phase,parent_anchor)
                phase=V[ring[0]]-c;rings.append(ring);radius.append(r)
            for j,(a,b)in enumerate(zip(rings[:-1],rings[1:])):
                fs=sidefaces(a,b)
                if lat and j==2:
                    source_lat=lat[0];c_lat=np.asarray(source_lat['actual_native_source_parent_terminal_tip_m']);end_lat=np.asarray(source_lat['actual_new_persistent_woody_terminal_tip_m']);out=unit((end_lat-c_lat)-dirs[k]*np.dot(end_lat-c_lat,dirs[k]));c_center=(np.asarray([V[x]for x in a]).mean(0)+np.asarray([V[x]for x in b]).mean(0))*.5
                    shift_index=max(range(6),key=lambda z:np.dot(np.asarray([V[x]for x in fs[z]]).mean(0)-c_center,out))
                    socket=list(fs.pop(shift_index));sc=np.asarray([V[i]for i in socket]);sc0=np.asarray([A[i]for i in socket]);seat=sc.mean(0);axis=unit(end_lat-seat);rr=(radius[j]+radius[j+1])*.5
                    # The physical parent socket replaces one face. Existing
                    # four original parent boundary vertices are reused, not
                    # a second independently capped tube pushed into wood.
                    assert np.dot(normals(sc),axis)>0.
                    rbase=min(.39*rr,float(np.linalg.norm(sc[1]-sc[0]))*.38)
                    assert rbase>0.;last=socket.copy();ref=sc[0]-seat
                    for u in (.17,.44,.73,1.):
                        c=seat+u*(end_lat-seat);r=rbase*(1.-.43*u);new=add_ring(c,axis,r,4,ref,sc0);ref=V[new[0]]-c
                        branch_faces.extend(sidefaces(last,new));last=new
                    branch_faces.append(tuple(last))
                    assert boundary(branch_faces)==ringedge(socket)
                    local_faces.extend(branch_faces)
                local_faces.extend(fs)
            # Each year's complete persistent wood shell is a true manifold
            # with only its two deliberate annual ring boundaries still open.
            assert boundary(local_faces)==ringedge(rings[0])|ringedge(rings[-1])
            assert rings[0]==prev
            F.extend(local_faces);prev=rings[-1];prevradius=radius[-1]
            cap_events.append(dict(old_tip=idx,relative_year=yr,remove_cap_exact_previous_ring=rings[0],active_new_terminal_cap_exact_new_ring=rings[-1],parent_socket_removed_face_index=shift_index,actual_full_new_shell_first_face=len(F)-len(local_faces),actual_full_new_shell_face_count=len(local_faces)))
            # Physical needle roots on actual triangles, not abstract branch
            # circles. New face barycentric values are directly reconstructable
            # under the future evaluated deformations.
            Va=np.asarray(V,'f8')
            for part in p['actual_real_new_annual_woody_segments']:
                role=part['role'];S0=np.asarray(part['actual_native_source_parent_terminal_tip_m']);E=np.asarray(part['actual_new_persistent_woody_terminal_tip_m']);old_axis=unit(E-S0);newS=S0 if role=='primary' else seat;new_axis=unit(E-newS)
                support=local_faces if role=='primary' else branch_faces
                tris=np.asarray(triangle_ids(support),'i4')
                for needle in part['actual_source_individual_needle_rows']:
                    b=np.asarray(needle['base_local_m']);t=np.asarray(needle['tip_local_m']);u=float(np.clip(np.dot(b-S0,E-S0)/np.dot(E-S0,E-S0),0.,1.));c=newS+u*(E-newS);rad=b-(S0+u*(E-S0));rad=unit(rad-new_axis*np.dot(rad,new_axis));length=np.linalg.norm(t-b);hit=None;maxdist=max(.0015,R0*3.)
                    for angle in (0.,.13,-.13,.26,-.26,.40,-.40,.55,-.55,.69,-.69):
                        d=rad_turn(rad,new_axis,angle);h=ray(c,d,Va,tris)
                        if h is not None and h[2]<maxdist:hit=h;break
                    assert hit is not None,(T['variant'],idx,yr,role,needle['needle_identity'])
                    ids,w,dist,point=hit;peg=min(.000025,dist*.10);bb=point-d*peg;delta=rad_turn(t-b,new_axis,angle);tt=bb+delta
                    assert abs(np.linalg.norm(tt-bb)-length)<1e-12 and np.linalg.norm(w@Va[ids]-point)<1e-10
                    assert np.linalg.norm(bb-point)<=.00002500001
                    max_peg=max(max_peg,peg);max_delta=max(max_delta,float(np.linalg.norm(bb-b)));max_angle=max(max_angle,abs(angle));source_face_barys+=1
                    n=dict(needle_identity=needle['needle_identity'],relative_year=yr,old_true_stem_index=idx,role=role,source_triangle_vertex_ids=ids.tolist(),source_triangle_barycentric=w.tolist(),source_surface_radial_peg_m=peg,source_radial_unit_vector=d.tolist(),base_local_m=bb.tolist(),tip_local_m=tt.tolist(),actual_physical_length_module_m=float(length),original_exact_needle_radius_module_m=needle['actual_needle_radius_module_m'],exact_original_local_retirement_years=needle['actual_needle_retirement_after_source_years'])
                    needles.append(n)
            if k+1<len(segments):jumps.append(segments[k+1]['actual_taper_radius0_module_m']/primary['actual_taper_radius1_module_m'])
            tip_rec.append(dict(relative_year=yr,shared_proximal_ring=rings[0],shared_distal_ring=rings[-1],exact_local_radii=radius,actual_new_lateral_weld=bool(lat),actual_boundary_source_same_prior_ring=True))
        F.append(tuple(prev));tip_rows.append(dict(old_tip_idx=idx,old_exact_native_terminal_ring=r0,old_actual_radius_m=R0,actual_new_years=tip_rec,actual_final_terminal_quad_or_hex_cap=prev))
    assert not boundary(F) and len(removed)==len(tip_rows) and len(set(removed))==len(removed)
    assert np.asarray(V[:288],'<f4').tobytes()==old_v[:288].tobytes()
    allowed=set(old_faces)-set(removed);assert set(F[:len(allowed)])==allowed and len(F)==len(set(F))
    vv=np.asarray(V,'f8');a=np.asarray(A,'f8');tri=np.asarray(triangle_ids(F),'i4');area=.5*np.linalg.norm(np.cross(vv[tri[:,1]]-vv[tri[:,0]],vv[tri[:,2]]-vv[tri[:,0]]),axis=1);assert float(area.min())>1e-12
    old_count=sum(len(s['actual_source_individual_needle_rows'])for t in T['actual_distinct_native_original_tip_renewal_recipes']for p in t['actual_persistent_new_annual_segments']for s in p['actual_real_new_annual_woody_segments']);assert source_face_barys==old_count==len(needles)
    new_source=dict(variant=T['variant'],scale_class=T['scale_class'],vigor_class=T['vigor_class'],old_original_exact_288_wood_vertex_f32_sha256=H(old_v[:288].tobytes()),actual_exact_full_wood_vertices=vv.tolist(),actual_exact_per_year_growth_anchor_vertices=a.tolist(),actual_exact_full_wood_faces=F,actual_exact_old_only_removed_terminal_caps=removed,actual_annual_manifold_cap_events=cap_events,actual_exact_true_tip_continuous_taper_rings=tip_rows,actual_individual_new_needles_physical_face_seats=needles)
    proof=dict(variant=T['variant'],scale_class=T['scale_class'],vigor_class=T['vigor_class'],actual_exact_old_288_wood_vertices=True,actual_unchanged_old_wood_faces_except_selected_tip_cap_count=len(allowed),actual_old_removed_terminal_caps=len(removed),actual_continuous_annual_shells=len(cap_events),actual_welded_lateral_grafts=sum(int(z['parent_socket_removed_face_index']is not None)for z in cap_events),actual_complete_source_closed_oriented_edges=True,actual_all_annual_cap_events_have_exact_shared_boundary=True,actual_near_native_annual_radius_jump_ratio_new=1.,actual_old_first_growth_radius_jump_min=float(min(first_j)),actual_old_first_growth_radius_jump_max=float(max(first_j)),actual_old_internal_year_radius_jump_min=float(min(jumps)),actual_old_internal_year_radius_jump_max=float(max(jumps)),actual_exact_new_individual_needle_count=old_count,actual_new_physical_needle_surface_barycentric_count=source_face_barys,actual_max_tiny_needle_peg_depth_module_m=max_peg,actual_max_needle_base_translation_module_m=max_delta,actual_max_graft_avoidance_needle_azimuth_change_rad=max_angle,actual_min_full_wood_triangle_area_m2=float(area.min()),actual_full_new_wood_vertex_count=len(vv),actual_full_new_wood_face_count=len(F),actual_full_new_wood_position_sha256=H(vv.astype('<f4').tobytes()),actual_full_new_wood_topology_sha256=H(json.dumps(F,separators=(',',':')).encode()))
    return new_source,proof

def main(out):
    assert not out.exists()
    p=BASE/'colorado-blue-spruce/d12-evergreen-cohort-renewal-study-v2';assert disk(p/'actual-v2-evergreen-cohort-renewal-source.json')==V2
    v4=BASE/'spruce-evergreen-cohort-calendar-groups-v4/exact-calendar-group-proof/source-proof.json';assert disk(v4)==V4
    q=json.loads((p/'actual-v2-evergreen-cohort-renewal-source.json').read_bytes())
    sys.path.insert(0,str(BASE/'colorado-blue-spruce/revision-d6/Source'));import crown_modules as CM
    sources={};old={};T0={}
    for t in q['actual_two_exact_original_template_partitions_and_12_real_native_tip_records']:
        v=t['variant'];p0=CM.spruce_module(v);vertices=np.asarray(p0.vertices,'<f4')
        assert H(vertices.tobytes())==t['actual_exact_template_position_sha256'] and H(np.asarray([i for f in p0.faces for i in f],'i4').tobytes())==t['actual_exact_template_face_index_sha256']
        sources[v]=p0
    results=[];z=[]
    for i,t in enumerate(q['actual_new_true_tip_multiannual_woody_and_needle_recipes']):
        g,proof=build(t,sources[t['variant']]);z.append(g);results.append(proof);print('exact welded source recipe',i+1,'/',44,proof['actual_exact_new_individual_needle_count'],flush=True)
    assert len(z)==44
    data=(json.dumps(z,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
    rec=dict(scope='Pure exact source annual weld/taper and physical new individual needle seat study. Existing V2/V4 clock/placement/old source preserved. Native evaluated camera/resource validation mandatory before acceptance.',source_exact_V2_geometry_sha256=V2,source_exact_V4_calendar_sha256=V4,actual_new_exact_shared_old_terminal_rings=sum(x['actual_old_removed_terminal_caps']for x in results),actual_new_exact_connected_annual_shells=sum(x['actual_continuous_annual_shells']for x in results),actual_new_exact_opened_lateral_union_count=sum(x['actual_welded_lateral_grafts']for x in results),actual_new_exact_real_needle_triangle_seats=sum(x['actual_new_physical_needle_surface_barycentric_count']for x in results),actual_all_new_annual_taper_radius_jumps_exact_unity=True,actual_original_native_288_woody_template_positions_exact=True,actual_biological_new_needle_identity_length_retirement_unchanged=True,actual_all_new_wood_manifold_and_annual_birth_cap_events_exact_source=True,actual_source_recipe_rows=results,actual_native_visual_acceptance=False,local_source_cache=dict(name='welded-tip-source-recipes.json',bytes=len(data),sha256=H(data)))
    out.mkdir(mode=0o700)
    with (out/rec['local_source_cache']['name']).open('xb')as f:f.write(data)
    p=out/'source-proof.json'
    with p.open('x')as f:json.dump(rec,f,sort_keys=True,indent=2);f.write('\n')
    print(disk(p),p.stat().st_size,rec['local_source_cache'],flush=True)
if __name__=='__main__':assert len(sys.argv)==2;main(Path(sys.argv[1]))
