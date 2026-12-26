"""Exact additive Japanese maple first-life developmental correction.
Persistent source axes and native linear curves, original V12 second adult
season, all 398 separated wing flights and full earlier mature optical state
remain exact. Only the accepted early wood and old leaf coordinate keys are
changed in the new native file. Root native author/stock only; no render.
"""
import sys,json,hashlib,math,collections,importlib.util,runpy
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(BASE/'maple-v12-adult-phenology-material-binding-fixed-v1'))
import maple_v12_native_author as V
V12='f619f322f3820785b36a4d72781c186896182923ac07bdd8bf73a0c2bbadd693';A12='0012c9254b8eb28d90d691f54753a93748a61c471b39fc0a274db63cc9c548b6';S12='d1b9629f883de650a280bd88fe2dd9d4d3bb64c0ba0f6b54d9cfa7c437d95a65'
CONTRACT='90c2b4597a218f131fe5c4b85de7c6cee87396b60e3f9b9aa8c2cd8f3a767e45';SOURCE='95a847ca4147d02236ff52b4589e1ab18bc4d41f3599638df8d60fffee98baee';INTER='86349989cfff52270ef514f75ee941d3d9e80a18cf09040b4b81102e0c000f29';OLD=V.ROOT;SROOT=BASE/'japanese-maple';CACHE=SROOT/'persistent-growth-transport-study-v1';COMB=SROOT/'root-and-growth-combined-source-v15-expectations';R23=SROOT/'v13-curved-root-rib-v23-expectations';CCON='ac341c4afe1acc07c1cb6fe551f7b6775b3fa339634ef2c7750b2d3197e3c433';MERGE='a856456324e693de777035444f0a1a3c8ddc03b0ed9fad24839f022e95fd4bdb';ROOTPURE='8535f25739501d54c67120f4a1c93dcd3573ade493d10e025e312713f9c09935';RAY=SROOT/'native-v11-root-fork-anatomy-diagnostic-v1/ray-proof.json';ROOT=SROOT/'native-author-guarded-root-growth-v15';MASTER=ROOT/'Japanese-Maple-Root-and-Growth-V15.blend';AUTH=ROOT/'author-proof.json';TEXT='Maple V15 · living root and persistent crown'
H=lambda b:hashlib.sha256(b).hexdigest();js=V.js;f32=V.f32

def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):assert disk(p)==h;return json.loads(Path(p).read_bytes())
def co(a):
    p=np.empty(len(a)*3,dtype='f4');a.foreach_get('co',p);return p.reshape(-1,3)
def setup(bpy,cp,new,mp,ap):
    assert disk(OLD/'Japanese-Maple-Adult-Year-V12.blend')==V12 and disk(OLD/'author-proof.json')==A12 and disk(OLD/'verify-source/proof.json')==S12
    accepted=read(COMB/'v12-and-root-accepted-inputs.json',cp);assert accepted['native_sha256']==V12 and accepted['author_sha256']==A12 and accepted['static_sha256']==S12 and accepted['actual_exact_original_adult_year_and_flight_dynamic_prerequisite'] and accepted['actual_all_398_wing_release_rows_preserved']
    for q in accepted['actual_independent_adult_year_and_release_scope_receipts']:
        p=OLD/q['scope']/'proof.json';assert disk(p)==q['sha256'];r=json.loads(p.read_bytes());assert r['native_sha256']==V12 and r['exact_author_sha256']==A12 and r['independent_reopen']
    assert disk(RAY)==accepted['actual_V11_native_root_fork_diagnostic_sha256'];ray=read(RAY,accepted['actual_V11_native_root_fork_diagnostic_sha256']);assert ray['native_sha256']=='e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54'and ray['actual_native_RGB_sha256']=='67a756614a02e30d99fc883876a7e1fe4434278dd4a56920f3d11b5913579f90'and ray['actual_scene_and_source_restored']and len(ray['actual_pixel_rows'])==32
    both=read(COMB/'source-proof.json',MERGE);assert both['actual_disjoint_upper_root_changed_vertices'] and both['actual_zero_shared_changed_triangle_count']==0 and both['actual_all_old_unaffected_source_faces_15_shapes_byte_exact'] and both['actual_all_existing_V14_76640_early_leaf_source_contacts_unchanged_by_root_only_merge'] and both['actual_all_V23_1007400_source_root_positive_triangle_witnesses_unchanged_by_crown_merge']
    cc=read(HERE/'combined-native-contract.json',CCON);assert cc['source_V12_native_sha256']==V12 and cc['source_V15_combined_exact_pure_sha256']==MERGE and cc['source_V23_root_exact_366_source_sha256']==ROOTPURE
    rp=read(R23/'source-proof.json',ROOTPURE);assert rp['actual_source_curved_root_candidate_ready_for_native_review'] and rp['actual_full_native_original_linear_growth_clock_source_checks']['actual_new_nonpositive_projected_top_triangles']==0 and rp['actual_full_native_original_linear_growth_clock_source_checks']['actual_all_sampled_root_points_below_closed_original_floor']==0
    cache={}
    for row in rp['local_source_caches']:
        p=R23/row['name'];assert p.is_file()and not p.is_symlink()and disk(p)==row['sha256']and p.stat().st_size==row['bytes'];cache[row['name']]=p.read_bytes()
    a=read(OLD/'author-proof.json',A12);cn=read(HERE/'native-contract.json',CONTRACT);src=read(CACHE/'source-proof.json',SOURCE);inter=read(CACHE/'intermediate-source-proof.json',INTER);assert src['actual_source_correction_ready_for_native_review']and inter['actual_actual_source_intermediate_geometry_candidate_ready_for_review']and inter['actual_original_407_intermediate_arc_contractions_over0p5mm']==407 and inter['actual_candidate_arc_contractions_over0p5mm']==0 and inter['actual_opening_same_host_leaf_contact_witnesses']==76640
    assert cn['source_V12_sha256']==V12 and cn['source_verified_growth_sha256']==SOURCE and cn['source_every_early_frame_sha256']==INTER
    raws={}
    for row in src['local_exact_verified_candidate_geometry']:
        p=CACHE/row['name'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==row['bytes']and disk(p)==row['sha256'];raws[row['name']]=p.read_bytes()
    upper=np.frombuffer(raws['wood-poses.f32'],'<f4').reshape(15,53505,3);NL=np.frombuffer(raws['original-leaf-poses.f32'],'<f4').reshape(27,3306,3);assert [H(v.tobytes())for v in upper]==cn['actual_exact_new_15_wood_pose_hashes']and [H(v.tobytes())for v in NL]==cn['actual_exact_new_27_leaf_pose_hashes']
    mp0=COMB/both['local_combined_exact_wood_cache']['name'];assert disk(mp0)==both['local_combined_exact_wood_cache']['sha256']and mp0.stat().st_size==both['local_combined_exact_wood_cache']['bytes'];NW=np.fromfile(mp0,'<f4').reshape(15,53505,3);assert [H(v.tobytes())for v in NW]==cc['actual_exact_15_combined_wood_pose_hashes']
    RW=np.frombuffer(cache['root-curved-poses.f32'],'<f4').reshape(15,53505,3);chart=np.frombuffer(cache['root-rest-bark-chart.f32'],'<f4').reshape(53505,3);grade=np.frombuffer(cache['root-rest-grade.f32'],'<f4')
    oldcache=SROOT/'v11-native-expectations/wood-poses.f32';assert disk(oldcache)=='e85a6ff1911ed4d5c66164ad7ade0a96aa5691ad839552f4aa002604fa771a52';OW=np.fromfile(oldcache,'<f4').reshape(15,53505,3);assert [H(v.tobytes())for v in OW]==cn['actual_exact_original_wood_pose_hashes']
    a0=np.any(upper!=OW,axis=(0,2));b0=np.any(RW!=OW,axis=(0,2));assert not np.any(a0&b0)and not np.any(b0[:51512])and np.array_equal(NW[:,a0],upper[:,a0])and np.array_equal(NW[:,b0],RW[:,b0])and np.array_equal(NW[:,~(a0|b0)],OW[:,~(a0|b0)])and np.array_equal(NW[-1],RW[-1])and cn['actual_exact_new_27_leaf_pose_hashes'][14:]==cn['actual_exact_original_leaf_pose_hashes'][14:]
    S=bpy.context.scene;assert S.frame_current==484 and [S.frame_start,S.frame_end]==[1,1085] and sorted(o.name for o in bpy.data.objects)==cn['actual_all_453_original_object_names']
    w=bpy.data.objects[cn['actual_old_wood_object']];l=bpy.data.objects[cn['actual_old_leaf_object']];ad=bpy.data.objects[cn['actual_separate_adult_leaf_object']];assert (w.data.name,l.data.name,ad.data.name)==(cn['actual_old_wood_mesh_name'],cn['actual_old_leaf_mesh_name'],cn['actual_separate_adult_leaf_mesh_name']);assert w.matrix_world.is_identity and l.matrix_world.is_identity and ad.matrix_world.is_identity
    p12=read(SROOT/'v12-adult-phenology-source-proof.json',V.QSHA);A=runpy.run_path(str(BASE/'japanese-maple-structural-v7/author_structural_maple.py'),run_name='verified_actual_maple_native_api');assert A['camera_digest'](S)==a['original_exact_camera_sha256'];proto=next(n.inputs['Object'].default_value for n in l.modifiers[0].node_group.nodes if n.bl_idname=='GeometryNodeObjectInfo');assert proto.name==p12['actual_existing_leaf_prototype']
    c=dict(S=S,wood=w,leaf=l,adult=ad,proto=proto,A=A,q=p12,cn=cn,cc=cc,src=src,inter=inter,NW=NW,NL=NL,OW=OW,RW=RW,chart=chart,grade=grade,old_author=a,accepted_pin=cp)
    if new:
        assert Path(bpy.data.filepath)==MASTER and disk(MASTER)==mp;ar=read(AUTH,ap);assert ar['native_sha256']==mp and ar['native_bytes']==MASTER.stat().st_size and ar['source_V12_sha256']==V12 and ar['source_V12_full_acceptance_sha256']==cp and ar['source_native_growth_contract_sha256']==CONTRACT and ar['source_combined_root_growth_native_contract_sha256']==CCON and ar['source_exact_combined_pure_sha256']==MERGE
        embedded=json.loads(bpy.data.texts[TEXT].as_string());assert embedded['actual_full_author_ledger_sha256']==H(js({k:v for k,v in ar.items()if k not in ('native_sha256','native_bytes')}));c['ar']=ar
    else:assert Path(bpy.data.filepath)==OLD/'Japanese-Maple-Adult-Year-V12.blend'and mp==V12 and ap==A12
    return c

def animation(id):
    a=getattr(id,'animation_data',None)
    if a is None:return None
    act=a.action;dr=[]
    for f in a.drivers:
        d=f.driver;assert d.is_valid and f.is_valid and not f.mute and d.is_simple_expression
        vs=[dict(name=q.name,type=q.type,targets=[dict(id=t.id.name_full if t.id else None,path=t.data_path,id_type=t.id_type,bone=t.bone_target,space=t.transform_space,transform=t.transform_type,rotation_mode=t.rotation_mode)for t in q.targets])for q in d.variables]
        dr.append(dict(path=f.data_path,index=f.array_index,type=d.type,expression=d.expression,variables=vs))
    return dict(action=dict(name=act.name,rows=V.action_rows(act))if act else None,drivers=dr,nla=[dict(name=t.name,mute=t.mute,strips=[dict(name=s.name,frame_start=s.frame_start,frame_end=s.frame_end,action=s.action.name if s.action else None)for s in t.strips])for t in a.nla_tracks])
def graph(g):
    return H(js(dict(name=g.name,graph=V.graph(g),outputs=[(n.name,[(s.identifier,V.primitive(s.default_value))for s in n.outputs if hasattr(s,'default_value')])for n in g.nodes],animation=animation(g))))
def array_attr(a):
    if not len(a.data):return []
    first=a.data[0];out=[]
    for p in first.bl_rna.properties:
        n=p.identifier
        if n=='rna_type'or p.type not in ('BOOLEAN','INT','FLOAT','STRING'):continue
        if p.type=='STRING':out.append((n,[getattr(x,n)for x in a.data]));continue
        count=max(1,p.array_length);ty={'BOOLEAN':'?','INT':'i4','FLOAT':'f4'}[p.type];v=np.empty(len(a.data)*count,dtype=ty);a.data.foreach_get(n,v);out.append((n,H(v.tobytes()),count,p.type))
    assert out,(a.name,a.data_type);return out

def source_field(m,n,w):
    x=m.attributes[n];assert x.domain=='POINT' and x.data_type==('FLOAT_VECTOR'if w==3 else'FLOAT') and len(x.data)==53505
    a=np.empty(len(x.data)*w,dtype='f4');x.data.foreach_get('vector'if w==3 else'value',a);return a
def mesh_ledger(m,masked,rootc=None,new=False):
    h=hashlib.sha256();positions=f32(co(m.vertices))
    if rootc is not None:
        cc=rootc['cc'];assert H(positions)==cc['actual_exact_'+('candidate'if new else'original')+'_wood_basis_position_sha256'];h.update(f32(rootc['OW'][0]))
    else:h.update(positions)
    e=np.empty(len(m.edges)*2,dtype='i4');m.edges.foreach_get('vertices',e);h.update(e.tobytes());l=np.empty(len(m.loops),dtype='i4');m.loops.foreach_get('vertex_index',l);h.update(l.tobytes())
    for n in ('loop_start','loop_total','material_index','use_smooth'):
        a=np.empty(len(m.polygons),dtype='?'if n=='use_smooth'else'i4');m.polygons.foreach_get(n,a);h.update(n.encode()+a.tobytes())
    h.update(js([a.name if a else None for a in m.materials]));attrs=[]
    for a in sorted(m.attributes,key=lambda x:x.name):
        row=array_attr(a)
        if rootc is not None and a.name in rootc['cc']['actual_exact_declared_native_source_fields']:
            z=rootc['cc']['actual_exact_declared_native_source_fields'][a.name];want=z['actual_new_stored_f32_sha256'if new else'actual_old_stored_f32_sha256'];assert a.domain=='POINT' and a.data_type==z['native_data_type'] and len(row)==1
            prop,digest,width,ty=row[0];assert prop==z['rna_field'] and width==z['width'] and ty=='FLOAT' and digest==want
            assert H(source_field(m,a.name,width).tobytes())==want
            # Only these four explicit coordinate/metric fields have a
            # different declared digest. All field metadata and every
            # other CNA property still hash through unchanged.
            if a.name in rootc['cc']['actual_only_four_declared_source_field_normalizations']:row=[(prop,z['actual_old_stored_f32_sha256'],width,ty)]
            else:assert z['actual_new_stored_f32_sha256']==z['actual_old_stored_f32_sha256']
        attrs.append((a.name,a.domain,a.data_type,row))
    h.update(js(attrs))
    K=m.shape_keys
    if K:
        rows=[]
        for k in K.key_blocks:
            z=dict(name=k.name,relative=k.relative_key.name,interpolation=k.interpolation,slider_min=k.slider_min,slider_max=k.slider_max,mute=k.mute,vertex_group=k.vertex_group,frame=k.frame)
            if not masked:z['source_shape_sha256']=H(f32(co(k.data)))
            rows.append(z)
        h.update(js(dict(id=K.name,use_relative=K.use_relative,keys=rows,exact_animation=animation(K))))
    return h.hexdigest()
def modifier(m):
    try:k=list(m.keys())
    except TypeError:props=dict(supported=False,actual_RNA=m.bl_rna.identifier)
    else:props=dict(supported=True,values={str(n):V.primitive(m[n])for n in k})
    scalars={}
    for p in m.bl_rna.properties:
        k=p.identifier
        if k in ('rna_type','is_active','is_expanded','execution_time')or p.type not in ('BOOLEAN','INT','FLOAT','STRING','ENUM'):continue
        scalars[k]=V.primitive(getattr(m,k))
    return dict(name=m.name,type=m.type,props=props,values=scalars,graph=m.node_group.name if m.type=='NODES'and m.node_group else None)
def ledger(bpy,c,new=False):
    masked={c['wood'].data.name,c['leaf'].data.name};assert len(masked)==2;mesh={};obj={}
    for o in sorted(bpy.data.objects,key=lambda x:x.name):
        d=o.data;row=dict(name=o.name,type=o.type,data=d.name if d else None,parent=o.parent.name if o.parent else None,matrix_basis=list(map(list,o.matrix_basis)),matrix_world=list(map(list,o.matrix_world)),matrix_parent_inverse=list(map(list,o.matrix_parent_inverse)),hide_render=o.hide_render,hide_viewport=o.hide_viewport,hide_set=o.hide_get(),collections=sorted(x.name for x in o.users_collection),animation=animation(o),modifiers=[modifier(m)for m in o.modifiers],properties={str(k):V.primitive(o[k])for k in o.keys()})
        if o.type=='MESH':
            if d.name not in mesh:mesh[d.name]=mesh_ledger(d,d.name in masked,c if d.name==c['wood'].data.name else None,new)
            row['actual_normalized_mesh_sha256']=mesh[d.name]
        elif o.type=='CAMERA':row['camera']=[d.type,d.lens,d.ortho_scale,d.clip_start,d.clip_end,d.sensor_fit,d.shift_x,d.shift_y,animation(d)]
        elif o.type=='LIGHT':row['light']=[d.type,d.energy,list(d.color),animation(d)]
        obj[o.name]=H(js(row))
    assert len(obj)==453;groups={g.name:graph(g)for g in bpy.data.node_groups};mats={m.name:H(js([m.name,list(m.diffuse_color),graph(m.node_tree)if m.node_tree else None]))for m in bpy.data.materials};S=c['S']
    return dict(actual_all_453_object_ids_and_transforms_actions_visibility_material_group_ledger_sha256=H(js(obj)),actual_all_source_meshes_normalized_only_two_early_shape_coordinate_sets_sha256=H(js(mesh)),actual_original_material_and_node_graph_ledger_sha256=H(js([groups,mats])),actual_original_all_453_row_hashes=obj,actual_exact_unchanged_camera_sha256=c['A']['camera_digest'](S),actual_frame_span=[S.frame_start,S.frame_end],actual_453_objects=len(obj),actual_masked_only_two_explicit_mesh_IDs=sorted(masked))

def shape_proof(bpy,c,new):
    cn=c['cn'];w,l,ad=c['wood'],c['leaf'],c['adult'];W=[co(k.data)for k in w.data.shape_keys.key_blocks];L=[co(k.data)for k in l.data.shape_keys.key_blocks];A=[co(k.data)for k in ad.data.shape_keys.key_blocks]
    assert [k.name for k in w.data.shape_keys.key_blocks]==cn['actual_original_15_wood_key_names']and [k.name for k in l.data.shape_keys.key_blocks]==cn['actual_original_27_old_leaf_key_names']
    wh=[H(f32(a))for a in W];lh=[H(f32(a))for a in L];ah=[H(f32(a))for a in A];assert wh==(c['cc']['actual_exact_15_combined_wood_pose_hashes'] if new else cn['actual_exact_original_wood_pose_hashes']) and lh==cn['actual_exact_'+('new_27_leaf_pose_hashes'if new else 'original_leaf_pose_hashes')] and ah==cn['actual_exact_unmodified_separate_adult_leaf_pose_hashes']
    for o,n in [(w,'wood'),(l,'earlier_leaf'),(ad,'adult_leaf')]:
        act=o.data.shape_keys.animation_data.action;V.check_action_against_pure(act,cn['actual_exact_original_'+n+'_action']);assert all(k.interpolation=='LINEAR'for f in act.fcurves for k in f.keyframe_points)
    old=c['OW'];assert np.array_equal(W[-1][:51512],old[-1][:51512])and lh[14:]==cn['actual_exact_original_leaf_pose_hashes'][14:]
    ids=cn['actual_original_shared_root_vertex_ids'];bas=c['cc']['actual_original_8_root_base_ids'];assert all(np.array_equal(a[bas],b[bas])for a,b in zip(W,old));assert all(np.array_equal(a[ids],b[ids])for a,b in zip(W,c['RW']if new else old))
    if new:assert [H(f32(a[ids]))for a in W]==c['cc']['actual_exact_15_root_candidate_subset_hashes']
    f88=cn['actual_original_15_wood_key_names'].index('Authored pose 088');ids=cn['actual_former_f88_fixed_original_seat_vertex_ids'];assert np.array_equal(W[f88][ids],old[f88][ids])
    # All original ring cross-section shape and parent centerline relative
    # sockets retain their known true sources, not nearest-other seats.
    maxcross=0.;maxseat=0.;layout=cn['actual_1040_original_axis_layout'];ancestry=cn['actual_1040_original_axis_ancestry'];arcs=[]
    for oo,nn in zip(old,W):
        prior=[];after=[];rad=[]
        for off,n,s in layout:
            x=oo[off:off+n*s].reshape(n,s,3).astype('f8');y=nn[off:off+n*s].reshape(n,s,3).astype('f8');p=x.mean(1);q=y.mean(1);prior.append(p);after.append(q);maxcross=max(maxcross,float(np.max(abs((x-p[:,None,:])-(y-q[:,None,:])))));rad.append(float(np.linalg.norm(np.diff(q,axis=0),axis=1).sum()))
        arcs.append(rad)
        for i,(_,p,u)in enumerate(ancestry):
            if p<0:continue
            j=min(len(prior[p])-2,int(u*(len(prior[p])-1)));t=u*(len(prior[p])-1)-j;before=prior[i][0]-(prior[p][j]*(1-t)+prior[p][j+1]*t);now=after[i][0]-(after[p][j]*(1-t)+after[p][j+1]*t);maxseat=max(maxseat,float(np.linalg.norm(now-before)))
    assert maxcross<3e-7 and maxseat<5e-7
    nbad=int(np.sum(np.diff(np.asarray(arcs),axis=0)<-.001));assert nbad==(0 if new else 71)
    return dict(actual_15_native_wood_pose_hashes=wh,actual_27_native_original_leaf_pose_hashes=lh,actual_27_unchanged_separate_adult_leaf_pose_hashes=ah,actual_native_all_1040_original_axes_ring_relative_error_m=maxcross,actual_native_all_original_biological_parent_socket_relative_error_m=maxseat,actual_source_native_key_arc_contraction_count_over1mm=nbad,actual_original_mature_upper_wood_and_leaf_season_keys_exact=True,actual_exact_original_root_donor_base_and_prior_f88_support_vertices=True,actual_generated_root_source_subset_exact_declared_candidate_or_original=True,actual_all_original_linear_source_actions_exact=True)

def organs(bpy,c):
    a=c['old_author'];new=c['adult'];assert new.name==a['leaf']['new_leaf'];q=V.proof_leaf(bpy,c,a['leaf'],new);o=V.proof_organs(bpy,c,a);assert q==a['actual_leaf_native_static']and o==a['actual_organ_native_static'];return dict(actual_exact_V12_second_year_leaf_native_static=q,actual_exact_V12_all_398_wing_acts_and_true_buds_flowers_static=o)
def author(bpy,c):
    assert not MASTER.exists()and not AUTH.exists()and bpy.data.texts.get(TEXT)is None
    # Revalidate actual prior V12 native input exact old geometry and all old
    # separate adult organs under the exact original source verifier.
    old=V.inputs(bpy,True);assert V.source_receipt(bpy,old)==c['old_author'];before=ledger(bpy,c);a0=shape_proof(bpy,c,False);print('Maple V15 exact old V12 source, 453 objects, current source geometry verified',flush=True)
    w=c['wood'];m=w.data
    # Basis changed exclusively in generated dormant root coordinates. Set
    # actual Mesh source positions to exact candidate Basis, then every key.
    m.vertices.foreach_set('co',c['NW'][0].reshape(-1));assert H(f32(co(m.vertices)))==c['cc']['actual_exact_candidate_wood_basis_position_sha256']
    for name,values,wid in [('Maple V9 rest position',c['NW'][-1],3),('Maple V9 rest height above actual grade',c['grade'],1),('Maple V11 living metric axial and circular chart',c['chart'],3)]:
        f=m.attributes[name];f.data.foreach_set('vector'if wid==3 else'value',f32(values).reshape(-1));assert H(source_field(m,name,wid).tobytes())==c['cc']['actual_exact_declared_native_source_fields'][name]['actual_new_stored_f32_sha256']
    for o,Q in ((c['wood'],c['NW']),(c['leaf'],c['NL'])):
        for k,p in zip(o.data.shape_keys.key_blocks,Q):
            if H(f32(co(k.data)))==H(f32(p)):continue
            k.data.foreach_set('co',p.reshape(-1));assert H(f32(co(k.data)))==H(f32(p))
        o.data.update()
    c['S'].frame_set(484);bpy.context.view_layer.update();new=shape_proof(bpy,c,True);assert new['actual_source_native_key_arc_contraction_count_over1mm']==0 and a0['actual_source_native_key_arc_contraction_count_over1mm']==71
    unchanged=ledger(bpy,c,True);assert unchanged==before;oldorg=organs(bpy,c)
    z=dict(scope='V15 combined exact earlier persistent crown/leaf growth and actual closed rooted cambial source; full V12 same 453 objects, adult year two organ clocks and optics exact. Native contact/optical independent next.',source_V12_sha256=V12,source_V12_full_acceptance_sha256=c['accepted_pin'],source_native_growth_contract_sha256=CONTRACT,source_combined_root_growth_native_contract_sha256=CCON,source_exact_combined_pure_sha256=MERGE,source_V23_root_closure_sha256=ROOTPURE,source_actual_V11_root_ray_sha256=json.loads((COMB/'v12-and-root-accepted-inputs.json').read_bytes())['actual_V11_native_root_fork_diagnostic_sha256'],source_all_366_exact_earlier_source_proof_sha256=INTER,actual_exact_original_noncoordinate_scene_ledger=unchanged,actual_original_native_pose_proof=a0,actual_candidate_native_pose_proof=new,actual_exact_original_adult_annual_and_flight_source=oldorg,actual_artistic_acceptance=False)
    assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False);bpy.data.texts.new(TEXT).write(json.dumps(dict(source_V12_sha256=V12,source_native_growth_contract_sha256=CONTRACT,actual_full_author_ledger_sha256=H(js(z))),sort_keys=True));bpy.context.preferences.filepaths.save_version=0
    assert bpy.ops.wm.save_as_mainfile(filepath=str(MASTER),compress=True,check_existing=False)=={'FINISHED'};z.update(native_sha256=disk(MASTER),native_bytes=MASTER.stat().st_size)
    with AUTH.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')

def verify(bpy,c):
    a=c['ar'];p=shape_proof(bpy,c,True);assert p==a['actual_candidate_native_pose_proof'];ledger0=ledger(bpy,c,True);assert ledger0==a['actual_exact_original_noncoordinate_scene_ledger'];org=organs(bpy,c);assert org==a['actual_exact_original_adult_annual_and_flight_source']
    return dict(scope='Exact independent V15 closed root and earlier geometry/parent/socket/pose, original all 453 same objects and mature V12 year-two source',native_sha256=a['native_sha256'],source_author_sha256=disk(AUTH),source_V12_sha256=V12,source_V12_full_acceptance_sha256=c['accepted_pin'],source_all_366_exact_earlier_source_proof_sha256=INTER,source_combined_root_growth_native_contract_sha256=CCON,source_exact_combined_pure_sha256=MERGE,source_V23_root_closure_sha256=ROOTPURE,actual_independent_native_source_reopen=True,actual_all_existing_453_noncoordinate_object_mesh_material_actions_exact=True,actual_native_growth_source_pose=p,actual_exact_V12_second_adult_organ_static=org)
if __name__=='__main__':
    import bpy
    mode,cp,mp,ap,out=sys.argv[sys.argv.index('--')+1:];out=Path(out);assert not out.exists()and mode in ('author','verify-source');c=setup(bpy,cp,mode!='author',mp,ap)
    if mode=='author':assert out==AUTH;author(bpy,c)
    else:
        q=verify(bpy,c);assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
        with out.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
