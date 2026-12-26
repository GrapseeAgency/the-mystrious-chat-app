"""Source-only actual new V16.4 annual shoot growth + physically grounded
new leaf paths on the same original Maple. All 365 adult year frames,
actual welded support vertices and exact old native leaf prototype.
No native render; actual release world pose under wind MUST be resampled
during future native author, not claimed from the pure rest source.
"""
import sys,json,hashlib,math,runpy,collections,struct,importlib.util
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation,Slerp
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
PROOF='47777d49934b665f350a7bb6eacf53f9b7a3c3038ca5fd5df91cc2fa576ea7ce';GRAFT='595ec7c31d3bd6b99daf31a65dc1f6db208b75916cf99f1b42ba575d9d004b30';DORM='d26df0c3495f0f11ebe4fef8a9403fb2dad3f5555c8329eebe97448988d91678';OFF='f88b4b3cc071c87ef7925ae10c2909b3e1fc0351af201b2385878ae0a8b092ac';W15='f0d8461bda7a45198c55a0e486c380fe08e254259a0bc506ab63d1a56cbd3e84';V12='f619f322f3820785b36a4d72781c186896182923ac07bdd8bf73a0c2bbadd693';LEAF='bc5a76f7544e9e47364a93011a05dc865408775a7ef6b740a8aa60b260cefee4'
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def H(b):return hashlib.sha256(b).hexdigest()
def load(n,p,h):
    assert disk(p)==h;s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def sm(x):
    a=np.clip(x,0.,1.);return a*a*a*(a*(6*a-15)+10)
def unit(x):
    v=np.asarray(x,'f8');assert np.linalg.norm(v)>1e-12;return v/np.linalg.norm(v)
def tri(f):return [(f[0],f[i],f[i+1])for i in range(1,len(f)-1)]
def pseg(x,a,b):
    u=b-a;return float(np.linalg.norm(x-a-u*np.clip(np.dot(x-a,u)/max(np.dot(u,u),1e-25),0.,1.)))
def segdist(a,b,c,d):
    u=b-a;v=d-c;w=a-c;uu=np.dot(u,u);vv=np.dot(v,v);uv=np.dot(u,v);uw=np.dot(u,w);vw=np.dot(v,w);den=uu*vv-uv*uv
    z=min(pseg(a,c,d),pseg(b,c,d),pseg(c,a,b),pseg(d,a,b))
    if den>1e-25:
        s=(uv*vw-vv*uw)/den;t=(uu*vw-uv*uw)/den
        if 0<=s<=1 and 0<=t<=1:z=min(z,float(np.linalg.norm(w+s*u-t*v)))
    return z

def prototype_and_grade():
    p=BASE/'maple-v12-adult-phenology-source-v1/maple_v12_phenology_source.py';P=load('v12_sdna',p,'9e897e2ebd1c21c625deb73b01bf07fe8b6e64da8a724c89efe60b821f63491f')
    h=BASE/'maple-metadata-proof/clean_native_fileselect_metadata.py';assert disk(h)=='b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d';native=BASE/'japanese-maple/native-author-guarded-adult-year-v12-material-binding-fixed/Japanese-Maple-Adult-Year-V12.blend';assert disk(native)==V12
    r=P.Reader.__new__(P.Reader);a=runpy.run_path(str(h),run_name='verified_v16_sdna');r.raw=a['decode'](native);r.blocks=list(a['blocks'](r.raw));d=next(x for x in r.blocks if x[0]==b'DNA1');r.N,r.T,r.S,r.SS=a['sdna'](r.raw[d[-2]:d[-1]]);r.index=collections.defaultdict(list)
    for x in r.blocks:
        if x[2]:r.index[x[2]].append(x)
    r.layout={};ob=r.obj('OBV12 adult year two original-shape prototype');m,cnt=r.mesh(ob);assert cnt==(564,1559,998,2994)
    off=m[-2]+r.fields('Mesh')['vdata'][0];n=struct.unpack_from('<i',r.raw,off+r.fields('CustomData')['totlayer'][0])[0];lay=r.one(r.ptr(off),'CustomDataLayer');raw=None
    for i in range(n):
        x=lay[-2]+i*120;name=r.raw[x+32:x+100].split(b'\0',1)[0].decode()
        if name=='position':raw=r.data(r.ptr(x+104),cnt[0]*12)
    assert H(raw)==LEAF;v=np.frombuffer(raw,'<f4').reshape(-1,3).astype('f8')
    # Actual native original rolling-loam mesh's exact geometry, same source
    # as preceding closure. Derive finite real triangulated grade.
    g=r.obj('OBRolling shaded loam');me,cnt=r.mesh(g);off=me[-2]+r.fields('Mesh')['vdata'][0];n=struct.unpack_from('<i',r.raw,off+r.fields('CustomData')['totlayer'][0])[0];lay=r.one(r.ptr(off),'CustomDataLayer');rawv=None
    for i in range(n):
        x=lay[-2]+i*120;name=r.raw[x+32:x+100].split(b'\0',1)[0].decode()
        if name=='position':rawv=r.data(r.ptr(x+104),cnt[0]*12)
    vv=np.frombuffer(rawv,'<f4').reshape(-1,3).astype('f8')
    la=r.one(r.ptr(me[-2]+1008),'CustomDataLayer');assert r.raw[la[-2]+32:la[-2]+100].split(b'\0',1)[0]==b'.corner_vert';co=np.frombuffer(r.data(r.ptr(la[-2]+104),cnt[3]*4),'<u4');offset=np.frombuffer(r.data(r.ptr(me[-2]+256),4*(cnt[2]+1)),'<u4');F=[tuple(map(int,co[a:b]))for a,b in zip(offset[:-1],offset[1:])]
    U=load('exact_grade_grid',BASE/'maple-v13-root-rib-study-v1/maple_v13_root_rib_source_finite.py','a6f850026bcdc88c6649f2aabee880f52ecc82a11012d355848c071a5b5aa54b');grade=U.grade_grid(vv,F)
    return v,grade,H(rawv),H(json.dumps(F,separators=(',',':')).encode())

def leaf_pose(src,shoot,wood,scale,proto):
    rings=shoot['actual_new_6_vertex_cambial_growth_rings'];j=(1,3)[src['opposite_node']];ring=wood[rings[j]];c=ring.mean(0);prev=wood[rings[max(0,j-1)]].mean(0);nxt=wood[rings[min(len(rings)-1,j+1)]].mean(0);t=unit(nxt-prev)
    k=src['actual_new_twig_physical_support_vertex'];seat=wood[k];rad=unit(seat-c);y=unit(.86*rad+.22*t+np.array([0.,0.,-.10]));z=np.array([0.,0.,1.]);z=unit(z-y*np.dot(z,y));x=unit(np.cross(y,z));z=unit(np.cross(x,y));M=np.stack([x,y,z],1);assert np.linalg.det(M)>1-1e-10
    root=proto[0];origin=seat-M@(root*scale);assert np.linalg.norm(origin+M@(root*scale)-seat)<1e-12
    return seat,origin,M

def trajectory(src,origin,M,scale,proto,grade):
    i=src['shoot_axis']*17+src['shoot_bud_side']*103+src['opposite_node']*19+src['opposite_leaf_side']*7
    a=.715*i;drift=(.18+.16*(.5+.5*math.sin(i*1.17)))*np.array([math.cos(a),math.sin(a)])
    targetxy=origin[:2]+drift;az=a+math.pi*.7;dx=np.array([math.cos(az),math.sin(az),0.])
    e=.01;gx=(float(grade(targetxy+np.array([e,0])))-float(grade(targetxy-np.array([e,0]))))/(2*e);gy=(float(grade(targetxy+np.array([0,e])))-float(grade(targetxy-np.array([0,e]))))/(2*e)
    n=unit(np.array([-gx,-gy,1.]));y=unit(dx-n*np.dot(dx,n));x=unit(np.cross(y,n));n=unit(np.cross(x,y));Mf=np.stack([x,y,n],1);assert np.linalg.det(Mf)>1-1e-10
    end=np.array([targetxy[0],targetxy[1],float(grade(targetxy))]);P=(proto*scale)@Mf.T+end;end[2]+=float(np.max(grade(P)+.001-P[:,2]))
    q0=Rotation.from_matrix(M);q1=Rotation.from_matrix(Mf);sl=Slerp([0.,1.],Rotation.from_quat(np.asarray([q0.as_quat(),q1.as_quat()])))
    frames=[];duration=src['detached_flight_length_frames'];rotations=1+(i%2)
    for j in range(duration+1):
        t=j/duration;u=sm(t);origin0=origin*(1-u)+end*u
        origin0[:2]+=.035*math.sin(math.pi*t)*np.array([math.sin(8*t+a),math.cos(7*t+a)])
        rt=sl([u]).as_matrix()[0];angle=rotations*math.tau*u+.62*math.sin(math.pi*t)*math.sin(9*math.pi*t+a);tw=Rotation.from_rotvec(np.array([0.,angle,0.])).as_matrix();rt=rt@tw
        if j==0:origin0=origin.copy();rt=M.copy()
        if j==duration:origin0=end.copy();rt=Mf.copy()
        points=(proto*scale)@rt.T+origin0;clear=float(np.min(points[:,2]-grade(points)));adjust=max(0.,.001-clear)
        # Source planned physical floor contact for each real prototype
        # vertex. Start remains exactly attached source launch; not a jump.
        if j==0:assert adjust==0.
        else:origin0[2]+=adjust
        points=(proto*scale)@rt.T+origin0;gap=float(np.min(points[:,2]-grade(points)));assert gap>=.000999999
        frames.append(dict(frame=src['leaf_release']+j,source_origin_m=origin0.tolist(),source_rotation_xyzw=Rotation.from_matrix(rt).as_quat().tolist(),actual_source_terrain_minimum_vertex_clearance_m=gap))
    assert np.linalg.norm(np.asarray(frames[0]['source_origin_m'])-origin)<1e-12 and frames[-1]['actual_source_terrain_minimum_vertex_clearance_m']<.00100001
    return frames

def main(out):
    assert not out.exists()
    p=BASE/'japanese-maple/adult-vegetative-renewal-v164-expectations'
    for n,h in [('source-proof.json',PROOF),('annual-shoot-grafts-and-seats.json',GRAFT),('annual-shoot-dormant-added-15-source-poses.f32',DORM),('annual-shoot-new-full-mature-offsets.f32',OFF)]:assert disk(p/n)==h
    q=json.loads((p/'annual-shoot-grafts-and-seats.json').read_bytes());shoots=q['shoots'];leaves=q['leaves'];assert len(shoots)==64 and len(leaves)==256
    w=BASE/'japanese-maple/root-and-growth-combined-source-v15-expectations/root-and-persistent-growth-combined-wood-poses.f32';assert disk(w)==W15;wood0=np.fromfile(w,'<f4').reshape(15,53505,3)[-1].astype('f8');d=np.fromfile(p/'annual-shoot-dormant-added-15-source-poses.f32','<f4').reshape(15,-1,3)[-1].astype('f8');delta=np.fromfile(p/'annual-shoot-new-full-mature-offsets.f32','<f4').reshape(-1,3).astype('f8');assert len(d)==64*39==len(delta)
    whole=np.concatenate([wood0,d]);grown=whole.copy();grown[53505:]+=delta
    by={(x['axis'],x['side']):x for x in shoots};assert len(by)==64
    # Actual new shoot-shoot woody source clearance after their respective
    # integrated old parent sockets. No shared source host moved.
    curves=[]
    for S in shoots:
        rings=S['actual_new_6_vertex_cambial_growth_rings'];P=np.asarray([grown[r].mean(0)for r in rings]);R=np.asarray([float(np.max(np.linalg.norm(grown[r]-p,axis=1)))for r,p in zip(rings,P)]);curves.append((P,R))
    minsep=1e100;tests=0
    for i,(P,A)in enumerate(curves):
        for Q,B in curves[:i]:
            if np.linalg.norm(P[-1]-Q[-1])>.15:continue
            for j in range(len(P)-1):
                for k in range(len(Q)-1):
                    s=segdist(P[j],P[j+1],Q[k],Q[k+1])-max(A[j],A[j+1])-max(B[k],B[k+1]);minsep=min(minsep,s);tests+=1
    assert tests>0 and minsep>0.
    byS={};props={}
    for S in shoots:
        key=S['axis'],S['side'];s=S['actual_new_source_vertex_start'];T=np.asarray([t for f in q['exact_original_face_replacements'][str(S['source_old_quad_id'])]for t in tri(f)if any(i>=53505 for i in t)],'i4');row_ids=np.arange(s,s+39);assert set(T.flatten())&set(row_ids)
        byS[key]=T;props[key]=(s,row_ids)
    proto,grade,terrainv,terrainf=prototype_and_grade();arc0={k:-1. for k in by};allleaf={k:[]for k in by}
    for q0 in leaves:allleaf[q0['shoot_axis'],q0['shoot_bud_side']].append(q0)
    dates=[];trajectories=[];minarea=1e100;triangle_checks=0;pose_checks=0;max_gap=0.;min_active_wood=1e100
    for frame in range(721,1086):
        cur=whole.copy();wood_live=0;leaves_on=0;leaf_drop=0;wood_arc=0.
        for k,S in by.items():
            s,row_ids=props[k];g=float(sm((frame-S['actual_living_new_annual_shoot_birth'])/(S['actual_living_new_annual_shoot_full']-S['actual_living_new_annual_shoot_birth'])));cur[row_ids]=d[row_ids-53505]+delta[row_ids-53505]*g
            T=byS[k];P=cur[T];area=.5*np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1);assert np.all(area>1e-15);minarea=min(minarea,float(area.min()));triangle_checks+=len(area)
            C=[cur[S['actual_new_real_parent_welded_socket_ring']].mean(0)]+[cur[r].mean(0)for r in S['actual_new_6_vertex_cambial_growth_rings']];arc=float(np.sum(np.linalg.norm(np.diff(C,axis=0),axis=1)))
            # Float32 exact dormant patch barycentric ring centers can show
            # sub-100nm source encoding noise at zero extension. Real active
            # geometry monotonic, no appreciable contraction/abrupt reset.
            assert arc>=arc0[k]-2e-7;arc0[k]=arc;wood_arc+=arc;wood_live+=int(g>0)
            for l in allleaf[k]:
                if l['leaf_open']<frame<=l['leaf_release']:
                    grow=float(sm((frame-l['leaf_open'])/(l['leaf_full']-l['leaf_open'])));scale=l['actual_real_native_leaf_uniform_scale']*grow
                    seat,origin,M=leaf_pose(l,S,cur,scale,proto);gap=float(np.linalg.norm(origin+M@(proto[0]*scale)-seat));max_gap=max(max_gap,gap);pose_checks+=1;min_active_wood=min(min_active_wood,arc)
                    assert g>0 and arc>.0005 and gap<1e-10
                    if frame==l['leaf_release']:
                        assert grow==1.;z=trajectory(l,origin,M,scale,proto,grade);trajectories.append(dict(shoot_axis=l['shoot_axis'],shoot_bud_side=l['shoot_bud_side'],node=l['opposite_node'],opposite_leaf_side=l['opposite_leaf_side'],actual_static_source_exact_release_attached_origin_m=origin.tolist(),actual_static_source_exact_petiole_seat_m=seat.tolist(),actual_uniform_scale_preserved=scale,source_flight_path=z,actual_future_native_release_under_wind_required=True));leaf_drop+=1
                    else:leaves_on+=1
        if frame in (721,750,770,810,845,880,930,940,950,970,980,1040,1085):dates.append(dict(frame=frame,actual_living_new_annual_wood_shoots=wood_live,actual_attached_source_new_leaves=leaves_on,actual_new_leaf_release_count_this_frame=leaf_drop,actual_total_new_wood_source_arclength_m=wood_arc))
    assert len(trajectories)==256 and len({(x['shoot_axis'],x['shoot_bud_side'],x['node'],x['opposite_leaf_side'])for x in trajectories})==256 and dates[-1]['actual_living_new_annual_wood_shoots']==64 and dates[-1]['actual_attached_source_new_leaves']==0
    assert dates[0]['actual_living_new_annual_wood_shoots']==0 and dates[0]['actual_attached_source_new_leaves']==0
    blob=(json.dumps(trajectories,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode();r=dict(scope='Actual source V16.4 true vegetative annual wood growth over all365 adult source dates, physical old actual leaf prototype attached via exact new ring vertex and explicit terrain-contact planned detached paths. Actual native wind release and optics still required.',source_V16_4_geometry_proof_sha256=PROOF,actual_source_terrain_stored_position_sha256=terrainv,actual_source_terrain_topology_sha256=terrainf,actual_365_real_year_source_frames=True,actual_all_new_woody_surface_triangle_growth_witnesses=triangle_checks,actual_min_new_triangle_area_all_source_frames_m2=minarea,actual_new_annual_wood_monotonic_arclength_level_tolerance_m=2.e-7,actual_true_new_wood_all64_shoots_persist_to_winter=True,actual_source_all_256_leaf_physical_petiole_root_pose_witnesses=pose_checks,actual_max_source_petiole_transform_attachment_error_m=max_gap,actual_min_new_wood_arc_when_leaf_visibly_opens_m=min_active_wood,actual_new_shoot_pair_clearance_tests=tests,actual_min_new_shoot_pair_physical_clearance_m=minsep,actual_all256_distinct_existing_prototype_new_leaf_flight_source_plans=True,actual_all_flight_prototype_vertex_clearances_ge_1mm=True,actual_actual_future_native_wind_measure_at_release_required=True,actual_all_new_leaves_detached_by_winter=True,actual_selected_annual_source_census=dates,actual_native_or_visual_acceptance=False,local_source_fall_plan=dict(name='actual-prototype-grounded-new-leaf-flight-source.json',bytes=len(blob),sha256=H(blob)))
    out.mkdir(mode=0o700)
    with(out/r['local_source_fall_plan']['name']).open('xb')as f:f.write(blob)
    z=out/'source-proof.json'
    with z.open('x')as f:json.dump(r,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
    print(disk(z),z.stat().st_size,json.dumps({k:v for k,v in r.items()if not isinstance(v,list)}),flush=True)
if __name__=='__main__':assert len(sys.argv)==2;main(Path(sys.argv[1]))
