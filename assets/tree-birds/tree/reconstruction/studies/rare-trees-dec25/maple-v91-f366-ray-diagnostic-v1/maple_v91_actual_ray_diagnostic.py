"""Actual matched V9.1 f366 evaluated source rays: read-only geometry diagnosis.
No render, no save, no timer or source changes. Uses actual prior camera matrix
and exact source raster coordinates; no synthetic rendering or camera changes.
"""
import bpy,sys,json,hashlib,math,collections
from pathlib import Path
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
import numpy as np
sys.dont_write_bytecode=True
def H(b):return hashlib.sha256(b).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
p,out=map(Path,sys.argv[sys.argv.index('--')+1:]);assert not out.exists()
base=p;master=base/'japanese-maple/native-author-guarded-structural-v9-1/Japanese-Maple-Structural-V9-1.blend'
native=base/'japanese-maple/native-author-guarded-structural-v9-1/reopen-proof.json'
optic=base/'japanese-maple/native-structural-scout-v91/root-adult-matched-v91/native-exposures.jsonl'
image=optic.parent/'root-adult-matched-v91-f0366.png'
assert Path(bpy.data.filepath)==master and disk(master)=='0ca302fbc07001b29cf9b79d590fc1f35a3ce3f60b786b23040e6da0874f8823'
assert disk(native)=='8763711789731cad6f980dd87813103972f0a30c6067abbba02869eab4fbe7a0'
assert disk(optic)=='498ce1da744e697e37f8d27210f7a64b2d33f816655bfd864d9d505195d40d2e'
assert disk(image)=='e31b0b3ce0c5c5aff5bdd58b45a6e5e92e430b74405595eee2a87997acb90f16'
N=json.loads(native.read_bytes());assert N['independent_reopen']and N['native_sha256']==disk(master)
rows=[json.loads(x)for x in optic.read_text().splitlines()];assert len(rows)==4 and rows[1]['exact_expected_camera']and rows[-1]['complete']
cam=rows[1]['camera_snapshot'];assert cam==rows[2]['native_proof']['actual_native_camera']and rows[2]['source_frame']==366 and rows[2]['native_proof']['actual_pre_post_camera_equal']
assert rows[2]['native_proof']['actual_render_handler_camera_equal']and cam['type']=='ORTHO' and abs(cam['ortho_scale']-1.7863975763320923)<1e-8
assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
S=bpy.context.scene;oldframe=S.frame_current;original=S.camera;assert oldframe==484
o=[o for o in S.objects if o.name.startswith('Maple V9.1 · continuous cambial wood')];assert len(o)==1
o=o[0];assert not o.hide_render and not o.hide_viewport and o.matrix_world.is_identity
assert len(o.data.vertices)==53373 and len(o.data.polygons)==49881
k=o.data.shape_keys.key_blocks['Authored pose 366'];v=np.empty(len(k.data)*3,dtype='f4');k.data.foreach_get('co',v);assert H(v.astype('<f4').tobytes())=='37138f7964a40361df7b925a196e500ea1845a9debaee050569d403cf266f3f1'
F=[tuple(f.vertices)for f in o.data.polygons];assert H(json.dumps(F,separators=(',',':')).encode())==N['new_skin_topology_sha256']=='24349e9fe9ffc3b32c4c2fb39937f05589440741712edf01aa1f56be345b4cc1'
mat=o.data.materials[0];assert mat.name.startswith('Acer palmatum V9')and mat.node_tree.nodes
markers=[(m.name,m.frame,m.camera.name if m.camera else None)for m in S.timeline_markers]
def norm(v):return tuple(float(x)for x in v)
def points(m,f):return [norm(m.vertices[j].co)for j in f.vertices]
def report_face(me,i,camera_dir):
    f=me.polygons[i];v=points(me,f)
    return dict(index=i,source_face_indices=list(F[i]),actual_evaluated_face_indices=list(f.vertices),local_points=v,face_normal=norm(f.normal),face_normal_dot_camera=float(f.normal.dot(-camera_dir)),area_m2=float(f.area),smooth=bool(f.use_smooth),material_slot=int(f.material_index),material_name=o.data.materials[f.material_index].name)
# Centers are the actual rendered darkest pixels inside the two main slits;
# bright adjacent witnesses and two real root tabs. RGB was independently
# read from the pinned actual 432-square native PNG, not inferred from rays.
sample=[('upper-center',214,213,[23,18,14]),('upper-center2',209,212,[25,20,17]),('upper-left',204,211,[29,25,21]),('upper-end',196,209,[34,28,21]),('upper-bark-above',204,202,[117,105,92]),('upper-bark-below',204,219,[122,109,97]),('upper-bark-below2',211,219,[134,123,111]),('lower-center',194,247,[18,16,13]),('lower-center2',191,246,[21,18,17]),('lower-edge',185,244,[28,25,24]),('lower-left',182,243,[37,34,32]),('lower-bark-above',189,236,[143,132,117]),('lower-bark-below',190,253,[120,107,94]),('fork-boundary',223,173,[49,43,36]),('fork-bark',213,181,[137,127,114]),('left-root',129,276,[138,124,107]),('left-root-inner',144,282,[120,105,90]),('right-root',246,291,[146,136,126]),('right-root-inner',227,293,[130,116,100])]
M=Matrix(cam['matrix']);dir=-(M.to_3x3().col[2]);dir.normalize();scale=cam['ortho_scale'];S.frame_set(366);dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);assert e.matrix_world.is_identity
me=e.to_mesh()
try:
    assert len(me.vertices)==len(o.data.vertices) and len(me.polygons)==len(F)
    assert [tuple(f.vertices)for f in me.polygons]==F
    me.calc_loop_triangles();tri=[tuple(t.vertices)for t in me.loop_triangles];poly=[int(t.polygon_index)for t in me.loop_triangles]
    assert all(set(t)<=set(F[i])for t,i in zip(tri,poly))
    T=BVHTree.FromPolygons([v.co.copy()for v in me.vertices],tri,all_triangles=True,epsilon=0.0)
    xyz=np.asarray([tuple(v.co)for v in me.vertices],dtype='<f4')
    scopes=[]
    for n,x,y,rgb in sample:
        origin=M@Vector((((x+.5)/432-.5)*scale,(.5-(y+.5)/432)*scale,-cam['clip_start']))
        first=S.ray_cast(dg,origin,dir,distance=40.)
        hit,loc,normal,face,obj,_=first
        scene=dict(hit=bool(hit),object=obj.name if hit else None,face_index=int(face)if hit else None,world_position=norm(loc)if hit else None,normal=norm(normal)if hit else None,depth_m=float((loc-origin).dot(dir)+cam['clip_start'])if hit else None)
        inner=[];pos=origin.copy()
        for count in range(14):
            loc,norm0,i,d=T.ray_cast(pos,dir,40.)
            if loc is None:break
            assert i is not None and norm0 is not None
            row=report_face(me,poly[i],dir)
            row.update(actual_loop_triangle_index=int(i),actual_loop_triangle_vertices=list(tri[i]),world_position=norm(loc),hit_triangle_normal=norm(norm0),hit_normal_dot_camera=float(norm0.dot(-dir)),depth_m=float((loc-origin).dot(dir)+cam['clip_start']))
            inner.append(row);pos=loc+dir*.000015
        assert all(b['depth_m']>a['depth_m']for a,b in zip(inner,inner[1:]))
        if scene['object']==o.name and inner:assert abs(scene['depth_m']-inner[0]['depth_m'])<.001
        scopes.append(dict(label=n,pixel=[x,y],actual_native_RGB=rgb,actual_scene_nearest_hit=scene,actual_all_visible_skin_hit_layers=inner))
    # Critical actual face neighborhoods including boundary fork faces and
    # optional grafts identified by independent stored-key projection.
    samples=sorted({q['index']for s in scopes for q in s['actual_all_visible_skin_hit_layers']}|{47897,47900,47816,47815,47804,47479,47474,415})
    selected=[report_face(me,i,dir)for i in samples]
    actual_evaluated_points_sha=H(xyz.tobytes())
finally:e.to_mesh_clear()
S.frame_set(oldframe);S.camera=original
assert S.frame_current==oldframe and S.camera==original and markers==[(m.name,m.frame,m.camera.name if m.camera else None)for m in S.timeline_markers] and disk(master)==N['native_sha256']
q=dict(scope='Actual Blender 4.3.2 evaluated f366 ray/face diagnostic against the previously rendered camera, no art claim or new render.',exact_native_sha=disk(master),exact_native_receipt_sha=disk(native),exact_prior_actual_camera_receipt_sha=disk(optic),exact_prior_raw_png_sha=disk(image),source_f366_authored_key_sha='37138f7964a40361df7b925a196e500ea1845a9debaee050569d403cf266f3f1',actual_evaluated_skin_points_sha256=actual_evaluated_points_sha,actual_same_face_topology_sha256=N['new_skin_topology_sha256'],actual_camera_snapshot=cam,actual_pixels=scopes,critical_evaluated_faces=selected,scene_source_frame_restored=oldframe,original_camera_and_all_markers_restored=True)
with out.open('x')as f:json.dump(q,f,indent=2,sort_keys=True);f.write('\n')
print('MAPLE V9.1 ACTUAL SOURCE RAY DIAG',len(scopes),'queried pixels',len(selected),'faces',flush=True)
