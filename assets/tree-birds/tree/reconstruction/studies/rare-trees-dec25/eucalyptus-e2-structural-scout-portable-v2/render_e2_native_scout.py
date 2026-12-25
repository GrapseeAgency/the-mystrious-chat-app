"""Render exactly ONE selected E2 native structural shot with existing official CPU OIDN.
Documented temporary camera, exact source byte readback; no source save or scene geometry/material change.
"""
import bpy,hashlib,json,sys,os,struct,time,math
from mathutils import Vector,Matrix
from pathlib import Path
sys.dont_write_bytecode=True
P,shot,slot=sys.argv[sys.argv.index('--')+1:];P=Path(P);slot=Path(slot);base=P.parent.parent
sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
plan=json.loads(P.read_text());plan_sha=sha(P);spec=plan['source'];cfg=plan['settings'];rt=plan['official_runtime'];sh=plan['shots'][shot]
assert bpy.app.version_string==rt['version'] and bpy.app.build_hash.decode('ascii')==rt['build_hash'] and sha(bpy.app.binary_path)==rt['binary_sha256']
master=Path(bpy.data.filepath);assert master.stat().st_size==spec['native_bytes'] and sha(master)==spec['native_sha256'] and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
assert master.resolve()==(base/spec['relative_native_path']).resolve()
manifest=base/spec['source_manifest_path'];assert sha(manifest)==spec['source_manifest_sha256']
closure=json.loads(manifest.read_text());assert len(closure['paths'])==10
for a in closure['paths']:
 p=manifest.parent.parent/a['path'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==a['bytes']and sha(p)==a['sha256']
for rel,h in plan['provenance'].items():assert sha(base/rel)==h
srcdir=base/spec['stage_source_relative_dir'];sys.path.insert(0,str(srcdir));sys.path.insert(0,str(base/'structural-realism'))
from architecture import build
from continuity_wood import blueprint,integrated_support
assert sha(P.parent/'verify_e2_portable_geometry.py')==plan['portable_validation']['verifier_sha256']
assert sha(P.parent/'structural_close_framing_portable.py')==plan['portable_validation']['camera_sha256']
sys.path.insert(0,str(P.parent))
from verify_e2_portable_geometry import gate,phase_at_render
from structural_close_framing_portable import e2_configure,nearest_clock,setframe,worldpts,ground_z,vmean,camera_exact,validate_after_render
native_reopen=json.loads((base/'rainbow-eucalyptus/native-reopen-clean-e2/reopen-clean.json').read_text())
metadata=json.loads((base/'rainbow-eucalyptus/clean-derivative-e2/metadata-derivative-receipt.json').read_text())
assert native_reopen['verified']and native_reopen['sha256']==spec['native_sha256'] and native_reopen['exact_bytes']==spec['native_bytes']
assert native_reopen['bark_ribbon_visibility']['actual_replacement_proximal_tubes']==122
assert native_reopen['bark_ribbon_visibility']['static_blueprint']['actual_peeling_mesh_count']==48
assert native_reopen['isolated_native_observations'][-1]['active_distal_sites']==2055
assert metadata['target_sha256']==spec['native_sha256'] and metadata['all_other_decoded_bytes_equal'] and metadata['decoded_compressed_roundtrip_equal']
S=bpy.context.scene;C=bpy.data.objects['Clock · plant age apart from local weather'];original_camera=S.camera
assert original_camera.name==spec['native_source_camera'] and (S.frame_start,S.frame_end,S.render.fps)==(1,696,24)and S.render.engine=='CYCLES'
assert S.render.resolution_x==540 and S.render.resolution_y==1040 and S.view_settings.view_transform==cfg['source_view_transform'] and S.view_settings.look==cfg['source_look']
assert abs(S.view_settings.exposure-cfg['source_exposure_ev'])<1e-6
P0=build('eucalyptus');B=blueprint(P0,'eucalyptus')
geometry_gate=gate(bpy,P0,B,native_reopen,integrated_support)
assert geometry_gate['exact_stored_native_geometry_verified'] and geometry_gate['actual_stored_float32_and_index_sha256']==plan['portable_validation']['expected_stored_aggregate']
assert geometry_gate['authoritative_stock_json_double_sha256']==plan['portable_validation']['authoritative_stock_double_sha256']
assert geometry_gate['official_python_json_double_sha256']==plan['portable_validation']['official_double_sha256']
print('E2 EXACT STORED NATIVE GEOMETRY & PHASE AUTHORITY CONFIRMED',json.dumps(geometry_gate,separators=(',',':')),flush=True)
def lower_bole_root():
    f=nearest_clock(C,'Day',sh['target_day'],239,696);sc,dg=setframe(bpy,f);clock=C.evaluated_get(dg)
    age=float(clock['Years']);day=float(clock['Day']);assert abs(age-27.5)<1e-5 and abs(day-sh['target_day'])<1.0
    rig={int(o['native_axis_id']):o for o in sc.objects if 'native_axis_id'in o};assert len(rig)==1336
    trunk=bpy.data.objects['Wood continuous bole · shared annual rings'];assert trunk['single_closed_trunk']
    ground=bpy.data.objects['Vegetated meadow or rain-forest dirt base']
    roots=[o for o in sc.objects if o.get('replacement_support_id')in range(26,34)];assert len(roots)==8
    rp=[v for o in roots for v in worldpts(o,dg)];basepoint=rig[0].evaluated_get(dg).matrix_world.translation;z=ground_z(ground,basepoint.x,basepoint.y)
    reach=max(math.hypot(p.x-basepoint.x,p.y-basepoint.y)for p in rp)
    ids=[3,4];rimpts=[];targets=[];actual=[];offsets=[]
    for idx in ids:
        b=B['ribbons'][idx]
        o=bpy.data.objects['Actual loose bark ribbon E %03d'%idx];ev=o.evaluated_get(dg);offset=float(o['strip_clock_offset'])
        assert abs(offset-b['phase']*365)<1e-7
        actual.append(not bool(ev.hide_render));offsets.append(offset)
        coords=[rig[i].evaluated_get(dg).matrix_world@Vector(tuple(a-c for a,c in zip(p,P0.xyz(i))))for p,i in zip(b['full'],b['owner'])]
        targets.append(vmean(coords));rimpts+=coords
    assert actual==sh['expected_visible']
    assert [((day+x)%365)>=299 for x in offsets]==actual
    h=max(p.z for p in rimpts)+.24
    lower=[p for p in worldpts(trunk,dg) if z-.08<=p.z<=h]
    assert lower and reach>.45
    # Selected true evaluated root and bole surfaces, actual local grade witnesses;
    # measured source bark seats are framing witnesses only (never drawn when invisible).
    pts=rp+lower+rimpts
    for dx,dy in ((-.95,-.95),(-.95,.95),(.95,-.95),(.95,.95)):
        x=basepoint.x+dx*reach;y=basepoint.y+dy*reach
        pts.append(Vector((x,y,ground_z(ground,x,y))))
    aim=Vector((basepoint.x,basepoint.y,(z+h)*.5))
    az=-1.36;direction=Vector((math.cos(az),math.sin(az),0))
    hint=h-z;eye=aim+direction*(3.4*hint)+Vector((0,0,.66*hint));rot=(aim-eye).to_track_quat('-Z','Y');basis=rot.to_matrix()
    right=basis.col[0];up=basis.col[1];fw=-basis.col[2]
    x=[(p-aim).dot(right)for p in pts];y=[(p-aim).dot(up)for p in pts]
    shift=right*((max(x)+min(x))*.5)+up*((max(y)+min(y))*.5);aim+=shift;eye+=shift
    aspect=sh['width']/sh['height'];span=max((max(x)-min(x))*1.20/aspect,(max(y)-min(y))*1.20)
    grade=ground_z(ground,eye.x,eye.y);low=eye.z-up.z*span*.5
    if low<grade+.04:
        assert fw.z<-.08
        eye-=fw*((grade+.04-low)/(-fw.z)+.02)
    low=eye.z-up.z*span*.5;assert low>grade+.02 and fw.z<0
    mat=Matrix.Translation(eye)@basis.to_4x4();cam,old=camera_exact(bpy,mat,span)
    def xy(p):return [(p-aim).dot(right)/(span*aspect)+.5,.5-(p-aim).dot(up)/span]
    px=[xy(p)[0]for p in pts];py=[xy(p)[1]for p in pts]
    assert min(px)>.02 and max(px)<.98 and min(py)>.02 and max(py)<.98
    root_uv=xy(Vector((basepoint.x,basepoint.y,z)));assert .45<root_uv[1]<.98
    proof=dict(species='Rainbow Eucalyptus E2',shot=shot,source_frame=f,age_years=age,local_day=day,wind=float(clock['Wind']),source_native_sha256=spec['native_sha256'],source_manifest_sha256=spec['source_manifest_sha256'],source_file_never_saved=True,width=sh['width'],height=sh['height'],camera_matrix=[list(v)for v in cam.matrix_world],ortho_scale_m=span,
        actual_selected_ribbons=ids,actual_ribbon_visibility=actual,local_phase_offsets_day=offsets,actual_local_wrap_days=[365-x for x in offsets],selected_source_surface_target_uv=[xy(t)for t in targets],root_uv=root_uv,actual_root_ids=list(range(26,34)),actual_root_vertices=len(rp),actual_lower_bole_vertices=len(lower),actual_root_extent_m=reach,actual_ground_plane_z_m=z,lowest_ray_origin_m=low,selected_geometry_normalized_bounds=[min(px),max(px),min(py),max(py)],source_geometry_materials_lights_untouched=True,source_foliage_not_hidden=True)
    return cam,old,proof
# One frame, selected actual native source clock. No auto-chained follow-up.
t=time.monotonic()
if shot.startswith('bark-root-'):cam,old,proof=lower_bole_root()
else:cam,old,proof=e2_configure(bpy,shot,spec['native_sha256'],manifest,P0,B,geometry_gate)
assert (proof['width'],proof['height'])==(sh['width'],sh['height']) and proof['source_frame']==S.frame_current
geometry_gate=phase_at_render(bpy,proof['source_frame'],geometry_gate)
proof['portable_geometry_gate']=geometry_gate
if 'source_frame'in sh:assert proof['source_frame']==sh['source_frame']
if 'target_day'in sh:assert abs(proof['local_day']-sh['target_day'])<1.0
if 'target_age'in sh:assert abs(proof['age_years']-sh['target_age'])<.25
# Exact previously approved CPU OIDN raster settings. Film-only exposure and temp optics, no source changes.
S.view_settings.exposure=cfg['film_only_exposure_ev'];S.render.resolution_x=sh['width'];S.render.resolution_y=sh['height'];S.render.resolution_percentage=100
S.render.use_stamp=False;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.film_transparent=False
S.cycles.device='CPU';S.cycles.samples=cfg['cycles_samples'];S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.seed=cfg['native_seed'];S.cycles.use_adaptive_sampling=False;S.cycles.use_animated_seed=False
if hasattr(S.cycles,'denoising_use_gpu'):S.cycles.denoising_use_gpu=False
assert S.cycles.use_denoising and S.cycles.denoiser=='OPENIMAGEDENOISE';S.render.threads_mode='FIXED';S.render.threads=2;S.render.use_file_extension=True
assert slot.is_dir()and not (slot/'native-exposures.jsonl').exists()
name=f'{shot}-f{proof["source_frame"]:04d}.png';out=slot/name;assert not out.exists()
with (slot/'native-exposures.jsonl').open('x')as log:
    def write(x):log.write(json.dumps(x,separators=(',',':'))+'\n');log.flush();os.fsync(log.fileno())
    write(dict(kind='header',mode='scout',shot=shot,count=1,plan_sha256=plan_sha,source_clean_sha256=spec['native_sha256'],source_manifest_sha256=spec['source_manifest_sha256'],official_binary_sha256=rt['binary_sha256'],prior_native_reopen_sha256=plan['provenance']['rainbow-eucalyptus/native-reopen-clean-e2/reopen-clean.json'],denoising='OPENIMAGEDENOISE CPU',samples=cfg['cycles_samples'],width=sh['width'],height=sh['height'],source_exposure_ev=cfg['source_exposure_ev'],film_only_exposure_ev=cfg['film_only_exposure_ev'],no_source_scene_or_tree_edit=True,portable_geometry_gate=geometry_gate))
    print('ONE NATIVE E2 SCOUT',shot,proof['source_frame'],proof['age_years'],proof['local_day'],flush=True)
    S.render.filepath=str(out);assert bpy.ops.render.render(write_still=True)=={'FINISHED'}
    bpy.context.view_layer.update();post=validate_after_render(bpy,cam,proof)
    data=out.read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack_from('>II',data,16)==(sh['width'],sh['height'])
    write(dict(kind='exposure',mode='scout',shot=shot,source_frame=proof['source_frame'],native_camera_proof=post,filename=name,raw_png_bytes=len(data),raw_png_sha256=hashlib.sha256(data).hexdigest(),elapsed_seconds=round(time.monotonic()-t,3),real_native_pose=True,synthetic_interpolation=False,added_static_filler=False))
    S.camera=old;dat=cam.data;bpy.data.objects.remove(cam,do_unlink=True);bpy.data.cameras.remove(dat)
    assert sha(master)==spec['native_sha256'];write(dict(kind='footer',complete=True,source_unchanged=True,exposures=1))
