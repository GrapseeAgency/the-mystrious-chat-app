"""Actual read-only D8 f43 root-pixel and continuous-surface diagnostic, no native save or render."""
import bpy,sys,json,hashlib,math,collections
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
BASE,OUT=map(Path,sys.argv[sys.argv.index('--')+1:])
NATIVE='75f98ee20ca77059cf927524cdb1fe6c7e065d4104df4fcb3895260a5b9443af'
STOCK='90e25df770fbc4c04dc12cdd4cfe4ec02faa858c1f2e656705ffbc891d5e14f3'
JUV='2b096d6ada50b6a0dbebdf31a86bcd3001de4be9ae543daf29e0b2f3de228c35'
CONT='21c7c64120931203a4575d4b6a7b93b1a23a6649e97ea90287cc42d3e73407d8'
OPT='29f6457f3fc6b017af58c9d0db550722ee5b44a68db4999491df0aab4d0d4242'
PNG='3914d97380e84e87f7b43ad2ecd263c7de01a5ef854747b8a39d59c96d31bc76'
RGB='17671d77b31b5fb0ea664235cb39bce33253629296f7678a068f31ff2199fce0'
ARCH='7fb387ac7a6e240ba9f5527474bbe3b0453ea279396726d74b1e7f06df9cb7e1'
B=BASE/'colorado-blue-spruce/native-reopen-guarded-d8-import-fixed'
O=BASE/'colorado-blue-spruce/native-structural-scout-d8-ancestry-fixed/young-anatomy-matched-d8-f43'
PIX=[(202,665,(146,128,100)),(186,675,(114,105,87)),(169,686,(123,113,90)),(234,666,(147,131,105)),(259,691,(161,142,116)),(270,705,(156,139,116)),(279,714,(142,126,102)),(225,705,(111,96,72)),(226,718,(122,106,80)),(219,660,(75,63,44)),(209,666,(36,29,20)),(198,680,(108,99,81)),(179,703,(98,90,75)),(166,712,(70,63,50)),(215,730,(94,84,71)),(210,645,(66,57,42)),(191,716,(113,102,83)),(240,711,(78,70,58)),(213,671,(24,18,9))]
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def vv(q):return [float(x)for x in q]
def md(q):return [vv(x)for x in q]
def mean(q):return sum(q,Vector((0,0,0)))/len(q)
master=Path(bpy.data.filepath);assert sha(master)==NATIVE and master.stat().st_size==27757062 and not OUT.exists()
assert bpy.app.version_string=='4.3.2' and bpy.app.build_hash.decode()=='32f5fdce0a0a' and sha(bpy.app.binary_path)=='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
for p,h in ((B/'native-reopen-base.json',STOCK),(B/'juvenile-native-proof.json',JUV),(B/'continuity-receipt.json',CONT),(O/'native-exposures.jsonl',OPT),(O/'young-anatomy-matched-d8-f43-f0043.png',PNG),(O/'safe-archive/archive-receipt.json',ARCH)):assert sha(p)==h
prior=json.loads((B/'native-reopen-base.json').read_bytes());juv=json.loads((B/'juvenile-native-proof.json').read_bytes());archive=json.loads((O/'safe-archive/archive-receipt.json').read_bytes())
assert prior['verified']and juv['verified']and prior['sha256']==juv['native_sha256']==NATIVE and archive['native_pixel_sha256']==RGB
head,pre,exp,foot=[json.loads(x)for x in(O/'native-exposures.jsonl').read_text().splitlines()]
assert head['source_native_sha256']==NATIVE and (head['width'],head['height'])==(432,832) and pre['exact_expected_camera'] and exp['source_frame']==43 and exp['raw_png_sha256']==PNG and foot['complete']
cam=pre['camera_snapshot'];assert cam==exp['native_proof']['actual_native_camera']and cam['type']=='ORTHO'and cam['shift_x']==cam['shift_y']==0. and abs(cam['ortho_scale']-.5221986770629883)<1e-9 and cam['sensor_fit']=='VERTICAL'
S=bpy.context.scene;start=S.frame_current;oldcam=S.camera;S.frame_set(43);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
C=bpy.data.objects['Clock · plant age apart from local weather'];age=float(C.evaluated_get(dg)['Years']);day=float(C.evaluated_get(dg)['Day']);assert abs(age-2.8)<1e-5 and day==100.
rig={int(o['native_axis_id']):o for o in S.objects if 'native_axis_id'in o};assert set(rig)==set(range(3110))
base=rig[0].evaluated_get(dg).matrix_world.translation.copy()
ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'];ge=ground.evaluated_get(dg);gm=ge.matrix_world.copy();gi=gm.inverted()
def grade(p):
    a=gi@Vector((p.x,p.y,4.));d=gi.to_3x3()@Vector((0,0,-1));hit,v,_,_=ge.ray_cast(a,d,distance=9.);assert hit
    return float((gm@v).z)
def radial(p):return math.hypot(p.x-base.x,p.y-base.y)
def height(p):return float(p.z-grade(p))
def record(p):return dict(world_m=vv(p),actual_height_above_terrain_m=height(p),actual_radius_from_original_base_m=radial(p))
roots={int(o['replacement_support_id']):o for o in S.objects if o.get('replacement_support_id')in range(32,39)};assert set(roots)==set(range(32,39))
wood=bpy.data.objects['Wood continuous bole · shared annual rings']
# True evaluated triangles, original face indices, actual scene first hit separately.
def eval_mesh(o):
    e=o.evaluated_get(dg);m=e.to_mesh()
    try:
        pts=[e.matrix_world@v.co for v in m.vertices];m.calc_loop_triangles();tris=[tuple(x.vertices)for x in m.loop_triangles];fac=[tuple(f.vertices)for f in m.polygons];ids=[int(x.polygon_index)for x in m.loop_triangles];mat=[int(f.material_index)for f in m.polygons]
        assert all(math.isfinite(v)for p in pts for v in p)
        return pts,fac,tris,ids,mat,[x.name if x else None for x in m.materials]
    finally:e.to_mesh_clear()
def about(o):
    e=o.evaluated_get(dg);p=o
    while p and 'native_axis_id'not in p:p=p.parent
    return dict(object=o.name,kind=o.type,source_parent=o.parent.name if o.parent else None,original_native_axis=int(p['native_axis_id'])if p else None,replacement_support_id=int(o['replacement_support_id'])if 'replacement_support_id'in o else None,actual_hide_render=bool(e.hide_render or o.hide_render or any(c.hide_render for c in o.users_collection)),actual_hide_viewport=bool(e.hide_viewport or o.hide_viewport))
def summary(samples):
    return dict(samples=len(samples),actual_exposed_radius_by_height_m={str(h):max((r for r,z in samples if z>=h),default=0.)for h in (-.0015,0.,.003,.010)},actual_highest_above_grade_m=max(z for r,z in samples))
cache={o.name:eval_mesh(o)for o in [wood,*roots.values()]}
target_bvh={}
for o in (wood,*roots.values()):
    v,f,tr,ids,mi,mats=cache[o.name];target_bvh[o.name]=BVHTree.FromPolygons(v,tr,all_triangles=True,epsilon=0.)
allvertex=[];allsurface=[];alltip=[];rootrows=[]
for i,o in sorted(roots.items()):
    v,f,tr,ids,mi,mats=cache[o.name];sides=int(o['collar_sides']);nr=int(o['collar_rings']);assert len(v)==sides*nr and nr>=3
    verts=[(radial(p),height(p))for p in v];allvertex+=verts;alltip.extend(z for r,z in verts[-sides:]);ring=[]
    for j in range(nr):
        row=v[j*sides:(j+1)*sides];c=mean(row);ring.append(dict(ring=j,center=record(c),actual_mean_section_radius_m=sum((p-c).length for p in row)/sides,actual_max_section_radius_m=max((p-c).length for p in row),actual_crest_above_grade_m=max(height(p)for p in row)))
    # Deterministic barycentric samples on every continuous evaluated triangle,
    # including long inter-ring sides and edge interiors, not only ring vertices.
    surf=[];by=collections.defaultdict(list)
    for ix,t in enumerate(tr):
        p,q,r=[v[j]for j in t];s=min(t)//sides;N=max(5,min(30,math.ceil(max((p-q).length,(q-r).length,(p-r).length)/.004)))
        for a in range(N+1):
            for b in range(N+1-a):
                c=N-a-b;hit=p*(a/N)+q*(b/N)+r*(c/N)
                item=(radial(hit),height(hit));surf.append(item);by[s].append(item)
    allsurface.extend(surf);rootrows.append(dict(identity=about(o),ring_rows=ring,actual_vertex_surface_statistics=summary(verts),actual_continuous_triangle_samples=summary(surf),actual_segment_triangle_sample_statistics={str(j):summary(k)for j,k in sorted(by.items())}))
# Bole lower-ring and grade facts: stored ring first topology and actual world coordinates.
v,f,tr,ids,mi,mats=cache[wood.name];lower=[];levels=sorted(set(round(p.z,6)for p in v));lowidx=sorted(range(len(v)),key=lambda i:(v[i].z,i))[:48]
for i in lowidx:lower.append(dict(vertex=i,**record(v[i])))
before=next(q for q in prior['structural_realism']['D8_actual_root_grade']['actual_age_grade_observations']if q['frame']==43)
vs=summary(allvertex);assert abs(vs['actual_exposed_radius_by_height_m']['0.0']-before['actual_exposed_root_radius_m'])<1e-5 and abs(vs['actual_exposed_radius_by_height_m']['0.003']-before['actual_root_radius_above_3mm_m'])<1e-5 and abs(max(alltip)-before['actual_root_tip_highest_above_grade_m'])<1e-5 and abs(vs['actual_highest_above_grade_m']-before['actual_root_shoulder_maximum_height_m'])<1e-5
M=Matrix(cam['matrix']);direction=-M.to_3x3().col[2];direction.normalize();scale=float(cam['ortho_scale']);rows=[]
def pick(o,i,p,n,dist):
    vv0,ff,tt,ii,mat,materials=cache[o.name];face=ff[i]
    return dict(**about(o),face_index=i,face_vertex_indices=list(face),material=materials[mat[i]] if materials else None,hit=record(p),depth_m=float(dist+cam['clip_start']),normal_dot_camera=float(n.dot(-direction)),actual_face_vertex_above_grade_m=[height(vv0[k])for k in face],actual_face_root_radial_m=[radial(vv0[k])for k in face])
for x,y,rgb in PIX:
    origin=M@Vector((((x+.5)/432-.5)*scale*432/832,(.5-(y+.5)/832)*scale,-cam['clip_start']))
    ret=[]
    for o in (wood,*roots.values()):
        p,n,j,dist=target_bvh[o.name].ray_cast(origin,direction,20.)
        if p is not None:ret.append(pick(o,cache[o.name][3][j],p,n,dist))
    ret.sort(key=lambda q:q['depth_m'])
    a,p,n,ix,ob,mt=S.ray_cast(dg,origin,direction,distance=20.)
    scene=None
    if a:
        original=getattr(ob,'original',ob);assert original is not None
        scene=dict(**about(original),face_index=int(ix),hit=record(p),depth_m=float((p-origin).dot(direction)+cam['clip_start']),normal_dot_camera=float(n.dot(-direction)))
    rows.append(dict(pixel=[x,y],actual_pinned_image_rgb=list(rgb),actual_scene_nearest_hit=scene,actual_target_root_or_bole_hits=ret))
assert len(rows)==19 and all(r['actual_scene_nearest_hit'] is not None for r in rows)
actual_grade_at_base=grade(base)
S.frame_set(start);bpy.context.view_layer.update();assert S.camera==oldcam and S.frame_current==start and sha(master)==NATIVE and not OUT.exists()
out=dict(scope='Actual D8 f43 previously rendered camera, real evaluated ray hit ownership and continuous root face/vertex samples. Forensic only, no geometry edits, render, save or art claim.',native_sha256=NATIVE,native_stock_sha256=STOCK,juvenile_sha256=JUV,continuity_sha256=CONT,actual_optical_exposure_sha256=OPT,actual_native_rgb_sha256=RGB,actual_native_png_sha256=PNG,camera=cam,age_years=age,local_day=day,original_base_world_m=vv(base),actual_ground_at_original_base_m=actual_grade_at_base,root_expected_vertex_only_stock=before,actual_all_seven_roots_vertex_statistics=vs,actual_all_seven_roots_continuous_sample_statistics=summary(allsurface),actual_highest_distal_tip_m=max(alltip),actual_root_rows=rootrows,actual_bole_lowest_48_vertices=lower,actual_targeted_pixel_ray_rows=rows,actual_scene_hit_census=dict(collections.Counter(r['actual_scene_nearest_hit']['object']for r in rows)),actual_source_frame_camera_and_master_restored=True)
with OUT.open('x')as f:json.dump(out,f,sort_keys=True,indent=2);f.write('\n')
