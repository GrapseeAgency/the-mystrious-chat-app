"""Pure audit of actual saved D9 mature blue-spruce linked and direct needle
source. Physically distinguish true evergreen local renewal from permanent
needle cohorts, and actual upper-leader source seats buried in cambium.
No Blender, render, scene modification or visual acceptance.
"""
import sys,json,hashlib,math,collections,struct,importlib.util,runpy
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parent.parent;HERE=Path(__file__).resolve().parent
D9='6bfd43e2e57769f5be4bb55633551d212bee6adca0fb4843299e9848e86bde60';AUTHOR='cd91ef1825559b112007bff3e72838a53c4eb4fb206424aad7be59195aaeea8f';STOCK='9fc22ddb5bdd86d11e3eab50f4139be988d41b092f0fa7cc12642de61bd76e7b';D10='db81a3fb2b0bb5fb39bde489e3f2e3c2d4a08dd4091071f9a09edec8059ced60';P12='9e897e2ebd1c21c625deb73b01bf07fe8b6e64da8a724c89efe60b821f63491f';HELPER='b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d';MATURE=34.20000076293945
def H(b):return hashlib.sha256(b).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p);z=importlib.util.module_from_spec(s);s.loader.exec_module(z);return z

def full_reader(master):
    p=BASE/'maple-v12-adult-phenology-source-v1/maple_v12_phenology_source.py';h=BASE/'maple-metadata-proof/clean_native_fileselect_metadata.py';assert disk(p)==P12 and disk(h)==HELPER and disk(master)==D9;P=load('exact_actual_d9_sdna_reader',p);R=P.Reader.__new__(P.Reader);a=runpy.run_path(str(h),run_name='readonly_existing_spruce_source');R.raw=a['decode'](master);R.blocks=list(a['blocks'](R.raw));d=next(x for x in R.blocks if x[0]==b'DNA1');R.N,R.T,R.S,R.SS=a['sdna'](R.raw[d[-2]:d[-1]]);R.index=collections.defaultdict(list)
    for x in R.blocks:
        if x[2]:R.index[x[2]].append(x)
    R.layout={};return R

def raw_point_fields(R,mesh,count):
    off=mesh[-2]+R.fields('Mesh')['vdata'][0];n=struct.unpack_from('<i',R.raw,off+R.fields('CustomData')['totlayer'][0])[0];lay=R.one(R.ptr(off),'CustomDataLayer');assert lay[1]==n*120
    fields={}
    for j in range(n):
        a=lay[-2]+j*120;name=R.raw[a+32:a+100].split(b'\0',1)[0].decode();ty=struct.unpack_from('<i',R.raw,a)[0]
        if ty==10:fields[name]=np.frombuffer(R.data(R.ptr(a+104),count*4),'<f4').copy()
        if ty==48:fields[name]=np.frombuffer(R.data(R.ptr(a+104),count*12),'<f4').reshape(count,3).copy()
    return fields

def project_axis(P,B,wood,axis,pts):
    b=P.axes[axis];path=np.asarray(b.points,'f8');o=np.asarray(P.xyz(axis),'f8');seg=np.diff(path,axis=0);p=pts.astype('f8');g=np.clip(np.sum((p[:,None,:]-path[None,:-1,:])*seg,axis=2)/np.sum(seg**2,axis=1),0,1);centre=path[None,:-1,:]+g[:,:,None]*seg[None,:,:];d=np.linalg.norm(p[:,None,:]-centre,axis=2);ix=d.argmin(1);c=centre[np.arange(len(p)),ix];t=(ix+g[np.arange(len(p)),ix])/(len(path)-1);dist=p-c
    # Exact source continuous mature bole ring positions, actual own axis
    # ring support and local tangent, not the original approximate r0/r1.
    rings=B['rings'];indices=[j for j,r in enumerate(rings)if r['owner']==axis or (j>0 and rings[j-1]['owner']==axis)or (j+1<len(rings)and rings[j+1]['owner']==axis)];assert len(indices)>=2
    own=[]
    for k in indices:
        if k>=len(wood)//32:continue
        V=wood[k*32:(k+1)*32].astype('f8');C=V.mean(0);radius=np.linalg.norm(V-C,axis=1);own.append((C,np.mean(radius)))
    centers=np.asarray([q[0]for q in own]);radii=np.asarray([q[1]for q in own]);u=np.diff(centers,axis=0);length=np.sum(u**2,axis=1);ok=length>1e-12;u=u[ok];l=centers[:-1][ok];r0=radii[:-1][ok];r1=radii[1:][ok];length=length[ok];world=p+o
    tt=np.clip(np.sum((world[:,None]-l)*u,axis=2)/length,0,1);near=l[None,:,:]+tt[:,:,None]*u;nd=np.linalg.norm(world[:,None]-near,axis=2);ii=nd.argmin(1);rad=r0[ii]+tt[np.arange(len(p)),ii]*(r1[ii]-r0[ii]);dd=nd[np.arange(len(p)),ii];return t,dd,rad

def derive():
    # D10 exact source authority already proves D9 mature plant unchanged.
    p=BASE/'spruce-d10-interwhorl-source-v1/spruce_d10_interwhorl_source.py';assert disk(p)==D10;S=load('actual_existing_spruce_authority',p);c=S.exact_authority(BASE);P=c['P'];B=c['B'];master=c['master'];R=full_reader(master)
    # Actual mature shape stored in native D9, not source recompute. D9 new
    # earlier juvenile/root anatomy keeps exact actual mature bole support.
    ob=R.obj('OBWood continuous bole · shared annual rings');me,cnt=R.mesh(ob);assert cnt[0]==306*32;K,poses=R.mesh_poses(me,cnt[0]);assert 'Mature radial cambium'in poses;wood=poses['Mature radial cambium'];assert wood.shape==(9792,3)
    objects={R.name(b)[2:]:b for b in R.blocks if b[0]==b'OB\0\0'};assert len(objects)==len([b for b in R.blocks if b[0]==b'OB\0\0'])
    linked={};direct={};roles=collections.Counter();template=collections.Counter();all_birth=[];all_ret=[];direct_birth=[];direct_ret=[];records=[];upper=[]
    for name,b in objects.items():
        if name.startswith('Linked real distal shoot '):
            a,i=map(int,name.split()[-1].split('-'));linked[(a,i)]=b;pm,_=R.mesh(b);template[R.name(pm)[2:]]+=1
        elif name.startswith('Supported distal needle spray sites '):
            a=int(name.split()[-1]);me,n=R.mesh(b);f=raw_point_fields(R,me,n[0]);assert set(('organ_birth','organ_retire','organ_length','tone_seed','organ_rotation','position'))<=set(f);roles[P.axes[a].role]+=n[0];all_birth.extend(f['organ_birth']);all_ret.extend(f['organ_retire']);records.append(dict(axis=a,role=P.axes[a].role,points=n[0],actual_site_birth_years=f['organ_birth'].tolist(),actual_site_retirement_years=f['organ_retire'].tolist(),actual_site_scale=f['organ_length'].tolist()))
        elif name.startswith('Native organs on '):
            a=int(name.split()[-1]);me,n=R.mesh(b);f=raw_point_fields(R,me,n[0]);assert all(k in f for k in ('organ_birth','organ_retire','organ_length','position','organ_rotation'));direct[a]=n[0];direct_birth.extend(f['organ_birth']);direct_ret.extend(f['organ_retire'])
            if a in P.main[-8:]:
                t,dd,rad=project_axis(P,B,wood,a,f['position']);active=(f['organ_birth']<MATURE)&(f['organ_retire']>MATURE);gap=rad-dd;L=f['organ_length'];upper.append(dict(axis=a,role=P.axes[a].role,actual_original_leader_segment_length_m=float(np.sum(np.linalg.norm(np.diff(np.asarray(P.axes[a].points),axis=0),axis=1))),actual_original_direct_needle_count=n[0],actual_native_visible_clock_count=int(active.sum()),actual_native_median_source_origin_dist_to_centerline_m=float(np.median(dd[active]))if np.any(active)else None,actual_median_native_surface_radius_m=float(np.median(rad[active]))if np.any(active)else None,actual_median_buried_source_needle_base_m=float(np.median(gap[active]))if np.any(active)else None,actual_native_visible_clock_needle_origins_buried_over5mm_count=int(np.sum(active&(gap>.005))),actual_needles_shorter_than_intrinsic_burial_count=int(np.sum(active&(gap>L))),actual_source_origin_spacing_m=float(np.sum(np.linalg.norm(np.diff(np.asarray(P.axes[a].points),axis=0),axis=1))/n[0]),actual_conservative_radius_projection_method='nearest own continuous mature bole ring and linear interpolation, not native ray or visual proof'))
    assert len(linked)==5488 and sum(len(r['actual_site_birth_years'])for r in records)==5488 and all((r['axis'],i)in linked for r in records for i in range(r['points']))
    birth=np.array(all_birth);ret=np.array(all_ret);db=np.asarray(direct_birth);dr=np.asarray(direct_ret);ages=[]
    for age in (2.8,6.2,13.2,23.2,MATURE):
        a=(birth<age)&(age<ret);b=(db<age)&(age<dr);v=age-birth[a];d=age-db[b];ages.append(dict(age_years=age,actual_native_linked_spray_site_cohort_visible_clocks=int(a.sum()),actual_linked_age_over10yr=int(np.sum(v>10)),actual_linked_age_over20yr=int(np.sum(v>20)),actual_linked_max_needle_cohort_age_years=float(v.max(initial=0.)),actual_direct_needle_clock_live=int(b.sum()),actual_direct_age_over10yr=int(np.sum(d>10)),actual_direct_age_over20yr=int(np.sum(d>20)),actual_direct_max_needle_age_years=float(d.max(initial=0.))))
    assert len(upper)==8 and ages[-1]['actual_linked_age_over10yr']>0 and sum(x['actual_native_visible_clock_needle_origins_buried_over5mm_count']for x in upper)>0
    return dict(scope='Actual exact D9 SDNA native direct needle and original5488 linked distal source point clock records, exact mature stored bole key. Source-only radius estimate, no actual native ray or new geometry/art acceptance.',source_D9_sha256=D9,source_D9_author_sha256=AUTHOR,source_D9_stock_sha256=STOCK,source_actual_D9_mature_bole_key_sha256=H(wood.tobytes()),actual_original_5488_linked_sites_exact=True,actual_persistent_native_linked_template_mesh_counts=dict(template),actual_native_linked_role_count=dict(roles),actual_native_all_direct_carrier_count=len(direct),actual_native_source_date_witnesses=ages,actual_mature_upper_leader_existing_direct_sites=upper,actual_existing_linked_site_age_records=records,botanical_primary_references=['https://planttalk.colostate.edu/topics/weeds-cultural-problems/2123-needle-browning-evergreens/','https://mortonarb.org/plant-and-protect/trees-and-plants/blue-spruce/','https://mastergardener.osu.edu/sites/mgv/files/imce/FactSheet-Is_It_Pine-Spruce-or-Fir_Branded%20%281%29.pdf#page=2','https://www.srs.fs.usda.gov/pubs/misc/ag_654/volume_1/picea/pungens.htm'])
if __name__=='__main__':
    assert len(sys.argv)==2;out=Path(sys.argv[1]);assert not out.exists();z=derive()
    with out.open('x')as f:json.dump(z,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps({k:v for k,v in z.items()if k!='actual_existing_linked_site_age_records'},indent=2));print(disk(out),out.stat().st_size)
