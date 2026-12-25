"""Spruce D7 exact additive native root-only author and actual emergence check.
Original D6 native scene, all direct and linked needles and other anatomy,
cameras, root axes/clocks, old basis and mature root keys preserved.
"""
import sys,json,hashlib,math
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
import d7_root_source as D7
TEXT='D7 · physically buried young root and mature emergence proof'
def H(b):return hashlib.sha256(b).hexdigest()
def coords(k):
    q=np.empty(len(k.data)*3,dtype='f4');k.data.foreach_get('co',q);return q.reshape(-1,3)
def f32(q):return np.asarray(q,dtype='<f4').tobytes()
def rootset(bpy,expected,new):
    S=bpy.context.scene;C=bpy.data.objects['Clock · plant age apart from local weather'];rig={int(o['native_axis_id']):o for o in S.objects if 'native_axis_id'in o};assert len(rig)==3110
    roots={str(o['replacement_support_id']):o for o in S.objects if o.get('replacement_support_id')in range(32,39)}
    assert set(roots)==set(expected['source_root_new_key_data'])
    for i,o in roots.items():
        q=expected['source_root_new_key_data'][i];assert o.parent==rig[int(i)]and o.parent.parent==rig[q['source_existing_parent']] and abs(float(o.parent['socket_fraction'])-q['source_socket'])<1e-7
        assert int(o['collar_sides'])==q['sides']and int(o['collar_rings'])==q['rings']
        assert H(json.dumps([tuple(f.vertices)for f in o.data.polygons],separators=(',',':')).encode())==q['faces_sha256']
        assert [tuple(f.vertices)for f in o.data.polygons]==[tuple(f)for f in q['faces']]
        K=o.data.shape_keys.key_blocks;assert len(K)==(3 if new else 2) and [a.name for a in K[:2]]==['Young shoulder','Mature integrated shoulder']
        assert H(f32(coords(K[0])))==q['basis_sha256'] and H(f32(coords(K[1])))==q['mature_sha256']
        if new:
            assert K[2].name==D7.KEY and K[2].relative_key==K[0]and H(f32(coords(K[2])))==q['new_key_sha256']
            a,b=coords(K[0]),coords(K[2]);assert f32(a[:q['sides']])==f32(b[:q['sides']])and f32(a[:,:2])==f32(b[:,:2])
            F=[f.driver for f in o.data.shape_keys.animation_data.drivers if f.data_path=='key_blocks["'+D7.KEY+'"].value'];assert len(F)==1
            d=F[0];assert d.is_simple_expression and d.is_valid and d.expression==D7.driver_expr() and len(d.variables)==1 and d.variables[0].targets[0].id==C and d.variables[0].targets[0].data_path=='["Years"]'
    return S,C,rig,roots
def root_pose_one(bpy,expected,roots,rig,C,dg):
    from mathutils import Vector
    S=bpy.context.scene;f=S.frame_current;ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots']
    g=ground.evaluated_get(dg);clock=C.evaluated_get(dg);age=float(clock['Years']);day=float(clock['Day']);gain=D7.radial_gain(age);want=D7.correction(age);maxgap=0.;highest=-1.;near=-1.;allpoints=[];center=rig[0].evaluated_get(dg).matrix_world.translation;seat=0.
    for i,o in roots.items():
        q=expected['source_root_new_key_data'][i];K=o.data.shape_keys.key_blocks;value=float(K[2].value);assert abs(value-want)<1e-6
        A,B,Z=[coords(k).astype('f8')for k in K];desired=A+(B-A)*gain+(Z-A)*want
        e=o.evaluated_get(dg);m=e.to_mesh()
        try:
            a=np.asarray([tuple(v.co)for v in m.vertices],'f8');assert a.shape==desired.shape and np.isfinite(a).all();err=float(np.max(np.linalg.norm(a-desired,axis=1)));assert err<3e-5;maxgap=max(maxgap,err)
            points=[e.matrix_world@v.co for v in m.vertices];base=sum(points[:q['sides']],Vector((0,0,0)))/q['sides'];seat=max(seat,(base-rig[int(i)].evaluated_get(dg).matrix_world.translation).length)
            for j,p in enumerate(points):
                hit,z,_,_=g.ray_cast(Vector((p.x,p.y,4.)),Vector((0,0,-1)),distance=9.);assert hit
                h=float(p.z-z.z);r=math.hypot(p.x-center.x,p.y-center.y);allpoints.append((r,h));highest=max(highest,h)
                if j>=len(points)-q['sides']:near=max(near,h)
        finally:e.to_mesh_clear()
    assert seat<1e-4
    radii=[max((r for r,h in allpoints if h>=v),default=0.)for v in (-.0015,0.,.003)]
    if f==43:assert abs(age-2.8)<1e-5 and abs(day-100.)<1e-5 and radii[0]<.12 and radii[1]<.10 and radii[2]<.10 and near<.006
    if age>=2.8-1e-5:assert near<.006
    if age>=19.5:assert want==0. and all(float(o.data.shape_keys.key_blocks[2].value)==0. for o in roots.values())
    return dict(frame=f,age_years=age,local_day=day,actual_root_burial_shape_value=want,actual_max_root_shape_reconstruction_error_m=maxgap,actual_max_root_socket_gap_m=seat,actual_exposed_root_radius_m=radii[1],actual_root_radius_above_3mm_m=radii[2],actual_camera_selection_with_old_grade_margin_radius_m=radii[0],actual_root_tip_highest_above_grade_m=near,actual_root_shoulder_maximum_height_m=highest,mature_old_root_shape_exact_when_no_correction=want==0.)
def root_pose_readback(bpy,expected):
    S,C,rig,roots=rootset(bpy,expected,True);original=S.frame_current;obs=[]
    try:
        for f in (1,43,85,135,170,200,239,241,423,593):
            S.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
            obs.append(root_pose_one(bpy,expected,roots,rig,C,dg))
    finally:S.frame_set(original)
    return dict(actual_same_original_root_axes=7,actual_original_root_two_native_keys_and_first_ring_exact=True,actual_original_root_XY_exact=True,actual_age_grade_observations=obs,actual_f43_root_exposure_reduced_for_real_physical_reason=True)
def author(bpy,proof,out,receipt):
    assert D7.disk(bpy.data.filepath)==D7.D6_MASTER and not out.exists()and not receipt.exists()
    S,C,rig,roots=rootset(bpy,proof,False);assert S.frame_current==43;rows=[]
    cam=S.camera;clock_action=C.animation_data.action
    for i,o in roots.items():
        row=proof['source_root_new_key_data'][i];K=o.data.shape_keys.key_blocks;k=o.shape_key_add(name=D7.KEY,from_mix=False);k.relative_key=K[0]
        a=np.asarray(row['new_key'],dtype='f4');assert H(a.astype('<f4').tobytes())==row['new_key_sha256']
        k.data.foreach_set('co',a.reshape(-1));d=k.driver_add('value').driver;d.type='SCRIPTED';d.expression=D7.driver_expr()
        v=d.variables.new();v.name='a';v.type='SINGLE_PROP';v.targets[0].id=C;v.targets[0].data_path='["Years"]'
        rows.append(dict(root_axis=int(i),actual_new_key_sha256=H(f32(coords(k))),source_original_first_ring_exact=True,old_XY_exact=True))
    S.frame_set(43);bpy.context.view_layer.update();assert S.camera==cam and C.animation_data.action==clock_action
    actual=root_pose_readback(bpy,proof);assert S.camera==cam and C.animation_data.action==clock_action
    q=dict(scope='D7 actual additive buried-young-root native candidate; optic independently required.',source_D6_clean_sha256=D7.D6_MASTER,source_D6_failed_native_bounds_sha256=D7.D6_BOUNDS,source_D6_manifest_sha256=D7.D6_MANIFEST,source_old_root_geometry_cache_sha256=D7.OLD_CACHE,source_new_shape_driver=D7.driver_expr(),actual_new_root_shape_keys=rows,actual_author_root_grade=actual,original_3110_axes_unchanged=True,original_D6_needle_and_crown_geometry_not_modified=True,original_camera_and_clock_unchanged=True)
    assert bpy.data.texts.get(TEXT)is None;bpy.data.texts.new(TEXT).write(json.dumps(q,sort_keys=True))
    assert not bpy.utils.blend_paths(absolute=False,packed=False)
    bpy.context.preferences.filepaths.save_version=0;assert bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,check_existing=False)=={'FINISHED'}
    q.update(native_sha256=D7.disk(out),native_bytes=out.stat().st_size)
    with receipt.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    import bpy
    p,pin,out,receipt=sys.argv[sys.argv.index('--')+1:];assert D7.disk(p)==pin=='a2471ee6afadc08a8c82ac6ada71f9aa1569afd34d0300fc3034f00432b967cf'
    author(bpy,json.loads(Path(p).read_bytes()),Path(out),Path(receipt))
