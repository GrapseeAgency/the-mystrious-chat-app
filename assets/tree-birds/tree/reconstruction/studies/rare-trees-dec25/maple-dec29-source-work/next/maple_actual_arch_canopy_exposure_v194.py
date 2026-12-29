"""Actual distinct Acer palmatum canopy-local pigment source driver.
V193 actual new arch source and V17 physical donor geometry; V1873 actual
shifted first-eight root IDs respected. No mutation of V185, V189 or old
seasonal clocks; no native/photorealistic/physical lab reflectance claim.
"""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np

def H(b):return hashlib.sha256(b).hexdigest()
def raw(v):return (json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1.e-14,np.linalg.norm(v))

def ray_box(o,d,lo,hi):
    a=(lo-o)/d;b=(hi-o)/d;entry=np.minimum(a,b).max(1);exit=np.maximum(a,b).min(1)
    return (exit>=np.maximum(1e-6,entry)),entry

def ray_triangle(o,d,T):
    """Two-sided physical surface intersection. Edge hits included."""
    if len(T)==0:return math.inf
    a=T[:,0];e=T[:,1]-a;f=T[:,2]-a;t=np.cross(d,f);det=np.einsum('ij,ij->i',e,t);ok=np.abs(det)>1e-13
    den=np.where(ok,det,1.);q=o-a;u=np.einsum('ij,ij->i',q,t)/den;p=np.cross(q,e);v=p@d/den;dist=np.einsum('ij,ij->i',f,p)/den
    ok&=(u>=-1e-9)&(v>=-1e-9)&(u+v<=1+1e-9)&(dist>1e-5)
    return float(np.min(dist[ok])) if np.any(ok)else math.inf

def main(src,cache,physical,arch,out):
    sys.path.insert(0,str(src));sys.dont_write_bytecode=True
    import maple_source_age_pose_and_organ_clock_v14 as life
    from maple_source_live_closed_growth_front_v14 import lookup,visible
    d=cache/'source-geometry-plan.json';source=d.read_bytes();assert H(source)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';D=json.loads(source);A=D['source_leaf_actors'];assert len(A)==1920
    p=json.loads((physical/'source-proof.json').read_bytes());record=(physical/'leaf-actor-records.json').read_bytes();assert p['actual_candidate_ready']and H(record)==p['actual_records_sha256'];rec=json.loads(record);V0=np.fromfile(physical/'leaf-vertices.f32','<f4').reshape(-1,3);F0=np.fromfile(physical/'leaf-faces.u32','<u4').reshape(-1,3);R0=np.fromfile(physical/'leaf-face-roles.u8','u1');assert H(V0.astype('<f4').tobytes())==p['actual_leaf-vertices.f32_sha256'] and H(F0.astype('<u4').tobytes())==p['actual_leaf-faces.u32_sha256']
    L=lookup(D);age=27.5;day=160.;V,extent,active=life.pose(D,age);ref=np.asarray(D['wood_vertices'],'f8');assert np.array_equal(ref.astype('<f4'),V.astype('<f4'));stock=visible(D,L,age);assert stock['actual_closed_oriented'];woodraw=(arch/'maple-v193-mature-source-wood.f64').read_bytes();transraw=(arch/'maple-v193-mature-actual-leaf-subtree-transforms.json').read_bytes();assert H(woodraw)=='4c4f056f41bd3517d7c77c456df9854d38dc92e2ecea9271b13ee0c496ae472b' and H(transraw)=='92bbe93a9ea78a0f9840805554349430fc48991eafe1d71a97cd56dc478d19ea';newwood=np.frombuffer(woodraw,'<f8').reshape(-1,3);transforms=json.loads(transraw);assert len(transforms)==1920 and newwood.shape==V.shape
    leaf_tris=[];centroids=[];normals=[];records=[];seats=[];bounds=[];owners=[]
    for i,x in enumerate(A):
        q=rec[i];assert q['id']==i and H(raw(x))==q['actual_original_actor_sha256'];j,n=q['actual_vertex_offset'],q['actual_vertex_count'];k,m=q['actual_face_offset'],q['actual_face_count'];v=V0[j:j+n].astype('f8');f=F0[k:k+m];roles=R0[k:k+m];assert H(v.astype('<f4').tobytes())==q['actual_vertex_sha256'] and H(f.astype('<u4').tobytes())==q['actual_face_sha256'];i0=x['host_mesh_index'];i1=i0;s=life.organ(x,age,day,V);assert s['open_fraction']==1. and s['fall_fraction']==0.
        if i<8:
            a=D['axis_records'][x['host_axis']];j0=x['host_station'];ids=np.asarray([L[a['id']][j0,h]for h in range(a['sides'])]);i1=ids[(x['host_source_side']-1)%a['sides']];r0=unit(ref[i0]-ref[ids].mean(0));r1=unit(V[i1]-V[ids].mean(0));ang=math.acos(np.clip(r0@r1,-1,1));u=unit(np.cross(r0,r1));v=v if ang<1e-9 else v*math.cos(ang)+np.cross(u,v)*math.sin(ang)+u*(v@u)[:,None]*(1-math.cos(ang))
        seats.append(int(i1));tr=transforms[i];assert tr['actor']==i and tr['actual_prior_corrected_host_vertex']==i1 and np.array_equal(np.asarray(tr['actual_new_seat']),newwood[i1]);R=np.asarray(tr['actual_leaf_rigid_subtree_rotation']);assert np.max(np.abs(R@R.T-np.eye(3)))<1e-12;world=newwood[i1]+v@R.T;blade=world[f[roles==0]];delta=np.cross(blade[:,1]-blade[:,0],blade[:,2]-blade[:,0]);area=np.linalg.norm(delta,axis=1);assert min(area)>0.;center=(blade.mean(1)*area[:,None]).sum(0)/sum(area);normal=unit(delta.sum(0));leaf_tris.append(blade);centroids.append(center);normals.append(normal);bounds.append((blade.reshape(-1,3).min(0),blade.reshape(-1,3).max(0)));owners.append(x['host_axis'])
    assert seats[:8]==[10712,10716,10728,10732,10744,10748,10760,10764]
    # Physical wood triangles grouped by true original axis, both side and cap rows.
    wood={}
    for f,own in zip(stock['source_faces'],stock['source_face_owners']):
        wood.setdefault(own,[]).extend(newwood[[f[0],f[j],f[j+1]]].tolist()for j in range(1,len(f)-1))
    wood_keys=sorted(wood);wood_tris=[np.asarray(wood[k])for k in wood_keys];wood_bounds=[(t.reshape(-1,3).min(0),t.reshape(-1,3).max(0))for t in wood_tris]
    lo=np.asarray([x[0]for x in bounds]);hi=np.asarray([x[1]for x in bounds]);wl=np.asarray([x[0]for x in wood_bounds]);wh=np.asarray([x[1]for x in wood_bounds]);centroids=np.asarray(centroids);normals=np.asarray(normals)
    # Model high/medium directional daylight from three-dimensional canopy.
    # Not a real weather record; physical stock occludes these directions.
    solar=[unit([math.cos(math.radians(a))*math.cos(math.radians(e)),math.sin(math.radians(a))*math.cos(math.radians(e)),math.sin(math.radians(e))]) for a,e in ((13,25),(61,42),(107,61),(151,77),(197,61),(243,42),(289,25))];weights=np.asarray([.65,.9,1.0,1.1,1.0,.9,.65]);weights/=weights.sum();narrow=0;leaf_hits=0;wood_hits=0;open_count=0;occlusion=[]
    for i,(o,n) in enumerate(zip(centroids,normals)):
        rays=[];direct=0.
        for h,(direction,wgt) in enumerate(zip(solar,weights)):
            start=o+direction*.00020;use,entry=ray_box(start,direction,lo,hi);use[i]=False;ids=np.flatnonzero(use);wooduse,we=ray_box(start,direction,wl,wh);woods=np.flatnonzero(wooduse)
            near=math.inf;kind='open';owner=None
            for j in ids[np.argsort(entry[ids])]:
                if entry[j]>near:break
                T=leaf_tris[j];narrow+=len(T);hh=ray_triangle(start,direction,T)
                if hh<near:near=hh;kind='leaf';owner=int(j)
            for j in woods[np.argsort(we[woods])]:
                if we[j]>near:break
                T=wood_tris[j];narrow+=len(T);hh=ray_triangle(start,direction,T)
                if hh<near:near=hh;kind='wood';owner=wood_keys[j]
            if kind=='leaf':leaf_hits+=1
            elif kind=='wood':wood_hits+=1
            else:open_count+=1;direct+=float(wgt*abs(n@direction))
            rays.append(dict(direction=h,occluder=kind,source_owner=owner,distance_m=near if math.isfinite(near)else None))
        # Exposure is a separate source material factor. Does not bake direct
        # lighting into RGB. Slight physiological variation, not measured values.
        e=float(np.clip(direct/.85,0,1));f=dict(chlorophyll_intensity=.96+.08*(1-e),anthocyanin_capacity=.72+.28*e,carotenoid_capacity=.98-.10*e,cuticle_roughness_scale=.98+.06*(1-e));occlusion.append(e)
        records.append(dict(actor=i,original_actor_sha256=rec[i]['actual_original_actor_sha256'],source_host_axis=owners[i],source_host_vertex=seats[i],original_host_vertex=A[i]['host_mesh_index'],original_day_offset=A[i]['day_offset'],original_birth=A[i]['source_birth_age'],actual_blade_centroid=o.tolist(),actual_lamina_normal=n.tolist(),rays=rays,model_exposure=e,model_pigment_source_factors=f))
    assert leaf_hits+wood_hits+open_count==1920*len(solar)
    raw0=raw(records);out.mkdir(exist_ok=False);(out/'maple-actual-arch-canopy-exposure-v194-source.json').write_bytes(raw0)
    report=dict(scope='Actual V193 mature gravity-arch geometry and V17 physical adult donors with V1873 root offsets; source material driver, prior separate V185/V189 geometry/date held; no lab reflectance/native/art/full seasonal clearance',actual_cache_sha256=H(source),actual_new_arch_wood_sha256=H(woodraw),actual_new_arch_leaf_transform_sha256=H(transraw),actual_physical_source_sha256=H((physical/'source-proof.json').read_bytes()),actual_source_actor_count=len(records),actual_wood_source_owners=len(wood),actual_directional_rays=leaf_hits+wood_hits+open_count,actual_leaf_occlusion_rays=leaf_hits,actual_wood_occlusion_rays=wood_hits,actual_open_rays=open_count,actual_ray_triangle_candidates=narrow,model_exposure_quantiles=np.quantile(occlusion,[0,.10,.25,.50,.75,.90,1]).tolist(),source_sha256=H(raw0),source_bytes=len(raw0),prior_v7_and_v193_source_geometry_not_mutated_by_exposure=True,revised_first_eight_host_vertex_ids=seats[:8],original_V189_cross_crown_hold_unchanged=True)
    (out/'maple-actual-arch-canopy-exposure-v194-proof.json').write_bytes(raw(report));print(json.dumps(report,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('src','cache','physical','arch','out')];a=p.parse_args();main(a.src,a.cache,a.physical,a.arch,a.out)
