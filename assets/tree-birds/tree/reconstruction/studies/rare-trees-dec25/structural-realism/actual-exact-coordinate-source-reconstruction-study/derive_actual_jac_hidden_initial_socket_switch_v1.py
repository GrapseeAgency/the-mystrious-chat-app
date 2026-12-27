"""Find actual collision-free delayed first lateral socket switch while hidden.
Exact reconstructed old host, original appended source/collar topology and
root6 measured distal correction. Original active f220 tiny body had strict
inherited socket/body self contacts; holding old root untouched until a later
fully buried contact-free source date avoids introducing them. New topology
switch only when both removed old socket and all introduced skin triangles
are fully below the two exact source terrain fans (not just point samples).
"""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as original
from verify_actual_recovered_jac_lateral_socket_and_old_wood_focal_v1 import broad_sat,fan,SCHEDULE_PINS,SAT_PIN
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'actual-recovered-lateral-roundness-source-study'))
from recovered_exact_lateral_curved_sections_v1 import read_source,candidate,hasharray
from calculate_recovered_root6_distal_bend_v3 import corrected_root6_source
from verify_recovered_curved_section_physical_coverage_v1 import soil
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def clip(poly,fn):
    if len(poly)==0:return poly
    out=[];last=poly[-1];lv=fn(last)
    for curr in poly:
        cv=fn(curr)
        if (lv>=-1e-12)!=(cv>=-1e-12):
            t=(lv+1e-12)/(lv-cv);out.append(last+t*(curr-last))
        if cv>=-1e-12:out.append(curr.copy())
        last=curr;lv=cv
    return np.asarray(out,dtype='f8').reshape(-1,3)
def exact_max_grade(S,triangles,f):
    # Each wood triangle is clipped in XYZ by the projected piecewise-affine
    # terrain triangles' half-planes. For each surviving polygon, Z minus the
    # terrain plane is affine so the maximum occurs at a resulting vertex.
    # Also covers vertical wood triangle projections.
    w=S.weights[int(round((f-1)*2))];worst=-1e30
    for tri in triangles:
        for a,b,c,den,z,dz in S.rows:
            pts=np.stack([a,a+b,a+c],axis=1);lo=tri[:,:2].min(0);hi=tri[:,:2].max(0)
            keep=np.all((pts.min(1)<=hi+1e-10)&(pts.max(1)>=lo-1e-10),axis=1)
            total_area=0.;hit=0
            for aa,bb,cc,de,zz,dd in zip(a[keep],b[keep],c[keep],den[keep],z[keep],dz[keep]):
                def bc(p):
                    q=p[:2]-aa
                    x=(q[0]*cc[1]-q[1]*cc[0])/de;y=(bb[0]*q[1]-bb[1]*q[0])/de
                    return x,y
                poly=tri.copy()
                for g in (lambda p:bc(p)[0],lambda p:bc(p)[1],lambda p:1-sum(bc(p))):
                    poly=clip(poly,g)
                    if not len(poly):break
                if not len(poly):continue
                hit+=1
                plane=zz+w*dd
                for p in poly:
                    x,y=bc(p);z0=plane[0]+x*(plane[1]-plane[0])+y*(plane[2]-plane[0])
                    worst=max(worst,float(p[2]-z0))
                total_area+=abs(float(np.sum(poly[:,0]*np.roll(poly[:,1],-1)-poly[:,1]*np.roll(poly[:,0],-1))))*.5
            # All actual original wood triangle vertices are covered, and the
            # projected clipped area equals original projected triangle area.
            # Vertical degenerate projections use the full covered interval
            # and actual original candidate vertices via exact S.at.
            ll,hh=S.at(tri,f);worst=max(worst,float((tri[:,2]-ll).max()))
            target_area=abs(float(np.cross(tri[1][:2]-tri[0][:2],tri[2][:2]-tri[0][:2])))*.5
            assert hit and abs(total_area-target_area)<max(1e-11,target_area*1e-6),(f,target_area,total_area)
    return worst
def main(base):
    e=original.binding(base,'jac');folder=base/'structural-realism/actual-recovered-lateral-roundness-source-study'
    p=folder.parent/'native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py';assert sha(p)==SAT_PIN
    K={};exec(compile(p.read_bytes(),str(p),'exec'),K);results=[]
    for ax in (1,2,5,6):
        held=Path(__file__).with_name('actual-jac-active-lateral-focal-whole-wood-v1')/f'root-{ax}.json'
        assert json.loads(held.read_bytes())['held_contact_landmarks']
        schedule=folder/('physical-switch-v3-root6-source'if ax==6 else'physical-switch-v2-source')/'jac-root{}-separate_crest_and_cap_source.json'.format(ax)
        assert sha(schedule)==SCHEDULE_PINS[ax]
        doc,x=read_source(folder.parent,'jac',ax,'separate_crest_and_cap_source')
        d,raw=e['original'][ax];host=e['lo'][ax].reshape(-1,143,3);assert hasharray(host)==doc['exact_old_original_root_vertices_float32_archive_sha256']
        assert hasharray(np.concatenate((host,x),axis=1))==doc['exact_new_native_full_absolute_key_vertex_payload_sha256']
        if ax==6:
            p=folder/'ACTUAL-JAC-ROOT6-DISTAL-BEND-SOURCE-v3.json';assert sha(p)=='ebccaa1dd1c8db6e18932efbb6825c77c7cadb7f7dc7b54ee930a9efcf05a7ef'
            _,_,x,_=corrected_root6_source(folder.parent,'separate_crest_and_cap_source',json.loads(p.read_bytes())['common_actual_f245_terminal_ring_down_m'])
        stock=np.concatenate((host,x),axis=1)
        faces=doc['actual_native_exact_root_helper_face_lists']
        fs=[fan(faces,m)for m in(0,1)];socket=tuple(doc['actual_original_shared_socket_quad_boundary_ids'])
        cs=[np.concatenate((fan([socket],m),t[(t>=143).any(1)]))for m,t in enumerate(fs)]
        unique=np.unique(np.concatenate(cs).reshape(-1));S,_,_=soil(folder.parent,'jac',stock[:,unique].astype('f8'))
        dates=np.arange(220,245.0001,.5);rows=[]
        for f in dates:
            v=e['sample'](d,stock,f)
            contacts=checks=0
            for t in fs:
                c,h=broad_sat(v,t,v,t,K,True);contacts+=len(h);checks+=c
            # Exact clipping only on dates having no newly introduced body
            # contacts, including the actual old removed socket face.
            worst=max(exact_max_grade(S,v[t],f)for t in cs) if contacts==0 else None
            rows.append(dict(frame=float(f),source_entire_active_old_welded_socket_and_host_self_contacts=contacts,
                actual_narrow_checks=checks,exact_complete_changed_skin_and_removed_socket_upper_grade_m=worst))
        possible=[]
        for j,r in enumerate(rows):
            if r['frame']>=245 or r['source_entire_active_old_welded_socket_and_host_self_contacts']!=0:continue
            if r['exact_complete_changed_skin_and_removed_socket_upper_grade_m'] is None or r['exact_complete_changed_skin_and_removed_socket_upper_grade_m']>=-.0003:continue
            if any(q['source_entire_active_old_welded_socket_and_host_self_contacts'] for q in rows[j:]):continue
            possible.append(r['frame'])
        chosen=min(possible)if possible else None
        results.append(dict(axis=ax,original_active_focal_held_sha256=sha(held),exact_active_body_source_schedule_sha256=sha(schedule),
            exact_old_host_archive_sha256=hasharray(host),actual_first_candidate_delayed_socket_switch=chosen,
            earliest_all_remaining_contact_free_date=next((r['frame']for j,r in enumerate(rows)if not any(q['source_entire_active_old_welded_socket_and_host_self_contacts']for q in rows[j:])),None),
            actual_initial_delayed_switch_source_candidate_pass=chosen is not None,source_halfdate_rows=rows))
    result=dict(scope="Actual reconstructed Jac root lateral first switch delay candidate. Original full host and tiny body contact failures preserved. Exact above- and below-grade clipping of removed old socket and added skin, all old welded host contact suffix checks through f245. No new geometry, all source clock coordinates retained; native or full remaining old wood halfdate gate still held.",species='jac',actual_delayed_first_socket_switch_candidates=results,actual_all_four_candidate_switches_found=all(r['actual_initial_delayed_switch_source_candidate_pass']for r in results))
    print(json.dumps(result,separators=(',',':')))
    if not result['actual_all_four_candidate_switches_found']:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
