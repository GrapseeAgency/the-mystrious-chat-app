"""Actual same Japanese-maple adult year new woody growth, source-only V16.
Uses immutable V12 true opposite terminal bud supports and V15 exact mature
wood. New physically joined tiny vegetative shoots only on sterile source
axes (no flower/fruit source moved). Existing vertex IDs and real original
leaf-support faces retained. Dormant patch triangulates the original exact
parent triangle; continuous closed collar extends gradually after bud open.
Native triangle, wind, organ seat and optical verification mandatory.
"""
import sys,json,hashlib,math,collections
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
W15='f0d8461bda7a45198c55a0e486c380fe08e254259a0bc506ab63d1a56cbd3e84';P15='a856456324e693de777035444f0a1a3c8ddc03b0ed9fad24839f022e95fd4bdb';SITES='b0c1edaf4ef57e063c6817ee086b6093b8ea81c0c99b0b9e3b5796d00b61b1a8';C14='90c2b4597a218f131fe5c4b85de7c6cee87396b60e3f9b9aa8c2cd8f3a767e45';F11='d6a3e3854d6a006f19416c80fe032614d2ee314240bcef5611af570b5c4005f2';LEAFPROTO='bc5a76f7544e9e47364a93011a05dc865408775a7ef6b740a8aa60b260cefee4';LEAFROOT=np.asarray([-5.337610894154746e-19,.00469616986811161,.002030258998274803]);LEAFCHORD=1.291762
def H(x):return hashlib.sha256(x).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def unit(v):
    p=np.asarray(v,'f8');n=np.linalg.norm(p);assert n>1e-12;return p/n
def f32(v):return np.asarray(v,'<f4')
def tri(f):return [(f[0],f[i],f[i+1])for i in range(1,len(f)-1)]
def area(p):return .5*float(np.linalg.norm(np.cross(p[1]-p[0],p[2]-p[0])))
def frame(t,ref):
    t=unit(t);u=unit(ref-t*np.dot(ref,t));return u,unit(np.cross(t,u))
def zipper(a,b):
    n,m=len(a),len(b);out=[];i=j=0
    while i<n or j<m:
        x=(i+1)*m if i<n else 10**9;y=(j+1)*n if j<m else 10**9
        if x==y:out.append((a[i%n],a[(i+1)%n],b[(j+1)%m],b[j%m]));i+=1;j+=1
        elif x<y:out.append((a[i%n],a[(i+1)%n],b[j%m]));i+=1
        else:out.append((a[i%n],b[(j+1)%m],b[j%m]));j+=1
    return out
def edge_counts(F):
    e=collections.Counter();d=collections.Counter()
    for f in F:
        for a,b in zip(f,f[1:]+f[:1]):e[tuple(sorted((a,b)))]+=1;d[a,b]+=1
    return e,d
def nearest_triangle_point(p,T):
    # Exact point-to-closed-triangle via interior barycentric and all edges.
    A=T[:,0];B=T[:,1];C=T[:,2];ab=B-A;ac=C-A;q=p-A;d00=np.einsum('ij,ij->i',ab,ab);d01=np.einsum('ij,ij->i',ab,ac);d11=np.einsum('ij,ij->i',ac,ac);d20=np.einsum('ij,ij->i',q,ab);d21=np.einsum('ij,ij->i',q,ac);det=d00*d11-d01*d01;ok=det>1e-25
    v=np.divide(d11*d20-d01*d21,det,out=np.zeros_like(det),where=ok);w=np.divide(d00*d21-d01*d20,det,out=np.zeros_like(det),where=ok);inside=ok&(v>=0)&(w>=0)&(v+w<=1)
    P=A+ab*v[:,None]+ac*w[:,None];D=np.where(inside,np.linalg.norm(P-p,axis=1),np.inf)
    for a,b in ((A,B),(B,C),(C,A)):
        d=b-a;l=np.einsum('ij,ij->i',d,d);u=np.clip(np.divide(np.einsum('ij,ij->i',p-a,d),l,out=np.zeros_like(l),where=l>1e-25),0.,1.);D=np.minimum(D,np.linalg.norm(a+d*u[:,None]-p,axis=1))
    return D
def exact_clearance(p,T,center,radius,tree,omit=None):
    # Bounding spheres provide conservative complete broad phase for
    # candidate point/body clearance. No nearest-vertex approximation.
    inds=tree.query_ball_point(p,float(radius.max())+.008);ids=np.asarray(inds,'i4')
    if len(ids):
        keep=np.linalg.norm(center[ids]-p,axis=1)<=radius[ids]+.008
        if omit is not None:keep&=~np.isin(ids,omit)
        ids=ids[keep]
    if not len(ids):return .008
    return float(min(.008,np.min(nearest_triangle_point(p,T[ids]))))
def old_quad_planarity(P):
    a=P[:,1]-P[:,0];b=P[:,2]-P[:,0];n=np.cross(a,b);l=np.linalg.norm(n,axis=1);ok=l>1e-11
    if not np.any(ok):return 0.
    return float(np.max(abs(np.einsum('ij,ij->i',n[ok],P[ok,3]-P[ok,0]))/l[ok]))
def pick_candidates(V,F,layout,sites,used):
    mature=V[-1].astype('f8');triangles=np.asarray([t for f in F for t in tri(f)],'i4');Tv=mature[triangles];cent=Tv.mean(1);radius=np.max(np.linalg.norm(Tv-cent[:,None,:],axis=2),axis=1);tree=cKDTree(cent);vfaces=collections.defaultdict(list)
    for fi,f in enumerate(F):
        for k in f:vfaces[k].append(fi)
    flowers={x['axis']for x in sites['actual_40_existing_inflorescence_support_sites']};Fl=np.asarray([x['actual_terminal_flower_surface_seat_m']for x in sites['actual_40_existing_inflorescence_support_sites']]);out=[];old_near=cKDTree(mature[:51512]);exclusion=0
    for row in sites['actual_133_existing_opposed_bud_sites']:
        axis=row['axis']
        if axis in flowers:continue
        off,n,s=layout[axis];host=range(off,off+n*s);hostmask=np.all((triangles>=off)&(triangles<off+n*s),axis=1);omit=np.flatnonzero(hostmask)
        t=unit(row['actual_terminal_tangent_direction']);rr=row['actual_terminal_twig_radius_m']
        for side,(k,p,d) in enumerate(zip(row['actual_bud_opposite_surface_indices'],row['actual_bud_opposite_surface_seats_m'],row['actual_bud_outward_directions'])):
            p=np.asarray(p,'f8');d=unit(d);assert np.linalg.norm(p-mature[k])<1e-12
            options=[]
            for fi in vfaces[k]:
                f=F[fi]
                if len(f)!=4 or not all(j in host for j in f):continue
                ts=tri(f)
                if any(tuple(sorted(a))in used for a in ts):continue
                plan=old_quad_planarity(V[:,f].astype('f8'))
                # Native old quad nearly planar under all actual source keys.
                if plan>3e-6:continue
                for T in ts:
                    if k not in T:continue
                    X=mature[list(T)];nn=np.cross(X[1]-X[0],X[2]-X[0]);
                    if np.linalg.norm(nn)<=1e-12:exclusion+=1;continue
                    normal=unit(nn);align=float(np.dot(normal,d))
                    if align<.38:continue
                    C=np.full(3,.10);C[T.index(k)]=.80;seat=C@X;dist=float(np.linalg.norm(seat-p))
                    if dist>.0013:continue
                    ar=area(X);equiv=math.sqrt(ar/math.pi)
                    dscale=min(.26,.44*rr/equiv)
                    hole=equiv*dscale
                    if hole<.000075:continue
                    # A triangular inset centered on a non-centroid source
                    # bary point does NOT have that nominal point as actual
                    # centroid. Use true inner socket center for all physical
                    # source clearance/growing centerline tests.
                    SC=C*(1-dscale)+np.ones(3)*dscale/3.;seat=SC@X;dist=float(np.linalg.norm(seat-p))
                    if dist>.0013:continue
                    rank=align-.14*(dist/.0013)-.08*plan/3e-6
                    options.append((rank,fi,f,T,C,seat,normal,hole,dscale,plan))
            if not options:continue
            options.sort(key=lambda x:-x[0])
            for rank,fi,f,T,C,seat,normal,hole,ds,plan in options:
                phase=(axis*7)%11;seed=axis*1.327+side*2.79;direction=unit(.78*d+.22*t+.12*normal)
                L=min(.049,max(.023,row['actual_local_twig_length_m']*(.47+.22*(.5+.5*math.sin(seed)))))
                lift=np.array([0.,0.,1.]);bend=lift-direction*np.dot(lift,direction)
                if np.linalg.norm(bend)<1e-8:bend=normal-direction*np.dot(normal,direction)
                bend=unit(bend)*(.08+.09*(.5+.5*math.cos(seed)))
                path=[seat+L*(u*direction+u*u*bend)for u in np.linspace(.16,1.,10)]
                # Intentional overlap into proper original host allowed
                # only at the true source socket; other old wood checked
                # completely by conservative broad-phase actual triangles.
                clearance=min(exact_clearance(z,Tv,cent,radius,tree,omit)for z in path)
                ownclear=min(exact_clearance(z,Tv,cent,radius,tree,None)for z in path[2:])
                flowerdist=min(float(np.linalg.norm(Fl-z,axis=1).min())for z in path)
                if clearance<.0012 or ownclear<.00085 or flowerdist<.020:continue
                # Favor little terminal advances into available crown space,
                # not artificial padding near busy original flowers/twigs.
                tip=path[-1];gain=np.linalg.norm(tip[:2])-np.linalg.norm(seat[:2]);score=.42*rank+.42*min(1.,clearance/.006)+.16*np.clip(gain/.035,-1.,1.)
                out.append(dict(axis=axis,side=side,old_bud_vertex=k,old_bud_seat=p.tolist(),source_old_quad_id=fi,source_old_quad_vertices=list(f),source_old_triangle_indices=list(T),exact_source_triangle_collar_bary=C.tolist(),exact_source_collar_center_m=seat.tolist(),actual_source_quad_max_plane_deviation_all_15_poses_m=plan,actual_source_parent_face_normal=normal.tolist(),actual_true_new_twig_radius_equivalent_m=hole,actual_inner_hole_fraction=ds,actual_new_twig_direction=direction.tolist(),actual_new_twig_bend=bend.tolist(),actual_new_twig_source_length_m=L,actual_new_twig_tip_source_m=tip.tolist(),actual_other_old_wood_clearance_m=clearance,actual_after_source_collar_old_wood_clearance_m=ownclear,actual_existing_flower_support_clearance_m=flowerdist,source_bud_phase=phase,score=float(score)))
                break
    return out,exclusion
def select(candidates):
    # Deterministically distributed actual source crown regions. Each chosen
    # old bud remains same source axis; never move flower-bearing axes.
    axes=collections.Counter();used=set();cells=collections.Counter();out=[]
    for c in sorted(candidates,key=lambda q:-q['score']):
        ax=c['axis'];face=c['source_old_quad_id'];p=np.asarray(c['actual_new_twig_tip_source_m']);theta=int((math.atan2(p[1],p[0])+math.pi)/(math.tau)*8)%8;height=int(p[2]/.40);cell=theta,height
        if face in used or axes[ax]>=2 or cells[cell]>=6:continue
        if axes[ax] and c['score']<.46:continue
        if any(np.linalg.norm(p-np.asarray(x['actual_new_twig_tip_source_m']))<.017 for x in out):continue
        out.append(c);axes[ax]+=1;used.add(face);cells[cell]+=1
        if len(out)>=64:break
    assert len(out)>=40 and len(set(q['axis']for q in out))>=30
    return sorted(out,key=lambda x:(x['axis'],x['side'])),cells
def patch(c,original,at):
    T=c['source_old_triangle_indices'];X=original[T];nominal=np.asarray(c['exact_source_triangle_collar_bary']);rad=c['actual_true_new_twig_radius_equivalent_m'];ds=c['actual_inner_hole_fraction'];d=unit(c['actual_new_twig_direction']);bend=np.asarray(c['actual_new_twig_bend']);L=c['actual_new_twig_source_length_m']
    innerB=np.asarray([nominal*(1-ds)+np.eye(3)[i]*ds for i in range(3)]);center=innerB.mean(0);seat=center@X;assert np.linalg.norm(seat-np.asarray(c['exact_source_collar_center_m']))<1e-12;inner=innerB@X;B=list(innerB);Y=list(inner);ring0=list(range(at,at+3));rings=[ring0];count=3;ref=inner[0]-seat
    relative_t=(.07,.24,.43,.62,.80,1.)
    for j,u in enumerate(relative_t):
        P=seat+L*(u*d+u*u*bend);tang=unit(d+2*u*bend);a,b=frame(tang,ref);R=rad*(.28+.67*(1-u)**.72)
        ring=list(range(at+count,at+count+6));rings.append(ring)
        dormant_size=(.86,.72,.56,.40,.25,.10)[j]
        for k in range(6):
            w=k*.5;i=int(w)%3;v=w-int(w);bv=innerB[i]*(1-v)+innerB[(i+1)%3]*v;B.append(center+(bv-center)*dormant_size*(1.025 if j>0 and k%2 else 1.))
            Y.append(P+R*(a*math.cos(k*math.tau/6)+b*math.sin(k*math.tau/6)))
        ref=Y[-6]-P;count+=6
    B=np.asarray(B,'f8');Y=np.asarray(Y,'f8');D=B@X;assert len(B)==39 and np.max(abs(B.sum(1)-1.))<1e-12 and np.min(B)>0.
    faces=zipper(T,ring0)
    for a,b in zip(rings[:-1],rings[1:]):faces.extend(zipper(a,b))
    faces.append(tuple(rings[-1]))
    edges,ori=edge_counts(faces);boundary={k for k,v in edges.items()if v==1};assert boundary=={tuple(sorted((T[i],T[(i+1)%3])))for i in range(3)}and all(v in (1,2)for v in edges.values())and all(ori[a,b]==ori[b,a]==1 for (a,b),v in edges.items()if v==2)
    # Dormant patch is a true exact triangulation of the actual host face,
    # not an extra visible double layer or a hollow capped separate twig.
    ids={k:p for k,p in zip(T,X)};ids.update({at+i:p for i,p in enumerate(D)});tf=[t for f in faces for t in tri(f)];oldnormal=unit(np.cross(X[1]-X[0],X[2]-X[0]));areas=[]
    for f in tf:
        v=np.asarray([ids[i]for i in f]);normal=np.cross(v[1]-v[0],v[2]-v[0]);assert np.dot(normal,oldnormal)>1e-15;areas.append(.5*np.linalg.norm(normal))
    assert abs(sum(areas)-area(X))<1e-12
    # None of the real local faces degenerates during actual phased extrusion.
    min_area=1e100;last_vo=[];centerrows=[]
    for g in (0.,.006,.025,.1,.35,.7,1.):
        Z=D+(Y-D)*g;ids.update({at+i:p for i,p in enumerate(Z)});v=np.asarray([[ids[j]for j in f]for f in tf]);ar=.5*np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1);assert float(ar.min())>1e-15;min_area=min(float(ar.min()),min_area)
        centers=np.asarray([np.mean([ids[i]for i in ring],axis=0)for ring in rings]);long=(centers-seat)@d
        if g>0:assert np.all(np.diff(long)>0)
        centerrows.append(dict(growth_fraction=g,actual_min_face_area_m2=float(ar.min()),actual_centerline_projections_m=long.tolist()))
    # Opposite paired leaves on two genuine same-shoot body station rings,
    # rest seat is real new surface vertex and old prototype actual petiole
    # root is explicitly accounted for, not the object's nominal origin.
    leaves=[];birth=742+c['source_bud_phase'];full=806+c['source_bud_phase']
    for node,ring in enumerate((rings[2],rings[4])):
        pts=Y[np.asarray(ring)-at];C=pts.mean(0);tang=unit(d+2*relative_t[(2,4)[node]-1]*bend)
        for side,k in enumerate((0,3)):
            vi=ring[k];pos=Y[vi-at];radial=unit(pos-C);direction=unit(.86*radial+.22*tang+np.array([0.,0.,-.10]))
            p0=.044+.021*(.5+.5*math.sin(c['axis']*1.731+node*.89+side*2.1));scale=p0/LEAFCHORD
            opening=birth+int((relative_t[(2,4)[node]-1])*(full-birth))+3+side;lf=opening+22;release=940+(c['axis']*13+node*19+side*7)%37;flight=34+(c['axis']*7+node*3+side)%19
            assert opening<lf<845 and 940<=release<=976 and release+flight<1040
            leaves.append(dict(shoot_axis=c['axis'],shoot_bud_side=c['side'],opposite_node=node,opposite_leaf_side=side,actual_new_twig_physical_support_vertex=vi,actual_source_leaf_seat_m=pos.tolist(),actual_leaf_direction_unit=direction.tolist(),actual_original_leaf_prototype_source_hash=LEAFPROTO,actual_original_leaf_prototype_unit_root_vertex0=LEAFROOT.tolist(),actual_native_plant_leaf_chord_target_m=p0,actual_real_native_leaf_uniform_scale=scale,leaf_open=opening,leaf_full=lf,leaf_release=release,detached_flight_length_frames=flight,detached_first_actual_world_position_must_be_measured=True,ground_target_must_use_actual_original_terrain=True))
    assert len(leaves)==4
    winter=[dict(support_vertex=rings[-2][k],actual_growth_year_birth=970+c['source_bud_phase'],actual_winter_full=1010+c['source_bud_phase'],same_actual_V12_bud_prototype=True)for k in (0,3)]
    return B,D,Y,faces,rings,leaves,winter,centerrows,min_area,birth,full
def main(out):
    assert not out.exists()
    p=BASE/'japanese-maple/root-and-growth-combined-source-v15-expectations';assert disk(p/'source-proof.json')==P15 and disk(p/'root-and-persistent-growth-combined-wood-poses.f32')==W15
    V=np.fromfile(p/'root-and-persistent-growth-combined-wood-poses.f32','<f4').reshape(15,53505,3).astype('f8')
    sp=BASE/'japanese-maple/v12-adult-phenology-expectations/adult-real-source-sites.json';assert disk(sp)==SITES;sites=json.loads(sp.read_bytes())
    cp=BASE/'maple-persistent-growth-native-v1/native-contract.json';assert disk(cp)==C14;cn=json.loads(cp.read_bytes());layout=cn['actual_1040_original_axis_layout']
    f=BASE/'japanese-maple/v11-native-expectations/wood-faces.json';assert disk(f)==F11;F=[tuple(x)for x in json.loads(f.read_bytes())]
    lp=BASE/'japanese-maple/adult-leaf-source-seat-evidence-verified-v1/source-proof.json';l=json.loads(lp.read_bytes());assert len(l['actual_native_prototype_dimensions'])==4
    np0=lp.parent/'all-source-seat-distance-records.json';assert disk(np0)==l['local_all_exact_triangle_correspondences']['sha256'];nearest=json.loads(np0.read_bytes());assert len(nearest)==3306
    used={tuple(sorted(x['actual_source_triangle_vertex_ids']))for x in nearest}
    candidates,excluded=pick_candidates(V,F,layout,sites,used);chosen,cells=select(candidates);print('candidate suitable actual sterile buds',len(candidates),'selected actual physical annual shoots',len(chosen),flush=True)
    mature=V[-1];at=len(mature);Dall=[];Yall=[];Fnew={};shoots=[];leaves=[];winter=[];bary=[];phases=collections.Counter();min_area=1e100;old_total=0.
    for c in chosen:
        B,D,Y,faces,rings,leaf,wint,stage,min_a,start,full=patch(c,mature,at)
        oldface=tuple(c['source_old_quad_vertices']);target=tuple(c['source_old_triangle_indices']);fi=c['source_old_quad_id'];assert fi not in Fnew and F[fi]==oldface
        remains=[x for x in tri(oldface)if x!=target];assert len(remains)==1 and all(tuple(sorted(x))not in used for x in tri(oldface))
        Fnew[fi]=remains+faces;Dall.extend(D);Yall.extend(Y);bary.extend(dict(source_old_triangle_vertex_ids=list(target),source_exact_barycentric=w.tolist(),source_true_growth_phase=c['source_bud_phase'])for w in B);leaves.extend(leaf);winter.extend(wint);min_area=min(min_area,min_a);phases[c['source_bud_phase']]+=1
        shoots.append(dict(c,actual_new_source_vertex_start=at,actual_new_source_vertex_count=len(B),actual_living_new_annual_shoot_birth=start,actual_living_new_annual_shoot_full=full,actual_new_real_parent_welded_socket_ring=rings[0],actual_new_6_vertex_cambial_growth_rings=rings[1:],actual_new_source_local_patch_face_count=len(faces),actual_dormant_and_partial_source_growth_stage_checks=stage,actual_old_source_face_surface_dormant_area_exact=True,actual_new_wood_persists_after_autumn=True))
        at+=len(B)
    FF=[]
    for i,face in enumerate(F):FF.extend(Fnew.get(i,[face]))
    edges,dr=edge_counts(FF);assert all(n==2 for n in edges.values())and all(dr[a,b]==dr[b,a]==1 for a,b in edges);assert len(set(FF))==len(FF)
    # All original source vertex IDs exactly same; actual old face topology
    # only the selected sterile bud host quads changed. Existing nearest
    # adult leaf-support source triangles remain old and present unchanged.
    assert len(Fnew)==len(shoots)and len(FF)==len(F)-len(shoots)+sum(map(len,Fnew.values()))
    assert len(leaves)==4*len(shoots)and len(winter)==2*len(shoots)
    allB=np.asarray([x['source_exact_barycentric']for x in bary],'f8');allT=np.asarray([x['source_old_triangle_vertex_ids']for x in bary],'i4')
    dorm=np.einsum('ij,fijk->fik',allB,V[:,allT]);newadult=np.asarray(Yall,'f8');assert np.max(abs(dorm[-1]-np.asarray(Dall)))<1e-12
    # Source exact dormant graft surface for ALL original 15 source poses.
    # Original old quad is retained as two exact prior constituent triangles,
    # with only one triangle split into a planar closed patch and no moved
    # original vertex. Validate full prior mesh area at every host patch.
    max_area_error=0.;old_stage_checks=0
    allv=np.concatenate([V,dorm],axis=1)
    for c in shoots:
        fi=c['source_old_quad_id'];sub=np.asarray([t for face in Fnew[fi]for t in tri(face)],'i4');base=np.asarray(tri(F[fi]),'i4');V0=V[:,base];V1=allv[:,sub]
        A=.5*np.linalg.norm(np.cross(V0[:,:,1]-V0[:,:,0],V0[:,:,2]-V0[:,:,0]),axis=2).sum(1);B0=.5*np.linalg.norm(np.cross(V1[:,:,1]-V1[:,:,0],V1[:,:,2]-V1[:,:,0]),axis=2).sum(1);max_area_error=max(max_area_error,float(np.max(abs(A-B0))));old_stage_checks+=len(A);assert np.max(abs(A-B0))<1e-11
    delta=newadult-dorm[-1];assert np.isfinite(delta).all();assert len(phases)<=11
    result=dict(scope='Distinct true adult-year Maple vegetative wood and opposite leaves from actual sterile original V12 terminal bud sites. Full original pre-existing vertex IDs preserved, physically welded parent socket patch dormant exactly prior triangle all earlier actual source poses, no native optics/resource acceptance. Actual native old quad triangulation/leaf/root/wind verification remains required.',source_exact_V15_merged_wood_sha256=W15,source_exact_V15_merge_proof_sha256=P15,source_exact_V12_source_bud_flower_flight_sites_sha256=SITES,source_exact_native_existing_leaf_prototype_position_sha256=LEAFPROTO,actual_old_all_53505_original_vertices_unchanged=True,actual_excluded_source_old_degenerate_host_triangles=excluded,actual_40_original_flower_sites_and_398_existing_samara_flights_not_used_or_moved=True,actual_old_all_existing_leaf_support_faces_untouched=True,actual_selected_real_source_sterile_bud_axes=len({x['axis']for x in shoots}),actual_real_new_annual_shoot_count=len(shoots),actual_new_opposite_real_leaf_count=len(leaves),actual_new_terminal_winter_bud_count=len(winter),actual_local_annual_welded_source_quads_replaced=len(Fnew),actual_first_dormant_coarse_to_fine_zipper_midpoint_factor=1.0,actual_later_dormant_six_ring_convex_midpoint_radial_factor=1.025,actual_true_inner_socket_centroid_used_for_all_annual_branch_growth_ring_centers=True,actual_original_wood_surface_closed_winding_full=True,actual_earlier_dormant_original_surface_area_15_pose_witnesses=old_stage_checks,actual_global_old_dormant_source_patch_area_max_residual_m2=max_area_error,actual_min_new_growth_stage_face_area_m2=min_area,actual_max_original_host_quad_plane_dev_m=max(x['actual_source_quad_max_plane_deviation_all_15_poses_m']for x in shoots),actual_min_new_twig_other_old_wood_clearance_m=min(x['actual_other_old_wood_clearance_m']for x in shoots),actual_min_existing_flower_support_clearance_m=min(x['actual_existing_flower_support_clearance_m']for x in shoots),actual_annual_new_shoot_local_length_m=[min(x['actual_new_twig_source_length_m']for x in shoots),max(x['actual_new_twig_source_length_m']for x in shoots)],actual_new_true_short_annual_wood_year_phase_groups=dict(phases),actual_source_new_topology_vertices=at,actual_source_new_topology_faces=len(FF),actual_new_woody_growth_native_groups_at_most_11=True,actual_distinct_new_leaf_real_prototype_physical_chord_m=[min(x['actual_native_plant_leaf_chord_target_m']for x in leaves),max(x['actual_native_plant_leaf_chord_target_m']for x in leaves)],actual_old_source_all_food_and_organ_actor_clocks_preserved=True,actual_source_native_leaf_flight_and_ground_requires_actual_world_release_sample=True,actual_native_or_artist_acceptance=False)
    blob=(json.dumps(dict(shoots=shoots,leaves=leaves,winter_buds=winter,exact_original_face_replacements=Fnew,exact_new_complete_wood_faces=FF,exact_new_dormant_source_barycentric_rows=bary),sort_keys=True,separators=(',',':'))+'\n').encode()
    cache={'annual-shoot-grafts-and-seats.json':blob,'annual-shoot-dormant-added-15-source-poses.f32':f32(dorm).tobytes(),'annual-shoot-new-full-mature-offsets.f32':f32(delta).tobytes()}
    result['local_exact_source_cache']=[dict(name=k,bytes=len(v),sha256=H(v))for k,v in cache.items()]
    out.mkdir(mode=0o700)
    for k,v in cache.items():
        with(out/k).open('xb')as f:f.write(v)
    p=out/'source-proof.json'
    with p.open('x')as f:json.dump(result,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
    print(disk(p),p.stat().st_size,json.dumps({k:v for k,v in result.items()if k.startswith('actual_real_')or k.startswith('actual_new_opposite')or k.startswith('actual_annual_new')or k.startswith('actual_min_') or k.startswith('actual_global_')}),flush=True)
if __name__=='__main__':assert len(sys.argv)==2;main(Path(sys.argv[1]))
