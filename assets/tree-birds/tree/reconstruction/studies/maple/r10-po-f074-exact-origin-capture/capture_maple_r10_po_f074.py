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
from mathutils import Vector

import bpy

PIN = '6f0cb704f9a9e36c4ec14cfac36fa57bee022b578bcfd5ada8077f1d9c0304c3'
SIZE = 104018052
SCENE = 'Maple | Where the Wing Fell · origin'
LAYER = 'Whole origin portrait'
RIG = 'Still Under the Sky | PO · From the seed in portrait · 390 ×'
MARKER = 'Cotyledons in the light'
WIRE = 'Where the Wing Fell | '
FLOOR = 'Still Under the Sky | Whole origin portrait floor extension'
COLS = {
    WIRE+'Inherited stem at handoff': 'inherited-shaft',
    WIRE+'First true leaves and cotyledons': 'foliage',
    WIRE+'Radicle and laterals': 'subgrade-root',
    'The Living Tip | Living end and original leaf seats': 'growing-tip',
    'Maple | The Same Fork · The first two fork shoulders': 'fork-shoulder',
}
GUIDE_SHA = '28d70d4528b481c73ee867d7048d435e5e7667e7c34e8c76cd448eb6347ad4d0'
WITNESS_SHA = '9be4d9716ad7dacd6a5ffa4a7e19c72fcbcd1a9fc2581c584aa64928d008bd8f'
ROOT_ID = '1c73bbb2b483902c68e1709e'
FRAMES = {74:'Cotyledons in the light; authored PO portrait'}
# Proposed trial bound; not authorization to alter earlier process limits.
CAP = 16 * 1024**2
INSTANCE_CAP = 96
RECORD_CAP = 40 * 1024**2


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


def phase(name):
    print('PROFILE_CAPTURE_PHASE '+json.dumps({'stage':74,'phase':name}),flush=True)


def packed(name, sha):
    txt = bpy.data.texts.get(name)
    require(txt is not None, 'missing authored authority')
    data = '\n'.join(line.body for line in txt.lines)
    require(hashlib.sha256(data.encode()).hexdigest() == sha, 'changed authored authority')
    return data


def run():
    argv = sys.argv[sys.argv.index('--') + 1:]
    require(len(argv)==3, 'usage: -- <pinned-master> 74 <new-meshzip>')
    frame=int(argv[1]);target=Path(argv[2]);partial=target.with_suffix(target.suffix+'.partial')
    require(frame==74 and not target.exists() and not partial.exists(), 'stage/output path')
    require(bpy.app.version==(4,3,2) and not bpy.data.filepath, 'wrong Blender or starting state')
    src=Path(argv[0]).resolve(strict=True)
    require(src.stat().st_size==SIZE, 'wrong master size')
    with src.open('rb') as f:
        require(hashlib.file_digest(f,'sha256').hexdigest()==PIN, 'wrong master sha256')
    phase('load_begin')
    require(bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=True,use_scripts=False)=={'FINISHED'},'cannot open pinned master')
    require(Path(bpy.data.filepath).resolve()==src,'wrong opened source')
    phase('load_end')
    guide=packed('Still Under the Sky | Start here',GUIDE_SHA)
    portrait=json.loads(packed('Still Under the Sky | Witness ledger',WITNESS_SHA))['portrait']
    require(portrait['origin']==RIG and portrait['size']==[390,844] and
            any((x['scene'],x['layer'],x['name_of_collection'])==(SCENE,LAYER,FLOOR) for x in portrait['portrait_layers'])
            and {'66','89'}<=portrait['early'].keys() and 'for PO, enable Whole origin portrait' in guide,
            'wrong packed authored camera route')
    scene=bpy.data.scenes[SCENE]; layer=scene.view_layers[LAYER]; lc=layer.layer_collection.children
    authored=[m for m in scene.timeline_markers if m.frame==74 and m.name==MARKER]
    require(len(authored)==1 and all(m.camera is None for m in scene.timeline_markers), 'wrong stage/camera authority')
    render=scene.render
    require(scene.camera and scene.camera.name==WIRE+'OA · Lift from the seedbed' and
            (scene.frame_start,scene.frame_end,render.resolution_x,render.resolution_y,render.resolution_percentage)==(1,168,960,720,100)
            and scene.sequence_editor is None, 'wrong untouched original scene defaults')
    require(lc.get(FLOOR) and not lc[FLOOR].exclude and lc.get(WIRE+'Only in the explanatory root study') and
            lc[WIRE+'Only in the explanatory root study'].exclude, 'wrong original optical layer routing')
    roster={}
    for name,role in COLS.items():
        node=lc.get(name)
        require(node and not node.exclude and node.collection.library is None, 'wrong original plant collection routing')
        for obj in node.collection.all_objects:
            require(obj.name not in roster and obj.library is None, 'ambiguous original plant ownership')
            roster[obj.name]=role
    root_name=WIRE+'Inherited shaft '+ROOT_ID
    mandatory={root_name,WIRE+'Seed leaf on the left',WIRE+'Seed leaf on the right',WIRE+'The primary root'}
    require(mandatory<=roster.keys(),'essential original actors missing')
    camera=scene.objects.get(RIG)
    require(camera and camera.type=='CAMERA' and camera.data.type=='ORTHO' and
            camera.animation_data and camera.data.animation_data, 'wrong original PO camera')
    # Follow packed author opt-in locally; source is never saved.
    bpy.context.window.scene=scene
    bpy.context.window.view_layer=layer
    layer.use=True
    scene.camera=camera
    render.resolution_x,render.resolution_y,render.resolution_percentage=390,844,100
    require(render.pixel_aspect_x==render.pixel_aspect_y==1 and not render.use_border, 'wrong pixel aspect or render crop')
    phase('frame_begin')
    scene.frame_set(74,subframe=0.0)
    dg=bpy.context.evaluated_depsgraph_get()
    require(dg.mode=='VIEWPORT' and scene.frame_current==74 and scene.frame_subframe==0 and
            bpy.context.view_layer==layer and scene.camera==camera, 'unexpected pose/view state')
    phase('depsgraph_end')
    cam=camera.evaluated_get(dg)
    require(cam and cam.type=='CAMERA' and cam.original==camera, 'evaluated PO camera differs')
    trunk=scene.objects[root_name]
    require(trunk.get('source_organ_id',ROOT_ID)==ROOT_ID,'wrong original Maple root organ')
    require(scene.unit_settings.scale_length == 1.0, 'review native unit scale')
    render, source_camera = scene.render, cam.data
    coords = {'basis':'Blender/native XYZ z-up', 'units':'m', 'matrix_layout':'row-major',
              'renderer_basis_adapter':'(x,y,z)->(x,z,-y); do not rescale individual stages',
              'origin':'shared exact Blender origin-scene world zero, not a newly inferred root collar'}
    m = {'schema':'maple-r10-po-origin-stage-capture-v1','frame':frame,'stage':FRAMES[frame],
         'scene':scene.name,'view_layer':bpy.context.view_layer.name,'source_sha256':PIN,
         'depsgraph':dg.mode,'authority_text_sha256':[GUIDE_SHA,WITNESS_SHA],'timeline_marker':MARKER, 'coordinates':coords, 'prototype_table':[],
         'exclusions':['not RENDER-level modifiers', 'no native material nodes/textures or baked appearance',
                       'environment, seed husk, loose/dry litter, closure marks and explanatory section meshes not exported; complete original portrait layer is evaluated', 'native source camera and organ animation at f74, no reconstructed tween'],
         'camera':{'name':cam.original.name,'type':source_camera.type,
                   'world_matrix':matrix(cam.matrix_world),
                   'projection_matrix':matrix(cam.calc_matrix_camera(
                       dg,x=render.resolution_x,y=render.resolution_y,
                       scale_x=render.pixel_aspect_x,scale_y=render.pixel_aspect_y)),
                   'raster':[render.resolution_x,render.resolution_y]},
         'trunk_original_id':ROOT_ID, 'trunk_world_matrix':matrix(trunk.evaluated_get(dg).matrix_world)}
    projection=cam.calc_matrix_camera(dg,x=render.resolution_x,y=render.resolution_y,scale_x=render.pixel_aspect_x,scale_y=render.pixel_aspect_y)
    camera_view=cam.matrix_world.normalized().inverted()
    vp=projection@camera_view
    in_profile=[]; plant_live=0; plant_wood=0
    expanded_bound = encoded_records = 0
    mesh_instances = direct = trunk_hits = 0
    ids, cache, other = set(), {}, {}
    seen_native_instances = inspected = 0
    active=set()
    omitted={}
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
                inspected+=1
                require(inspected<=80000,'native depsgraph row census cap')
                ob=it.object
                ancestor0=it.parent
                owner_name=ob.original.name
                parent_name=ancestor0.original.name if ancestor0 else None
                instance=bool(it.is_instance)
                if owner_name not in roster and (not instance or parent_name not in roster):continue
                cls=roster.get(owner_name,roster.get(parent_name))
                seen_native_instances+=int(instance)
                if not it.show_self:
                    actor_filters["show_self"] += 1
                    if not instance: omitted[owner_name]="show_self"
                    continue
                if not ob.visible_camera or ob.hide_render:
                    actor_filters["camera_or_render_hide"] += 1
                    if not instance: omitted[owner_name]="authored_hide"
                    continue
                require(ob.type=='MESH','unexpected camera-eligible plant non-mesh')
                geom = ob.data
                require(geom is not None,'mesh record missing evaluated data')
                address=geom.as_pointer()
                if address not in cache: geom.calc_loop_triangles()
                if not geom.vertices or not geom.polygons or (address not in cache and not any(t.area>0 for t in geom.loop_triangles)):
                    actor_filters["empty"] += 1
                    if not instance: omitted[owner_name]="empty_or_degenerate_at_stage"
                    continue
                owner = label(ob)
                ancestor = label(it.parent) if instance else None
                pid = [int(x) for x in it.persistent_id] if instance else None
                bound_key = tuple(owner),tuple(ancestor or ()),tuple(pid or ())
                require(bound_key not in ids, f'nonunique original actor {bound_key}')
                ids.add(bound_key)
                dw = matrix(it.matrix_world)
                original=ob.original
                source_id=original.get('source_organ_id')
                source_parent=original.get('source_parent_id')
                if not instance:active.add(owner_name)
                if cls!='subgrade-root':
                    plant_live+=int(cls=='foliage');plant_wood+=int(cls in ('inherited-shaft','growing-tip','fork-shoulder'))
                    for cxyz in ob.bound_box:
                        loc=vp@it.matrix_world@Vector((*cxyz,1.))
                        require(math.isfinite(loc.w) and loc.w>0,'plant behind original PO camera')
                        in_profile.append((loc.x/loc.w,loc.y/loc.w,loc.z/loc.w))
                require(len(in_profile)<=INSTANCE_CAP*8,'plant corner capture cap')
                # Pointer only deduplicates the very same evaluated Mesh in this fixed depsgraph.
                # Never dedupe matching names or infer object-level material override.
                address = geom.as_pointer()
                if address not in cache:
                    mesh_i = len(cache)
                    require(mesh_i<96,'unique evaluated prototype cap')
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
                       'native_role':cls,'source_organ_id':source_id,'source_parent_id':source_parent,
                       'mesh':cache[address],'matrix_world':dw,'effective_slots':materials}
                packed_rows += encoded(row)+b'\n'
                mesh_instances += int(instance); direct += int(not instance)
                trunk_hits += int(not instance and owner[0]==root_name)
                require(direct+mesh_instances <= INSTANCE_CAP and len(packed_rows) <= CAP, 'actor cap')
            require(trunk_hits == 1 and direct > 0, 'no unique evaluated source trunk captured')
            require(plant_live>=2 and plant_wood>0 and mandatory<=active,'missing live shaft, radicle or opposing cotyledons')
            m['plant_members']={'authored_collections':COLS,'saved_count':len(roster),'camera_eligible_nondegenerate_direct':sorted(active),
                                'direct_omissions':omitted,'absent_from_direct_iterator':sorted(roster.keys()-active-omitted.keys()),
                                'all_native_iterator_rows_scanned':inspected}
            require(in_profile and all(all(math.isfinite(v) for v in p) for p in in_profile),'plant camera footprint missing')
            lo=[min(p[k] for p in in_profile) for k in range(3)]
            hi=[max(p[k] for p in in_profile) for k in range(3)]
            require(all(lo[k]>=-.96 and hi[k]<=.96 for k in range(2)) and lo[2]>=-1 and hi[2]<=1,
                    'exact original camera does not frame the whole plant; no recrop override')
            m['whole_plant_scope']={'camera_eligible_foliage':plant_live,'camera_eligible_shaft_tip':plant_wood,
                 'conservative_evaluated_mesh_aabb_ndc':[lo,hi],'framing_guard':'2% each edge; no crop or camera change',
                 'site_note':'Above-grade plant bounds only, with original roots archived separately from framing. No measured occlusion, soil contact, mounted-surface intersection or rendered appearance.'}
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
