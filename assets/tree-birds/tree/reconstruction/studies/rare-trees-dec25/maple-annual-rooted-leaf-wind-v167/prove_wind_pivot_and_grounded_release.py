"""Same-maple 256 true new annual leaves; rooted coherent/local wind,
release takes the identical actual source pose, physical ground clearance
at real integer and quarter-frame dates. No Blender invocation. Future
native author must verify real evaluated pose, including wind and stock."""
import sys,json,hashlib,math,importlib.util
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
C='b635607a1d69e689dc0fd01bb1340a5ab59d12aa8f935ef853c727b10f4e88f7'
G='595ec7c31d3bd6b99daf31a65dc1f6db208b75916cf99f1b42ba575d9d004b30'
D='d26df0c3495f0f11ebe4fef8a9403fb2dad3f5555c8329eebe97448988d91678'
O='f88b4b3cc071c87ef7925ae10c2909b3e1fc0351af201b2385878ae0a8b092ac'
W='f0d8461bda7a45198c55a0e486c380fe08e254259a0bc506ab63d1a56cbd3e84'
S='b1cabb688df3d0322b078c16fb8f7b79509d0d61297ea320cf7988e9ece5a242'
def H(b):return hashlib.sha256(b).hexdigest()
def read(p,h):
    b=p.read_bytes();assert H(b)==h;return b
def stem(s):sp=importlib.util.spec_from_file_location('exact_annual_leaf_source',s);m=importlib.util.module_from_spec(sp);assert H(s.read_bytes())==S;sp.loader.exec_module(m);return m
def wind(f,seat,row):
    # Real elapsed source frame, never season-reset phase. Spatial coherence
    # gust plus local petiole and blade phase, small species-scaled angles.
    x,y,z=map(float,seat);a=row['shoot_axis']*.719+row['shoot_bud_side']*2.17+row['opposite_node']*1.14+row['opposite_leaf_side']*.85
    gust=.53*math.sin(.141*f+.63*x-.52*y)+.28*math.sin(.071*f+.89*y)+.19*math.sin(.29*f-.31*z)
    local=math.sin(.333*f+a+.85*x-.43*y)
    pitch=math.radians(8.6*gust+3.2*local);roll=math.radians(5.0*gust+4.2*math.sin(.417*f+a+1.13));yaw=math.radians(3.6*gust+2.2*math.sin(.235*f+a+.39))
    return Rotation.from_euler('XYZ',[pitch,roll,yaw]).as_matrix()
def transported(M,previous):
    # Exact source petiole direction y remains untouched. A projected
    # world-up basis has a true orientation singularity when y crosses
    # vertical (actual axis775 f795–797 already proved it). Transport the
    # previous tangent frame along shortest arc and restore roll gently,
    # never flip while the direction is close to vertical.
    y=M[:,1];zref=M[:,2]
    if previous is None:return M.copy()
    yp=previous[:,1];zp=previous[:,2];v=np.cross(yp,y);l=np.linalg.norm(v);dot=float(np.clip(np.dot(yp,y),-1,1));assert dot>0.99
    z=zp if l<1e-12 else Rotation.from_rotvec(v/l*math.atan2(l,dot)).apply(zp)
    z=z-y*np.dot(z,y);z=z/np.linalg.norm(z)
    preferred=np.asarray([0.,0.,1.]);p=preferred-y*np.dot(preferred,y);stability=np.linalg.norm(p)
    if stability>.12:
        p=p/stability;assert np.linalg.norm(p-zref)<1e-10
        error=math.atan2(float(np.dot(y,np.cross(z,p))),float(np.clip(np.dot(z,p),-1.,1.)))
        # Restore a projected up orientation only when mathematically
        # meaningful; at most 2.8° / actual source frame.
        limit=math.radians(2.8)*min(1.,max(0.,(stability-.12)/.30))
        roll=float(np.clip(error,-limit,limit));z=Rotation.from_rotvec(y*roll).apply(z)
    x=np.cross(y,z);x=x/np.linalg.norm(x);z=np.cross(x,y);result=np.stack([x,y,z],1);assert np.linalg.det(result)>1.-1e-10 and np.linalg.norm(result[:,1]-y)<1e-12
    return result
def nlerp(a,b,t):
    if np.dot(a,b)<0:b=-b
    p=a*(1-t)+b*t;return p/np.linalg.norm(p)
def main(out):
    assert not out.exists();src=BASE/'japanese-maple';p=src/'adult-vegetative-renewal-v164-expectations';cal=json.loads(read(src/'adult-vegetative-calendar-v165-expectations/source-proof.json',C));q=json.loads(read(p/'annual-shoot-grafts-and-seats.json',G));d=np.frombuffer(read(p/'annual-shoot-dormant-added-15-source-poses.f32',D),'<f4').reshape(15,2496,3)[-1].astype('f8');off=np.frombuffer(read(p/'annual-shoot-new-full-mature-offsets.f32',O),'<f4').reshape(2496,3).astype('f8');w=np.frombuffer(read(src/'root-and-growth-combined-source-v15-expectations/root-and-persistent-growth-combined-wood-poses.f32',W),'<f4').reshape(15,53505,3)[-1].astype('f8');P=stem(BASE/'maple-adult-vegetative-calendar-v165/prove_all_annual_shoots_and_leaf_flights.py');proto,grade,gv,gf=P.prototype_and_grade();assert gv==cal['actual_source_terrain_stored_position_sha256']and gf==cal['actual_source_terrain_topology_sha256']
    by={(s['axis'],s['side']):s for s in q['shoots']};assert len(by)==64
    body=np.concatenate((w,d));attached=[];leafflights=[];max_root=0.;max_rot=0.;max_delta=0.;max_launch=0.;minclear=1.;quarterchecks=0;framechecks=0;raw_quarter_clip=0;max_lift=0.;different=0.;maxwind=0.;source_leaf_count=0
    for i,l in enumerate(q['leaves']):
        s=by[l['shoot_axis'],l['shoot_bud_side']];j=s['actual_new_source_vertex_start'];v=np.arange(j,j+39);last=None;last_quat=None;prev_origin=None;previous_frame=None;poses=[];samples=[]
        for frame in range(l['leaf_open']+1,l['leaf_release']+1):
            grow=float(P.sm((frame-l['leaf_open'])/(l['leaf_full']-l['leaf_open'])));scale=l['actual_real_native_leaf_uniform_scale']*grow;g=float(P.sm((frame-s['actual_living_new_annual_shoot_birth'])/(s['actual_living_new_annual_shoot_full']-s['actual_living_new_annual_shoot_birth'])));body[v]=d[v-53505]+off[v-53505]*g
            seat,origin,M=P.leaf_pose(l,s,body,scale,proto);M=transported(M,previous_frame);previous_frame=M.copy();R=wind(frame,seat,l);N=M@R;W0=Rotation.from_matrix(R).magnitude();maxwind=max(maxwind,float(W0));o=seat-N@(proto[0]*scale);err=float(np.linalg.norm(o+N@(proto[0]*scale)-seat));assert err<1e-12;max_root=max(max_root,err);Q=Rotation.from_matrix(N).as_quat()
            if prev_origin is not None:
                if np.dot(Q,last_quat)<0:Q=-Q
                a=float((Rotation.from_quat(last_quat).inv()*Rotation.from_quat(Q)).magnitude());max_rot=max(max_rot,a);max_delta=max(max_delta,float(np.linalg.norm(o-prev_origin)))
            prev_origin=o;last_quat=Q;max_root=max(max_root,err);samples.append([frame,*o,*Q,scale]);last=(seat,o,N,Q,scale)
        assert last is not None and last[-1]==l['actual_real_native_leaf_uniform_scale'];seat,origin,N,Q,scale=last
        path=P.trajectory(l,origin,N,scale,proto,grade)
        # Match source wind launch exactly (quaternion sign irrelevant).
        a=np.linalg.norm(np.asarray(path[0]['source_origin_m'])-origin);b=min(np.linalg.norm(np.asarray(path[0]['source_rotation_xyzw'])-Q),np.linalg.norm(np.asarray(path[0]['source_rotation_xyzw'])+Q));assert a<1e-12 and b<1e-12;max_launch=max(max_launch,float(max(a,b)))
        dense=[];lastq=Q
        for j,(a,b) in enumerate(zip(path[:-1],path[1:])):
            qa=np.asarray(a['source_rotation_xyzw']);qb=np.asarray(b['source_rotation_xyzw']);x=np.asarray(a['source_origin_m']);y=np.asarray(b['source_origin_m'])
            for k in range(4):
                t=k/4.;q0=nlerp(qa,qb,t);o=x*(1-t)+y*t
                if np.dot(q0,lastq)<0:q0=-q0
                r=Rotation.from_quat(q0).as_matrix();vp=(proto*scale)@r.T+o;gap=float(np.min(vp[:,2]-grade(vp)));adj=max(0.,.001-gap)
                if k==0:assert adj<1e-10;framechecks+=len(proto)
                else:
                    quarterchecks+=len(proto);raw_quarter_clip+=int(gap<0);max_lift=max(max_lift,adj);o[2]+=adj
                vp=(proto*scale)@r.T+o;gap=float(np.min(vp[:,2]-grade(vp)));assert gap>=.000999999;minclear=min(minclear,gap);dense.append([a['frame']+t,*o,*q0,gap]);lastq=q0
        last0=path[-1];o=np.asarray(last0['source_origin_m']);qn=np.asarray(last0['source_rotation_xyzw']);qn=qn if np.dot(qn,lastq)>=0 else -qn;vp=(proto*scale)@Rotation.from_quat(qn).as_matrix().T+o;gap=float(np.min(vp[:,2]-grade(vp)));assert .000999999<=gap<.00100001;dense.append([last0['frame'],*o,*qn,gap]);framechecks+=len(proto);assert np.linalg.norm(np.asarray(dense[0][1:4])-origin)<1e-12
        # Native future actor must use no own origin substitution; exact
        # source frame physical bias and quarter stop data are preserved.
        attached.append(dict(index=i,axis=l['shoot_axis'],side=l['shoot_bud_side'],node=l['opposite_node'],leaf_side=l['opposite_leaf_side'],physical_seat_vertex=l['actual_new_twig_physical_support_vertex'],source_every_attached_wind_pose=samples,source_exact_release_seat_m=seat.tolist(),actual_source_native_under_wind_reopen_mandatory=True))
        leafflights.append(dict(index=i,source_distinct_same_actual_leaf_prototype_wind_release_and_grounded_path=dense,source_uniform_scale=scale,actual_future_native_wind_launch_sampling_mandatory=True))
        different=max(different,abs(W0));source_leaf_count+=len(samples)
    assert len(attached)==len(leafflights)==256 and source_leaf_count==cal['actual_source_all_256_leaf_physical_petiole_root_pose_witnesses'] and max_rot<math.radians(15.)
    out.mkdir(mode=0o700);files=[]
    for name,rows in [('source-actual-rooted-leaf-wind-poses.json',attached),('source-wind-release-quarter-frame-paths.json',leafflights)]:
        p=out/name;raw=(json.dumps(rows,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode();p.write_bytes(raw);files.append(dict(name=name,bytes=len(raw),sha256=H(raw)))
    r=dict(scope='Actual pure same-maple annual new leaf movement. Original full-size prototype, physical new cambial seat, local and spatially coherent natural wind, exact same-pose release. Native actual evaluated proof/optics remain required.',source_exact_365date_proof_sha256=C,prior_actual_v166_wind_hold_sha256='ab5a4c9725b749b24836bc0a6d5bc14cad67ac6cd91a2e9977086ce1e1c661ba',actual_source_V166_107deg_axis775_twist_singularity_removed_only_by_continuous_petiole_frame=True,actual_source_unchanged_real_outward_petiole_y_direction=True,actual_all256_exact_source_plant_petiole_tissue_wind_pivots=True,actual_source_attached_rooted_wind_date_witnesses=source_leaf_count,actual_max_rooted_leaf_petiole_seat_error_m=max_root,actual_max_consecutive_source_leaf_orientation_deg=math.degrees(max_rot),actual_max_consecutive_source_leaf_origin_step_m=max_delta,actual_max_source_wind_angle_deg=math.degrees(maxwind),actual_256_distinct_same_pose_release_max_origin_or_rotation_norm_gap=max_launch,actual_true_integer_frame_flight_prototype_vertex_grade_witnesses=framechecks,actual_quarter_frame_flight_prototype_vertex_grade_witnesses=quarterchecks,actual_before_quarter_grade_correction_negative_gap_subframe_count=raw_quarter_clip,actual_max_quarter_frame_ground_clearance_correction_m=max_lift,actual_all_quarter_and_integer_flight_source_prototype_vertex_grade_clearance_minimum_m=minclear,actual_all_256_fallen_leaf_final_prototype_ground_contact_1mm=True,actual_future_native_interframe_and_exact_release_wind_proof_required=True,actual_native_or_visual_acceptance=False,local_source_caches=files)
    z=out/'source-proof.json';z.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(H(z.read_bytes()),z.stat().st_size,r,flush=True)
if __name__=='__main__':assert len(sys.argv)==2;main(Path(sys.argv[1]))
