"""E9 actual E8 physical blade source extension: the same original 120
thin bark laminae, unchanged original phase, host attachment vertices,
rooted core, physical footprint, source keys Basis/adult/rise. True
transverse free-edge bending around actual tissue arc with physical
thickness normal rotating (old lift delta translated both layers).
Four staged pose samples keep real tissue thickness through rolling.
No native or optical claim."""
import sys,json,math
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(BASE/'eucalyptus-e9-observed-stratified-bark-authority-v1'))
import e9_source_authority as E
P=E.P
def norm(v):return np.linalg.norm(v,axis=-1)
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-25)
def smooth(x):return P.smooth(x)
def shape(c,b,i,anglescale):
    r=c['rows'][i];v=c['A'][i].astype('f8');base=v[2];A=base[:119].reshape(17,7,3);O=base[119:].reshape(17,7,3);free=np.asarray(r['exact_physical_free_margin_weights'],'f8').reshape(17,7)
    T=c['old'][1][b['I'][i]].astype('f8').reshape(17,7,3,3);normal=unit(np.cross(T[:,:,1]-T[:,:,0],T[:,:,2]-T[:,:,0]));th=norm(O-A);result=[];edges=[];theta0=[]
    side=1 if free[:,-1].mean()>free[:,0].mean()else -1
    spans=[];views=[]
    for j in range(17):
        order=list(range(7))if side==1 else list(range(6,-1,-1))
        # Actual old core index is 3 or 4 across the ragged rows. Use
        # the smallest continuous shared physical source anchor line
        # containing every original attached-core vertex, rather than
        # discontinuously moving the root of the roll row-by-row.
        last=next(k for k in order[::-1]if free[j,k]<.035);k0=order.index(last);assert k0 in (3,4)
        attach=order[4];anchor=A[j,attach];n=normal[j,attach];t=A[j,order[5]]-anchor;t=unit(t-n*float(np.dot(t,n)))
        arc=np.r_[0.,np.cumsum(norm(np.diff(A[j,order[4:]],axis=0)))];L=arc[-1];assert L>.002
        spans.append(L);views.append((j,attach,tuple(order),arc,anchor,t,n))
    # The same continuous local radius along the complete longitudinal
    # strip gives a real approximately cylindrical roll. Natural actual
    # width varies, thus the local edge angle varies continuously without
    # stretching the longitudinal surface or jumping the attached seat.
    target=math.radians(110.+24.*math.sin(i*.765)+9.*math.sin(i*.291+1.7))*anglescale
    kappa=min(target/float(np.median(spans)),math.radians(150.)/max(spans),1./(3.*float(th.max())))
    for L,view in zip(spans,views):
        theta=kappa*L;theta0.append(theta);edges.append((*view,theta))
    for stage in (.25,.50,.75,1.):
        out=np.array(base,'f8');inner=out[:119].reshape(17,7,3);outer=out[119:].reshape(17,7,3)
        for j,anchoridx,order,arc,anchor,t,n,theta in edges:
            kk=order.index(anchoridx);L=arc[-1];k=theta*stage/L
            for m,h in enumerate(order[kk+1:],1):
                distance=arc[m];ang=k*distance
                # Actual arc at same tissue length with continuous tangent.
                # Keep original full real host curved/irregular positions,
                # then add only the true bent-tangent displacement.
                d=t*(math.sin(ang)/k-distance)+n*((1-math.cos(ang))/k)
                inner[j,h]=A[j,h]+d
                # Rotate actual two-layer physical thickness vector,
                # preserving magnitude. Earlier E8 kept it vertical even
                # on lifted margin, making a shallow glued-on strip.
                normal0=unit(O[j,h]-A[j,h]);tan=t-normal0*float(np.dot(t,normal0));tan=unit(tan)
                rnorm=unit(normal0*math.cos(ang)-tan*math.sin(ang))
                outer[j,h]=inner[j,h]+rnorm*th[j,h]
        core=free.ravel()<.035;assert np.array_equal(out[:119][core],base[:119][core])and np.array_equal(out[119:][core],base[119:][core])
        result.append(out.astype('<f4'))
    return np.asarray(result,'<f4'),theta0
def current_pose(v,C,g,u):
    p=v[0]+(v[1]-v[0])*g+(v[2]-v[1])*g;ks=[v[2]]+list(C)
    for i in range(4):p+=(ks[i+1]-ks[i])*g*float(np.clip(4*u-i,0.,1.))
    return p
def main(out):
    assert not out.exists();z=E.load();c=z['c'];b=z['b'];pose=c['A'].astype('f8');V0=c['old'][0].astype('f8');V1=c['old'][1].astype('f8');T=np.asarray([p for f in c['F']for p in ((f[0],f[1],f[2]),(f[0],f[2],f[3]))],'i4');rows=[];C=[];all_cases=0;held=[];max_t=0.;min_t=1.;min_dot=1.;global_arc=0.;old_lip=[];new_lip=[]
    for i,r in enumerate(c['rows']):
        ids=b['I'][i];weight=b['W'][i].astype('f8');core=np.asarray(r['exact_physical_free_margin_weights'])<.035;ready=b['proof']['actual_per_sheet_support'][i]['actual_new_sheet_supported_cortex_age_years'];orig=pose[i];full=orig[2];W0=V0[ids];W1=V1[ids];old_lip.append(float(r['actual_max_free_edge_lift_m']))
        ok=None;states=[]
        for angle in (1.,.90,.80,.70,.60,.50):
            q,thetas=shape(c,b,i,angle);qs=q.astype('f8');minarea=1.;thickness_min=1.;thickness_max=0.;nd=1.;arcmax=0.;crease=0.;grade0=1.;free_ratio=1e9;mature_free=1.;oldmax=0.;newmax=0.;thick0=norm(full[119:]-full[:119]);free_mask=np.asarray(r['exact_physical_free_margin_weights'])>=.60;assert np.any(free_mask)
            if max(thetas)<math.radians(75.):states.append([angle,'actual_width_and_physical_thickness_insufficient_for_meaningful_rolled_lip']);break
            try:
                # At mature and actual earlier live host ages, all four
                # relative native curl segments, both endpoints and
                # quarter-step between. Source tied to real old host.
                for age in (ready,max(ready,13.2),27.5):
                    a=np.clip(age/27.5,0.,1.);g=a*(.60+.40*a);src=W0+(W1-W0)*g;seat=np.sum(src*weight[...,None],axis=1);nor=unit(np.cross(src[:,1]-src[:,0],src[:,2]-src[:,0]));prev=None
                    for u in np.linspace(0.,1.,33):
                        p=current_pose(orig,qs,g,u);tr=p[T];normals=np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]);area=.5*norm(normals);assert float(area.min())>1e-13;minarea=min(minarea,float(area.min()))
                        if prev is not None:
                            d=np.sum(unit(normals)*prev,axis=1);assert float(d.min())>.25;nd=min(nd,float(d.min()))
                        prev=unit(normals)
                        sep=p[119:]-p[:119];t=norm(sep)/(g*thick0);assert t.min()>.90 and t.max()<1.06;thickness_min=min(thickness_min,float(t.min()));thickness_max=max(thickness_max,float(t.max()))
                        inner=(p[:119]-seat);outer=p[119:]-seat;gap=np.sum(outer*nor,axis=1)
                        assert float(np.max(np.abs(np.sum(inner*nor,axis=1)[core])))<.00020
                        assert float(gap.min())>=.00015*g-2e-6
                        if u>.90:
                            vals=gap[free_mask];grade0=min(grade0,float(vals.min()));free_ratio=min(free_ratio,float(np.min(vals/(g*thick0[free_mask]))))
                            if age==27.5:mature_free=min(mature_free,float(vals.min()))
                        # Widthwise sheet arc and longitudinal physical
                        # rigidity measured from preserved full source.
                        p0=current_pose(orig,qs,g,0.);a0=norm(np.diff(p0[:119].reshape(17,7,3),axis=1)).sum(1);a1=norm(np.diff(p[:119].reshape(17,7,3),axis=1)).sum(1);arcmax=max(arcmax,float(np.max(abs(a1/a0-1))))
                        assert float(np.max(abs(a1/a0-1)))<.115
                        l0=norm(np.diff(p0[:119].reshape(17,7,3),axis=0));l1=norm(np.diff(p[:119].reshape(17,7,3),axis=0));crease=max(crease,float(np.max(abs(l1/l0-1))));assert float(np.max(abs(l1/l0-1)))<.30
                        all_cases+=1
                newmax=float(norm(qs[-1,:119]-full[:119]).max());assert free_ratio>1.15 and mature_free>.0016 and newmax<.090
                ok=(q,thetas,dict(actual_source_roll_angle_scale=angle,actual_min_dynamic_thickness_ratio=thickness_min,actual_max_dynamic_thickness_ratio=thickness_max,actual_min_dynamic_triangle_face_area_m2=minarea,actual_min_consecutive_phase_triangle_normal_dot=nd,actual_max_source_widthwise_arc_relative_change=arcmax,actual_max_longitudinal_neighbour_source_relative_change=crease,actual_min_real_free_margin_above_same_original_bole_m=grade0,actual_min_real_free_margin_clearance_in_actual_local_scaled_tissue_thickness=free_ratio,actual_mature_free_margin_clearance_m=mature_free,actual_new_curl_max_real_free_lift_displacement_m=newmax));break
            except AssertionError as err:
                states.append([angle,minarea,thickness_min,thickness_max,nd,arcmax,crease,grade0,free_ratio,mature_free])
        if ok is None:
            held.append(dict(index=i,source_physical_hold=states));continue
        q,thetas,w=ok;C.append(q);new_lip.append(w['actual_new_curl_max_real_free_lift_displacement_m']);max_t=max(max_t,w['actual_max_dynamic_thickness_ratio']);min_t=min(min_t,w['actual_min_dynamic_thickness_ratio']);global_arc=max(global_arc,w['actual_max_source_widthwise_arc_relative_change']);min_dot=min(min_dot,w['actual_min_consecutive_phase_triangle_normal_dot'])
        w.update(index=i,actual_old_exact_source_basis_adult_full_sha256s=r['source_physical_pose_sha256s'][:3],actual_new_four_incremental_curled_pose_sha256s=[P.H(v.tobytes())for v in q],actual_current_attachment_core_vertex_count=int(np.count_nonzero(core)),actual_exact_source_original_phase=r['phase'],actual_old_physical_curl_shape_sha256=r['source_physical_pose_sha256s'][3],actual_source_curl_angle_range_deg=np.degrees([min(thetas),max(thetas)]).tolist())
        rows.append(w)
    # A narrow or strongly irregular existing real sheet need not be
    # made to roll. Preserve exact E8 prior original curve for any sheet
    # that cannot improve without violating true tissue bounds.
    assert len(C)==len(rows)>30 and len(C)+len(held)==120
    out.mkdir(mode=0o700);p=out/'real-admissible-existing-sheet-four-rolled-poses.f32';p.write_bytes(np.asarray(C,'<f4').tobytes())
    z=dict(scope='E9 physically bent existing real admissible paper laminae subset, gradual four roll stages preserve thickness; other actual E8 native laminae unchanged. All original E8 physical seat/host-phase, old root/old48 source retained. Native source and true same lens art still pending.',source_E8_actual_native_sha256=E.MP,source_E8_exact_actual_contact_proof_sha256=E.DATE,source_E8_actual_early_native_RGB_sha256='bd9e2a755d18175a3bed364be5dded1f3153d42ef734f59329549a93cf73715e',actual_all120_old_exact_core_and_basis_adult_rise_retained=True,actual_accepted_existing_sheet_ids=[r['index']for r in rows],actual_other_existing_E8_sheet_old_curl_source_and_clock_exactly_retained_ids=[r['index']for r in held],actual_accepted_existing_sheet_count=len(rows),actual_other_existing_sheet_unmodified_count=len(held),actual_true_four_new_real_physical_rolled_pose_children_only_for_admissible_sheet_subset=True,actual_original_new_sheet_count=120,actual_original_old_48_native_sheet_sources_untouched=True,actual_source_accepted_physical_age_phase_cases=len(rows)*3*33,actual_source_attempted_physical_age_phase_cases=all_cases,actual_exact_previous_source_free_span_min_m=.005632839953347136,actual_true_roll_radius_min_three_times_local_physical_thickness=True,actual_old_ragged_core_closed_continuous_shared_row_anchor_index=4,actual_each_real_thin_bark_sheet_constant_physical_bend_radius_along_length=True,actual_min_thickness_ratio=min_t,actual_max_thickness_ratio=max_t,actual_max_sheet_widthwise_arc_relative_change=global_arc,actual_min_consecutive_source_phase_normal_dot=min_dot,actual_new_source_median_free_roll_displacement_m=float(np.median(new_lip)),actual_old_source_median_free_lip_displacement_m=float(np.median(old_lip)),actual_rolled_actor_source_records=rows,actual_physically_held_actor_old_E8_source_retained_records=held,actual_older_host_actual_minimum_free_edge_clearance_scaled_to_real_tissue_thickness=True,actual_native_or_visual_acceptance=False,local_source_cache=dict(name=p.name,bytes=p.stat().st_size,sha256=P.disk(p)))
    q=out/'source-proof.json';q.write_text(json.dumps(z,sort_keys=True,indent=2)+'\n');print(P.disk(q),q.stat().st_size,dict(accepted=len(rows),unchanged=len(held),cases=all_cases,thickness=(min_t,max_t),arc=global_arc,old=np.median(old_lip),new=np.median(new_lip)),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
