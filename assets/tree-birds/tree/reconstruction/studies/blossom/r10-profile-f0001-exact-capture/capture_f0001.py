"""Capture one actual evaluated R10 scene frame as a renderer-neutral archive.
Run only with specifically authorized original/native execution. No save/render.
"""
import array
import hashlib
import json
import math
import os
import sys
import time
import zipfile
from pathlib import Path

import bpy

PIN = '8261639dea8499390d9a2de2b04109e5b2cb45891a07164632e462376375f203'
SIZE = 89224056
SCENE = 'Fork / Portrait'
CAMERA = 'Profile | 390 × 844'
SOURCE_COMMIT = '466d4ace97822c9538bf83e893dc6c7911159b8d'
RUNTIME = '0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
FRAMES = {1:'Two side shoots (original authored Profile timeline start)'}
# Proposed trial bound; not authorization to alter earlier process limits.
CAP = 64 * 1024**2
BUFFER_CAP = 42 * 1024**2
INSTANCE_CAP = 80000
RECORD_CAP = 145 * 1024**2


T0 = time.monotonic()
MARKERS = {'factory_verified', 'hash_verified', 'load_begin', 'load_end',
           'frame_begin', 'frame_end', 'depsgraph_begin', 'depsgraph_end',
           'geometry_admission_end', 'zip_open_begin', 'enumeration_begin',
           'enumeration_progress', 'mesh_stream_begin', 'mesh_stream_end', 'enumeration_end', 'zip_metadata_begin',
           'zip_close_end', 'zip_crc_begin', 'zip_crc_end', 'sealed'}
COUNT_KEYS = {'iterator_rows','accepted_rows','prototypes','expanded_bytes','actor_bytes','packed_bytes','corners'}

def phase(name, **counts):
    assert name in MARKERS and counts.keys() <= COUNT_KEYS
    assert all(type(v) is int and 0 <= v <= RECORD_CAP for v in counts.values())
    print('PROFILE_CAPTURE_PHASE ' + json.dumps(
        {'frame':1,'phase':name,'elapsed_s':round(time.monotonic()-T0,3),**counts},
        sort_keys=True,allow_nan=False,separators=(',',':')),flush=True)

def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def encoded(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, allow_nan=False,
                      separators=(',', ':')).encode()


def numeric(seq, prop, width, fmt, count=None):
    n = len(seq) if count is None else count
    require(n >= 0 and n * width * 4 <= BUFFER_CAP, f'invalid RNA count {prop} {n}')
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
    with Path(bpy.app.binary_path).open('rb') as binary:
        require(hashlib.file_digest(binary,'sha256').hexdigest() == RUNTIME, 'wrong Blender binary')
    require(not bpy.data.filepath, 'start from factory only')
    phase('factory_verified')
    src = Path(argv[0]).resolve(strict=True)
    require(src.stat().st_size == SIZE, 'wrong master size')
    with src.open('rb') as file:
        require(hashlib.file_digest(file,'sha256').hexdigest() == PIN, 'wrong master sha256')
    phase('hash_verified')
    phase('load_begin')
    require(bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=True, use_scripts=False)=={'FINISHED'}, 'cannot open pinned master')
    phase('load_end')
    require(Path(bpy.data.filepath).resolve()==src, 'wrong opened source')
    scene = bpy.data.scenes[SCENE]
    bpy.context.window.scene = scene
    require(bpy.context.view_layer.name == 'ViewLayer', 'wrong authored view layer')
    require(scene.frame_current == 203 and scene.frame_subframe == 0 and scene.camera is not None and scene.camera.name == CAMERA,
            'input did not retain the exact originally staged Profile frame/camera')
    require(scene.frame_start == 1 and scene.frame_end == 1702 and scene.animation_data is None,
            'unexpected original Profile timeline')
    require(tuple(m.name for m in scene.timeline_markers if m.frame == 1) == ('Two side shoots',)
            and len(scene.timeline_markers) == 98
            and all(m.camera is None for m in scene.timeline_markers), 'wrong authored f1 marker/camera binding')
    active = scene.camera
    require(active.data.name == 'Camera.005' and active.parent is None and len(active.constraints) == 0
            and active.animation_data is None and active.data.animation_data is None, 'unexpected original camera motion/binding')
    phase('frame_begin')
    scene.frame_set(frame,subframe=0.)
    phase('frame_end')
    phase('depsgraph_begin')
    dg = bpy.context.evaluated_depsgraph_get()
    phase('depsgraph_end')
    require(dg.mode == 'VIEWPORT' and scene.frame_current == frame, 'unexpected depsgraph/frame')
    cam = scene.camera.evaluated_get(dg)
    require(cam is not None and cam.type == 'CAMERA', 'missing camera')
    trunk = scene.objects.get('TRUNK')
    nursery = scene.objects.get('Short shoots | nursery forks')
    require(trunk is not None and trunk.type == 'MESH' and nursery is not None and nursery.type == 'MESH',
            'wrong original woody anchors')
    require(scene.collection.children.get('01 Woody organs') is not None or
            any(c.name == '01 Woody organs' for c in trunk.users_collection),'wrong original trunk lineage')
    require(any(c.name == '11 | Spurs in the young crown' for c in nursery.users_collection),
            'wrong original nursery-forks lineage')
    render, source_camera = scene.render, cam.data
    require(cam.original.name == CAMERA and source_camera.type == 'ORTHO'
            and (render.resolution_x,render.resolution_y,render.resolution_percentage,render.pixel_aspect_x,render.pixel_aspect_y)
                == (780,1688,50,1.0,1.0), 'wrong authored Profile raster/aspect or camera type')
    require((source_camera.ortho_scale,source_camera.clip_start,source_camera.clip_end,
             source_camera.shift_x,source_camera.shift_y,source_camera.dof.use_dof)
            == (6.639999866485596,0.10000000149011612,1000.,0.,0.,False),'wrong authored camera optics')
    camera_matrix=matrix(cam.matrix_world)
    known=[0.406736820936203,-0.25180724263191223,0.8781561851501465,14.635178565979004,
           0.9135453701019287,0.11211192607879639,-0.3909805119037628,-7.745254039764404,
           -4.923992946714861e-8,0.9612616896629333,0.2756373882293701,7.690479278564453,0,0,0,1]
    require(max(abs(a-b) for a,b in zip(camera_matrix,known)) <= 2e-6,'wrong original static Profile camera world matrix at f1')
    coords = {'basis':'Blender/native XYZ z-up', 'units':'original scene coordinates, no physical calibration added',
              'native_unit_system':scene.unit_settings.system,'native_unit_scale_length':float(scene.unit_settings.scale_length),
              'matrix_layout':'row-major', 'renderer_basis_adapter':'(x,y,z)->(x,z,-y); do not rescale',
              'origin':'exact Blender Profile world zero; no inferred root/collar reposition'}
    m = {'schema':'yoshino-profile-stage-capture-v1','frame':frame,'stage':FRAMES[frame],
         'scene':scene.name,'view_layer':bpy.context.view_layer.name,'source_sha256':PIN,'source_commit':SOURCE_COMMIT,
         'saved_open_frame':[203,0.0], 'authored_marker':'Two side shoots',
         'depsgraph':dg.mode, 'coordinates':coords, 'prototype_table':[],
         'known_source_artifact':'Original R10 Profile f203 (a different date) witnessed Icosphere rig-helper primary pixels. This f1 viewport capture uses unchanged authored eligibility and does not infer helper presence or raster visibility.',
         'exclusions':['not RENDER-level modifiers','capture filters identical to reference: show_self and camera/render object flags',
                       'no native material nodes/textures or baked appearance','non-mesh objects counted but not triangulated',
                       'no age or pose interpolation','original helper not edited or suppressed'],
         'camera':{'name':cam.original.name,'type':source_camera.type,'world_matrix':camera_matrix,
                   'projection_matrix':matrix(cam.calc_matrix_camera(dg,x=render.resolution_x,y=render.resolution_y,
                   scale_x=render.pixel_aspect_x,scale_y=render.pixel_aspect_y)),
                   'raster_nominal':[render.resolution_x,render.resolution_y],
                   'raster_effective':[390,844],'resolution_percent':render.resolution_percentage,
                   'pixel_aspect':[render.pixel_aspect_x,render.pixel_aspect_y],'ortho_scale':source_camera.ortho_scale,
                   'clip':[source_camera.clip_start,source_camera.clip_end]},
         'trunk_original_id':trunk.name,'trunk_world_matrix':matrix(trunk.evaluated_get(dg).matrix_world)}
    phase('geometry_admission_end')
    expanded_bound = encoded_records = 0
    mesh_instances = direct = trunk_hits = 0
    role_counts = {}
    ids, cache, other = set(), {}, {}
    original_collections = {}
    heavy_markers = 0

    def collection_names(original, expected_name):
        # Frozen ORIGINAL ID membership only, never material slots, transforms, or evaluated RNA.
        # No graph mutation/refresh occurs during enumeration. Keep no RNA wrappers in this cache.
        require(original.name_full == expected_name and original.library is None, 'original collection owner changed')
        address = original.as_pointer()
        require(address != 0, 'original collection owner pointer missing')
        if address not in original_collections:
            original_collections[address] = (
                expected_name, tuple(sorted(x.name_full for x in original.users_collection)))
        name, names = original_collections[address]
        require(name == expected_name, 'original collection owner pointer changed')
        return names
    seen_native_instances = 0
    actor_filters = {"show_self":0,"camera_or_render_hide":0,"empty":0}
    try:
        phase('zip_open_begin')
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
            phase('enumeration_begin')
            for observed, it in enumerate(dg.object_instances, 1):
                if (observed & (observed-1)) == 0 or (observed <= 4096 and observed % 512 == 0):
                    phase('enumeration_progress', iterator_rows=observed,
                          accepted_rows=mesh_instances+direct, prototypes=len(cache), expanded_bytes=expanded_bound)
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
                    corners = len(geom.loops)
                    trace_heavy = corners >= 100000 and heavy_markers < 32
                    if trace_heavy:
                        heavy_markers += 1
                        phase('mesh_stream_begin', iterator_rows=observed, accepted_rows=mesh_instances+direct,
                              prototypes=len(cache), expanded_bytes=expanded_bound, corners=corners)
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
                    if trace_heavy:
                        phase('mesh_stream_end', iterator_rows=observed, accepted_rows=mesh_instances+direct,
                              prototypes=len(cache), expanded_bytes=expanded_bound, corners=corners)
                materials = [[slot.link,label(slot.material)] for slot in ob.material_slots]
                owner_collections=collection_names(ob.original,owner[0])
                carrier_collections=collection_names(it.parent.original,ancestor[0]) if ancestor else ()
                # These labels derive from exact owner IDs/collection membership, not geometry guesses.
                roles=[]
                if owner[0]=='TRUNK': roles.append('original trunk')
                if '01 Woody organs' in owner_collections: roles.append('original woody collection')
                if owner[0]=='Short shoots | nursery forks': roles.append('original nursery forks')
                if '11 | Spurs in the young crown' in owner_collections+carrier_collections: roles.append('original young-crown actor/carrier')
                if owner[0] in {'Icosphere','Articulated Common chaffinch','BirdAsset','EditableBird',
                               'Ordinary chaffinch | verified Yoshino branch seat'}:
                    roles.append('original bird/rig named actor; not visibility evidence')
                if not roles:roles=['unclassified original scene source; no role inferred']
                for role in roles:role_counts[role]=role_counts.get(role,0)+1
                row = {'object':owner,'source_carrier':ancestor,'persistent_id':pid,'original_owner_collections':owner_collections,
                       'original_carrier_collections':carrier_collections,'verified_source_roles':roles,
                       'mesh':cache[address],'matrix_world':dw,'effective_slots':materials}
                packed_rows += encoded(row)+b'\n'
                mesh_instances += int(instance); direct += int(not instance)
                trunk_hits += int(not instance and owner[0]=='TRUNK')
                require(direct+mesh_instances <= INSTANCE_CAP and len(packed_rows) <= BUFFER_CAP, 'actor cap')
            phase('enumeration_end', accepted_rows=mesh_instances+direct, prototypes=len(cache), expanded_bytes=expanded_bound)
            require(trunk_hits==1 and direct>1 and role_counts.get('original woody collection',0)>0,
                    'no complete trunk/wood f1 stage geometry capture')
            m['exact_source_role_counts']=role_counts
            m['roster']={'direct_mesh':direct, 'native_instance_mesh':mesh_instances,
                          'skipped_non_mesh_by_type':other, 'native_instance_iterator_rows_before_filters':seen_native_instances,
                          'excluded_actor_counts':actor_filters, 'unique_geometry':len(cache)}
            phase('zip_metadata_begin', accepted_rows=mesh_instances+direct, actor_bytes=len(packed_rows))
            m['rows']=write('actors.ndjson',packed_rows)
            write('stage.json',encoded(m))
        phase('zip_close_end', packed_bytes=partial.stat().st_size)
        require(partial.stat().st_size <= CAP, 'final archive cap')
        phase('zip_crc_begin')
        with zipfile.ZipFile(partial) as archive:
            require(archive.testzip() is None,'zip CRC mismatch')
        phase('zip_crc_end')
        # Link, never replace any source or prior output. Same filesystem target.
        os.link(partial,target)
        with target.open('rb') as output:
            sealed = hashlib.file_digest(output,'sha256').hexdigest()
        phase('sealed',packed_bytes=target.stat().st_size)
        print('PROFILE_CAPTURE_STAGE',frame,target.stat().st_size,sealed,m['roster'],flush=True)
    finally:
        partial.unlink(missing_ok=True)


if __name__ == '__main__':
    run()
