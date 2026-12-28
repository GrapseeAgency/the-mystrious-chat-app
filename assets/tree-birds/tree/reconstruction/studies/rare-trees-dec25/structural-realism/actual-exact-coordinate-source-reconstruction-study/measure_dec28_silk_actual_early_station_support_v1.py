"""Light exact current source cross sections at original early leaf stations.

This does not assign a cotyledon site, old leaf opening clock, azimuth,
donor replacement, or material. Actual two fan ray distances and candidate
local donor root-radius support are geometric conditions only.
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
D=Path(__file__).resolve().parent;R=D.parent.parent
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def need(p,h):
    assert sha(p)==h,(str(p),h);return p
def sample(d,a,f):
    j=int(np.searchsorted(d,f,side='right'))
    if j==len(d):return a[-1].astype('f8')
    if j==0:return a[0].astype('f8')
    t=(f-d[j-1])/float(d[j]-d[j-1]);return a[j-1].astype('f8')*(1-t)+a[j].astype('f8')*t
def unit(x):return x/np.linalg.norm(x)
def hits(tris,c,ray):
    a=tris[:,0];e1=tris[:,1]-a;e2=tris[:,2]-a
    p=np.cross(ray,e2);det=np.einsum('ij,ij->i',e1,p);m=np.abs(det)>1e-15
    a,e1,e2,p,det=a[m],e1[m],e2[m],p[m],det[m]
    t=c-a;u=np.einsum('ij,ij->i',t,p)/det;q=np.cross(t,e1);v=q@ray/det
    d=np.einsum('ij,ij->i',e2,q)/det
    d=np.sort(d[(u>=-1e-10)&(v>=-1e-10)&(u+v<=1+1e-10)&(d>1e-10)])
    if len(d):d=d[np.r_[True,np.diff(d)>1e-8]]
    return d
def main(out):
    assert not out.exists()
    p=need(D/'actual-silk-early-apical-bud-seat-safe-source-v2/actual-silk-early-apical-bud-seat-safe-arrays-v2.npz','c09686963d964dc45d2adfc61a5eb43cfa4724cf3089db1b60cdde769facce01')
    oldp=need(R/'structural-realism/persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz','2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a')
    footp=need(D.parent/'native-root-safe-trunk-cap-study/persian-v42-root-safe-trunk-cap-readable-patch.json','36c5e079065a2695d994eead7e4304e27678f7a8324716fe535c548a91bfb666')
    ap=need(R/'persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json','0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe')
    gp=need(D/'actual-silk-young-vertical-growth-field-v1.json','0292e27ec3a0583055c4a11907e1b8beba7ede6e9cbbfaa7342840f8c05588a2')
    A=json.loads(ap.read_bytes());G=json.loads(gp.read_bytes());F=json.loads(footp.read_bytes());growth={r['frame']:r for r in G['rows']}
    with np.load(oldp,allow_pickle=False)as z:dr=z['axis_0000_dates'];raw=z['axis_0000_rings'][:,0].copy()
    assert hd(raw)==F['actual_original_native_first_ring_payload_sha256']
    for r in F['actual_source_patch_rows']:
        j=r['source_stored_native_key_index'];assert int(dr[j])==r['source_stored_frame']and hd(raw[j])==r['exact_original_native_first_ring_float32_sha256'];raw[j,:,2]=np.asarray(r['actual_target_new_Z_m'],dtype='f4');assert hd(raw[j])==r['exact_target_native_first_ring_float32_sha256']
    assert hd(raw)==F['actual_target_native_first_ring_payload_sha256']
    with np.load(p,allow_pickle=False)as z:d=z['dates'];V=z['vertices'];flat=z['faces_flat'];offset=z['face_offsets']
    faces=[flat[a:b].tolist()for a,b in zip(offset[:-1],offset[1:])]
    fans=[]
    for rot in(0,1):
        inds=[]
        for x in faces:
            x=x if rot==0 else x[1:]+x[:1]
            inds.extend([x[0],x[j],x[j+1]]for j in range(1,len(x)-1))
        fans.append(np.asarray(inds,dtype='i4'))
    seeds=[x for x in A['leaf_anchor_witnesses']if x['axis']==0];assert len(seeds)==11
    # Root0 station formula is the historical exact apex verifier: s*12,
    # piecewise interpolate old combined centerline. The first four existing
    # true leaf stations are not cotyledons and do not prove their node.
    seeds=seeds[:4];rows=[]
    for f in(1.,2.,15.,22.,43.5,115.,221.):
        v=sample(d,V,f).astype('f4').astype('f8');original=sample(dr,raw,f)
        center=np.concatenate((original[None],v[:132].reshape(12,11,3))).mean(axis=1)
        plane=G['actual_fixed_initial_original_ground_plane_m'];g=growth[f]['actual_aboveground_vertical_growth_scale']
        def affine(v):
            z=v.copy();z[...,2]=np.where(v[...,2]>plane,plane+(v[...,2]-plane)*g,v[...,2]);return z
        vc=affine(v);cc=affine(center)
        alltri=[vc[t]for t in fans]
        for a in seeds:
            q=a['station']*12;j=min(11,int(q));u=q-j;c0=(1-u)*center[j]+u*center[j+1];c=affine(c0)
            axial=unit(cc[j+1]-cc[j])
            ref=np.array([1.,0.,0.]);ref=ref-axial*(ref@axial)
            if np.linalg.norm(ref)<1e-6:ref=np.array([0.,1.,0.])-axial*axial[1]
            x=unit(ref);y=unit(np.cross(axial,x))
            rs=[]
            for fi,tri in enumerate(alltri):
                # Plane/AABB distance exclusion only for triangles that
                # cannot possibly cross the infinite radial ray plane.
                dist=(tri-c)@axial;tri=tri[(dist.min(1)<=1e-10)&(dist.max(1)>=-1e-10)]
                for angle in np.arange(16)*2*np.pi/16:
                    ray=np.cos(angle)*x+np.sin(angle)*y;rr=hits(tri,c,ray)
                    rs.append(dict(fan=fi,ray_azimuth_deg=float(angle*180/np.pi),crossings=len(rr),first_exit_m=float(rr[0])if len(rr)else None))
            valid=[r['first_exit_m']for r in rs if r['crossings']%2==1]
            lo=min(valid)if valid else None;hi=max(valid)if valid else None
            both=len(valid)==len(rs)
            rows.append(dict(frame=f,actor=a['name'],source_original_station=a['station'],source_original_first_frame=a['first'],
              actual_hypocotyl_node_unestablished=True,source_center_m=c.tolist(),source_axial_interval=[j,j+1],
              actual_fan_ray_count=len(rs),actual_odd_parity_rays=len(valid),actual_all_rays_inside=both,
              actual_min_sampled_exit_m=lo,actual_max_sampled_exit_m=hi,
              maximum_open_cotyledon_donor_scale_if_site_and_all_rays_valid=lo/(1.8*.00068)if both else None,
              maximum_open_first_pinnate_donor_scale_if_site_and_all_rays_valid=lo/(1.8*.00072)if both else None,
              finite_open_scale_one_cotyledon_supported=bool(both and lo>1.8*.00068),
              finite_open_scale_one_first_pinnate_supported=bool(both and lo>1.8*.00072), rays=rs))
    out.write_text(json.dumps(dict(scope='Actual restored root0 historical first four existing leaf material stations, exact safe V2 host, original positive affine height field. 7 selected actual dates ×4 stations ×2 triangulations ×16 radial rays only. No new donor, full clearance, true cotyledon node, old action clock, native or final art claim.',source_hashes={str(x.relative_to(R)):sha(x)for x in(p,oldp,footp,ap,gp)},original_anchor_witnesses=seeds,rows=rows),indent=2)+'\n')
    print(sha(out),len(rows))
if __name__=='__main__':main(Path(sys.argv[1]))
