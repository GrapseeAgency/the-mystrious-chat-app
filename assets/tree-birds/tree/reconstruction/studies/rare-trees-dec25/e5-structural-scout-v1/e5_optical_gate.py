"""E5 source-only expected float32 digest and native portable optical gate.
Never launches, saves or renders Blender. Build expected JSON on the stock source runtime;
the separately authorized official renderer compares actual stored native data, not fragile
cross-version double-valued source sums. All previous source/masters stay immutable.
"""
import hashlib,json,math,struct,sys,collections
from pathlib import Path
import numpy as np
def H(q):return hashlib.sha256(q).hexdigest()
def packed(v):return np.asarray(v,dtype='<f4').reshape(-1).tobytes()
def uints(v):return np.asarray(v,dtype='<u4').reshape(-1).tobytes()
def facebytes(f):return b''.join(uints((len(x),*x))for x in f)
def indexed(f):return [tuple(x)for x in f]
def aggregate(*v):return H(b''.join(v))
def vec(k):return [tuple(q.co)for q in k.data]
def actualfaces(o):return [tuple(p.vertices)for p in o.data.polygons]
def closed(o,f):
    e=collections.Counter(tuple(sorted((a,b)))for x in f for a,b in zip(x,x[1:]+x[:1]));assert all(i==2 for i in e.values()) and len(e)==len(o.data.edges)
def phase(o):return [float(q.value)for q in o.data.attributes['local_bark_phase'].data]
def rest(o):return [tuple(q.vector)for q in o.data.attributes['bark_rest_position'].data]
UV='E3 persistent bark rest coordinates'
def actualuv(o):return [tuple(q.uv)for q in o.data.uv_layers[UV].data]
CACHE_SHA='c5bf44ec968d6eda1025ce8beecaa9335754597ed9cc00e2e084c50a6b089c49'
MANIFEST_SHA='dea7189c66689cc8cf35ef335155daa24282644edce269f0c50fea053b77179a'
def source_expected(src,cache):
    src=Path(src);raw=(src/'checks/source-checkpoint.json').read_bytes();m=json.loads(raw)
    assert H(raw)==MANIFEST_SHA and m['phase']=='revision-e5'and m['parent_source_sha']=='881358d50fa1048eef1c166a37b639486fb2e4ef5373d4331181388d971eaf83'
    assert len(m['paths'])==16
    for q in m['paths']:
        path=src/q['path'];assert path.is_file()and not path.is_symlink()and path.stat().st_size==q['bytes'] and H(path.read_bytes())==q['sha256']
    assert sys.version_info[:3]==(3,13,5) and np.__version__=='2.2.4'
    sys.dont_write_bytecode=True;sys.path.insert(0,str(src/'Source'))
    from architecture import build
    from continuity_wood import integrated_support
    from bark_field_e5 import loop_uv,PALETTE,ATLAS_NAME,ATLAS_2
    cache=Path(cache);raw=cache.read_bytes();assert len(raw)==29865020 and H(raw)==CACHE_SHA
    x=json.loads(raw);b=x['blueprint'];assert x['parent_source_manifest']==m['parent_source_sha']
    for n,h in x['source_code_hashes'].items():assert Path(n).name==n and H((src/'Source'/n).read_bytes())==h
    p=build('eucalyptus');r=b['rings'];f=b['faces'];prior={};branches={}
    trunk=aggregate(packed(b['thin']),packed(b['full']),packed(b['root_full']),facebytes(f),uints(b['owner']),packed(b['phase']),packed(b['root_full']),packed(loop_uv(f,b['uv'])))
    peels={}
    for i,o in enumerate(b['ribbons']):
        peels[str(i)]=aggregate(packed(o['thin']),packed(o['full']),packed(o['curl']),facebytes(o['faces']),uints(o['owner']),struct.pack('<d',o['phase']*365),packed(o['lip']),packed([o['phase']]*len(o['full'])),packed(o['full']))
    for a in p.axes:
        if not integrated_support(p,a):continue
        q=x['branches'][str(a.id)]
        branches[str(a.id)]=dict(parent=a.parent,sides=q['sides'],rings=q['rings'],continuation=a.parent in prior,
            sha256=aggregate(packed(q['thin']),packed(q['full']),facebytes(q['faces']),packed(q['phase']),packed(q['world']),packed(loop_uv(q['faces'],q['uv']))))
        prior[a.id]=q
    terrain={}
    for k in ('ground','grass','litter'):
        v=x['terrain'][k];terrain[k]=aggregate(packed(v[0]),facebytes(v[1]),uints(v[2])if len(v)>2 else b'')
    assert len(peels)==48 and len(branches)==122 and len(b['root_outer_ring'])==64 and len(b['root_new_loops'])==22
    atlas=[b['bark_field']['proof'][k]for k in ('primary_atlas_bytes_sha256','neighbour_atlas_bytes_sha256')]
    for n,h in zip(('phase-primary.raw','phase-neighbor.raw'),atlas):
        p0=cache.parent/n;assert p0.is_file()and not p0.is_symlink()and p0.stat().st_size==9437184 and H(p0.read_bytes())==h
    return dict(source_manifest_sha256=MANIFEST_SHA,source_cache_sha256=CACHE_SHA,source_stock_geometry_sha256=b['report']['geometry_sha256'],source_atlas_sha256=atlas,source_atlas_dimensions=b['bark_field']['proof']['atlas_pixels'],source_atlas_names=[ATLAS_NAME,ATLAS_2],palette=PALETTE,source_leader_origins={str(i):list(p.xyz(i))for i in p.main},native_expected_trunk=trunk,native_expected_peels=peels,native_expected_branches=branches,native_expected_ground=terrain,root_outer_ring=b['root_outer_ring'],root_shoulder_indices=sum(b['root_new_loops'][:-1],[]),root_plate=b['report']['actual_integrated_root_plate'],scope='Exact expected stored float32 shape keys, faces, bark phases, rest UV and two actual packed atlas; integrated rooted skin and physical original peel offsets. No native execution.')
def actualowners(o,rig,origins):
    from mathutils import Matrix,Vector
    mods=list(o.modifiers);assert all(m.type=='HOOK'for m in mods)
    result=[]
    for v in o.data.vertices:
        assert len(v.groups)==1 and abs(v.groups[0].weight-1)<1e-7
        a=o.vertex_groups[v.groups[0].group].name;assert a.startswith('Existing axis ');i=int(a.split()[-1]);assert i in rig
        result.append(i)
    assert len(mods)==len(set(result))and {m.object['native_axis_id']for m in mods}==set(result)
    assert all(m.object==rig[int(m.vertex_group.split()[-1])] for m in mods)
    for m in mods:
        i=m.vertex_group.split()[-1];a=Matrix.Translation(-Vector(origins[i]));assert max(abs(m.matrix_inverse[j][k]-a[j][k])for j in range(4)for k in range(4))<1e-5
    return result
def gate(bpy,expected,authoritative):
    assert bpy.app.version_string.startswith('4.3') and sys.version_info[:3]==(3,11,9)
    sc=bpy.context.scene;rig={int(o['native_axis_id']):o for o in sc.objects if 'native_axis_id'in o};assert sorted(rig)==list(range(1336))
    au=authoritative['bark_ribbon_visibility'];assert authoritative['verified'] and au['actual_closed_native_mesh'] and au['actual_replacement_proximal_tubes']==122
    source=au['static_blueprint'];assert source['geometry_sha256']==expected['source_stock_geometry_sha256']
    assert [source['irregular_bark_field'][k]for k in ('primary_atlas_bytes_sha256','neighbour_atlas_bytes_sha256')]==expected['source_atlas_sha256'] and source['actual_peeling_mesh_count']==48 and source['internal_annual_caps']==0
    t=bpy.data.objects['Wood continuous bole · shared annual rings'];assert t['single_closed_trunk'] and json.loads(t['continuous_bole_report'])==source
    assert t.parent is None and t.matrix_world.is_identity and not t.hide_render and not t.hide_viewport
    f=actualfaces(t);closed(t,f);k=list(t.data.shape_keys.key_blocks);assert [x.name for x in k]==['Young continuous skin','Mature radial cambium','Root plate follows real root extension'] and k[2].relative_key==k[1] and t['integrated_root_plate']
    h=aggregate(packed(vec(k[0])),packed(vec(k[1])),packed(vec(k[2])),facebytes(f),uints(actualowners(t,rig,expected['source_leader_origins'])),packed(phase(t)),packed(rest(t)),packed(actualuv(t)));assert h==expected['native_expected_trunk']
    assert source['actual_integrated_root_plate']==expected['root_plate'] and len(t.data.vertices)==22913 and len(t.data.polygons)==22721
    rootdrv=[q.driver for q in t.data.shape_keys.animation_data.drivers if q.data_path=='key_blocks["Root plate follows real root extension"].value'];assert len(rootdrv)==1 and rootdrv[0].is_valid and rootdrv[0].is_simple_expression and rootdrv[0].expression==expected['root_plate']['root_plate_driver']
    assert rootdrv[0].variables[0].targets[0].id==bpy.data.objects['Clock · plant age apart from local weather'] and rootdrv[0].variables[0].targets[0].data_path=='["Years"]'
    mat=t.data.materials[0];assert mat.name.startswith('E5 Rainbow eucalyptus')
    images=expected['source_atlas_names']
    atlas=[]
    for name,h0 in zip(images,expected['source_atlas_sha256']):
        im=bpy.data.images[name];assert im.packed_file and list(im.size)==expected['source_atlas_dimensions'] and im.colorspace_settings.name=='Non-Color'
        px=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(px);h1=H(np.rint(px*255).astype(np.uint8).tobytes());assert h0==h1;atlas.append(h1)
    nodes=mat.node_tree.nodes;img=[n for n in nodes if n.type=='TEX_IMAGE'];assert len(img)==2 and {n.image.name for n in img}==set(images)and all(n.interpolation=='Linear'and n.extension=='REPEAT'for n in img)
    assert sum(n.type=='MATH'and n.operation=='ARCTAN2'for n in nodes)==2 and any(n.type=='UVMAP'and n.uv_map==UV for n in nodes)
    assert sum(n.type=='TEX_NOISE'for n in nodes)>=3 and any(n.type=='TEX_VORONOI'for n in nodes) and any(n.type=='BUMP'for n in nodes)
    palette=expected['palette']
    def exact_palette(n):
        assert len(n.color_ramp.elements)==len(palette)
        for v,(pos,col)in zip(n.color_ramp.elements,palette):
            assert abs(v.position-pos)<1e-7 and all(abs(x-y)<1e-7 for x,y in zip(v.color,col))
    ramps=[n for n in nodes if n.type=='VALTORGB'and n.label.startswith('Actual irregular local exposure')];assert len(ramps)==2
    for n in ramps:exact_palette(n)
    drivers=list(mat.node_tree.animation_data.drivers);assert len(drivers)==2 and all(q.driver.is_valid and q.driver.is_simple_expression for q in drivers)
    peels={}
    for i,w in expected['native_expected_peels'].items():
        o=bpy.data.objects[f'Actual loose bark ribbon E {int(i):03d}'];assert o['actual_longitudinal_peel']and o.parent is None
        f=actualfaces(o);closed(o,f);k=list(o.data.shape_keys.key_blocks);assert [x.name for x in k]==['Young continuous skin','Mature radial cambium','Local released bark curl'] and k[-1].relative_key==k[1]
        fm=o.data.materials[0];assert fm.name.startswith('E5 thin dry peeling edge')
        fns=fm.node_tree.nodes;fr=[n for n in fns if n.type=='VALTORGB'and n.label.startswith('Same actual local post-shed pigment')];assert len(fr)==1;exact_palette(fr[0])
        assert {n.attribute_name for n in fns if n.type=='ATTRIBUTE'}=={'peel_phase','peel_lip','bark_rest_position'}
        fd=list(fm.node_tree.animation_data.drivers);assert len(fd)==1 and all(x.driver.is_valid and x.driver.is_simple_expression for x in fd)
        lip=[v.value for v in o.data.attributes['peel_lip'].data];local=[v.value for v in o.data.attributes['peel_phase'].data]
        assert len(lip)==len(local)==len(o.data.vertices) and min(lip)==0. and .20<max(lip)<=1. and sum(x<.12 for x in lip)>.65*len(lip)
        peels[i]=aggregate(packed(vec(k[0])),packed(vec(k[1])),packed(vec(k[2])),facebytes(f),uints(actualowners(o,rig,expected['source_leader_origins'])),struct.pack('<d',float(o['strip_clock_offset'])),packed(lip),packed(local),packed(rest(o)))
        assert peels[i]==w,(i,peels[i],w)
    all_by={str(o['replacement_support_id']):o for o in sc.objects if 'replacement_support_id'in o};assert set(all_by)==set(expected['native_expected_branches'])
    branches={}
    for i,w in expected['native_expected_branches'].items():
        o=all_by[i];assert o.parent==rig[int(i)]and o.parent.parent==rig[w['parent']] and o['existing_parent_support_id']==w['parent']
        N=int(o['collar_sides']);R=int(o['collar_rings']);assert (N,R)==(w['sides'],w['rings']) and len(o.data.vertices)==N*R and o.data.materials[0]==mat
        f=actualfaces(o);closed(o,f);k=list(o.data.shape_keys.key_blocks);assert len(k)==(3 if w['continuation'] else 2)
        thin=vec(k[0]);full=vec(k[1])
        if w['continuation']:
            q=vec(k[2]);assert packed(full[:N])==packed(thin[:N])and packed(q[N:])==packed(thin[N:]);full=q[:N]+full[N:]
        branches[i]=aggregate(packed(thin),packed(full),facebytes(f),packed(phase(o)),packed(rest(o)),packed(actualuv(o)))
        assert branches[i]==w['sha256'],(i,branches[i],w['sha256'])
    t={}
    for tag,name in [('ground','Uneven continuous terrain under and beyond real roots'),('grass','Fine curved rooted ground blades'),('litter','Individual curved fallen eucalyptus leaves')]:
        o=bpy.data.objects[name];f=actualfaces(o);v=[tuple(x.co)for x in o.data.vertices]
        t[tag]=aggregate(packed(v),facebytes(f),uints([q.material_index for q in o.data.polygons])if tag!='ground'else b'')
        assert t[tag]==expected['native_expected_ground'][tag]
    assert len([o for o in sc.objects if o.get('legacy_segment_hidden')])==26
    assert all(o.hide_render and o.hide_viewport for o in sc.objects if o.get('legacy_segment_hidden'))
    assert not any(o.name.startswith('Wood integrated collar sleeve')for o in sc.objects)
    scars=[o for o in sc.objects if o.name.startswith('Wood scar ')]
    assert scars and all(o.data.materials[0]==mat and UV in o.data.uv_layers and 'bark_rest_position' in o.data.attributes for o in scars)
    return dict(exact_stored_native_e5_float32_index_uv_geometry=True,native_actual_dual_atlas_sha256=atlas,native_actual_trunk_sha256=h,native_actual_48_peels_sha256=H(json.dumps(peels,sort_keys=True).encode()),native_actual_122_supports_sha256=H(json.dumps(branches,sort_keys=True).encode()),native_actual_terrain_sha256=t,source_stock_geometry_sha256=expected['source_stock_geometry_sha256'],source_cache_sha256=expected['source_cache_sha256'],actual_oriented_integrated_plate=True,authoritative_runtime_independent=True)
def phase_at_frame(bpy,frame,expected):
    from mathutils import Vector
    sc=bpy.context.scene;assert sc.frame_current==frame;dg=bpy.context.evaluated_depsgraph_get()
    C=bpy.data.objects['Clock · plant age apart from local weather'].evaluated_get(dg);age=float(C['Years']);day=float(C['Day']);shown=[]
    for i in range(48):
        o=bpy.data.objects[f'Actual loose bark ribbon E {i:03d}'];d=(day+float(o['strip_clock_offset']))%365;v=o.evaluated_get(dg);assert bool(v.hide_render)==bool(v.hide_viewport)==(age<7.8 or d<299)
        for a in (o,o.data.shape_keys):
            assert a.animation_data and all(q.driver.is_valid and q.driver.is_simple_expression for q in a.animation_data.drivers)
        if not v.hide_render:shown.append(i)
    gr=bpy.data.objects['Uneven continuous terrain under and beyond real roots'].evaluated_get(dg);max_gap=-1.
    for o in [o for o in sc.objects if o.get('replacement_support_id')in range(26,34)]:
        eo=o.evaluated_get(dg);m=eo.to_mesh()
        try:
            ns=int(o['collar_sides']);nr=int(o['collar_rings'])
            for q in list(m.vertices)[math.ceil((nr-1)*.36)*ns:]:
                p=eo.matrix_world@q.co;hit,z,_,_=gr.ray_cast(Vector((p.x,p.y,4.)),Vector((0,0,-1)),distance=9.);assert hit;max_gap=max(max_gap,p.z-z.z)
        finally:eo.to_mesh_clear()
    assert max_gap<.006
    tr=bpy.data.objects['Wood continuous bole · shared annual rings'];e=tr.evaluated_get(dg);m=e.to_mesh();outer=-1.;shoulder=-1.
    try:
        assert len(m.vertices)==22913
        for groups,tag in [(expected['root_outer_ring'],'tip'),(expected['root_shoulder_indices'],'shoulder')]:
            assert groups
            for i in groups:
                p=e.matrix_world@m.vertices[i].co;hit,z,_,_=gr.ray_cast(Vector((p.x,p.y,4.)),Vector((0,0,-1)),distance=9.);assert hit
                if tag=='tip':outer=max(outer,p.z-z.z)
                else:shoulder=max(shoulder,p.z-z.z)
    finally:e.to_mesh_clear()
    value=float(tr.data.shape_keys.key_blocks['Root plate follows real root extension'].value);assert abs(value-1.)<1e-6 and outer<.006 and shoulder>.035
    return dict(source_frame=frame,age_years=age,local_day=day,actual_visible_peel_ids=shown,actual_root_tip_highest_above_true_grade_m=max_gap,actual_outer_integrated_root_tip_above_grade_m=outer,actual_raised_integrated_bole_shoulder_m=shoulder,actual_root_extension_shape_value=value)
if __name__=='__main__':
    assert len(sys.argv)==3
    print(json.dumps(source_expected(Path(sys.argv[1]),Path(sys.argv[2])),ensure_ascii=False,sort_keys=True,indent=2))
