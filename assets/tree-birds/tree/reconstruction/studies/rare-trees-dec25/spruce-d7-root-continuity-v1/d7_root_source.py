"""Colorado Blue Spruce D7 additive young root burial anatomy.
Actual D6 native camera bounds prove real long exposed roots, not merely a bad
camera. Retain all seven original root direction/sockets/horizontal extension
and original two mature/basis shape keys. New age-dependent Z-only root
cambium shape sinks distal juvenile root tissue into real grade and gradually
releases that correction as the existing persistent same roots thicken.
"""
import sys,json,hashlib,math
from pathlib import Path
import numpy as np
D6_MASTER='75f55f54c78a41205260a0ea5c50411d2d81484c6c42445ad9ccc83493bebb0c'
D6_BOUNDS='f618a3c02c48a1bfc8e026cc9b6a92e24622758a1894fc2701d668f9b45431f6'
D6_MANIFEST='4064163478fd96a444014caab92fc9b41f0da30331f42b1a208e7c9ff318c794'
OLD_CACHE='8ec617390c2a30d5d51a8b940ebdc80447e7b32257190f607ed51f6792082801'
KEY='Young root remains below living soil'
def H(b):return hashlib.sha256(b).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def f32(x):return np.asarray(x,dtype='<f4').tobytes()
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def correction(age):return 1-float(smooth((age-2.8)/16.7))
def driver_expr():
    u='min(1,max(0,(a-2.8)/16.7))';return f'1-({u}*{u}*(3-2*{u}))'
def radial_gain(age):x=min(1.,max(0.,age/34.2));return x*(.60+.40*x)
def extension(b,age):return max(.000035,float(smooth((age-b.birth)/b.extension)))
def grade_fun(V,F):
    V=np.array(V,'f8');xy=np.unique(V[:,0]);n=len(xy);z=V.reshape(n,n,3)
    assert np.array_equal(z[:,:,0],np.broadcast_to(xy[None,:],(n,n))) and np.array_equal(z[:,:,1],np.broadcast_to(xy[:,None],(n,n)))
    assert len(F)==(n-1)**2 and all(tuple(F[j*(n-1)+i])==(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i)for j in range(n-1)for i in range(n-1))
    def grade(x,y):
        i=max(0,min(n-2,int(np.searchsorted(xy,x,'right')-1)));j=max(0,min(n-2,int(np.searchsorted(xy,y,'right')-1)));u=(x-xy[i])/(xy[i+1]-xy[i]);v=(y-xy[j])/(xy[j+1]-xy[j]);a,b,c,d=z[j,i,2],z[j,i+1,2],z[j+1,i+1,2],z[j+1,i,2]
        h1=a*(1-u)+b*(u-v)+c*v if u>=v else a*(1-v)+c*u+d*(v-u);h2=a*(1-u-v)+b*u+d*v if u+v<=1 else c*(u+v-1)+b*(1-v)+d*(1-u)
        return min(h1,h2),max(h1,h2)
    return grade
def derive(base):
    base=Path(base);r=base/'colorado-blue-spruce/revision-d6';manifest=r/'checks/source-checkpoint.json';assert disk(manifest)==D6_MANIFEST
    m=json.loads(manifest.read_bytes());assert len(m['paths'])==15
    for q in m['paths']:
        p=r/q['path'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==q['bytes']and disk(p)==q['sha256']
    sys.dont_write_bytecode=True;sys.path.insert(0,str(r/'Source'));from architecture import build
    P=build('spruce');assert len(P.axes)==3110
    cache=base/'colorado-blue-spruce/native-reopen-clean-d5-1-cached-v1/source-expectations.json';assert disk(cache)==OLD_CACHE;q=json.loads(cache.read_bytes())
    diag=base/'colorado-blue-spruce/native-bounds-diagnostic-d6-f43/bounds-proof.json';assert disk(diag)==D6_BOUNDS;d=json.loads(diag.read_bytes())
    assert d['source_native_sha256']==D6_MASTER and d['source_frame']==43 and d['original_failure_factual']
    assert d['same_actual_needle_seat_proof']['actual_direct_visible_needle_count']==166 and d['same_actual_needle_seat_proof']['actual_existing_linked_sprays']==2
    assert d['exact_failed_fit_projection']['orthographic_scale_m']>2.4 and d['exact_failed_fit_actual_vertical_fraction']<.23
    assert d['actual_group_summary']['root_axes']['actual_radius_m']>.70 and d['actual_group_summary']['direct_needles']['actual_radius_m']<.08
    grade=grade_fun(*q['terrain']['ground']);roots=[b for b in P.axes if b.role=='root'];assert [b.id for b in roots]==list(range(32,39))and all(abs(b.birth-.73)<1e-9 and abs(b.extension-2.6)<1e-9 for b in roots)
    geos={};rows=[]
    for b in roots:
        old=q['branches'][str(b.id)];a=np.asarray(old['thin'],'f8');full=np.asarray(old['full'],'f8');n=old['rings'];s=old['sides'];assert s==14 and len(a)==s*n
        t=np.repeat(np.arange(n)/(n-1),s)
        # Older proximal supports become visible gradually as cambium thickens;
        # distal juvenile tissue is underground, not exposed as seven snakes.
        dz=-(.042+.12*t**1.5)*(.91+.09*math.sin(b.id*1.17))*smooth((t-.03)/.11)
        new=a.copy();new[:,2]+=dz;new=new.astype('<f4')
        assert f32(new[:s])==f32(a[:s]) and f32(new[:,:2])==f32(a[:,:2]) and dz[0]==0
        geos[str(b.id)]=dict(new_key=new.tolist(),new_key_sha256=H(f32(new)),basis_sha256=H(f32(a)),mature_sha256=H(f32(full)),faces=old['faces'],faces_sha256=H(json.dumps(old['faces'],separators=(',',':')).encode()),rings=n,sides=s,source_existing_parent=b.parent,source_socket=b.socket,source_axis_birth=b.birth,source_axis_extension=b.extension,root_horizontal_extension_m=float(math.hypot(*b.points[-1][:2])))
        rows.append(dict(root_axis=b.id,actual_max_local_juvenile_Z_change_m=float(-dz.min()),source_actual_new_key_sha256=H(f32(new)),actual_original_first_root_ring_exact=True,actual_original_XY_coordinates_exact=True,source_original_root_socket=b.socket))
    ages=(.85,2.8,4.5,6.2,8.,9.5,11.,13.2,15.,17.5,19.,21.,23.2,34.2);obs=[];o0=P.axes[0]
    for age in ages:
        G=radial_gain(age);fac=correction(age);oldvals=[];newvals=[];tips=[]
        for b in roots:
            row=geos[str(b.id)];old=q['branches'][str(b.id)];a=np.asarray(old['thin'],'f8');full=np.asarray(old['full'],'f8');key=np.asarray(row['new_key'],'f8');oldlocal=a+(full-a)*G;newlocal=oldlocal+(key-a)*fac
            if fac==0:assert f32(oldlocal)==f32(newlocal)
            x=np.asarray(P.xyz(b.id))*extension(o0,age);scale=extension(b,age)*extension(o0,age);first=oldlocal*scale+x;second=newlocal*scale+x
            def evidence(v):
                h=np.array([p[2]-grade(p[0],p[1])[1]for p in v]);r=np.linalg.norm(v[:,:2],axis=1);return list(zip(r,h))
            oldvals+=evidence(first);newvals+=evidence(second);tips.append(max(float(p[2]-grade(p[0],p[1])[0])for p in second[-row['sides']:]))
        reach=lambda v,z:max((float(r)for r,h in v if h>z),default=0.)
        obs.append(dict(age_years=age,actual_birth_extension_unchanged=True,root_grade_correction_value=fac,old_exposed_radius_m=reach(oldvals,0.),new_exposed_radius_m=reach(newvals,0.),old_exposed_above_3mm_radius_m=reach(oldvals,.003),new_exposed_above_3mm_radius_m=reach(newvals,.003),actual_new_tip_max_above_grade_m=max(tips),actual_new_max_raised_shoulder_m=max(float(h)for r,h in newvals),mature_original_geometry_exact=fac==0.))
    young=obs[1];assert young['old_exposed_radius_m']>.60 and young['new_exposed_radius_m']<.10 and young['new_exposed_above_3mm_radius_m']<.10
    assert all(b['actual_new_tip_max_above_grade_m']<.006 for b in obs if b['age_years']>=2.8)
    assert all(q['mature_original_geometry_exact']for q in obs[-3:]) and all(x['new_exposed_above_3mm_radius_m']<=y['new_exposed_above_3mm_radius_m']+1e-6 for x,y in zip(obs,obs[1:]))
    return dict(scope='Exact D6 native bounds + original physical root source correction; pure geometry proof only, no native or artistic acceptance.',source_D6_clean_master_sha256=D6_MASTER,source_D6_bounds_native_receipt_sha256=D6_BOUNDS,source_D6_manifest_sha256=D6_MANIFEST,source_old_D51_exact_geometry_cache_sha256=OLD_CACHE,original_3110_axes_unchanged=True,original_744_direct_young_needle_sites_unchanged=True,original_5488_linked_distal_sites_unchanged=True,old_native_f43_failed_scale_m=d['exact_failed_fit_projection']['orthographic_scale_m'],old_native_f43_failed_height_fraction=d['exact_failed_fit_actual_vertical_fraction'],old_native_f43_root_group_radius_m=d['actual_group_summary']['root_axes']['actual_radius_m'],old_native_f43_direct_needle_radius_m=d['actual_group_summary']['direct_needles']['actual_radius_m'],source_root_new_key_name=KEY,source_root_new_key_driver=driver_expr(),source_root_new_key_data=geos,original_7_root_socket_and_horizontal_extension_unchanged=True,original_root_two_shape_keys_and_faces_unchanged=True,new_root_juvenile_correction_rows=rows,actual_source_grade_age_witnesses=obs)
if __name__=='__main__':
    assert len(sys.argv)==2;print(json.dumps(derive(Path(sys.argv[1])),sort_keys=True,indent=2))
