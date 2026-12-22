"""Capture one actual evaluated R10 scene frame as a renderer-neutral archive.
Run only with specifically authorized original/native execution. No save/render.
"""
import array
import hashlib
import json
import math
import os
import sys
import zipfile
from pathlib import Path

import bpy

PIN = '9f25761bc645c631be460fcfbd079863273f24b2512f6dea591a36654ef557b7'
SIZE = 103964138
SCENE = '04 • Anuxeve | Light-trained form'
FRAMES = {1258:'sapling', 3770:'juvenile', 6250:'growing-crown',
          9564:'adult-dormant', 9615:'adult-bloom', 9721:'adult-summer', 9825:'adult-autumn'}
# Proposed trial bound; not authorization to alter earlier process limits.
CAP = 96 * 1024**2
INSTANCE_CAP = 80000
RECORD_CAP = 128 * 1024**2


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def encoded(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, allow_nan=False,
                      separators=(',', ':')).encode()


def numeric(seq, prop, width, fmt, count=None):
    n = len(seq) if count is None else count
    require(n >= 0 and n * width * 4 <= CAP, f'invalid RNA count {prop} {n}')
    a = array.array(fmt, [0]) * (n * width)
    require(a.itemsize == 4, 'numeric layout')
    if n:
        seq.foreach_get(prop, a)
    if fmt == 'f':
        require(all(math.isfinite(x) for x in a), f'nonfinite {prop}')
    if sys.byteorder != 'little':
        a.byteswap()
    return a.tobytes()


def label(id_):
    if id_ is None:
        return None
    original = id_.original
    require(original.library is None, f"unreviewed external library on {original.name_full}")
    return [original.name_full, None]


def matrix(value):
    vals = [float(x) for row in value for x in row]
    require(len(vals) == 16 and all(math.isfinite(x) for x in vals), 'matrix')
    return vals


def run():
    argv = sys.argv[sys.argv.index('--') + 1:]
    require(len(argv) == 3, 'usage: -- <pinned-master> <authored-frame> <new-meshzip>')
    frame = int(argv[1]); target = Path(argv[2]); partial = target.with_suffix(target.suffix+'.partial')
    require(frame in FRAMES and not target.exists() and not partial.exists(), 'stage/output path')
    require(bpy.app.version == (4,3,2), 'wrong Blender version')
    require(not bpy.data.filepath, 'start from factory only')
    src = Path(argv[0]).resolve(strict=True)
    require(src.stat().st_size == SIZE, 'wrong master size')
    with src.open('rb') as file:
        require(hashlib.file_digest(file,'sha256').hexdigest() == PIN, 'wrong master sha256')
    require(bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=True, use_scripts=False)=={'FINISHED'}, 'cannot open pinned master')
    require(Path(bpy.data.filepath).resolve()==src, 'wrong opened source')
    scene = bpy.data.scenes[SCENE]
    bpy.context.window.scene = scene
    require(bpy.context.view_layer.name == 'ViewLayer', 'wrong authored view layer')
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    require(dg.mode == 'VIEWPORT' and scene.frame_current == frame, 'unexpected depsgraph/frame')
    cam = scene.camera.evaluated_get(dg)
    require(cam is not None and cam.type == 'CAMERA', 'missing camera')
    trunk = scene.objects.get('P / trunk')
    require(trunk is not None and trunk.get('V67 ID') == 'trunk', 'wrong source trunk')
    require(scene.unit_settings.scale_length == 1.0, 'review native unit scale')
    render, source_camera = scene.render, cam.data
    coords = {'basis':'Blender/native XYZ z-up', 'units':'m', 'matrix_layout':'row-major',
              'renderer_basis_adapter':'(x,y,z)->(x,z,-y); do not rescale individual stages',
              'origin':'shared exact Blender Profile world zero, not a newly inferred root collar'}
    m = {'schema':'magnolia-profile-stage-capture-v1','frame':frame,'stage':FRAMES[frame],
         'scene':scene.name,'view_layer':bpy.context.view_layer.name,'source_sha256':PIN,
         'depsgraph':dg.mode, 'coordinates':coords, 'prototype_table':[],
         'exclusions':['not RENDER-level modifiers', 'no native material nodes/textures or baked appearance',
                       'non-mesh objects are inventoried but not triangulated', 'no age or pose interpolation'],
         'camera':{'name':cam.original.name,'type':source_camera.type,
                   'world_matrix':matrix(cam.matrix_world),
                   'projection_matrix':matrix(cam.calc_matrix_camera(
                       dg,x=render.resolution_x,y=render.resolution_y,
                       scale_x=render.pixel_aspect_x,scale_y=render.pixel_aspect_y)),
                   'raster':[render.resolution_x,render.resolution_y]},
         'trunk_original_id':trunk.get('V67 ID'), 'trunk_world_matrix':matrix(trunk.evaluated_get(dg).matrix_world)}
    expanded_bound = encoded_records = 0
    mesh_instances = direct = trunk_hits = 0
    ids, cache, other = set(), {}, {}
    seen_native_instances = 0
    actor_filters = {"show_self":0,"camera_or_render_hide":0,"empty":0}
    try:
        with zipfile.ZipFile(partial,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as archive:
            def write(name, body):
                nonlocal expanded_bound
                expanded_bound += len(body)
                require(expanded_bound <= RECORD_CAP, 'archive expanded-byte cap')
                archive.writestr(name, body)
                require(archive.fp.tell() <= CAP, 'archive packed cap')
                return {'path':name,'bytes':len(body),'sha256':hashlib.sha256(body).hexdigest()}

            # Copy each instance record while iterator row is live. Do not store RNA wrappers.
            packed_rows = bytearray()
            for it in dg.object_instances:
                ob = it.object
                instance = bool(it.is_instance)
                seen_native_instances += int(instance)
                if not it.show_self:
                    actor_filters["show_self"] += 1
                    continue
                if not ob.visible_camera or ob.hide_render:
                    actor_filters["camera_or_render_hide"] += 1
                    continue
                if ob.type != 'MESH':
                    other[ob.type] = other.get(ob.type,0)+1
                    continue
                geom = ob.data
                require(geom is not None,'mesh record missing evaluated data')
                if not geom.vertices or not geom.polygons:
                    actor_filters["empty"] += 1
                    continue
                owner = label(ob)
                ancestor = label(it.parent) if instance else None
                pid = [int(x) for x in it.persistent_id] if instance else None
                bound_key = tuple(owner),tuple(ancestor or ()),tuple(pid or ())
                require(bound_key not in ids, f'nonunique original actor {bound_key}')
                ids.add(bound_key)
                dw = matrix(it.matrix_world)
                # Pointer only deduplicates the very same evaluated Mesh in this fixed depsgraph.
                # Never dedupe matching names or infer object-level material override.
                address = geom.as_pointer()
                if address not in cache:
                    mesh_i = len(cache)
                    cache[address] = mesh_i
                    geom.calc_loop_triangles()
                    stem = f'mesh/{mesh_i}/'
                    corner_domain = geom.corner_normals
                    require(len(corner_domain)==len(geom.loops), 'missing evaluated normals')
                    n = len(geom.loop_triangles)
                    files = {
                        'xyz_f32':write(stem+'position.f32',numeric(geom.vertices,'co',3,'f')),
                        'corner_vertex_i32':write(stem+'corner_vertex.i32',numeric(geom.loops,'vertex_index',1,'i')),
                        'corner_normal_f32':write(stem+'corner_normal.f32',numeric(corner_domain,'vector',3,'f')),
                        'triangle_corner_i32':write(stem+'triangle_corner.i32',numeric(geom.loop_triangles,'loops',3,'i')),
                        'triangle_face_i32':write(stem+'triangle_face.i32',numeric(geom.loop_triangles,'polygon_index',1,'i')),
                        'face_material_i32':write(stem+'face_material.i32',numeric(geom.polygons,'material_index',1,'i')),
                    }
                    uvs = []
                    for uv_i, uv in enumerate(geom.uv_layers):
                        uv_data = uv.uv
                        require(len(uv_data)==len(geom.loops),'UV not on original corner domain')
                        uvs.append([uv.name,write(stem+f'uv{uv_i}.f32',numeric(uv_data,'vector',2,'f'))])
                    m['prototype_table'].append({'index':mesh_i,'source_mesh':label(geom),
                       'counts':{'vertex':len(geom.vertices),'corner':len(geom.loops),'triangle':n,'face':len(geom.polygons)},
                       'streams':files,'uv_layers':uvs,
                       'attributes_not_copied':[[a.name,a.domain,a.data_type] for a in geom.attributes]})
                materials = [[slot.link,label(slot.material)] for slot in ob.material_slots]
                row = {'object':owner,'source_carrier':ancestor,'persistent_id':pid,
                       'profile_wood_id':ob.original.get('V67 ID'),
                       'wood_support_id':ob.original.get('support'),
                       'mesh':cache[address],'matrix_world':dw,'effective_slots':materials}
                packed_rows += encoded(row)+b'\n'
                mesh_instances += int(instance); direct += int(not instance)
                trunk_hits += int(not instance and owner[0]=='P / trunk')
                require(direct+mesh_instances <= INSTANCE_CAP and len(packed_rows) <= CAP, 'actor cap')
            require(trunk_hits == 1 and direct > 0, 'no unique evaluated source trunk captured')
            if frame >= 6250:
                require(mesh_instances > 0, 'organ population missing')
            m['roster']={'direct_mesh':direct, 'native_instance_mesh':mesh_instances,
                          'skipped_non_mesh_by_type':other, 'native_instance_iterator_rows_before_filters':seen_native_instances,
                          'excluded_actor_counts':actor_filters, 'unique_geometry':len(cache)}
            m['rows']=write('actors.ndjson',packed_rows)
            write('stage.json',encoded(m))
        require(partial.stat().st_size <= CAP, 'final archive cap')
        with zipfile.ZipFile(partial) as archive:
            require(archive.testzip() is None,'zip CRC mismatch')
        # Link, never replace any source or prior output. Same filesystem target.
        os.link(partial,target)
        with target.open('rb') as output:
            sealed = hashlib.file_digest(output,'sha256').hexdigest()
        print('PROFILE_CAPTURE_STAGE',frame,target.stat().st_size,sealed,m['roster'],flush=True)
    finally:
        partial.unlink(missing_ok=True)


if __name__ == '__main__':
    run()
