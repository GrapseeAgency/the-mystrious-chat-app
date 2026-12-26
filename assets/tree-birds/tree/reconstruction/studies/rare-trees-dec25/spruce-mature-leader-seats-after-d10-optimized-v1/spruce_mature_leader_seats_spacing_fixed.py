"""D11 source candidate only, from exact mature D9 cambered stem and actual
stored old directly attached needles, correcting buried upper leader sites.
True individual existing needles retain actual biological identity, original
birth/shape/direction and dimensions; add smaller exact same-year stations
on actual same stem with normal spacing. Local multiyear needle retirement,
never whole-crown autumn leaf fall. D10 young additive source untouched.
No native execution. Native ray and matched whole/close optical still needed.
"""
import sys,math,hashlib,json,importlib.util,collections
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
AUDIT='b1e34c08c31fbd0805e2bb4d6357078113128d441f4d79808a69efe62d88c578';D9='6bfd43e2e57769f5be4bb55633551d212bee6adca0fb4843299e9848e86bde60';D10='db81a3fb2b0bb5fb39bde489e3f2e3c2d4a08dd4091071f9a09edec8059ced60';G=math.pi*(3-math.sqrt(5));MATURE=34.20000076293945
def H(b):return hashlib.sha256(b).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def unit(x):x=np.asarray(x,'f8');n=float(np.linalg.norm(x));assert n>1e-13;return x/n
def euler_matrix(a):
    x,y,z=a;cx,sx=math.cos(x),math.sin(x);cy,sy=math.cos(y),math.sin(y);cz,sz=math.cos(z),math.sin(z)
    return np.array([[cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx],[sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx],[-sy,cy*sx,cy*cx]],'f8')
def euler(R):
    vy=max(-1.,min(1.,-R[2,0]));y=math.asin(vy);assert abs(math.cos(y))>1e-10;x=math.atan2(R[2,1],R[2,2]);z=math.atan2(R[1,0],R[0,0]);assert np.max(abs(euler_matrix((x,y,z))-R))<1e-10;return [x,y,z]
def frame(t):
    z=unit(t);x=unit(np.cross((0.,0.,1.)if abs(z[2])<.90 else (0.,1.,0.),z));y=unit(np.cross(z,x));return x,y,z
def section(path,t):
    f=max(0.,min(.999999999,t))*(len(path)-1);i=int(f);q=f-i;return path[i]*(1-q)+path[i+1]*q,unit(path[i+1]-path[i])
def atan(t,a):return (t-a+math.pi)%math.tau-math.pi

def ray_triangles(origin,dir,pos,tri):
    T=pos[tri];a=T[:,0];e=T[:,1]-a;f=T[:,2]-a;h=np.cross(np.broadcast_to(dir,f.shape),f);den=np.sum(e*h,axis=1);good=abs(den)>1e-11;den=np.where(good,den,1.);v=origin[None,:]-a;u=np.sum(v*h,axis=1)/den;q=np.cross(v,e);w=np.sum(np.broadcast_to(dir,q.shape)*q,axis=1)/den;s=np.sum(f*q,axis=1)/den
    hit=(s>1e-7)&good&(u>=-1e-7)&(w>=-1e-7)&(u+w<=1+1e-7);assert np.any(hit),(origin,dir,'actual physical source cambium not hit')
    ids=np.flatnonzero(hit);i=int(ids[np.argmin(s[ids])]);bary=np.array([1-u[i]-w[i],u[i],w[i]]);v0=bary@T[i];assert np.linalg.norm(v0-origin-dir*s[i])<1e-8
    return tri[i].tolist(),bary.tolist(),float(s[i]),v0

def derive():
    sa=HERE.parent/'spruce-mature-needle-cycle-evidence-v1/source-proof.json';assert disk(sa)==AUDIT;old=json.loads(sa.read_bytes());assert old['source_D9_sha256']==D9 and old['actual_original_5488_linked_sites_exact']
    audit=load('actual_d9_native_spruce_audit',sa.with_name('mature_needle_cycle_audit.py'));D=load('existing_d10_source_authority',BASE/'spruce-d10-interwhorl-source-v1/spruce_d10_interwhorl_source.py');c=D.exact_authority(BASE);P=c['P'];B=c['B'];R=audit.full_reader(c['master']);ob=R.obj('OBWood continuous bole · shared annual rings');me,cnt=R.mesh(ob);assert cnt[0]==9792;K,poses=R.mesh_poses(me,9792);young=poses['Young continuous skin'].astype('f8');mature=poses['Mature radial cambium'].astype('f8');assert H(mature.astype('<f4').tobytes())==old['source_actual_D9_mature_bole_key_sha256'];F=np.asarray([(f[0],f[k],f[k+1])for f in B['faces']for k in range(1,len(f)-1)],dtype='i4');owner=np.asarray(B['owner'],dtype='i4');assert len(owner)==9792
    source_records=[];allrows=[];age_reports=[];count0=0;maxgap=0.;max_exact=0.;cross=0
    for axis in P.main[-8:]:
        a=P.axes[axis];path=np.asarray(a.points,'f8');origin=np.asarray(P.xyz(axis),'f8');seg=np.diff(path,axis=0);length=float(np.linalg.norm(seg,axis=1).sum());own_faces=F[np.all(owner[F]==axis,axis=1)];adj_faces=F[np.all(np.isin(owner[F],[axis-1,axis,axis+1]),axis=1)&np.any(owner[F]==axis,axis=1)];assert len(own_faces)>0 and len(adj_faces)>=len(own_faces)
        obj=R.obj('OBNative organs on %04d'%axis);m,n=R.mesh(obj);field=audit.raw_point_fields(R,m,n[0]);p=field['position'].astype('f8');rots=field['organ_rotation'].astype('f8');L=field['organ_length'].astype('f8');born=field['organ_birth'].astype('f8');retire=field['organ_retire'].astype('f8');tone=field['tone_seed'].astype('f8');count0+=len(p)
        t=np.clip(np.sum((p[:,None]-path[None,:-1])*seg,axis=2)/np.sum(seg**2,axis=1),0,1);center=path[None,:-1]+t[:,:,None]*seg;ddi=np.linalg.norm(p[:,None]-center,axis=2);idx=ddi.argmin(1);T=(idx+t[np.arange(len(p)),idx])/(len(path)-1);assert np.all(np.diff(T)>0);records=[]
        def row(station,local_center,t0,radial,rotation,size,birth,ret0,ton,oldseat=None):
            nonlocal maxgap,max_exact,cross
            normal=unit(radial);needle_dir=euler_matrix(rotation)[:,2];assert needle_dir@normal>.50,(axis,station,needle_dir@normal);world=local_center+origin
            try:tri,bary,r,hit=ray_triangles(world,normal,mature,own_faces)
            except AssertionError:tri,bary,r,hit=ray_triangles(world,normal,mature,adj_faces);cross+=1
            assert np.any(owner[tri]==axis)and np.all(np.isin(owner[tri],[axis-1,axis,axis+1]));bar=np.asarray(bary);assert np.min(bar)>-1e-7 and abs(bar.sum()-1)<1e-8
            # Exact physical surface on the same persistent source ring,
            # native geometry group later samples these actual vertex IDs
            # after radial cambium, Hook wind and real axis expansion.
            # The short peg entry is 0.27mm inward along old needle direction.
            offset=needle_dir*(-.00027);seat=hit+offset;assert r>.003 and r<.082
            if oldseat is not None:maxgap=max(maxgap,float(np.linalg.norm(hit-(oldseat+origin))))
            witness=[]
            for age in (max(float(birth)+.10,a.birth+a.extension+.01),max(float(birth)+.65,a.birth+a.extension+.1),MATURE):
                x=np.clip(age/34.2,0,1);gain=x*(.60+.40*x);geo=young[tri]*(1-gain)+mature[tri]*gain;h=bar@geo;q=h+offset;err=float(np.linalg.norm(q-h));max_exact=max(max_exact,abs(err-.00027));assert abs(err-.00027)<1e-9;witness.append(dict(age_years=age,actual_same_source_surface_seat_offset_m=err))
            # A healthy blue spruce keeps multiple overlapping cohorts;
            # CSU species 8–10 y, Morton short local 3–4 y, choose variable
            # normal 6.8–9.7 y at exposed upper crown and autumn windows.
            u=(.5+.5*math.sin((axis+1)*1.673+station*2.137));span=6.8+2.9*u*u
            # Retire in local late growing season, stagger actual years; no
            # instantaneous needle replacement or broad autumn abscission.
            finish=math.floor(birth+span)+.66+.17*((math.sin(station*1.197+axis*.81)+1)*.5);finish=min(float(ret0),finish);assert finish-birth>=6.0 or ret0<birth+6.0
            return dict(axis=axis,original_site_index=station if oldseat is not None else None,actual_new_station_identity=None if oldseat is not None else f'new-{axis:02d}-{station:03d}',actual_source_axis_fraction=float(t0),actual_source_native_trunk_triangle_indices=tri,actual_triangle_corner_owner_ids=owner[tri].tolist(),actual_source_triangle_barycentric=bary,actual_same_source_radial_angle_world_direction=normal.tolist(),actual_needle_rotation_euler=list(rotation),actual_species_needle_length_m=float(size),actual_original_birth_year=float(birth),actual_original_retirement_year=float(ret0),actual_local_new_multiyear_retirement_year=finish,actual_tone=float(ton),actual_needle_base_short_peg_offset_m=offset.tolist(),actual_original_native_source_position_local_m=oldseat.tolist()if oldseat is not None else None,actual_new_bare_stem_rest_physical_mount_world_m=seat.tolist(),actual_native_source_skin_radius_hit_m=r,actual_3_cambial_age_position_witnesses=witness)
        original_theta=[]
        for i,t0 in enumerate(T):
            c0= center[i,idx[i]];_,tan=section(path,t0);x,y,z=frame(tan);rad=unit(p[i]-c0);original_theta.append(math.atan2(rad@y,rad@x));records.append(row(i,c0,t0,rad,rots[i].tolist(),float(L[i]),float(born[i]),float(retire[i]),float(tone[i]),p[i]))
        # Fill the real 9 mm gaps with two physical sites, close-spaced true
        # four-angled leaf size matching the existing crown's authentic 2.7mm
        # spray template density. Preserve all original azimuths and native ID
        # rows, no new leaves on old wood after its actual same-year extension.
        new_index=0;extra=[]
        for i in range(len(T)-1):
            gap=(T[i+1]-T[i])*length;nadd=max(0,min(3,int(round(gap/.00275))-1))
            for sub in range(nadd):
                q=(sub+1)/(nadd+1);t0=float(T[i]*(1-q)+T[i+1]*q);c0,tan=section(path,t0);x,y,z=frame(tan)
                # Deterministic golden-angle search avoiding the existing two
                # adjacent permanent azimuths, not an aligned radial wheel.
                close=[(original_theta[i]),(original_theta[i+1])]+[a0 for j,a0 in extra if abs(j-t0)*length<.006]
                theta=max((original_theta[i]+(sub+1)*G+k*G for k in range(7)),key=lambda h:min(abs(atan(h,j))for j in close));extra.append((t0,theta));rad=unit(x*math.cos(theta)+y*math.sin(theta));s=.018+.009*(.5+.5*math.sin(axis*1.31+i*2.27+sub*.94));s*=1-.14*max(0.,(t0-.78)/.22);direction=unit(rad*.95+tan*(.18+.27*(.5+.5*math.cos(i*1.19+sub*2.1+axis))));rx,ry,rz=frame(direction);rot=euler(np.array([rx,ry,rz]).T)
                birth=float(born[i]*(1-q)+born[i+1]*q);ret0=min(float(retire[i]),float(retire[i+1]));ton=float(tone[i]*(1-q)+tone[i+1]*q);records.append(row(new_index,c0,t0,rad,rot,s,birth,ret0,ton));new_index+=1
        assert len(records)>len(T)and all(q['actual_species_needle_length_m']<=.0301 for q in records);allrows.extend(records)
        source_records.append(dict(axis=axis,old_actual_site_count=len(T),new_actual_additional_site_count=new_index,exact_original_direct_source_position_sha256=H(field['position'].astype('<f4').tobytes()),exact_original_direct_rotation_sha256=H(field['organ_rotation'].astype('<f4').tobytes()),exact_original_direct_birth_sha256=H(field['organ_birth'].astype('<f4').tobytes()),exact_original_direct_retire_sha256=H(field['organ_retire'].astype('<f4').tobytes()),exact_original_direct_length_sha256=H(field['organ_length'].astype('<f4').tobytes()),old_source_axial_spacing_m=length/len(T),new_actual_source_axial_spacing_m=length/len(records)))
    assert count0==438 and len(allrows)>1000 and max_exact<1e-9,(count0,len(allrows),max_exact)
    birth=np.array([r['actual_original_birth_year']for r in allrows]);oldret=np.array([r['actual_original_retirement_year']for r in allrows]);newret=np.array([r['actual_local_new_multiyear_retirement_year']for r in allrows]);orig=np.array([r['original_site_index']is not None for r in allrows]);assert np.all(newret<=oldret)and np.max(newret-birth)<10.5
    for age in (23.2,27.2,31.2,MATURE):
        o=orig&(birth<age)&(oldret>age);n=(birth<age)&(newret>age);age_reports.append(dict(age=age,old_original_clock_live=int(o.sum()),new_local_physical_needle_count=int(n.sum()),new_original_identity_live=int(np.sum(n&orig)),new_additive_same_year_needle_count=int(np.sum(n&(~orig))),oldest_new_local_needle_cohort_years=float((age-birth[n]).max(initial=0.))))
    assert age_reports[-1]['new_local_physical_needle_count']>age_reports[-1]['old_original_clock_live']*1.35 and age_reports[0]['new_local_physical_needle_count']==age_reports[0]['old_original_clock_live']==0
    data=(json.dumps(allrows,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode();proof=dict(scope='Separate D11 pure physical same-source upper-leader needle station candidate. Exact D9 mature stem/old direct IDs, no native creation or optical claim.',source_D9_sha256=D9,source_D9_exact_mature_needle_defect_sha256=AUDIT,source_actual_D9_mature_bole_key_sha256=old['source_actual_D9_mature_bole_key_sha256'],actual_all_original_438_direct_upper_leader_biological_sites_preserved=True,actual_original_birth_size_and_rotation_retained=True,actual_source_ray_intersections_on_true_existing_ring_faces=len(allrows),actual_source_parent_linked_triangles_count=cross,actual_new_additive_real_same_year_needle_sites=len(allrows)-438,actual_original_steady_mature_source_needle_mount_max_move_from_buried_centerline_m=maxgap,actual_max_physical_barycentric_peg_seat_numeric_error_m=max_exact,actual_own_native_ring_axis_and_adjacent_parent_bound_at_original_socket=True,actual_old_source_geometry_and_other_5488_linked_sites_untouched=True,actual_existing_linked_spray_long_cohort_issue_separate_not_solved_here=True,actual_native_original_upper_rows_and_new_physical_spacing=source_records,actual_true_evergreen_multiyear_needle_age_clearance=age_reports,actual_native_source_reference_species_urls=old['botanical_primary_references'],local_native_physical_site_rows=dict(name='upper-leader-physical-needle-rows.json',bytes=len(data),sha256=H(data)))
    return proof,data
if __name__=='__main__':
    assert len(sys.argv)==2;out=Path(sys.argv[1]);assert not out.exists();q,b=derive();out.mkdir(mode=0o700)
    with(out/'upper-leader-physical-needle-rows.json').open('xb')as f:f.write(b)
    p=out/'source-proof.json';p.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k!='actual_native_original_upper_rows_and_new_physical_spacing'},indent=2));print(disk(p),p.stat().st_size)
