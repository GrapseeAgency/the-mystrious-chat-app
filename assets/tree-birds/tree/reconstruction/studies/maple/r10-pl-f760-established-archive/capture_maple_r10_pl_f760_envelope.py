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
import numpy as np

import bpy

PIN = '6f0cb704f9a9e36c4ec14cfac36fa57bee022b578bcfd5ada8077f1d9c0304c3'
SIZE = 104018052
SCENE = 'Maple | Between the Lobes'
ROOT_ID = '1c73bbb2b483902c68e1709e'
FRAMES = {760:'Follow the rising shoot; exact PL authored lens knot'}
LAYER='Whole maple portrait'
RIG='Still Under the Sky | PL · The whole maple in portrait · 390 '
FLOOR='Still Under the Sky | Whole maple portrait floor extension'
GUIDE_SHA='28d70d4528b481c73ee867d7048d435e5e7667e7c34e8c76cd448eb6347ad4d0'
WITNESS_SHA='9be4d9716ad7dacd6a5ffa4a7e19c72fcbcd1a9fc2581c584aa64928d008bd8f'
LENS=3.0553941757876206
EXACT={
  'Acer | renewal on source sockets':'living-foliage-station',
  'Acer | young leaf pairs · original node stations':'living-foliage-station',
  'Acer | sheltered lateral fans':'living-foliage-station',
  'Acer | Opposite pairs · pendant bough':'living-foliage-station',
  'Kaede | pendant terminal fans':'living-foliage-station',
  'Kaede | fine paired mounts':'plant-mount-tissue',
  'Kaede | paired samaras':'plant-reproductive',
  'Acer | Pendant bough and low sprays':'plant-wood',
  'Cambium | fluted collar · occluded scars':'plant-wood',
}
EXACT.update({f'Acer | cohort stations {i}':'living-foliage-station' for i in range(1,5)})
PROTOTYPES={f'Leaf · seven lobes · {i:02d}' for i in range(19)}
COVERAGE={
 'Source woody axes':'plant-wood',
 'Editable leaf organs':'living-foliage',
 'Recorded compact buds':'bud-tissue',
 'Permanent leaf scars':'scar-tissue',
 '05 | Annual extensions · four flushes':'plant-wood',
 '17 | Laterals in the light':'plant-wood',
 '26 | Opposite · where the twig thickens':'plant-mount-tissue',
 '29 | After the Rain · wood from last year’s buds':'plant-continuation',
 '32 | Under Silver Wood · the next branch order':'plant-continuation',
}
CORE_FOLIAGE={'living-foliage','living-foliage-station'}
CORE_WOOD={'plant-wood','plant-continuation'}
BURIED_TIPS='Acer | buttress roots · 8 buried tips'
MODES={'profile-envelope','archival-geometry'}
ENVELOPE_CACHE_CAP=24*1024**2
ENVELOPE_POINT_CAP=12000000
# Proposed trial bound; not authorization to alter earlier process limits.
CAP = 32 * 1024**2
INSTANCE_CAP = 4000
RECORD_CAP = 96 * 1024**2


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


class SurfaceEnvelope:
    # Exact triangle-surface envelope under the original orthographic product,
    # outward-padded for matrix arithmetic. No silhouette rasterization, no clips.
    def __init__(self, proj, view):
        self.p=self.affine(proj)
        self.v=self.affine(view)
        self.pv=self.p @ self.v
        self.abs_pv=np.abs(self.p) @ np.abs(self.v)
        self.prototypes={}
        self.cache_bytes=0
        self.eval_points=0
        self.subgrade_rows=0
        self.bounds={}
        self.counts={}

    @staticmethod
    def affine(flat):
        a=np.asarray(flat,dtype=np.float64).reshape(4,4)
        require(np.isfinite(a).all() and np.max(np.abs(a))<=1.e6 and
                np.array_equal(a[3],(0.,0.,0.,1.)), 'invalid or non-affine orthographic transform')
        return a

    def register(self, key, f32, corners_i32, face_tri_corners_i32):
        require(len(f32)%12==0 and len(corners_i32)%4==0 and len(face_tri_corners_i32)%12==0,
                'native topology stream byte layout')
        xyz=np.frombuffer(f32,dtype='<f4').reshape(-1,3)
        cv=np.frombuffer(corners_i32,dtype='<i4')
        t=np.frombuffer(face_tri_corners_i32,dtype='<i4')
        require(len(xyz)>0 and len(cv)>0 and len(t)>0 and int(t.min())>=0 and int(t.max())<len(cv)
                and int(cv.min())>=0 and int(cv.max())<len(xyz),'invalid native topology indices for envelope')
        native_used=np.unique(cv[t])
        prospective=len(native_used)*24+8*24
        require(self.cache_bytes+prospective<=ENVELOPE_CACHE_CAP,'exact envelope vertex cache cap')
        points=xyz[native_used].astype(np.float64)
        a,b=xyz.min(axis=0),xyz.max(axis=0)
        aabb=np.array([(x,y,z) for x in (a[0],b[0]) for y in (a[1],b[1]) for z in (a[2],b[2])],dtype=np.float64)
        qmax=np.maximum(np.abs(a),np.abs(b)).astype(np.float64)
        require(np.isfinite(points).all() and np.isfinite(qmax).all() and np.max(qmax)<=1.e6,
                'invalid native geometry coordinates for envelope')
        self.prototypes[key]=(points,aabb,np.r_[qmax,1.])
        self.cache_bytes+=prospective

    def accumulate(self,key,world,subgrade_name_only):
        points,aabb,sizes=self.prototypes[key]
        self.eval_points+=len(points)
        require(self.eval_points<=ENVELOPE_POINT_CAP,'exact envelope evaluated vertex work cap')
        w=self.affine(world)
        q=self.pv @ w
        # A conservative numerical envelope for the absolute sum of the exact terms
        # in P*V*M*[x,y,z,1]. 128*epsilon exceeds the accumulated float64 product/
        # sum error for these bounded four-term affine computations; force outward
        # rounding also for the aggregate extrema. The tiny floor covers small sums.
        term_bound=(self.abs_pv @ np.abs(w) @ sizes)[:3]
        pad=np.nextafter(np.maximum(1.e-12,(128*np.finfo(np.float64).eps)*term_bound),np.inf)
        require(np.isfinite(pad).all() and np.max(pad)<=1.e-6,'unusable numeric certificate')
        lohi=self.extrema(points,q,pad)
        self.include('all_admitted_triangle_surfaces',lohi)
        self.include('reference_aabb_from_same_native_stream',self.extrema(aabb,q,pad))
        if subgrade_name_only:
            self.subgrade_rows+=1
        else:
            self.include('abovegrade_organ_label_advisory',lohi)

    @staticmethod
    def extrema(points,q,pad):
        xyz=points @ q[:3,:3].T+q[:3,3]
        require(np.isfinite(xyz).all(),'nonfinite projected evaluated surface')
        raw=np.stack((xyz.min(axis=0),xyz.max(axis=0)))
        outward=np.stack((np.nextafter(raw[0]-pad,-np.inf),np.nextafter(raw[1]+pad,np.inf)))
        return np.stack((raw,outward))

    def include(self,group,b):
        self.counts[group]=self.counts.get(group,0)+1
        if group not in self.bounds:self.bounds[group]=b
        else:
            cur=self.bounds[group]
            cur[:,0,:]=np.minimum(cur[:,0,:],b[:,0,:])
            cur[:,1,:]=np.maximum(cur[:,1,:],b[:,1,:])

    def result(self):
        surface=self.bounds['all_admitted_triangle_surfaces']
        reference=self.bounds['reference_aabb_from_same_native_stream']
        # Each original triangle lies in the corresponding AABB; allow only bounded
        # machine rounding in this sanity comparison, not in the acceptance gate.
        require(np.all(surface[0,0]+1.e-10>=reference[0,0]) and
                np.all(surface[0,1]-1.e-10<=reference[0,1]),'surface unexpectedly outside common-source AABB')
        low,high=surface[1]
        allowed=np.array([.96,.96,1.])
        return {'within_original_gate':bool(np.all(low>=-allowed) and np.all(high<=allowed)),
                'bounds':{n:{'nominal_ndc':b[0].tolist(),'outward_ndc':b[1].tolist(),'actor_rows':self.counts[n]}
                          for n,b in self.bounds.items()},
                'evaluated_indexed_points':self.eval_points,'named_buried_tip_rows':self.subgrade_rows,
                'limit_xy':.96,'limit_z':1.0}


def phase(name):
    print('PROFILE_CAPTURE_PHASE '+json.dumps({'stage':760,'phase':name}),flush=True)


def packed(name, sha):
    t=bpy.data.texts.get(name)
    require(t is not None,'missing author text')
    data='\n'.join(b.body for b in t.lines)
    require(hashlib.sha256(data.encode()).hexdigest()==sha,'author text digest differs')
    return data


def plant_role(name, membership):
    if name in EXACT:return EXACT[name]
    if name.startswith('Silver branch | '):return 'plant-wood'
    if name.startswith('Winter bud | '):return 'bud-tissue'
    return membership.get(name)


def run():
    argv=sys.argv[sys.argv.index('--')+1:]
    require(len(argv)==4 and argv[3] in MODES,'usage: -- <pinned-master> 760 <new-meshzip> <profile-envelope|archival-geometry>')
    mode=argv[3]
    frame=int(argv[1]);target=Path(argv[2]);partial=target.with_suffix(target.suffix+'.partial')
    require(frame==760 and not target.exists() and not partial.exists(),'stage or output path')
    require(bpy.app.version==(4,3,2) and not bpy.data.filepath,'wrong Blender or factory scope')
    src=Path(argv[0]).resolve(strict=True)
    require(src.stat().st_size==SIZE,'wrong master size')
    with src.open('rb') as f:
        require(hashlib.file_digest(f,'sha256').hexdigest()==PIN,'wrong master SHA')
    phase('load_begin')
    require(bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=True,use_scripts=False)=={'FINISHED'},'cannot open exact original')
    require(Path(bpy.data.filepath).resolve()==src,'opened wrong input')
    phase('load_end')
    guide=packed('Still Under the Sky | Start here',GUIDE_SHA)
    w=json.loads(packed('Still Under the Sky | Witness ledger',WITNESS_SHA))['portrait']
    require(w['whole']==RIG and w['size']==[390,844] and w['poses']['760']['lens']==LENS
            and any((q['scene'],q['layer'],q['name_of_collection'])==(SCENE,LAYER,FLOOR) for q in w['portrait_layers'])
            and 'To render PL, enable the Whole maple portrait layer' in guide,'wrong author PL authority')
    scene=bpy.data.scenes[SCENE];layer=scene.view_layers[LAYER];rn=scene.render
    require(scene.camera and scene.camera.name=='F · From the first fork'
            and (scene.frame_start,scene.frame_end,rn.resolution_x,rn.resolution_y,rn.resolution_percentage)==(1,3120,1344,1008,100)
            and not any(m.camera for m in scene.timeline_markers),'unexpected original landscape defaults')
    require(any(m.frame==744 and m.name=='Follow the rising shoot' for m in scene.timeline_markers),'wrong source scene stage')
    lc=layer.layer_collection.children
    require(lc.get(FLOOR) and not lc[FLOOR].exclude,'wrong original PL layer')
    membership={}
    # Resolve classes in exact original IDs and original native collections. The complete graph is still evaluated.
    for label0,role in COVERAGE.items():
        col=bpy.data.collections.get(label0)
        require(col is not None and col.library is None,'missing original plant collection')
        for ob in col.objects:
            require(ob.name not in membership,'ambiguous direct plant collection')
            membership[ob.name]=role
    require(sum(x=='plant-wood' for x in membership.values())>=3381 and
            sum(x=='living-foliage' for x in membership.values())==3678,'wrong raw woody or leaf lineage count')
    require(all(scene.objects.get(k) for k in EXACT if k.startswith('Acer |')) and
            all(bpy.data.objects.get(k) for k in PROTOTYPES),'missing original station or leaf library')
    camera=scene.objects.get(RIG)
    require(camera and camera.type=='CAMERA' and camera.data.type=='ORTHO' and
            camera.animation_data and camera.data.animation_data,'wrong original PL camera')
    bpy.context.window.scene=scene
    bpy.context.window.view_layer=layer
    layer.use=True
    scene.camera=camera
    rn.resolution_x,rn.resolution_y,rn.resolution_percentage=390,844,100
    require(rn.pixel_aspect_x==rn.pixel_aspect_y==1 and not rn.use_border,'original PL pixel aspect/crop gate')
    phase('frame_begin')
    scene.frame_set(760,subframe=0.0)
    dg=bpy.context.evaluated_depsgraph_get()
    require(dg.mode=='VIEWPORT' and scene.frame_current==760 and scene.frame_subframe==0 and
            bpy.context.view_layer==layer and scene.camera==camera,'wrong exact PL pose/view')
    phase('depsgraph_end')
    cam=camera.evaluated_get(dg)
    require(cam and cam.original==camera and abs(cam.data.ortho_scale-LENS)<1e-6,'author native PL knot mismatch')
    trunk=scene.objects.get('Wood '+ROOT_ID)
    require(trunk and membership.get(trunk.name)=='plant-wood' and trunk.get('source_organ_id',ROOT_ID)==ROOT_ID,
            'wrong inherited Maple root organ')
    require(scene.unit_settings.scale_length == 1.0, 'review native unit scale')
    render, source_camera = scene.render, cam.data
    coords = {'basis':'Blender/native XYZ z-up', 'units':'m', 'matrix_layout':'row-major',
              'renderer_basis_adapter':'(x,y,z)->(x,z,-y); do not rescale individual stages',
              'origin':'shared exact Blender main-scene world zero, not a newly inferred root collar'}
    m = {'schema':'maple-r10-pl-stage-capture-v2','product':mode,'frame':frame,'stage':FRAMES[frame],
         'scene':scene.name,'view_layer':bpy.context.view_layer.name,'source_sha256':PIN,
         'depsgraph':dg.mode,'authority_text_sha256':[GUIDE_SHA,WITNESS_SHA],'author_lens_ortho_key':LENS, 'coordinates':coords, 'prototype_table':[],
         'exclusions':['not RENDER-level modifiers', 'no native material nodes/textures or baked appearance',
                       'scenery, birds, fallen organs and unknown cohorts are not substituted for the established wood and its scoped native canopy', 'no age or pose interpolation'],
         'camera':{'name':cam.original.name,'type':source_camera.type,
                   'world_matrix':matrix(cam.matrix_world),
                   'projection_matrix':matrix(cam.calc_matrix_camera(
                       dg,x=render.resolution_x,y=render.resolution_y,
                       scale_x=render.pixel_aspect_x,scale_y=render.pixel_aspect_y)),
                   'raster':[render.resolution_x,render.resolution_y]},
         'trunk_original_id':ROOT_ID, 'trunk_world_matrix':matrix(trunk.evaluated_get(dg).matrix_world)}
    projection=cam.calc_matrix_camera(dg,x=render.resolution_x,y=render.resolution_y,scale_x=render.pixel_aspect_x,scale_y=render.pixel_aspect_y)
    camera_view=cam.matrix_world.normalized().inverted()
    m['camera']['world_to_camera_matrix']=matrix(camera_view)
    envelope=SurfaceEnvelope(matrix(projection),matrix(camera_view))
    plant_live=0; plant_wood=0
    expanded_bound = encoded_records = 0
    mesh_instances = direct = trunk_hits = 0
    ids, cache, other = set(), {}, {}
    seen_native_instances = scanned = 0
    counts_by_role={}
    ambiguous_plant=[]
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
                scanned+=1
                require(scanned<=140000,'complete native layer iterator row bound')
                ob=it.object
                instance=bool(it.is_instance)
                name=ob.original.name
                source_carrier=it.parent
                cn=source_carrier.original.name if instance and source_carrier else None
                role0=plant_role(name,membership)
                cr=plant_role(cn,membership) if cn else None
                if instance and name in PROTOTYPES:
                    role0='living-foliage' if cr in CORE_FOLIAGE else None
                elif instance and cr is not None:
                    # Source lineage is the admitted original owner; per-occurrence ID and prototype remain separate.
                    role0=cr
                elif not instance and name in PROTOTYPES:
                    role0=None
                if role0 is None:
                    looks_plant=bool(name.startswith(('Wood ','Leaf ','Lateral | ','source-scar ','source-bud ')) or
                        (instance and name in PROTOTYPES and cn and not cn.startswith(('Garden |','Clearing |','Under the keys |'))))
                    if looks_plant and ob.type=='MESH' and it.show_self and ob.visible_camera and not ob.hide_render and ob.data.polygons:
                        require(len(ambiguous_plant)<16,'too many unclassified source-like meshes')
                        ambiguous_plant.append([name,cn])
                    continue
                seen_native_instances+=int(instance)
                if not it.show_self:
                    actor_filters["show_self"] += 1
                    continue
                if not ob.visible_camera or ob.hide_render:
                    actor_filters["camera_or_render_hide"] += 1
                    continue
                require(ob.type=='MESH','unsupported active native plant type')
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
                original=ob.original
                source_id=original.get('source_organ_id')
                source_parent=original.get('source_parent_id')
                cls=role0
                counts_by_role[cls]=counts_by_role.get(cls,0)+1
                # No terrain camera bound. The actual selected wood/foliage/tissue comes from one graph.
                plant_live+=int(cls in CORE_FOLIAGE)
                plant_wood+=int(cls in CORE_WOOD)
                # Pointer only deduplicates the very same evaluated Mesh in this fixed depsgraph.
                # Never dedupe matching names or infer object-level material override.
                address = geom.as_pointer()
                if address not in cache:
                    mesh_i = len(cache)
                    require(mesh_i<2400,'unique evaluated prototype cap')
                    cache[address] = mesh_i
                    geom.calc_loop_triangles()
                    stem = f'mesh/{mesh_i}/'
                    corner_domain = geom.corner_normals
                    require(len(corner_domain)==len(geom.loops), 'missing evaluated normals')
                    n = len(geom.loop_triangles)
                    positions=numeric(geom.vertices,'co',3,'f')
                    corners=numeric(geom.loops,'vertex_index',1,'i')
                    triangles=numeric(geom.loop_triangles,'loops',3,'i')
                    envelope.register(address,positions,corners,triangles)
                    files = {
                        'xyz_f32':write(stem+'position.f32',positions),
                        'corner_vertex_i32':write(stem+'corner_vertex.i32',corners),
                        'corner_normal_f32':write(stem+'corner_normal.f32',numeric(corner_domain,'vector',3,'f')),
                        'triangle_corner_i32':write(stem+'triangle_corner.i32',triangles),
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
                envelope.accumulate(address,dw,name==BURIED_TIPS or cn==BURIED_TIPS)
                materials = [[slot.link,label(slot.material)] for slot in ob.material_slots]
                row = {'object':owner,'source_carrier':ancestor,'persistent_id':pid,
                       'native_role':cls,'source_organ_id':source_id,'source_parent_id':source_parent,
                       'mesh':cache[address],'matrix_world':dw,'effective_slots':materials}
                packed_rows += encoded(row)+b'\n'
                mesh_instances += int(instance); direct += int(not instance)
                trunk_hits += int(not instance and owner[0]=='Wood '+ROOT_ID)
                require(direct+mesh_instances <= INSTANCE_CAP and len(packed_rows) <= CAP, 'actor cap')
            require(trunk_hits == 1 and direct > 0, 'no unique evaluated source trunk captured')
            require(not ambiguous_plant,'unclassified camera-eligible original wood or leaf occurrence')
            require(plant_live>0 and plant_wood>1 and mesh_instances>0,'missing scoped original evaluated wood or foliage')
            metric=envelope.result()
            print('PL_F760_ENVELOPE_DIAGNOSTIC '+json.dumps(metric,allow_nan=False,sort_keys=True),flush=True)
            if mode=='profile-envelope':
                require(metric['within_original_gate'],'exact native triangle surfaces fail unchanged PL envelope margins')
            m['whole_plant_scope']={'admitted_foliage_occurrences':plant_live,'admitted_wood_occurrences':plant_wood,
                 'counts_by_original_roles':counts_by_role,'native_rows_scanned':scanned,
                 'framing_claim':'original PL exact admitted triangle surfaces fit' if mode=='profile-envelope' else 'archival geometry only; not a PL framing qualification',
                 'envelope':metric,
                 'site_note':'No clipping or culling added. All admitted original triangle surfaces drive acceptance, including named buried tips. Advisory organ-label bounds exclude only the explicitly named buried-tip group and do not prove terrain/occlusion. No scenery, soil contact, attachment intersections, shader/visual parity or application claim.'}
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
        print('PL_F760_GEOMETRY_STAGE',mode,frame,target.stat().st_size,sealed,m['roster'],flush=True)
    finally:
        partial.unlink(missing_ok=True)


if __name__ == '__main__':
    run()
