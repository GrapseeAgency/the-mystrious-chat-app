"""Source-only framing for E2 and Japanese Maple structural V6. No save, launch, render,
material change, hidden grass, fake interpolation or guard. Call only in separately reviewed scout.
Uses actual evaluated root/wood/rig points; temporary camera only. Review frames are independent.
"""
import math,hashlib
from pathlib import Path
E2_MANIFEST="7734169655018ee2fe2c41344c546da61c4227d5a44588698386dda77d38d7f9"
D_REFERENCE_RECEIPT="e3b65ed7a34252c542db3a5bc3ec47c69a32c9ac10947120c21ca05bb0b79535"
D_CORRECTED_MATRIX=((.9713379740715027,-.036322616040706635,.23491109907627106,9.996718406677246),
(.23770266771316528,.1484271138906479,-.9599306583404541,-40.85016632080078),
(1.4668056991240519e-08,.9882560968399048,.15280687808990479,19.14604949951172),(0.,0.,0.,1.))
D_CORRECTED_ORTHO=37.12825012207031
MAPLE_V5_SHA="fb6bb918c1dc1f1ceffcc068078d0830ee2fa83c31fea318b7ebc754a7d72012"
MAPLE_DONOR_SHA="d736387b4351199787e559cde7b13ef6c6ee1ee411cbbf667b8545fa3ec5892b"
def disksha(p):
    with Path(p).open("rb")as f:return hashlib.file_digest(f,"sha256").hexdigest()
def nearest_clock(C,label,wanted,start,end):
    curves=[f for f in C.animation_data.action.fcurves if f.data_path=='["'+label+'"]']
    assert len(curves)==1
    cf=curves[0]
    return min(range(start,end+1),key=lambda k:abs(float(cf.evaluate(k))-wanted))
def vmean(V):
    from mathutils import Vector
    return sum(V,Vector((0,0,0)))/len(V)
def worldpts(o,dg):
    ev=o.evaluated_get(dg);me=ev.to_mesh()
    try:return [ev.matrix_world@v.co for v in me.vertices]
    finally:ev.to_mesh_clear()
def ground_z(ground,x,y):
    from mathutils import Vector
    inv=ground.matrix_world.inverted()
    hit,pt,_,_=ground.ray_cast(inv@Vector((x,y,50)),inv.to_3x3()@Vector((0,0,-1)),distance=100.)
    assert hit,(ground.name,x,y);return float((ground.matrix_world@pt).z)
def setframe(bpy,frame):
    sc=bpy.context.scene;sc.frame_set(frame);bpy.context.view_layer.update()
    assert sc.frame_current==frame and sc.frame_subframe==0 and not sc.tool_settings.use_keyframe_insert_auto
    return sc,bpy.context.evaluated_depsgraph_get()
def camera_exact(bpy,matrix,scale):
    from mathutils import Matrix
    sc=bpy.context.scene;old=sc.camera
    d=bpy.data.cameras.new("Temporary native structural review optics");d.type='ORTHO';d.sensor_fit='VERTICAL';d.clip_start=.005;d.clip_end=180.;d.ortho_scale=scale
    c=bpy.data.objects.new("Temporary native structural review camera",d);sc.collection.objects.link(c);c.matrix_world=Matrix(matrix);sc.camera=c
    bpy.context.view_layer.update();assert c.animation_data is None and d.animation_data is None
    return c,old
def fit_square(bpy,pts,aim,azimuth,scale_min,ground=None,span_hint=None):
    """Reciprocal 3/4 angle; fit REAL selected geometry with margin, not a cropped trunk.
    Ground witnesses are actual terrain ray intersections. For root views, camera and every
    lowest orthographic ray origin must be above the ground; do not hide the grass.
    """
    from mathutils import Matrix,Vector
    assert len(pts)>8
    direction=Vector((math.cos(azimuth),math.sin(azimuth),0))
    hint=max(scale_min,span_hint or 0.,max((p-aim).length for p in pts)*1.7)
    distance=3.4*hint
    eye=aim+direction*distance+Vector((0,0,.66*hint if ground else .18*hint))
    rot=(aim-eye).to_track_quat('-Z','Y');basis=rot.to_matrix();right=basis.col[0];up=basis.col[1]
    x=[(p-aim).dot(right)for p in pts];y=[(p-aim).dot(up)for p in pts]
    shift=right*((max(x)+min(x))/2)+up*((max(y)+min(y))/2);aim=aim+shift;eye=eye+shift
    span=max(scale_min,(max(x)-min(x))*1.24,(max(y)-min(y))*1.24)
    if ground:
        grade=ground_z(ground,eye.x,eye.y)
        # Keep optical direction, move eye backward on its own view line rather than aim at clipped soil.
        fw=-basis.col[2]
        low=eye.z-up.z*span*.5
        if low<grade+.04:
            assert fw.z<-.08
            eye=eye-fw*((grade+.04-low)/(-fw.z)+.02)
        low=eye.z-up.z*span*.5;assert low>grade+.02
    else:grade=low=None
    m=Matrix.Translation(eye)@basis.to_4x4()
    c,old=camera_exact(bpy,m,span)
    px=[(p-aim).dot(right)/span+.5 for p in pts];py=[.5-(p-aim).dot(up)/span for p in pts]
    assert min(px)>0 and max(px)<1 and min(py)>0 and max(py)<1
    return c,old,dict(portrait_or_square="square diagnostic",width=432,height=432,ortho_scale_m=span,
        selected_geometry_normalized_bounds=[min(px),max(px),min(py),max(py)],true_ground_at_eye_m=grade,lowest_ray_origin_m=low,
        camera_matrix=[list(row)for row in c.matrix_world],frame_targets_not_removed=True)
def e2_frame(bpy,shot):
    C=bpy.data.objects["Clock · plant age apart from local weather"]
    fixed={"portrait":423,"root-young":43,"root-adult":241,"branch-mature":423}
    if shot in fixed:return fixed[shot]
    # Select actual authored fcurve dates, never invent an interpolated render.
    age={"branch-before":10.62,"branch-mid":11.05,"branch-after":11.4,"continuation-after":12.4}
    day={"peel-before":104.,"peel-middle":118.,"peel-after":141.}
    if shot in age:return nearest_clock(C,"Years",age[shot],1,241)
    if shot in day:return nearest_clock(C,"Day",day[shot],239,696)
    raise ValueError(shot)
def e2_configure(bpy,shot,expected_native_sha,manifest_path,P,B,portable_gate):
    from mathutils import Vector
    assert disksha(bpy.data.filepath)==expected_native_sha and disksha(manifest_path)==E2_MANIFEST
    # Renderer must first independently establish exact native float32, topology and phase against stock evidence.
    assert B["report"]["geometry_sha256"]=="fb371b66424305ca5d63110a28785d8f644ae58ecde5943a921ab4b03d800a67"
    assert portable_gate["exact_stored_native_geometry_verified"] and portable_gate["official_python_json_double_sha256"]==B["report"]["geometry_sha256"]
    assert portable_gate["authoritative_stock_json_double_sha256"]=="9576cceae494c712ef2f8c3a388d134e95cafbe1d112f11861d7fb4d54347625"
    f=e2_frame(bpy,shot);sc,dg=setframe(bpy,f);C=bpy.data.objects["Clock · plant age apart from local weather"].evaluated_get(dg)
    rig={int(o["native_axis_id"]):o for o in sc.objects if "native_axis_id" in o};assert len(rig)==1336
    trunk=bpy.data.objects["Wood continuous bole · shared annual rings"]
    assert trunk["single_closed_trunk"] and sum(1 for o in sc.objects if "replacement_support_id"in o)==122
    proof=dict(species="Rainbow Eucalyptus E2",shot=shot,source_frame=f,age_years=float(C["Years"]),local_day=float(C["Day"]),wind=float(C["Wind"]),source_native_sha256=expected_native_sha,source_manifest_sha256=E2_MANIFEST,source_file_never_saved=True)
    if shot=="portrait":
        assert abs(float(C["Years"])-27.5)<1e-5 and abs(float(C["Day"])-203)<1e-5
        cam,old=camera_exact(bpy,D_CORRECTED_MATRIX,D_CORRECTED_ORTHO)
        proof.update(width=432,height=832,ortho_scale_m=D_CORRECTED_ORTHO,exact_prior_camera_receipt_sha256=D_REFERENCE_RECEIPT,camera_matrix=[list(v)for v in cam.matrix_world])
    elif shot.startswith("root-"):
        ground=bpy.data.objects["Vegetated meadow or rain-forest dirt base"]
        rr=[o for o in sc.objects if o.get("replacement_support_id")in range(26,34)];assert len(rr)==8
        root_pts=[p for o in rr for p in worldpts(o,dg)];base=rig[0].evaluated_get(dg).matrix_world.translation
        reach=max(math.hypot(p.x-base.x,p.y-base.y)for p in root_pts);z=ground_z(ground,base.x,base.y)
        assert reach>.001
        trunk_pts=[p for p in worldpts(trunk,dg) if z-.08*reach<=p.z<=z+max(.24,.94*reach)]
        pts=root_pts+trunk_pts
        for x,y in ((-.99,-.99),(-.99,.99),(.99,-.99),(.99,.99)):
            px=base.x+x*reach;py=base.y+y*reach;pts.append(Vector((px,py,ground_z(ground,px,py))))
        aim=Vector((base.x,base.y,z+.24*reach))
        cam,old,camera_proof=fit_square(bpy,pts,aim,P.axes[26].azimuth+.95,max(.5,2.5*reach),ground,2.5*reach)
        proof.update(camera_proof,root_ids=list(range(26,34)),measured_root_extent_m=reach,ground_plane_z_m=z,actual_root_vertices=len(root_pts),actual_lower_trunk_vertices=len(trunk_pts))
    elif shot.startswith("branch-")or shot=="continuation-after":
        branch=P.axes[418];cont=P.axes[428];assert branch.parent==10 and cont.parent==418 and branch.retirement>=80
        seat=rig[418].evaluated_get(dg).matrix_world.translation;parent=rig[10].evaluated_get(dg)
        # Same planned FULL source envelope around actual parent support across bud/extension dates,
        # stored as camera witness points only. Native geometry remains untouched.
        direction=parent.matrix_world.to_3x3()@Vector((math.cos(branch.azimuth),math.sin(branch.azimuth),0));direction.normalize()
        tube=[o for o in sc.objects if o.get("replacement_support_id")in (418,428)];assert len(tube)==2
        actual=[p for o in tube for p in worldpts(o,dg)]
        p0=parent.matrix_world@Vector((0,0,0));p1=parent.matrix_world@Vector(P.axes[10].points[-1])
        actual+=[p for p in worldpts(trunk,dg) if (p-seat).length<.72]
        rest=seat+direction*1.78+Vector((0,0,.58))
        pts=actual+[seat,rest,seat-direction*.30,seat+Vector((0,0,.65)),seat-Vector((0,0,.52))]
        aim=seat+direction*.55+Vector((0,0,.12))
        cam,old,camproof=fit_square(bpy,pts,aim,math.atan2(direction.y,direction.x)+1.08,2.2,span_hint=2.5)
        proof.update(camproof,actual_support_axis=418,continuation_axis=428,parent_axis=10,actual_seat_xyz=list(seat),camera_envelope_only_rest_endpoint=list(rest),actual_source_birth_year=branch.birth)
    elif shot.startswith("peel-"):
        ids=[3,4];pts=[];centers=[]
        for idx in ids:
            b=B["ribbons"][idx];assert abs(b["phase"]*365-([233.75216,258.94496][ids.index(idx)]))<1e-4
            # Stored source patch carried by identical existing axis Hooks, even on the date the ribbon sheds.
            coords=[rig[i].evaluated_get(dg).matrix_world@Vector(tuple(a-c for a,c in zip(p,P.xyz(i))))for p,i in zip(b["full"],b["owner"])]
            pts+=coords;centers.append(vmean(coords))
        aim=vmean(centers);pts += [p for p in worldpts(trunk,dg) if (p-aim).length<.78]
        cam,old,camproof=fit_square(bpy,pts,aim,-.88,1.68,span_hint=1.8)
        ribbons=[bpy.data.objects["Actual loose bark ribbon E %03d"%i].evaluated_get(dg)for i in ids]
        actual=[not bool(o.hide_render)for o in ribbons]
        expected={"peel-before":[True,True],"peel-middle":[True,False],"peel-after":[False,False]}[shot]
        assert actual==expected,(shot,float(C["Day"]),actual)
        proof.update(camproof,local_ribbon_ids=ids,actual_ribbon_visible=actual,stable_surface_targets=[list(c)for c in centers],actual_local_wrap_day=[131.24784,106.05504])
    else:raise ValueError(shot)
    return cam,old,proof
def maple_configure(bpy,shot,expected_native_sha,author_module,donor_path):
    from mathutils import Vector
    assert disksha(bpy.data.filepath)==expected_native_sha and disksha(donor_path)==MAPLE_DONOR_SHA
    d=author_module.donor(donor_path)
    frames={"root-young":112,"root-adult":366,"branch-before":78,"branch-mid":83,"branch-after":90,"branch-summer":484,
        "branch-spring":420,"branch-fall":550,"branch-winter":720}
    f=frames[shot];sc,dg=setframe(bpy,f)
    w,leaf,L=author_module.authority(bpy,d);newroot=author_module.unique(bpy.data.objects,"Revised planted radial roots")
    proof0=__import__("json").loads(bpy.data.texts["MAPLE · Structural V6 proof"].as_string())
    assert proof0["parent_sha256"]==MAPLE_V5_SHA and author_module.keydigest(leaf)==proof0["leaves_sha256"]
    allpts=worldpts(w,dg);assert len(allpts)==51512
    proof=dict(species="Japanese Maple Structural V6",source_frame=f,shot=shot,source_native_sha256=expected_native_sha,parent_sha256=MAPLE_V5_SHA,leaf_mounts=3306,native_leaf_source_sha256=proof0["leaves_sha256"],source_file_never_saved=True)
    if shot.startswith("root-"):
        ground=author_module.unique(bpy.data.objects,"Rolling shaded loam")
        rp=worldpts(newroot,dg);v,n,s=L[0];base=vmean(allpts[v:v+s]);reach=max(math.hypot(p.x-base.x,p.y-base.y)for p in rp)
        assert reach>.0005
        z=ground_z(ground,base.x,base.y);lower=[p for p in allpts if math.hypot(p.x-base.x,p.y-base.y)<max(.20,reach*1.5) and z-.04<=p.z<=z+max(.11,reach)]
        pts=rp+lower
        for x,y in ((-.94,-.94),(-.94,.94),(.94,-.94),(.94,.94)):
            a=base.x+x*reach;b=base.y+y*reach;pts.append(Vector((a,b,ground_z(ground,a,b))))
        aim=Vector((base.x,base.y,z+reach*.26));angles=author_module.directions(d)
        cam,old,camproof=fit_square(bpy,pts,aim,angles[0][0]+.92,max(.24,reach*2.65),ground,reach*2.65)
        proof.update(camproof,actual_root_extent_m=reach,actual_lower_wood_vertices=len(lower),original_root_compass_dirs=[list(x)for x in angles])
    else:
        i=16;axis=d["stems"][i];assert axis["id"]=="art9b-d659e482b5c38d982e40" and axis["pa"]==15
        v,n,s=L[i];pv,pn,ps=L[15];seats=[vmean(allpts[pv+j*ps:pv+(j+1)*ps])for j in range(pn)]
        first=vmean(allpts[v:v+s]);host=min(seats,key=lambda p:(p-first).length)
        # Mature donor axis direction only provides stable camera look; never draws a fictive branch.
        tail=axis["ring"][-1];head=axis["ring"][0];u=Vector((tail[0]-head[0],-(tail[2]-head[2]),tail[1]-head[1]));u.z=0;u.normalize()
        arm=allpts[v:v+n*s];near=[p for p in allpts[pv:pv+pn*ps]]+arm
        span=1.20 if f>=366 else .68
        pts=near+[host+u*span*.44,host-u*span*.1,host+Vector((0,0,span*.2)),host-Vector((0,0,span*.20))]
        aim=host+u*.16*span
        cam,old,camproof=fit_square(bpy,pts,aim,math.atan2(u.y,u.x)+1.04,span,span_hint=span)
        proof.update(camproof,stable_axis_id=axis["id"],parent_id=d["stems"][15]["id"],actual_child_first_ring=list(first),actual_parent_centerline_nearby=list(host),authored_birth_ratio=axis["birth"],source_only_camera_witnesses_not_drawn=True)
    return cam,old,proof
def validate_after_render(bpy,cam,proof):
    """Renderer must set exact resolution and OIDN parameters under its existing guard,
    render one actual frame, then call this before any image archival or camera deletion."""
    sc=bpy.context.scene;assert sc.camera==cam and sc.frame_current==proof["source_frame"]
    assert (sc.render.resolution_x,sc.render.resolution_y)==(proof["width"],proof["height"])
    assert max(abs(x-y)for a,b in zip(cam.matrix_world,proof["camera_matrix"])for x,y in zip(a,b))<1e-6
    assert abs(cam.data.ortho_scale-proof["ortho_scale_m"])<1e-6
    assert disksha(bpy.data.filepath)==proof["source_native_sha256"]
    return dict(proof,actual_post_camera_equal=True,source_unchanged=True)
