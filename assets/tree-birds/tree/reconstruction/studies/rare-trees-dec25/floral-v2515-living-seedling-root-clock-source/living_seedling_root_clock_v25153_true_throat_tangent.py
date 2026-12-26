"""V251.5.3 age-resolved living root–hypocotyl collar on exact existing body.
Actual seedling root Q1/Q2 were collapsed at submicrometre separation
below soil, while adult-based parent root openings occupied centimetres
of above-ground hypocotyl. Root-clock remap only in undeveloped early
age. True existing graph root courses, actual prior root terminal and
upper body/old protected support coordinate identities stay exact.
Same native topology candidate; mature V251.2 root anatomy unaffected.
No fake stub, root relocation from plant, scale entire tree, or native run.
"""
import math
from plant_graph import length_fraction,depth_fraction,smooth
from vascular_skin_final import basis
from adaptive_root_collar_emergence import mean,dot,sub,norm,unit

def blend(a,b,t):return tuple(x*(1-t)+y*t for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,k):return tuple(x*k for x in a)
def early_seedling_root_collar(src,skin,roots,grade,protected,frame):
    # Separate primary root establishment vs later secondary wood age.
    # Existing original root course is already substantially extended by
    # ~65f. Return to exact previous scene anatomy at f85, independent of
    # flower/leaf and trunk upper growth clocks.
    alpha=1.-smooth((frame-25.)/60.)
    if alpha<=0:return dict(src),dict(frame=frame,early_source_alpha=0.,source_original_body_exact=True)
    out=dict(src);rootv={i for d in roots.values()for vs in d['all_original_root_rings']for i in vs};parent={i for d in roots.values()for i in d['original_parent_opening_vertices']}
    desc=skin.descriptors;assert all(desc[i][0]==0 for i in parent)and not (parent|rootv)&set(protected)
    # Resolve the true trunk root collar from actual stored root opening
    # limits, not a fixed soil plane. All old leaf/branch support stencils
    # remain unattached to this changed source root/collar region.
    pu=max(skin.plans[0]['us'][desc[i][1]]for i in parent)
    protected_u=[skin.plans[0]['us'][desc[i][1]]for i in protected if desc[i][0]==0]
    u_bound=min(u for u in skin.plans[0]['us']if pu<u<=.18 and u<=min(protected_u,default=.30))
    root_parent_top=max(src[i][2]-grade.low(src[i][0],src[i][1])for i in parent)
    collar_end=min(src[i][2]-grade.low(src[i][0],src[i][1])for i,(aid,k,j) in enumerate(desc)if aid==0 and skin.plans[0]['us'][k]==u_bound and i in src)
    if not (parent and root_parent_top>0. and collar_end>0.):raise RuntimeError('actual seedling living root collar and unchanged upper body anchor absent')
    # Actual original living basal axis radius, not an adult root radius.
    path=skin.paths[0];real_basal_radius=path.at(0.)[2]*depth_fraction(skin.axes[0],frame)
    target=min(root_parent_top,max(.003,real_basal_radius*1.85))
    desired=root_parent_top-alpha*(root_parent_top-target)
    def height(z,u):
        # Exact old tissue ring at first protected station is an immovable
        # upper anchor, even when the original hidden future root and trunk
        # rings have virtually identical heights. Work by true axial ring
        # source station, not a nearly singular old-z interpolation.
        if z<=0. or u>=u_bound:return z
        fade=1.-smooth((u-pu)/(u_bound-pu))
        return z*(1.-(1.-desired/root_parent_top)*fade)
    changed_trunk=[]
    for i,p in src.items():
        aid,k,j=desc[i]
        if aid!=0 or skin.plans[0]['us'][k]>=u_bound:continue
        if i in protected:continue
        g=grade.low(p[0],p[1]);z=g+height(p[2]-g,skin.plans[0]['us'][k])
        q=(p[0],p[1],z)
        if q!=p:out[i]=q;changed_trunk.append(i)
    results=[]
    for aid,d in sorted(roots.items()):
        a=skin.axes[aid];p=skin.paths[aid];us=skin.plans[aid]['us'];original=d['all_original_root_rings'];n=len(original[0]);assert len(us)==len(original)
        centers=[mean(src[i]for i in row)for row in original];tip=centers[-1];u_front=length_fraction(a,frame);depth=depth_fraction(a,frame);start=us[0]
        # Reallocate existing actual root ring topology to the existing
        # living root length. Nothing extends beyond original actual tip.
        # Before adult first-ring station exists, living first ring sits
        # at an actual early throat within the physical living course.
        living_start=min(start,u_front*.19)
        first_ref=p.at(living_start)[0];tip_ref=p.at(u_front)[0]
        root_translation=sub(tip,tip_ref)
        base_center=mean(out[i]for i in d['original_parent_opening_vertices']);q0=add(first_ref,root_translation)
        _,t0,r0=p.at(living_start);radial=unit((t0[0],t0[1],0.));assert norm(radial)>.5
        r_age=r0*depth
        # Real parent-surface loop center already lies on the actual root
        # azimuth. A short, anatomically supported collar elbow moves into
        # the original physical root course just outside its parent wall.
        throat=max(.0004,min(.004,r_age*.92))
        x=base_center[0]+radial[0]*throat;y=base_center[1]+radial[1]*throat
        root_grade=grade.low(x,y)
        z=min(base_center[2]-.16*r_age,root_grade+.22*r_age)
        first=(x,y,z);shift=sub(first,q0)
        def course(t):
            u=living_start+(u_front-living_start)*t
            q=add(p.at(u)[0],root_translation)
            # Both endpoints inherit their true measured old root source
            # tangent: zero first derivative of the local displacement.
            # Previous quadratic fade caused an abrupt downward collar
            # tangent at seedling root emergence.
            return add(q,mul(shift,1.-smooth(t))),u
        # True original final radius is physically tiny at seedling age.
        # Interpolate actual unscaled source radius to that tip, not an
        # artificial larger adult root end.
        original_tip_radius=sum(norm(sub(src[i],tip))for i in original[-1])/n
        cooked=[]
        for k,u0 in enumerate(us):
            t=(u0-start)/(1.-start);q,u=course(t);_,ta,rr=p.at(u)
            h=1e-4;qa,_=course(max(0.,t-h));qb,_=course(min(1.,t+h));ta=unit(sub(qb,qa));assert norm(ta)>.5
            xbasis,ybasis,_=basis(ta,skin.ref[aid]);v=rr*depth;tip_w=smooth((t-.72)/.28);v=v*(1-tip_w)+original_tip_radius*tip_w
            for j,i in enumerate(original[k]):
                # Same species source irregular radial shape; no additional
                # actor or root graph. Existing ring index and IDs preserved.
                if k==len(us)-1:continue
                rvec=skin.radial(aid,u,math.tau*j/n,xbasis,ybasis,v)
                c=add(q,rvec);out[i]=blend(src[i],c,alpha)
            cooked.append(mean(out[i]for i in original[k]))
        assert all(out[i]==src[i]for i in original[-1]);assert all(math.isfinite(v)for row in original for i in row for v in out[i]);actual_root_extent=max(math.hypot(out[i][0],out[i][1])for row in original for i in row);old_root_extent=max(math.hypot(src[i][0],src[i][1])for row in original for i in row)
        results.append(dict(root=aid,source_original_living_true_root_front=u_front,source_early_living_first_ring_station=living_start,source_original_parent_socket_mean_z_m=mean(src[i]for i in d['original_parent_opening_vertices'])[2],source_corrected_parent_socket_mean_z_m=base_center[2],source_old_first_to_second_spacing_m=math.dist(centers[0],centers[1]),source_current_first_to_second_spacing_m=math.dist(cooked[0],cooked[1]),source_actual_root_terminal_unchanged=True,source_old_actual_root_course_max_radius_m=old_root_extent,source_current_actual_root_course_max_radius_m=actual_root_extent,source_actual_early_corrected_first_ring_center_tangent_alignment=dot(unit(sub(cooked[1],cooked[0])),unit(p.at(living_start)[1])),source_first_root_ring_actual_grade_clearance_m=max(out[i][2]-grade.low(out[i][0],out[i][1])for i in original[0])))
    assert all(out[i]==src[i]for i in protected)and all(out[i]==src[i]for i in src if i not in rootv and i not in changed_trunk)
    return out,dict(frame=frame,early_source_alpha=alpha,actual_original_parent_opening_top_clearance_m=root_parent_top,source_corrected_parent_opening_top_clearance_m=desired,actual_same_upper_anchor_clearance_m=collar_end,actual_same_upper_anchor_station=u_bound,actual_old_protected_support_coordinate_count=len(protected),actual_old_protected_support_coordinates_exact=True,actual_other_original_coordinates_exact=True,source_changed_basal_trunk_vertex_count=len(changed_trunk),source_max_actual_basal_trunk_displacement_m=max((math.dist(src[i],out[i])for i in changed_trunk),default=0.),source_root_course_rows=results)
