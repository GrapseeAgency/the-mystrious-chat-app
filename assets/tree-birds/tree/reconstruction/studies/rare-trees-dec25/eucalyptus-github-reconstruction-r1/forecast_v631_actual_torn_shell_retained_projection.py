"""Pure mathematical mature bark sheet projection at actual prior scout camera.
No Blender, no rendered RGB, no native Hook or shadow claim. Compare source
geometric coverage after actual frontmost-triangle depth occlusion, excluding
environment and wind. Diagnose how much visible paper face physically exists."""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def smooth(x):x=min(1,max(0,x));return x*x*(3-2*x)
def main(cache,flank,relief,peel,clear,additional,secondary,broad,shell,refined,camera,out):
    assert not out.exists()
    D=json.loads((cache/'source-expectations.json').read_bytes());B=D['blueprint'];b=(flank/'new-root-tube-crest-target.f32').read_bytes();assert hashlib.sha256(b).hexdigest()==json.loads((flank/'source-proof.json').read_bytes())['actual_source_new_root_target_sha256'];root=np.frombuffer(b,'<f4').reshape(-1,3);rr=(relief/'new-cortex-day-relief-poses.f32').read_bytes();assert hashlib.sha256(rr).hexdigest()==json.loads((relief/'source-proof.json').read_bytes())['actual_source_day_relief_sha256'];K=np.frombuffer(rr,'<f4').reshape(9,-1,3);bole=K[4].astype('f8')*(1-(203-180)/45)+K[5].astype('f8')*((203-180)/45)
    P=np.frombuffer((peel/'new-curl-pose.f32').read_bytes(),'<f4').reshape(48,902,3)
    Q=np.frombuffer((clear/'paired-host-normal-correction.f32').read_bytes(),'<f4').reshape(48,451,3);Q=np.concatenate((Q,Q),axis=1)
    # actual previous source-camera receipt, same immutable clock
    c=json.loads(camera.read_bytes());M=np.asarray(c['actual_camera_matrix']);assert c['actual_frame']==423 and c['actual_original_local_clock']['Years']==27.5
    day=c['actual_original_local_clock']['Day'];scale=c['actual_ortho_scale'];w,h=c['actual_render_size']; assert (w,h)==(432,832)
    def local(x):
        p=(np.asarray(x)-M[:3,3])@M[:3,:3]
        return np.column_stack((w/2+p[:,0]*(h/scale),h/2-p[:,1]*(h/scale),-p[:,2]))
    depth=np.full((h,w),np.inf);group=np.full((h,w),-1,'i4');ids=np.full((h,w),-1,'i4')
    def raster(x,F,g,i):
        xyz=local(x)
        for face in F:
            for k in range(1,len(face)-1):
                a,b,d=xyz[np.asarray([face[0],face[k],face[k+1]])];lo=np.maximum([0,0],np.floor(np.min([a[:2],b[:2],d[:2]],axis=0)).astype(int));hi=np.minimum([w,h],np.ceil(np.max([a[:2],b[:2],d[:2]],axis=0)).astype(int)+1)
                if np.any(lo>=hi):continue
                X,Y=np.meshgrid(np.arange(lo[0],hi[0])+.5,np.arange(lo[1],hi[1])+.5);v=b-a;u=d-a;den=v[0]*u[1]-v[1]*u[0]
                if abs(den)<1e-10:continue
                t=((X-a[0])*u[1]-(Y-a[1])*u[0])/den;s=(v[0]*(Y-a[1])-v[1]*(X-a[0]))/den;z=a[2]+t*v[2]+s*u[2]
                dd=depth[lo[1]:hi[1],lo[0]:hi[0]];gg=group[lo[1]:hi[1],lo[0]:hi[0]];ii=ids[lo[1]:hi[1],lo[0]:hi[0]];hit=(t>=-1e-7)&(s>=-1e-7)&(t+s<=1+1e-7)&(z>0)&(z<dd)
                dd[hit]=z[hit];gg[hit]=g;ii[hit]=i
    raster(bole,B['faces'],0,0)
    center=np.s_[:,w//4:3*w//4]
    base_count=int(np.count_nonzero(group>=0));base_central=int(np.count_nonzero(group[center]>=0))
    def stat():
        n=int(np.count_nonzero(group>=0));nc=int(np.count_nonzero(group[center]>=0));return dict(actual_projected_bole_and_paper_pixels=n,actual_central_half_pixels=nc,actual_visible_paper_group_pixels={str(g):int(np.count_nonzero(group==g))for g in (1,2,3,4,5)},actual_central_visible_paper_group_pixels={str(g):int(np.count_nonzero(group[center]==g))for g in (1,2,3,4,5)},actual_visible_each_sheet_pixels={str(i):int(np.count_nonzero(ids==i))for i in np.unique(ids)if i>=100})
    rows=json.loads((additional/'new-accepted-peel-source.json').read_bytes());rows2=json.loads((secondary/'new-accepted-secondary-flake-source.json').read_bytes());rows3=json.loads((broad/'new-accepted-broad-primary-lamina-source.json').read_bytes())
    p0=json.loads((shell/'source-proof.json').read_bytes());r0=(shell/'new-host-bound-cortical-shell-source.json').read_bytes();assert p0['actual_candidate_ready']and hashlib.sha256(r0).hexdigest()==p0['actual_geometry_source_sha256'];newrows=json.loads(r0);rp=json.loads((refined/'source-proof.json').read_bytes());rb=(refined/'actual-refined-real-shell-source.json').read_bytes();assert rp['actual_candidate_ready'] and rp['actual_corrected_exact_positive_support_failed_faces']==0 and hashlib.sha256(rb).hexdigest()==rp['actual_refined_source_sha256'] and rp['actual_parent_source_sha256']==hashlib.sha256(r0).hexdigest();refinedrows={x['patch_id']:x for x in json.loads(rb)}
    def stage(extended):
        depth.fill(np.inf);group.fill(-1);ids.fill(-1);raster(bole,B['faces'],0,0);r0=[]
        for i,r in enumerate(B['ribbons']):
            d=(day+r['phase']*365)%365;alpha=float(d>=299)
            if alpha<.80:continue
            f=np.asarray(r['full'],'f8');u=np.clip((d-299)/66,0,1);pose=f+u*(P[i]-f)+Q[i];raster(pose,r['faces'],1,100+i);r0.append(dict(sheet=i,actual_local_day=d,actual_retained_alpha=alpha,actual_existing_curl_fraction=float(u)))
        for i,r in enumerate(rows):
            d=(day+r['phase']*365)%365
            if not 271<=d<364.99:continue
            f=np.asarray(r['full'],'f8');p=f+smooth((d-272)/76)*(np.asarray(r['curl'])-f);raster(p,r['faces'],2,200+i)
        for g,rs in ((3,rows2),(4,rows3)):
            for i,r in enumerate(rs):
                d=(day+r['phase']*365)%365;start=r['actual_mature_paper_start_local_day'];end=r['actual_mature_paper_end_local_day']
                if not start<=d<end:continue
                f=np.asarray(r['full'],'f8');p=f+smooth((d-start)/(end-start-13))*(np.asarray(r['curl'])-f);raster(p,r['faces'],g,g*100+i)
        active=[]
        if extended:
            for r in newrows:
                ph=(r['phase']+day/365)%1;start=r['actual_local_cohort_start_fraction'];end=r['actual_local_cohort_end_fraction'];alpha=smooth((ph-start)/.065)*smooth((end-ph)/.045);gate=0.
                for a,b in r['actual_global_nonoverlap_visibility_intervals']:
                    d0=day+365 if b>365 and day<a else day;gate=max(gate,smooth((d0-a)/5)*smooth((b-d0)/5))
                alpha*=gate
                if alpha<.80:continue
                w=np.asarray(r['actual_host_bilinear_weights']);p0=np.einsum('ijk,ij->ik',bole[np.asarray(r['actual_host_four_vertex_indices'])],w);p1=np.einsum('ijk,ij->ik',bole[np.asarray(r['actual_opposite_four_vertex_indices'])],w);n=p0-p1;n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None];offset=np.asarray(r['actual_exterior_offset_m'])+np.asarray(r['actual_real_lift_max_m'])*smooth((ph-.56)/.36);v=p0+n*offset[:,None]
                if extended==2:
                    x=refinedrows[r['patch_id']];I=np.asarray(x['actual_original_source_indices'],'i4');W=np.asarray(x['actual_convex_source_weights'],'f8');v=np.einsum('ijk,ij->ik',v[I],W);raster(v,x['actual_refined_closed_faces'],5,r['patch_id'])
                else:raster(v,r['faces'],5,r['patch_id'])
                active.append(dict(id=r['patch_id'],actual_source_alpha=alpha))
        o=stat();o['actual_v61_active_host_shell_rows']=active;o['actual_existing_original_48_visible_sheet_clock_rows']=r0;o['actual_all_paper_coverage_pixels']=sum(o['actual_visible_paper_group_pixels'].values());o['actual_central_paper_coverage_pixels']=sum(o['actual_central_visible_paper_group_pixels'].values());return o
    old=stage(False);prior=stage(True);prior_group=group.copy();prior_ids=ids.copy();new=stage(2);new_group=group.copy();new_ids=ids.copy()
    # Actual full/curl geometry and old phase identities untouched. Only
    # source visibility of the physically attached existing layer advances.
    ready=new['actual_central_paper_coverage_pixels']>old['actual_central_paper_coverage_pixels']*1.25 and new['actual_all_paper_coverage_pixels']>old['actual_all_paper_coverage_pixels']*1.25;assert prior['actual_central_paper_coverage_pixels']==9823 and prior['actual_all_paper_coverage_pixels']==13446;removed=(prior_group==5)&(new_group!=5);changed=(prior_ids!=new_ids)&((prior_group==5)|(new_group==5))
    q=dict(scope='Actual V631 physically cut inward paper margin retains original V61 mathematical projected source coverage. Same original V49 camera, old109 geometry and clock unchanged, no RGB/native art claim.',actual_prior_camera_receipt_sha256=H(camera),actual_source_parent_cache_sha256=H(cache/'source-expectations.json'),actual_source_bole_silhouette_pixels=base_count,actual_source_central_half_bole_pixels=base_central,actual_v49_old=old,actual_v61_host_shells=prior,actual_v631_refined_host_shells=new,actual_physically_removed_visible_paper_pixels=int(removed.sum()),actual_changed_actual_paper_frontmost_identity_pixels=int(changed.sum()),actual_v631_corrected_source_geometry_sha256=hashlib.sha256(rb).hexdigest(),actual_candidate_ready=ready,actual_original_109_shape_and_clock_source_unchanged=True,actual_v61_source_geometry_sha256=hashlib.sha256(r0).hexdigest())
    out.mkdir(mode=0o700);(out/('source-proof.json'if ready else'held-proof.json')).write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(json.dumps(q,sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','flank','relief','peel','clear','additional','secondary','broad','shell','refined','camera','out')];q=a.parse_args();main(q.cache,q.flank,q.relief,q.peel,q.clear,q.additional,q.secondary,q.broad,q.shell,q.refined,q.camera,q.out)
