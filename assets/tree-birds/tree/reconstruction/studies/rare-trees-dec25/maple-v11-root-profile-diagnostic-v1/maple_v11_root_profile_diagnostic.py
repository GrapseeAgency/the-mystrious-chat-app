"""Forensic exact V11 f366 root-profile optical failure. No render/save/mutation.

Compare the exact original stock z4m/12m ray with the actual failing
optical selection helper z50m/100m ray, on the same actual evaluated
native points. Also compare direct optical frame versus prior complete
chronological prefix, maintaining every source and actual physical ray.
"""
import bpy,sys,json,hashlib,math,struct,importlib.util
from pathlib import Path
from mathutils import Vector
sys.dont_write_bytecode=True
P,OUT=map(Path,sys.argv[sys.argv.index('--')+1:]);base=P.parent.parent
PLAN='aeaefdaae1778052401e187e23d636ae7c793bbc74df951f901f119736a43774'
FAILED='28dfa9a6222905c823279514cb4be88bf197d002881d3568a77916bcdf0664ea'
MASTER='e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54'
AUTHOR='2b30c23e417a2071992e873be0720af569b0f9190e6bed851aaefa9717092c8c'
STOCK='b8cbaca95a32075f175aeda15a3da69cf49b31cd80e9d9ed91801a64f84c6f20'
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(name,path):
    su=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(su);su.loader.exec_module(m);return m
assert sha(P)==PLAN;plan=json.loads(P.read_bytes());spec=plan['source'];rt=plan['official_runtime'];master=Path(bpy.data.filepath)
assert master.resolve()==(base/spec['native_path']).resolve() and sha(master)==MASTER and master.stat().st_size==37043638
assert bpy.app.version_string==rt['version'] and bpy.app.build_hash.decode()==rt['build_hash'] and sha(bpy.app.binary_path)==rt['binary_sha256']
assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
for rel,h in plan['provenance'].items():assert sha(base/rel)==h
for rel,h in plan['code'].items():assert sha(P.parent/rel)==h
old=base/'japanese-maple/native-structural-scout-v11/root-adult-matched-v11/native.log'
assert sha(old)==FAILED and not any(old.parent.glob('*.png')) and not(old.parent/'safe-archive').exists()and not OUT.exists()
F=load('framing',base/'eucalyptus-e2-structural-scout-portable-v2/structural_close_framing_portable.py')
V=load('maple_v11_author',base/'japanese-maple-structural-v11/maple_v11_author.py')
G=load('maple_v11_optical_gate',P.parent/'maple_v11_optical_gate.py')
prior=json.loads((base/spec['independent_reopen']).read_bytes());assert sha(base/spec['independent_reopen'])==STOCK and sha(base/spec['author_receipt'])==AUTHOR
S=bpy.context.scene;initial=S.frame_current;initialcam=S.camera;assert initial==484
s,q,o,g,z,actual,exact=G.gate(bpy,V,base,prior);t=s['t'];assert t.matrix_world.is_identity and o.matrix_world.is_identity
A=s['api'];r=s['P3']['root'];want=next(x for x in prior['actual_native_root_growth_and_season_readback']if x['frame']==366)
ref=s['cam'];oldray=base/'japanese-maple/native-v91-f366-ray-diagnostic/ray-proof.json';assert sha(oldray)==V.RAY
def measure(type):
    dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh()
    try:
        assert S.frame_current==366 and len(m.vertices)==53505 and len(m.polygons)==49971 and t.matrix_world.is_identity
        allp=[ev.matrix_world@v.co for v in m.vertices];h=hashlib.sha256()
        for p in allp:h.update(struct.pack('<3f',*p))
        rows=[];near=[];far=[]
        for j,loop in enumerate(r['loops']):
            a=[];b=[]
            for i in loop:
                p=allp[i];ok,hit,_,_=t.ray_cast(Vector((p.x,p.y,4.)),Vector((0,0,-1)),distance=12.);assert ok
                n=float(p.z-hit.z);f=float(p.z-F.ground_z(t,p.x,p.y));a.append(n);b.append(f)
                rows.append(dict(ring=j,index=i,world_m=list(p),actual_stock_short_height_m=n,actual_optical_far_height_m=f,actual_difference_m=f-n))
            near.append(a);far.append(b)
        def summarize(x):
            p=[max(y)for y in x];flat=[z for y in x for z in y]
            return dict(tip_m=p[-1],shoulder_m=max(p),above20mm=sum(v>.02 for v in flat),crest_profile_m=p)
        def compare(a):
            p=want['actual_root_ring_crest_profile_m'];b=a['crest_profile_m'];assert len(p)==len(b)
            ds=dict(tip_abs_m=abs(a['tip_m']-want['actual_root_tip_highest_above_grade_m']),shoulder_abs_m=abs(a['shoulder_m']-want['actual_root_highest_shoulder_m']),above20mm_delta=a['above20mm']-want['actual_root_visible_above_20mm_count'],max_ring_crest_abs_m=max(abs(x-y)for x,y in zip(p,b)))
            return dict(**ds,strict_original_2um_gate=ds['tip_abs_m']<2e-6 and ds['shoulder_abs_m']<2e-6 and not ds['above20mm_delta']and ds['max_ring_crest_abs_m']<2e-6)
        a=summarize(near);b=summarize(far);nr=compare(a);fr=compare(b)
        # Separately retain actual nine prior and three local fork surface
        # ray geometry. Do not relax original optic physical tolerances.
        rays=s['V10'].actual_ray(bpy,ev,m,dict(s,P2=s['P3']),json.loads(oldray.read_bytes()));p=prior['actual_native_same_nine_ray_first_surfaces_exact'];assert len(rays)==len(p)==9
        for x,y in zip(rays,p):
            assert x['label']==y['label']and x['pixel']==y['pixel']and len(x['new_actual_native_hits'])==len(y['new_actual_native_hits'])
            for u,v in zip(x['new_actual_native_hits'],y['new_actual_native_hits']):assert u['face_index']==v['face_index']and u['source_indices']==v['source_indices']and abs(u['depth_m']-v['depth_m'])<3e-4 and abs(u['normal_dot_camera']-v['normal_dot_camera'])<3e-4
        ex=V.extra_ray(bpy,ev,m,s,ref);assert len(ex)==3
        for x,y in zip(ex,prior['actual_native_new_local_fork_and_real_foreground_rays']):G.ray_equal(x,y,3e-4)
        return dict(mode=type,actual_53505_world_point_float32_sha256=h.hexdigest(),actual_original_stock_short_ray=a,actual_failed_optical_far_ray=b,actual_short_method_vs_stock=nr,actual_far_method_vs_stock=fr,actual_all_points_ray_origin_difference_max_m=max(abs(x['actual_difference_m'])for x in rows),actual_points_differing_more_than_2um=sum(abs(x['actual_difference_m'])>2e-6 for x in rows),actual_worst_10_points=sorted(rows,key=lambda x:abs(x['actual_difference_m']),reverse=True)[:10],actual_prior_12_ray_sources_and_geometry_exact=True)
    finally:ev.to_mesh_clear()
F.setframe(bpy,366);direct=measure('direct optical frame and view-layer update')
S.frame_set(initial);bpy.context.view_layer.update()
for frame in (40,88,112,280,366):S.frame_set(frame);bpy.context.evaluated_depsgraph_get()
chron=measure('original stock chronological prefix')
S.frame_set(initial);S.camera=initialcam;bpy.context.view_layer.update()
assert S.frame_current==initial and A['camera_digest'](S)==z['actual_exact_original_camera_sha256']and G.V11Fields(V,bpy,s,q,o,g)==exact and sha(master)==MASTER
out=dict(scope='Actual native diagnostic only; no render, save or artistic acceptance.',source_native_sha256=MASTER,original_optical_plan_sha256=PLAN,original_failed_optical_log_sha256=FAILED,prior_actual_stock_sha256=STOCK,actual_ground_transform_identity=True,previous_strict_comparison_target=want,direct_optic_frame=direct,original_chronological_prefix=chron,actual_direct_and_chronological_53505_world_points_equal=direct['actual_53505_world_point_float32_sha256']==chron['actual_53505_world_point_float32_sha256'],actual_source_and_camera_unchanged=True)
with OUT.open('x')as f:json.dump(out,f,sort_keys=True,indent=2);f.write('\n')
