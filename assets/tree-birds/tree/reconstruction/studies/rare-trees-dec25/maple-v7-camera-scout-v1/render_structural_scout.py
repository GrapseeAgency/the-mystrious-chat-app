"""One actual Maple V7 or E3 native scout. No source save or new model; root-assigned guard only."""
import bpy,sys,json,hashlib,math,os,struct,time,importlib.util
from pathlib import Path
from mathutils import Matrix,Vector
sys.dont_write_bytecode=True
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
P,shot,slot=sys.argv[sys.argv.index('--')+1:];P=Path(P);slot=Path(slot);base=P.parent.parent
plan=json.loads(P.read_text());spec=plan['source'];settings=plan['settings'];target=plan['shots'][shot];kind=plan['kind'];rt=plan['official_runtime']
assert kind=="maple" and shot=="root-adult-camera-fixed"
master=Path(bpy.data.filepath);assert master.resolve()==(base/spec['native_path']).resolve() and master.stat().st_size==spec['native_bytes'] and sha(master)==spec['native_sha256']
assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False) and bpy.app.version_string==rt['version'] and bpy.app.build_hash.decode('ascii')==rt['build_hash'] and sha(bpy.app.binary_path)==rt['binary_sha256']
for p,h in plan['provenance'].items():assert sha(base/p)==h
for p,h in plan['code'].items():assert sha(P.parent/p)==h
def load(name,path):
    su=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(su);su.loader.exec_module(m);return m
F=load('framing',base/'eucalyptus-e2-structural-scout-portable-v2/structural_close_framing_portable.py')
S=bpy.context.scene;loaded_source_frame=S.frame_current;loaded_source_camera=S.camera
assert S.render.engine=='CYCLES' and [S.frame_start,S.frame_end,S.render.fps]==settings['source_timeline'] and [S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage]==settings['source_raster'] and S.view_settings.view_transform==settings['source_view_transform'] and S.view_settings.look==settings['source_look'] and abs(S.view_settings.exposure-settings['source_exposure_ev'])<1e-6
prior=json.loads((base/spec['independent_reopen']).read_text())
def snapshot(cam):
    e=cam.evaluated_get(bpy.context.evaluated_depsgraph_get());d=e.data
    return dict(name=cam.name,matrix=[list(r)for r in e.matrix_world],type=d.type,ortho_scale=float(d.ortho_scale),lens=float(d.lens),sensor_fit=d.sensor_fit,shift_x=float(d.shift_x),shift_y=float(d.shift_y),clip_start=float(d.clip_start),clip_end=float(d.clip_end))
def root_adult_geometry(w,root,L,terrain,frame):
    sc,dg=F.setframe(bpy,frame);v=F.worldpts(w,dg);r=F.worldpts(root,dg);assert len(v)==51512 and len(r)>0
    i,n,s=L[0];basepoint=F.vmean(v[i:i+s]);radius=max((p-basepoint).length for p in v[i:i+s])
    extent=max(math.hypot(p.x-basepoint.x,p.y-basepoint.y)for p in r);z=F.ground_z(terrain,basepoint.x,basepoint.y)
    assert extent>.0005 and radius>0
    gap=-1.;seat_gap=0.
    for j in range(int(root['actual_seed_root_directions'])):
        i=j*16*16;end=i+15*16;q=F.vmean(r[i:i+16]);seat_gap=max(seat_gap,math.hypot(q.x-basepoint.x,q.y-basepoint.y)-radius)
        for p in r[end:end+16]:gap=max(gap,p.z-F.ground_z(terrain,p.x,p.y))
    assert gap<.004 and seat_gap<.004,(frame,gap,seat_gap)
    lower=[p for p in v if math.hypot(p.x-basepoint.x,p.y-basepoint.y)<max(.075,extent*1.45) and z-.045<=p.z<=z+max(.10,extent*1.1)]
    pts=r+lower
    for x,y in ((-.94,-.94),(-.94,.94),(.94,-.94),(.94,.94)):
        a=basepoint.x+x*extent;b=basepoint.y+y*extent;pts.append(Vector((a,b,F.ground_z(terrain,a,b))))
    assert len(lower)>1
    return pts,Vector((basepoint.x,basepoint.y,z+extent*.26)),dict(actual_root_extent_m=extent,actual_root_base_radius_m=radius,actual_root_endpoint_highest_above_grade_m=gap,actual_root_socket_outside_bole_m=seat_gap,actual_root_vertices=len(r),actual_lower_wood_vertices=len(lower))
def axis_points(v,L,i):
    a,n,s=L[i];q=v[a:a+n*s];return q,[F.vmean(q[j*s:(j+1)*s])for j in range(n)],s
def branch_at(w,L,date):
    sc,dg=F.setframe(bpy,date);v=F.worldpts(w,dg);assert len(v)==51512
    arm,A,sa=axis_points(v,L,16);host,H,sh=axis_points(v,L,15);seat=A[0]
    options=[]
    for i in range(len(H)-1):
        d=H[i+1]-H[i];t=max(0.,min(1.,float((seat-H[i]).dot(d)/max(1e-15,d.length_squared))))
        c=H[i]+t*d
        r0=sum((p-H[i]).length for p in host[i*sh:(i+1)*sh])/sh
        r1=sum((p-H[i+1]).length for p in host[(i+1)*sh:(i+2)*sh])/sh
        options.append(((seat-c).length,i,t,c,r0*(1-t)+r1*t))
    dist,j,u,c,r=min(options,key=lambda z:z[0])
    # Actual native supporting rings, not a fictional rest branch on a blank frame.
    sample=host[max(0,j-2)*sh:min(len(H),j+4)*sh]+arm
    L0=sum((y-x).length for x,y in zip(A,A[1:]));rad=sum((p-seat).length for p in arm[:sa])/sa
    obs=dict(frame=date,actual_parent_id=15,actual_branch_id=16,actual_branch_centerline_length_m=L0,actual_branch_base_radius_m=rad,actual_parent_radius_m=r,actual_branch_seat_xyz=list(seat),closest_parent_centerline_xyz=list(c),actual_seat_radial_distance_m=dist,actual_seat_outside_parent_skin_m=max(0.,dist-r),actual_branch_parent_segment=j)
    assert all(math.isfinite(x)for x in (L0,rad,r,dist)) and sample
    return sample,obs
if kind=='maple':
    assert prior['independent_reopen'] and prior['native_sha256']==spec['native_sha256'] and prior['native_bytes']==spec['native_bytes']
    assert S.frame_current==484
    A=load('maple_v7',base/'japanese-maple-structural-v7/author_structural_maple.py');d=A.donor(base/'japanese-maple/maple-native-author-input.json');w,leaf,L=A.authority(bpy,d)
    embedded=json.loads(bpy.data.texts['MAPLE · Structural V7 proof'].as_string());root=A.unique(bpy.data.objects,'Revised planted radial roots');old=bpy.data.objects[embedded['old_flare_hidden']]
    assert embedded['parent_sha256']==A.MASTER_SHA and embedded['donor_sha256']==A.DONOR_SHA
    assert old.hide_render and old.hide_viewport and root['native_parent_root_id']==A.ROOT
    assert root.data.shape_keys.animation_data.action==w.data.shape_keys.animation_data.action and root.modifiers[0].node_group==w.modifiers[0].node_group
    for k,v in embedded.items():assert prior[k]==v,(k,prior[k],v)
    assert A.keydigest(leaf)==embedded['leaves_sha256'] and A.keydigest(w)==embedded['revised_wood_sha256'] and A.keydigest(root)==embedded['new_root_sha256'] and A.camera_digest(S)==embedded['cameras_sha256']
    whole,tail=A.native_pose_hashes(w);assert whole==embedded['revised_native_pose_coordinates_sha256'] and tail==embedded['untouched_v4_pose_sha256']==A.V4_APPEND_POSE_SHA
    assert embedded['stable_axes']==1040 and embedded['untouched_v4_fan_axes']==60 and len(leaf.data.vertices)==3306 and len(leaf.data.shape_keys.key_blocks)==27
    # The exact actual stock V7 independent proof (clean and original) is authority;
    # no new camera or source tree before all ancestry/geometry/clock checks succeed.
    auth=dict(original_parent_sha256=A.MASTER_SHA,donor_sha256=A.DONOR_SHA,actual_ancestry_sha256=embedded['complete_ancestry_sha256'],actual_layout_sha256=embedded['actual_ring_layout_sha256'],actual_wood_sha256=embedded['revised_wood_sha256'],actual_root_sha256=embedded['new_root_sha256'],actual_leaf_sha256=embedded['leaves_sha256'],untouched_60_appended_pose_sha256=tail,actual_axes=1040,actual_leaf_mounts=3306)
    ground=A.unique(bpy.data.objects,'Rolling shaded loam');frame=target['frame'];temporary=True
    if shot.startswith('root-'):
        pts,aim,measure=root_adult_geometry(w,root,L,ground,frame);extent=measure['actual_root_extent_m'];angles=A.directions(d)
        cam,old,fit=F.fit_square(bpy,pts,aim,angles[0][0]+.92,max(.24,extent*2.65),ground,extent*2.65);proof=dict(measure,**fit)
    elif shot.startswith('branch-'):
        row=d['stems'][16];assert row['id']=='art9b-d659e482b5c38d982e40' and row['pa']==15
        phases=[78,83,90] if shot!='branch-summer' else [484];pts=[];obs=[]
        for date in phases:
            q,o=branch_at(w,L,date);pts+=q;obs.append(o)
        # One identical camera envelope from three *evaluated native* dates for the birth series.
        F.setframe(bpy,frame)
        p0=Vector(obs[-1]['actual_branch_seat_xyz']);r=obs[-1]['actual_parent_radius_m'];u=Vector((row['ring'][-1][0]-row['ring'][0][0],-(row['ring'][-1][2]-row['ring'][0][2]),row['ring'][-1][1]-row['ring'][0][1]));u.z=0
        assert u.length>.00001;u.normalize()
        span=max(.065 if shot!='branch-summer'else .16,8*r);aim=p0+u*span*.16
        for q in (p0+u*span*.44,p0-u*span*.10,p0+Vector((0,0,span*.24)),p0-Vector((0,0,span*.23))):pts.append(q)
        # Ground-aware close camera: high enough near the juvenile stem, not under loam.
        cam,old,fit=F.fit_square(bpy,pts,aim,math.atan2(u.y,u.x)+1.04,span,ground if aim.z<.60 else None,span_hint=span)
        proof=dict(fit,source_donor_birth=row['birth'],source_donor_duration=row['duration'],matched_native_growth_dates=obs,one_camera_envelope_for_dates=phases,all_dates_measured_native_not_rendered=True,actual_contact_acceptance_guide_m=.004)
    elif shot in ('juvenile-whole','seedling-whole'):
        sc,dg=F.setframe(bpy,frame);cam=old=sc.camera;assert cam and cam.type=='CAMERA';temporary=False;v=F.worldpts(w,dg);r=F.worldpts(root,dg)
        assert len(v)==51512 and len(r)>0
        proof=dict(native_source_camera_unchanged=True,actual_juvenile_wood_vertices=len(v),actual_juvenile_leader_height_m=max(p.z for p in v),actual_juvenile_root_vertices=len(r))
    else:raise ValueError(shot)
    assert S.frame_current==frame;proof.update(species='Japanese Maple V7',actual_source_frame=frame,geometry_authority=auth)
elif kind=='eucalyptus':
    assert prior['verified'] and prior['sha256']==spec['native_sha256']and prior['exact_bytes']==spec['native_bytes']
    assert S.camera.name=='Profile · same root in the whole portrait'
    manifest=base/spec['source_manifest'];assert sha(manifest)==spec['source_manifest_sha256'];closure=json.loads(manifest.read_text());assert len(closure['paths'])==12
    for q in closure['paths']:
        p=manifest.parent.parent/q['path'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==q['bytes']and sha(p)==q['sha256']
    G=load('e3_optical_gate',P.parent/'e3_optical_gate.py');expected=json.loads((base/spec['expected_geometry']).read_text());assert expected['source_manifest_sha256']==spec['source_manifest_sha256']
    assert shot=='matched-bark-root-f261';frame=261;S.frame_set(frame);bpy.context.view_layer.update()
    auth=G.gate(bpy,expected,prior);phase=G.phase_at_frame(bpy,frame);assert abs(phase['age_years']-27.5)<1e-5 and abs(phase['local_day']-103.96784210205078)<1e-5 and all(i in phase['actual_visible_peel_ids']for i in (3,4))
    receipt=base/spec['e2_reference_receipt'];rows=[json.loads(x)for x in receipt.read_text().splitlines()];assert len(rows)==3 and rows[1]['source_frame']==261 and rows[2]['complete']
    ref=rows[1]['native_camera_proof'];assert ref['actual_post_camera_equal'] and ref['width']==432 and ref['height']==832
    cam,old=F.camera_exact(bpy,ref['camera_matrix'],ref['ortho_scale_m']);temporary=True
    # True uneven grade at each camera ray start: retain the old matched matrix, no reframing.
    ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'];matrix=cam.matrix_world;right=matrix.to_3x3().col[0];up=matrix.to_3x3().col[1];eye=matrix.translation
    low=[eye+right*x*ref['ortho_scale_m']*432/832/2-up*ref['ortho_scale_m']/2 for x in (-1.,0.,1.)]
    clearance=min(q.z-F.ground_z(ground,q.x,q.y)for q in low);assert clearance>.02
    proof=dict(species='Rainbow Eucalyptus E3',actual_source_frame=frame,geometry_authority=auth,actual_phase=phase,e2_exact_prior_camera_receipt_sha256=sha(receipt),matched_camera_matrix=ref['camera_matrix'],matched_ortho_scale_m=ref['ortho_scale_m'],actual_lowest_orthographic_ray_clearance_m=clearance,root_ends_may_extend_beyond_matched_older_view=True)
else:raise ValueError(kind)
# Exactly the failing source's five camera markers are the render-time override.
# Scope-local in-memory marker pointer suspension; preserve all marker IDs/frames/names.
assert loaded_source_frame==484 and loaded_source_camera.name=='FINAL · whole mature garden / 3D portrait'
assert temporary and frame==366 and shot=='root-adult-camera-fixed'
stored=[(m,m.name,m.frame,m.camera)for m in S.timeline_markers]
def marker_snapshot():
    return [[m.name,m.frame,m.camera.name if m.camera else None]for m in S.timeline_markers]
assert marker_snapshot()==plan['exact_saved_marker_map']
bound=[q for q in stored if q[3]is not None];assert len(stored)==13 and len(bound)==5
bounds=proof['selected_geometry_normalized_bounds'];assert bounds[1]-bounds[0]>=.26 and bounds[3]-bounds[2]>=.25,bounds
for m,n,f,c in bound:m.camera=None
assert all(m.camera is None for m in S.timeline_markers) and [(m.name,m.frame)for m in S.timeline_markers]==[(n,f)for m,n,f,c in stored]
S.frame_set(frame);S.camera=cam;bpy.context.view_layer.update()
before=snapshot(cam);assert S.camera==cam and S.frame_current==target['frame'] and cam.animation_data is None and cam.data.animation_data is None
def actual_scene_camera():
    ec=bpy.context.evaluated_depsgraph_get().scene_eval.camera
    assert ec is not None
    src=getattr(ec,'original',None) or ec
    return src
assert actual_scene_camera()==cam
S.view_settings.exposure=settings['scout_exposure_ev'];S.render.resolution_x=target['width'];S.render.resolution_y=target['height'];S.render.resolution_percentage=100
S.render.use_stamp=False;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.film_transparent=False
S.cycles.device='CPU';S.cycles.samples=settings['samples'];S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.seed=settings['native_seed'];S.cycles.use_adaptive_sampling=False;S.cycles.use_animated_seed=False
if hasattr(S.cycles,'denoising_use_gpu'):S.cycles.denoising_use_gpu=False
assert S.cycles.denoiser=='OPENIMAGEDENOISE' and S.cycles.use_denoising;S.render.threads_mode='FIXED';S.render.threads=2;S.render.use_file_extension=True
name=f'{shot}-f{S.frame_current:04d}.png';out=slot/name;assert slot.is_dir()and not out.exists()and not(slot/'native-exposures.jsonl').exists()
frame=S.frame_current;t0=time.monotonic();pre_events=[]
with (slot/'native-exposures.jsonl').open('x')as log:
    def write(x):log.write(json.dumps(x,separators=(',',':'))+'\n');log.flush();os.fsync(log.fileno())
    write(dict(kind='header',scope=kind,shot=shot,count=1,plan_sha256=sha(P),source_native_sha256=spec['native_sha256'],prior_reopen_sha256=plan['provenance'][spec['independent_reopen']],width=target['width'],height=target['height'],samples=settings['samples'],denoising='OPENIMAGEDENOISE CPU',geometry_authority=proof['geometry_authority'],source_geometry_material_clock_untouched=True,actual_pre_camera=before,actual_root_normalized_bounds=bounds,source_marker_bindings_suspended_count=len(bound),source_marker_frames_and_names_unchanged=True))
    def actual_render_pre(scene,*unused):
        snap=snapshot(cam);ec=actual_scene_camera();ok=(scene==S and scene.camera==cam and scene.frame_current==frame and ec==cam and snap==before)
        event=dict(kind='render_camera_pre',actual_camera=scene.camera.name if scene.camera else None,actual_evaluated_camera=ec.name,source_frame=scene.frame_current,camera_snapshot=snap,exact_expected_camera=ok)
        pre_events.append(event);write(event)
        assert ok,'Render-time scene or evaluated camera did not match the exact close optic.'
    rendered=False
    bpy.app.handlers.render_pre.append(actual_render_pre)
    try:
        print('ONE ACTUAL NATIVE MAPLE V7.1 MARKER-ISOLATED SCOUT',shot,frame,flush=True)
        S.render.filepath=str(out);assert bpy.ops.render.render(write_still=True)=={'FINISHED'}
        bpy.context.view_layer.update()
        # The original strict camera equality is unchanged; add actual render-start
        # event and evaluated scene camera identity, not a tolerance or blind reframe.
        assert S.camera==cam and S.frame_current==frame and before==snapshot(cam)
        assert actual_scene_camera()==cam and len(pre_events)==1 and pre_events[0]['exact_expected_camera'] and pre_events[0]['camera_snapshot']==before
        data=out.read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack_from('>II',data,16)==(target['width'],target['height']);rendered=True
    finally:
        if actual_render_pre in bpy.app.handlers.render_pre:bpy.app.handlers.render_pre.remove(actual_render_pre)
        for m,n,f,c in stored:
            assert m.name==n and m.frame==f
            m.camera=c
        S.frame_set(loaded_source_frame);S.camera=loaded_source_camera
        dat=cam.data;bpy.data.objects.remove(cam,do_unlink=True);bpy.data.cameras.remove(dat)
        bpy.context.view_layer.update()
        restored=marker_snapshot()==plan['exact_saved_marker_map'] and S.camera==loaded_source_camera and S.frame_current==loaded_source_frame and A.camera_digest(S)==embedded['cameras_sha256']
        original_wood_and_leaf=A.keydigest(w)==embedded['revised_wood_sha256'] and A.keydigest(leaf)==embedded['leaves_sha256'] and A.keydigest(root)==embedded['new_root_sha256']
        assert restored and original_wood_and_leaf and sha(master)==spec['native_sha256']
    assert rendered and restored
    proof.update(actual_pre_post_camera_equal=True,actual_native_camera=before,actual_native_frame=frame,source_file_unchanged=sha(master)==spec['native_sha256'],original_foliage_not_hidden=True,source_geometry_material_clock_untouched=True,actual_render_handler_camera_equal=True,actual_evaluated_render_camera_equal=True,source_marker_bindings_restored=True,source_camera_digest_restored=embedded['cameras_sha256'],source_loaded_frame_restored=loaded_source_frame,source_marker_names_frames_unchanged=True)
    assert proof['source_file_unchanged']
    write(dict(kind='exposure',scope=kind,shot=shot,source_frame=frame,filename=name,raw_png_bytes=len(data),raw_png_sha256=hashlib.sha256(data).hexdigest(),native_proof=proof,actual_native_pose=True,synthetic_interpolation=False,added_static_filler=False,elapsed_seconds=round(time.monotonic()-t0,3)))
    write(dict(kind='footer',complete=True,source_unchanged=True,exposures=1))
