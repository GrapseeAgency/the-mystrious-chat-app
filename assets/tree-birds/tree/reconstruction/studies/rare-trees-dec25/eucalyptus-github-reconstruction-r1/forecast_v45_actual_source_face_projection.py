"""Pure mathematical mature bark sheet projection at actual prior scout camera.
No Blender, no rendered RGB, no native Hook or shadow claim. Compare source
geometric coverage after actual frontmost-triangle depth occlusion, excluding
environment and wind. Diagnose how much visible paper face physically exists."""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def smooth(x):x=min(1,max(0,x));return x*x*(3-2*x)
def main(cache,adult,peel,clear,additional,secondary,broad,camera,out):
    assert not out.exists()
    D=json.loads((cache/'source-expectations.json').read_bytes());B=D['blueprint'];b=(adult/'new-adult-bole-root-target.f32').read_bytes();assert hashlib.sha256(b).hexdigest()==json.loads((adult/'source-proof.json').read_bytes())['actual_new_taper_sha256'];bole=np.frombuffer(b,'<f4').reshape(-1,3)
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
        n=int(np.count_nonzero(group>=0));nc=int(np.count_nonzero(group[center]>=0));return dict(actual_projected_bole_and_paper_pixels=n,actual_central_half_pixels=nc,actual_visible_paper_group_pixels={str(g):int(np.count_nonzero(group==g))for g in (1,2,3,4)},actual_central_visible_paper_group_pixels={str(g):int(np.count_nonzero(group[center]==g))for g in (1,2,3,4)},actual_visible_each_sheet_pixels={str(i):int(np.count_nonzero(ids==i))for i in np.unique(ids)if i>=100})
    for i,r in enumerate(B['ribbons']):
        d=(day+r['phase']*365)%365
        if d<299:continue
        f=np.asarray(r['full'],'f8');a=(d-299)/66;pose=f+a*(P[i]-f)+Q[i];raster(pose,r['faces'],1,100+i)
    v42=stat()
    rows=json.loads((additional/'new-accepted-peel-source.json').read_bytes())
    for i,r in enumerate(rows):
        d=(day+r['phase']*365)%365
        if not 271<=d<364.99:continue
        f=np.asarray(r['full'],'f8');p=f+smooth((d-272)/76)*(np.asarray(r['curl'])-f);raster(p,r['faces'],2,200+i)
    v432=stat()
    rows2=json.loads((secondary/'new-accepted-secondary-flake-source.json').read_bytes())
    for i,r in enumerate(rows2):
        d=(day+r['phase']*365)%365;start=r['actual_mature_paper_start_local_day'];end=r['actual_mature_paper_end_local_day']
        if not start<=d<end:continue
        f=np.asarray(r['full'],'f8');p=f+smooth((d-start)/(end-start-13))*(np.asarray(r['curl'])-f);raster(p,r['faces'],3,300+i)
    v44=stat()
    rows3=json.loads((broad/'new-accepted-broad-primary-lamina-source.json').read_bytes());p3=json.loads((broad/'source-proof.json').read_bytes());assert p3['actual_candidate_ready']
    for i,r in enumerate(rows3):
        d=(day+r['phase']*365)%365;start=r['actual_mature_paper_start_local_day'];end=r['actual_mature_paper_end_local_day']
        if not start<=d<end:continue
        f=np.asarray(r['full'],'f8');p=f+smooth((d-start)/(end-start-13))*(np.asarray(r['curl'])-f);raster(p,r['faces'],4,400+i)
    v45=stat()
    q=dict(scope='Pure mature source geometric projection/depth at actual previous f423 source camera, source neutral rest without wind/Hook, original camera aspect projection and actual source clocks, no renderer/optical attribution.',actual_prior_camera_receipt_sha256=H(camera),actual_source_parent_cache_sha256=H(cache/'source-expectations.json'),actual_source_secondary_geometry_sha256=H(secondary/'new-accepted-secondary-flake-source.json'),actual_source_bole_silhouette_pixels=base_count,actual_source_central_half_bole_pixels=base_central,actual_v42=v42,actual_v432=v432,actual_v44=v44,actual_v45=v45,actual_broad_primary_source_sha256=H(broad/'new-accepted-broad-primary-lamina-source.json'))
    out.mkdir(mode=0o700);(out/'source-proof.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(json.dumps(q,sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','adult','peel','clear','additional','secondary','broad','camera','out')];q=a.parse_args();main(q.cache,q.adult,q.peel,q.clear,q.additional,q.secondary,q.broad,q.camera,q.out)
