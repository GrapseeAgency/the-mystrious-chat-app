"""Exact detached slot 15 from R11, with slot 08 as non-output native control."""
import hashlib,json,resource,sys
from pathlib import Path
from mathutils import Matrix
import bpy
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from guard import seat_guard
from native_helpers import (coords,tris,public_attrs,point_arrays,bmesh_boundary,
  material_record,require,ARCHIVE,STAGED_FRAME)
D=bpy.data
SLOTS=(8,15)
OUTPUT_SLOT=15
MORPH={8:7,15:7}
LINEAGE_08='cd1fc09101ea82b6d40ebfca'
ACTIVE_SOURCE_OCCURRENCES=1692
ACTIVE_SOURCE_TRIS=11854152
ACTIVE_SOURCE_EVAL_NAME='Editable prototype 15 area64.001'
LABEL='Maple | Five and Seven reconstruction'
MATS=('Maple | At the Leaf Seat · Herbaceous stalk cuticle',
      'Maple | At the Leaf Seat · Lamina at the vascular fan',
      'Petiole • brick green','Side Veins | short tawny hairs')
FIELDS=('bl_fibre','bl_mix','bl_remaining','bl_source','palmate_ray','seat_local_annual',
        'sv_bands','sv_curve','sv_path','sv_relief','sv_slot','sv_surface')
ARCH_BLOB='dfd0836dffa50cb7ebb8ff1be839072fd83966c5'
BIN='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
def fsha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ds(a):return hashlib.sha256(a.tobytes()).hexdigest()
def flags(m,t):
    val=np.empty(len(m.polygons),dtype=np.bool_);m.polygons.foreach_get('use_smooth',val)
    idx=np.empty(len(t),dtype=np.int32);m.loop_triangles.foreach_get('polygon_index',idx)
    return val[idx]
def primitive_array(m):
    v=coords(m);t,mi=tris(m)
    return dict(xyz=v,tri=t,mat=mi,smooth=flags(m,t))
def value(v):
    if v is None or isinstance(v,(str,bool,int,float)):return v
    if isinstance(v,bpy.types.ID):return [v.bl_rna.identifier,v.name]
    try:return [value(q) for q in list(v)]
    except(TypeError,ValueError):return str(type(v))
def graph_details(mats):
    def graph(g, path):
        if not g:return None
        require(g.as_pointer() not in path,('recursive native shader',g.name))
        sub=[]
        for n in g.nodes:
            ng=getattr(n,'node_tree',None)
            ed=[(s.identifier,s.is_linked,value(getattr(s,'default_value',None))) for s in n.inputs]
            special=[(k,value(getattr(n,k))) for k in ('attribute_name','operation','blend_type','interpolation','space','extension','projection','uv_map','image') if hasattr(n,k)]
            if getattr(n,'color_ramp',None):
                r=n.color_ramp;special.append(('ramp',[r.interpolation,[(x.position,list(x.color))for x in r.elements]]))
            sub.append((n.name,n.bl_idname,n.mute,ed,special,graph(ng,path|{g.as_pointer()}) if ng else None))
        links=[(l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in g.links]
        ad=g.animation_data
        ap=[]
        if ad and ad.action:
            for c in ad.action.fcurves:
                ap.append((c.data_path,c.array_index,c.extrapolation,[(list(k.co),list(k.handle_left),list(k.handle_right),k.interpolation)for k in c.keyframe_points]))
        return [g.name,sub,links,ap]
    return {m.name:hashlib.sha256(json.dumps(graph(m.node_tree,set()),sort_keys=True,ensure_ascii=False).encode()).hexdigest()for m in mats}
def named(s):return f'Leaf · seven lobes · {s:02}'
def resultname(s):return f'Maple R11 | summer leaf {s:02} · {MORPH[s]} lobes · seat-locked LOD'
def native(arc,control):
    require(arc.stat().st_size==104056687 and fsha(arc)==ARCHIVE,'exact R11 archive only')
    s=bpy.context.scene
    for o in list(s.objects):D.objects.remove(o,do_unlink=True)
    with D.libraries.load(str(arc),link=False) as (src,dst):
        want=[named(x) for x in SLOTS]
        require(all(n in src.objects for n in want) and LABEL in src.texts,'exact native prototype/ledger absent')
        dst.objects=want;dst.texts=[LABEL]
    inventory=dict(scenes=len(D.scenes),objects=len(D.objects),meshes=len(D.meshes),
        nodes=sum(len(g.nodes)for g in D.node_groups),mesh_vertices=sum(len(m.vertices) for m in D.meshes),
        peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    require(inventory['scenes']==1 and len(SLOTS)<=inventory['objects']<=6 and inventory['mesh_vertices']<25000 and
        inventory['peak_rss_kib']<2400000 and inventory['nodes']<4000,('whole-scene/unbounded or extra object dependency',inventory))
    # Attachment-only append exposed two small exact dependencies. Authorize
    # no object unless it is the actual pointer in the native modifier tree
    # (or parent), not a guessed catalog name.
    primary={D.objects[named(i)] for i in SLOTS}
    linked=set(primary); todo=list(primary)
    while todo:
        item=todo.pop()
        refs={item.parent} if item.parent else set()
        trees=[m.node_group for m in item.modifiers if m.type=='NODES' and m.node_group]
        seen=set()
        while trees:
            g=trees.pop()
            if g in seen:continue
            seen.add(g)
            for n in g.nodes:
                t=getattr(n,'node_tree',None)
                if t:trees.append(t)
                for k in n.inputs:
                    z=getattr(k,'default_value',None)
                    if isinstance(z,bpy.types.Object):refs.add(z)
                    require(not isinstance(z,bpy.types.Collection),('unexpected collection pointer',g.name,n.name))
        for z in refs-linked:
            require(z.type in ('EMPTY','MESH','CURVE'),('unsupported support',z.name,z.type))
            linked.add(z);todo.append(z)
    # Material/object or other dependency may be imported and never needed for
    # geo evaluation; only actual graph inputs are linked to the detached scene.
    inventory['actual_linked_essential_supports']=sorted(x.name for x in linked-primary)
    inventory['unlinked_transitive_objects']=sorted(x.name for x in set(D.objects)-linked)
    print('EXACT_PROTOTYPE_APPEND',inventory,flush=True)
    for x in linked-primary:s.collection.objects.link(x)
    x=json.loads(D.texts[LABEL].as_string())
    require(x['five_lobed_indices']==[1,4,7,11,14,17] and all(i in x['seven_lobed_indices'] for i in SLOTS),'native lobe ledger mismatch')
    setup=json.loads((out/'stored-scene-clock.json').read_text())['Maple | Between the Lobes']
    require(setup=={'cfra':1,'framapto':100,'framelen':1.,'frs_sec':18,'frs_sec_base':1.,
          'size':100,'xasp':1.,'xsch':1344,'yasp':1.,'ysch':1008},'exact source clock record required')
    r=s.render
    r.fps=setup['frs_sec'];r.fps_base=setup['frs_sec_base']
    r.resolution_x=setup['xsch'];r.resolution_y=setup['ysch']
    r.resolution_percentage=setup['size'];r.pixel_aspect_x=setup['xasp'];r.pixel_aspect_y=setup['yasp']
    r.frame_map_old=100;r.frame_map_new=setup['framapto']
    for slot in SLOTS:
        o=D.objects[named(slot)]
        inherited=o.get('inherited_from')
        require(isinstance(inherited,str) and len(inherited)==24 and all(c in '0123456789abcdef' for c in inherited)
                and (inherited==LINEAGE_08 if slot==8 else inherited!=LINEAGE_08),('exact stored prototype lineage invalid',slot,inherited))
        require(o.type=='MESH' and o.parent is None and o.data.name.startswith(f'Editable prototype {slot} area64') and
             [m.name for m in o.modifiers]==['Side Veins | petiole to the last tooth','Between the Lobes | Follow the same stalk and blade'],
             (o.name,o.data.name,'native prototype lineage or deformers drift'))
        s.collection.objects.link(o)
        o.hide_set(False)
        # Palette objects are hidden from rendering in the master by design.
        # Viewport is evaluated only in this detached scratch context.
        o.hide_viewport=False
    s.frame_set(STAGED_FRAME)
    bpy.context.view_layer.update()
    d=bpy.context.evaluated_depsgraph_get()
    extracted={}
    for slot in SLOTS:
        o=D.objects[named(slot)];e=o.evaluated_get(d)
        m=D.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=d)
        require(m is not None and not m.has_custom_normals and m.shape_keys is None and not m.uv_layers,'unsupported authored normals/shape/uv field')
        a=primitive_array(m);p,t,mi=a['xyz'],a['tri'],a['mat']
        meta=public_attrs(m);data=point_arrays(m,meta)
        require(len(p)==3965 and len(t)==7006 and sorted(data)==list(FIELDS) and bmesh_boundary(m)==876 and
                all(d=='POINT' and ty in ('FLOAT_VECTOR','FLOAT') for d,ty in meta.values()),(slot,'topology or field drift',len(p),len(t),meta))
        require(tuple(ma.name for ma in m.materials)==MATS and set(np.unique(mi))=={0,1,3},'source native material indexes drift')
        require(np.array_equal(np.bincount(mi,minlength=4),[294,6624,0,88]),'stalk/lamina/hair topology drift')
        mat=material_record(tuple(m.materials));mat_deep=graph_details(tuple(m.materials))
        aux_sha=CONTROL_MATERIAL_SHA
        if slot==OUTPUT_SLOT:
            ref=r_control=extracted[8]
            require(not np.array_equal(p,ref[2]['xyz']) and not np.array_equal(data['palmate_ray'],ref[2]['field_palmate_ray']),
                    'slot15 is not geometrically distinct from the exact live slot08 control')
            reference=ref[2]['xyz'].astype(float)
            same_ids_delta=np.linalg.norm(p.astype(float)-reference,axis=1)
            difference=dict(native_vertex_count=len(p),different_coordinate_rows=int(np.count_nonzero(np.any(p!=reference,axis=1))),
                 vertex_id_comparison_max_delta_local=float(same_ids_delta.max()),
                 source_major_span_local=[float(v) for v in np.ptp(p,axis=0)],
                 exact_live_bookkeeping=dict(source_object=named(slot),evaluated_mesh=ACTIVE_SOURCE_EVAL_NAME,
                    captured_published_occurrences=ACTIVE_SOURCE_OCCURRENCES,source_expanded_triangles=ACTIVE_SOURCE_TRIS,
                    population_receipt_commit='58f34da0265829d90e5ed556e319acd312a52c31'),
                 caveat='Distinct source form of same seven-lobed morphology. Selective graph does not recensus live owners, occlusion, or seasonal placement.')
        else:difference=None
        require(mat_deep==aux_sha,('material inputs/action definitions drift from verified 04/08 comparator',slot))
        objkeys={k:value(o[k]) for k in o.keys() if k!='_RNA_UI'}
        arr={**a,**{'field_'+n:v for n,v in data.items()}}
        if slot==8:
            require(fsha(control)=='0236c9e6d62ad4bd026d8ff979351d869216aed6b49fcd91aae2117753cdc599','wrong exact prior f2897 slot08 comparator')
            with np.load(control,allow_pickle=False) as z:
                delta={k:dict(same_shape=z[k].shape==arr[k].shape,
                       unequal=int(np.count_nonzero(z[k]!=arr[k])),
                       max_abs=float(np.max(np.abs(z[k].astype(float)-arr[k].astype(float))))) for k in z.files if k in arr and z[k].shape==arr[k].shape}
                require(all(k in arr and np.array_equal(z[k],arr[k])for k in z.files),('isolated slot08 not exact native f2897 witness',delta))
        prior_material=control.with_name('slot08-source.receipt.json')
        with prior_material.open() as f: prior=json.load(f)
        require(mat==prior['source_materials'],'isolated material graph/clock mismatches on actual evaluated control')
        record=dict(slot=slot,lobes=MORPH[slot],prototype_name=o.name,source_mesh_name=o.data.name,
              source_frozen_frame=STAGED_FRAME,source_sha256=ARCHIVE,source_git_blob=ARCH_BLOB,
              isolated_graph_inventory=inventory,material_names=list(MATS),source_material_definitions=mat,
              source_material_params_and_clock_digest=mat_deep,
              source_object_semantic_keys=objkeys,object_basis_world=[list(x)for x in o.matrix_world],
              slot15_source_vs_control=difference,field_schema=meta,geometry_sha256={k:ds(v)for k,v in arr.items()},
              slot08_prior_native_source_geometry_equal=True if slot==8 else None,
              source_triangles=len(t), source_vertices=len(p), source_open_boundary_edges=876)
        extracted[slot]=(o,m,arr,record)
    return extracted
def asset_data(o,m,arr,record,choose):
    row=choose['selected_record']
    target=out/f"slot{record['slot']:02}"/(choose['selected']+'.npz')
    require(fsha(target)==row['candidate_sha256'],'offline selected byte mismatch')
    with np.load(target,allow_pickle=False)as z:
        p,t,mat,ids,fid=[z[x] for x in ('xyz','tri','mat','source_id','source_face_id')]
    require(np.array_equal(arr['xyz'][ids],p) and np.array_equal(arr['mat'][fid],mat),'selected vertex/face assignment drift')
    protect,_=seat_guard(arr['xyz'],arr['tri'],arr['mat'])
    chosen=np.isin(fid,np.flatnonzero(protect))
    require(np.array_equal(fid[chosen],np.flatnonzero(protect)) and np.array_equal(ids[t[chosen]],arr['tri'][protect]),'exact stalk/hair/guard triangles not retained')
    name=resultname(record['slot'])
    mm=D.meshes.new(name+' • mesh')
    mm.from_pydata(p.tolist(),[],t.tolist())
    for ma in m.materials:mm.materials.append(ma)
    mm.polygons.foreach_set('material_index',mat)
    mm.polygons.foreach_set('use_smooth',arr['smooth'][fid])
    mapping={}
    for k,(domain,dt) in record['field_schema'].items():
        a=mm.attributes.new(k,dt,domain)
        x=np.ascontiguousarray(arr['field_'+k][ids]);mapping[k]=x
        a.data.foreach_set('vector' if dt=='FLOAT_VECTOR' else 'value',x.ravel())
    mm.update()
    require(not mm.validate(verbose=False) and bmesh_boundary(mm)==876,'editable topology broken')
    b=primitive_array(mm)
    require(all(np.array_equal(x,b[k])for k,x in dict(xyz=p,tri=t,mat=mat,smooth=arr['smooth'][fid]).items()),'assembled face/winding/material/smooth drift')
    require({k:ds(x)for k,x in point_arrays(mm,public_attrs(mm)).items()}=={k:ds(x)for k,x in mapping.items()},'retained authored fields differ')
    result=D.objects.new(name,mm)
    result.matrix_world=Matrix(record['object_basis_world'])
    # Preserve the native prototype local geometry/origin and display basis;
    # do not point at the original live bank or inherit its motion modifiers.
    result['native_source_frame']=STAGED_FRAME
    result['native_source_slot']=record['slot']
    result['native_source_morphology']=record['lobes']
    result['native_source_sha256']=ARCHIVE
    result['inherited_from']=record['source_object_semantic_keys']['inherited_from']
    result['scope']='Detached fixed summer leaf. No dynamic attachment, bank rewiring or app use.'
    require(graph_details(tuple(mm.materials))==record['source_material_params_and_clock_digest'],'native shader exact digest drift')
    return result,dict(asset_object=name,slot=record['slot'],source_record=record,
        accepted_geometry=choose['selected_record'],boundary_edges=876,
        coordinates_triangles_material_smooth={k:ds(v)for k,v in b.items()},
        fields={k:ds(v)for k,v in mapping.items()},basis=record['object_basis_world'])
def cold(asset,receipt):
    check=json.loads(receipt.read_text())
    require(fsha(asset)==check['bytes_sha256'],'assembled library SHA differs')
    names=[a['asset_object']for a in check['objects']]
    require(names==[resultname(OUTPUT_SLOT)],'one exact slot15 output required')
    with D.libraries.load(str(asset),link=False) as (src,dst):
        require(sorted(src.objects)==sorted(names) and not src.scenes and len(src.meshes)==len(names) and set(src.materials)==set(MATS) and len(src.materials)==4,('not a detached exact library',src.objects,src.scenes,src.meshes))
        dst.objects=names
    rows=[]
    for o,e in zip(dst.objects,check['objects']):
        m=o.data;meta=public_attrs(m)
        require(o.name==e['asset_object'] and o.type=='MESH' and not o.modifiers and m.shape_keys is None and o.get('inherited_from')==e['source_record']['source_object_semantic_keys']['inherited_from'],'bad cold object or inherited prototype lineage')
        require({k:ds(v)for k,v in primitive_array(m).items()}==e['coordinates_triangles_material_smooth'],'cold triangles/material/smooth drift')
        require({k:ds(v)for k,v in point_arrays(m,meta).items()}==e['fields'] and
                {k:list(v)for k,v in meta.items()}==e['source_record']['field_schema'] and
                bmesh_boundary(m)==e['boundary_edges'] and
                graph_details(tuple(m.materials))==e['source_record']['source_material_params_and_clock_digest'] and
                material_record(tuple(m.materials))==e['source_record']['source_material_definitions'] and
                [list(r)for r in o.matrix_world]==e['basis'],'cold semantic/topology/origin/clock drift')
        rows.append(dict(slot=e['slot'],name=o.name,lobes=e['source_record']['lobes'],triangles=len(m.polygons),
               native_material_graph_parameters_actions_exact=True,point_fields=len(meta),open_boundary_edges=876,
               exact_stalk_hair_guard_faces=e['accepted_geometry']['exact_locked_source_faces'],editable=True))
    write(out/'independent-cold.receipt.json',dict(schema='maple-r11-seat-locked-detached-cold/1',runtime=bpy.app.version_string,
         signed_runtime_sha256=BIN,assembly_receipt_sha256=fsha(receipt),bytes_sha256=fsha(asset),
         bytes=asset.stat().st_size,objects=rows))
def write(path,obj):
    require(not path.exists(),('no overwrite',str(path)))
    path.write_text(json.dumps(obj,indent=2,sort_keys=True,ensure_ascii=False)+'\n')
CONTROL_MATERIAL_SHA={
'Maple | At the Leaf Seat · Herbaceous stalk cuticle':'19cf84fd8733af120b6148cf7d3bb5f4e720239991a22021bae1ac65fbcd8029',
'Maple | At the Leaf Seat · Lamina at the vascular fan':'b227cc476ed12b002b4831f22448e3428386252a02a9d874769245b608fe1311',
'Petiole • brick green':'e0ce3e142d4e20f58b0560fed632660947f8d1d3dd06214de580a01818b58c39',
'Side Veins | short tawny hairs':'b6a3259a32d5142f6baca4d2c2ec6d2565c0a7e28a2197b31322c303ff745456'}
a=sys.argv[sys.argv.index('--')+1:]
mode=a[0];out=Path(a[1])
require(tuple(bpy.app.version)==(4,3,2) and fsha(bpy.app.binary_path)==BIN,'signed exact Blender 4.3.2 required')
asset=out/'Maple-R11-Summer-Leaf-15-Seat-Locked.blend'
rec=out/'assembly.receipt.json'
if mode=='cold':cold(asset,rec)
else:
    source=Path(a[2]);control=Path(a[3]);r=native(source,control)
    if mode=='extract':
        for i,(_,m,data,q) in r.items():
            if i!=OUTPUT_SLOT:continue
            p=out/f'source{i:02}';p.mkdir(exist_ok=False)
            np.savez_compressed(p/'source.npz',**data)
            q['geometry_npz_sha256']=fsha(p/'source.npz')
            write(p/'source.receipt.json',q)
            print('NATIVE_EXACT_LIVE_SLOT15_SOURCE',i,q['source_vertices'],q['source_triangles'],q['geometry_npz_sha256'],q['source_object_semantic_keys'],q['slot15_source_vs_control'],flush=True)
    elif mode=='seal':
        require(not asset.exists() and not rec.exists(),'no candidate overwrite')
        all_obj=[]; rows=[]
        for i,(o,m,data,q) in r.items():
            if i!=OUTPUT_SLOT:continue
            source_meta=json.loads((out/f'source{i:02}'/'source.receipt.json').read_text())
            require({k:q[k] for k in ('source_sha256','geometry_sha256','source_material_params_and_clock_digest','object_basis_world')}==
                    {k:source_meta[k]for k in ('source_sha256','geometry_sha256','source_material_params_and_clock_digest','object_basis_world')},'source differs between cold extraction and assembly')
            choose=json.loads((out/f'slot{i:02}'/'comparison.json').read_text())
            require(choose['source_npz_sha256']==source_meta['geometry_npz_sha256'] and choose['selected'],'math gates did not pass')
            result,e=asset_data(o,m,data,q,choose)
            all_obj.append(result);rows.append(e)
        D.libraries.write(str(asset),set(all_obj),fake_user=True,compress=True)
        require(fsha(source)==ARCHIVE,'original master changed')
        write(rec,dict(schema='maple-r11-seat-locked-detached-assembly/1',bytes=asset.stat().st_size,bytes_sha256=fsha(asset),
         source_sha256=ARCHIVE, scope='Fixed summer single slot15 editable Blender append library only, no actual branch world attachment or Profile/mobile performance.',objects=rows))
    else:raise RuntimeError('unsupported mode')
