"""Root-author-only V43 source installation: real additional source sheets,
true local Hook owners, identical original V42 paper IDs/shape data retained.
Mature-only extra dry cortex; continuous age and local-phase curl gain.
No old binary claim, no final art approval."""
import hashlib,json,math
from pathlib import Path
import numpy as np
def H(x):return hashlib.sha256(x).hexdigest()
def points(key):
    a=np.empty(len(key.data)*3,'<f4');key.data.foreach_get('co',a);return a.tobytes()
def shape(a):return np.asarray(a,'<f4').tobytes()
def smooth(v):return f'({v}*{v}*(3-2*{v}))'
def add_mature_sheets(bpy,S,D,C,driver,VA,VD,expected,source):
    source=Path(source);p=json.loads((source/'source-proof.json').read_bytes());raw=(source/'new-accepted-peel-source.json').read_bytes()
    assert p['actual_candidate_ready'] and p['actual_accepted_sheet_count']>=12 and H(raw)==p['actual_new_source_cache_sha256']
    rows=json.loads(raw);assert len(rows)==p['actual_accepted_sheet_count'] and all(r['release_age']==22. for r in rows)
    B=expected['blueprint'];owners={int(x['native_axis_id']):x for x in D.objects if 'native_axis_id'in x}
    from architecture import build
    from mathutils import Matrix,Vector
    P=build('eucalyptus');assert len(P.axes)==1336
    W=D.collections['02 · continuous stem sections'];prior=[D.objects[f'Actual loose bark ribbon E {i:03d}']for i in range(48)]
    original_keys=[[H(points(x))for x in o.data.shape_keys.key_blocks]for o in prior]
    names=['Replayed dry old outer physical paper rind','Replayed pale fibrous real paper underside','Replayed oxidized thin torn edge'];old=[D.materials[x]for x in names]
    # Only additive cohort receives continuous phase visibility. Real
    # translucent fading at source release boundary, never scale the sheet
    # or move its original host station just to hide it.
    mats=[]
    for orig in old:
        m=orig.copy();m.name='V43 additive mature dry cortex · '+orig.name;G=m.node_tree;out=next(n for n in G.nodes if n.bl_idname=='ShaderNodeOutputMaterial' and n.is_active_output);links=out.inputs['Surface'].links;assert len(links)==1;shader=links[0].from_socket
        def mn(op,a,b=None):
            n=G.nodes.new('ShaderNodeMath');n.operation=op
            for i,q in enumerate((a,b)):
                if q is None:continue
                if isinstance(q,(int,float)):n.inputs[i].default_value=q
                else:G.links.new(q,n.inputs[i])
            return n.outputs[0]
        def sm(v,a,b):
            f=mn('MINIMUM',1.,mn('MAXIMUM',0.,mn('DIVIDE',mn('SUBTRACT',v,a),b-a)));return mn('MULTIPLY',mn('MULTIPLY',f,f),mn('SUBTRACT',3.,mn('MULTIPLY',2.,f)))
        a=G.nodes.new('ShaderNodeAttribute');a.attribute_name='peel_phase';d=G.nodes.new('ShaderNodeValue');driver(d.outputs[0],'default_value','d/365+1',VD)
        ph=mn('FRACT',mn('ADD',a.outputs['Fac'],d.outputs[0]));fade=mn('MULTIPLY',sm(ph,272/365,285/365),mn('SUBTRACT',1.,sm(ph,352/365,364/365)))
        v=G.nodes.new('ShaderNodeValue');driver(v.outputs[0],'default_value','min(1,max(0,(a-22)/.55))',VA)
        opacity=mn('MULTIPLY',fade,sm(v.outputs[0],0.,1.));tr=G.nodes.new('ShaderNodeBsdfTransparent');mx=G.nodes.new('ShaderNodeMixShader');G.links.new(opacity,mx.inputs[0]);G.links.new(tr.outputs[0],mx.inputs[1]);G.links.new(shader,mx.inputs[2]);G.links.new(mx.outputs[0],out.inputs['Surface']);mats.append(m)
    results=[];g='min(1,max(0,a/27.5))';gain=f'{g}*(.60+.40*{g})'
    for i,row in enumerate(rows):
        name=f'V43 additional actual mature longitudinal dry peel {i:03d}';me=D.meshes.new(name);me.from_pydata(row['thin'],[],row['faces']);me.update();ob=D.objects.new(name,me);W.objects.link(ob)
        for m in mats:me.materials.append(m)
        for j,f in enumerate(me.polygons):f.material_index=(int(j%2==0)if j<800 else 2);f.use_smooth=True
        for n,v,typ in [('peel_lip',row['lip'],'FLOAT'),('peel_phase',[row['phase']]*len(row['thin']),'FLOAT'),('bark_rest_position',row['full'],'FLOAT_VECTOR')]:
            a=me.attributes.new(n,typ,'POINT');a.data.foreach_set('vector'if typ=='FLOAT_VECTOR'else'value',np.asarray(v,'f4').reshape(-1))
        ob.shape_key_add(name='Actual original slim source host seat');f=ob.shape_key_add(name='Actual mature source dry paper host rest');f.data.foreach_set('co',np.frombuffer(shape(row['full']),'<f4'));driver(f,'value',gain,VA)
        k=ob.shape_key_add(name='Actual longitudinal dry free edge curl');k.relative_key=f;k.data.foreach_set('co',np.frombuffer(shape(row['curl']),'<f4'))
        off=row['phase']*365.;day=f'(d+{off:.9f}-365*(d+{off:.9f}>=365))';u=f'min(1,max(0,({day}-272)/76))'
        expr=f'({gain})*({u}**2*(3-2*{u}))';assert len(expr)<256;driver(k,'value',expr,VA+VD)
        for q in ('hide_render','hide_viewport'):driver(ob,q,f'max(a<22,max({day}<271,{day}>=364.99))',VA+VD)
        groups={}
        for j,owner in enumerate(row['owner']):groups.setdefault(owner,[]).append(j)
        for owner,ix in groups.items():
            vg=ob.vertex_groups.new(name=f'Existing axis {owner}');vg.add(ix,1.,'REPLACE');md=ob.modifiers.new(f'Shared living rings follow {owner}','HOOK');md.object=owners[owner];md.vertex_group=vg.name;md.falloff_type='NONE';md.matrix_inverse=Matrix.Translation(-Vector(P.xyz(owner)))
        ob['actual_source_phase_offset_days']=off;ob['actual_source_island_id']=row['actual_island_seed_id'];ob['actual_mature_only_peel']=True
        K=ob.data.shape_keys.key_blocks;expected_keys=[shape(row['thin']),shape(row['full']),shape(row['curl'])];actual_keys=[points(x)for x in K]
        drs=list(ob.data.shape_keys.animation_data.drivers)
        # Exact failed combined predicate instrumentation, BEFORE any
        # correction. Record actual bytes and each actual driver expression.
        diagnosis=dict(name=name,actual_before_key_sha256=[H(x)for x in actual_keys],expected_key_sha256=[H(x)for x in expected_keys],actual_before_key_matches=[a==b for a,b in zip(actual_keys,expected_keys)],actual_before_driver_rows=[dict(path=f.data_path,expression=f.driver.expression,simple=bool(f.driver.is_simple_expression))for f in drs])
        print('V431 EXACT PRECORRECTION '+json.dumps(diagnosis,sort_keys=True),flush=True)
        assert len(K)==len(expected_keys)==3 and len(drs)==2
        # Blender from_pydata/from_mix may normalize float coordinates or
        # sample current evaluated shape. Install every original intended
        # source key raw float32 bytes explicitly, never tolerate mismatch.
        for key,raw0,old0 in zip(K,expected_keys,actual_keys):
            if old0!=raw0:key.data.foreach_set('co',np.frombuffer(raw0,'<f4'))
        assert [points(x)for x in K]==expected_keys
        # Blender simple driver parser may not accept exponent syntax.
        # If actual original expression is not simple, replace with exact
        # algebraic equivalent using only min,max,multiplication.
        curl_drv=next(f.driver for f in drs if f.data_path==K[2].path_from_id('value'))
        if not curl_drv.is_simple_expression:
            gain0='min(1,max(0,a/27.5))';gain1=f'{gain0}*(.6+.4*{gain0})';day0=f'd+{off:.8f}-365*(d+{off:.8f}>=365)';u0=f'min(1,max(0,({day0}-272)/76))';expr0=f'{gain1}*{u0}*{u0}*(3-2*{u0})';assert len(expr0)<256
            curl_drv.expression=expr0
        if not all(f.driver.is_simple_expression for f in drs):
            ob.data.shape_keys.update_tag();bpy.context.view_layer.update()
        assert all(f.driver.is_simple_expression for f in drs),[(f.data_path,f.driver.expression)for f in drs]
        assert K[1].relative_key==K[0] and K[2].relative_key==K[1]
        assert [points(x)for x in K]==expected_keys
        diagnosis['actual_after_key_sha256']=[H(points(x))for x in K];diagnosis['actual_after_driver_rows']=[dict(path=f.data_path,expression=f.driver.expression,simple=bool(f.driver.is_simple_expression))for f in drs]
        print('V431 EXACT POSTCORRECTION '+json.dumps(diagnosis,sort_keys=True),flush=True)
        results.append(dict(name=name,actual_three_literal_geometry_keys_sha256=[H(points(x))for x in K],actual_source_island=row['actual_island_seed_id'],actual_source_native_hook_owner_count=len(groups)))
    assert original_keys==[[H(points(x))for x in o.data.shape_keys.key_blocks]for o in prior]
    fact=dict(scope='Actual additional mature paper source native author only; no stock/optical or complete shedding acceptance.',actual_independent_source_receipt_sha256=H((source/'source-proof.json').read_bytes()),actual_new_source_sheet_byte_sha256=H(raw),actual_original_48_native_keys_untouched=True,actual_new_source_sheet_count=len(rows),actual_source_new_peel_native_rows=results)
    D.texts.new('V43 actual mature cortex additive geometry receipt').write(json.dumps(fact,sort_keys=True,indent=2));return fact
