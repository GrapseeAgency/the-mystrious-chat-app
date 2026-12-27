"""Root-author-only V45 broad primary source installation: real additional source sheets,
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
def add_broad_primary_laminae(bpy,S,D,C,driver,VA,VD,expected,source):
    source=Path(source);p=json.loads((source/'source-proof.json').read_bytes());raw=(source/'new-accepted-broad-primary-lamina-source.json').read_bytes()
    assert p['actual_candidate_ready'] and p['actual_accepted_sheet_count']>=12 and H(raw)==p['actual_accepted_geometry_sha256']
    rows=json.loads(raw);assert len(rows)==p['actual_accepted_sheet_count'] and all(r['actual_release_age']==22. for r in rows)
    B=expected['blueprint'];owners={int(x['native_axis_id']):x for x in D.objects if 'native_axis_id'in x}
    from architecture import build
    from mathutils import Matrix,Vector
    P=build('eucalyptus');assert len(P.axes)==1336
    W=D.collections['02 · continuous stem sections'];prior=[D.objects[f'Actual loose bark ribbon E {i:03d}']for i in range(48)]+[D.objects[f'V43 additional actual mature longitudinal dry peel {i:03d}']for i in range(14)]+[D.objects[f'V44 actual secondary older dry peel flake {i:03d}']for i in range(35)]
    original_keys=[[H(points(x))for x in o.data.shape_keys.key_blocks]for o in prior]
    names=['Replayed dry old outer physical paper rind','Replayed pale fibrous real paper underside','Replayed oxidized thin torn edge'];old=[D.materials[x]for x in names]
    # Only additive cohort receives continuous phase visibility. Real
    # translucent fading at source release boundary, never scale the sheet
    # or move its original host station just to hide it.
    mats=[]
    for orig,material_name in zip(old,('V45 primary exposed older rind','V45 primary pale fibrous underside','V45 primary oxidized torn lip')):
        m=orig.copy();m.name=material_name;G=m.node_tree;out=next(n for n in G.nodes if n.bl_idname=='ShaderNodeOutputMaterial' and n.is_active_output);links=out.inputs['Surface'].links;assert len(links)==1;shader=links[0].from_socket
        def mn(op,a,b=None):
            n=G.nodes.new('ShaderNodeMath');n.operation=op
            for i,q in enumerate((a,b)):
                if q is None:continue
                if isinstance(q,(int,float)):n.inputs[i].default_value=q
                else:G.links.new(q,n.inputs[i])
            return n.outputs[0]
        def sm(v,a,b):
            f=mn('MINIMUM',1.,mn('MAXIMUM',0.,mn('DIVIDE',mn('SUBTRACT',v,a),mn('SUBTRACT',b,a))));return mn('MULTIPLY',mn('MULTIPLY',f,f),mn('SUBTRACT',3.,mn('MULTIPLY',2.,f)))
        a=G.nodes.new('ShaderNodeAttribute');a.attribute_name='peel_phase';d=G.nodes.new('ShaderNodeValue');driver(d.outputs[0],'default_value','d/365+1',VD)
        start=G.nodes.new('ShaderNodeAttribute');start.attribute_name='V45 paper start local day';end=G.nodes.new('ShaderNodeAttribute');end.attribute_name='V45 paper end local day'
        ph=mn('MULTIPLY',365.,mn('FRACT',mn('ADD',a.outputs['Fac'],d.outputs[0])));fade=mn('MULTIPLY',sm(ph,start.outputs['Fac'],mn('ADD',start.outputs['Fac'],16.)),mn('SUBTRACT',1.,sm(ph,mn('SUBTRACT',end.outputs['Fac'],10.),end.outputs['Fac'])))
        v=G.nodes.new('ShaderNodeValue');driver(v.outputs[0],'default_value','min(1,max(0,(a-22)/.55))',VA)
        opacity=mn('MULTIPLY',fade,sm(v.outputs[0],0.,1.));tr=G.nodes.new('ShaderNodeBsdfTransparent');mx=G.nodes.new('ShaderNodeMixShader');G.links.new(opacity,mx.inputs[0]);G.links.new(tr.outputs[0],mx.inputs[1]);G.links.new(shader,mx.inputs[2]);G.links.new(mx.outputs[0],out.inputs['Surface']);mats.append(m)
    results=[];g='min(1,max(0,a/27.5))';gain=f'{g}*(.60+.40*{g})'
    for i,row in enumerate(rows):
        name=f'V45 actual broad primary old cortex lamina {i:03d}';me=D.meshes.new(name);me.from_pydata(row['thin'],[],row['faces']);me.update();ob=D.objects.new(name,me);W.objects.link(ob)
        for m in mats:me.materials.append(m)
        for j,f in enumerate(me.polygons):f.material_index=(int(j%2==0)if j<352 else 2);f.use_smooth=True
        for n,v,typ in [('peel_lip',row['lip'],'FLOAT'),('peel_phase',[row['phase']]*len(row['thin']),'FLOAT'),('bark_rest_position',row['full'],'FLOAT_VECTOR'),('V45 paper start local day',[row['actual_mature_paper_start_local_day']]*len(row['thin']),'FLOAT'),('V45 paper end local day',[row['actual_mature_paper_end_local_day']]*len(row['thin']),'FLOAT')]:
            a=me.attributes.new(n,typ,'POINT');a.data.foreach_set('vector'if typ=='FLOAT_VECTOR'else'value',np.asarray(v,'f4').reshape(-1))
        b=ob.shape_key_add(name='Actual original slim source host seat',from_mix=False);b.data.foreach_set('co',np.frombuffer(shape(row['thin']),'<f4'));f=ob.shape_key_add(name='Actual mature source dry paper host rest',from_mix=False);f.data.foreach_set('co',np.frombuffer(shape(row['full']),'<f4'));driver(f,'value',gain,VA)
        k=ob.shape_key_add(name='Actual longitudinal dry free edge curl',from_mix=False);k.relative_key=f;k.data.foreach_set('co',np.frombuffer(shape(row['curl']),'<f4'))
        off=row['phase']*365.;start=row['actual_mature_paper_start_local_day'];end=row['actual_mature_paper_end_local_day'];day=f'(d+{off:.8f}-365*(d+{off:.8f}>=365))';duration=end-start-13.
        # Official Blender simple-expression smoothstep: continuously
        # curled from actual local tissue age start through release window.
        expr=f'({gain})*smoothstep(0,1,min(1,max(0,({day}-{start:.7f})/{duration:.7f})))';assert len(expr)<256;driver(k,'value',expr,VA+VD)
        for q in ('hide_render','hide_viewport'):driver(ob,q,f'max(a<22,max({day}<{start:.7f},{day}>={end:.7f}))',VA+VD)
        groups={}
        for j,owner in enumerate(row['owner']):groups.setdefault(owner,[]).append(j)
        for owner,ix in groups.items():
            vg=ob.vertex_groups.new(name=f'Existing axis {owner}');vg.add(ix,1.,'REPLACE');md=ob.modifiers.new(f'Shared living rings follow {owner}','HOOK');md.object=owners[owner];md.vertex_group=vg.name;md.falloff_type='NONE';md.matrix_inverse=Matrix.Translation(-Vector(P.xyz(owner)))
        ob['actual_source_phase_offset_days']=off;ob['actual_source_island_id']=row['actual_island_seed_id'];ob['actual_mature_only_peel']=True;ob['actual_primary_older_peel_start']=start;ob['actual_primary_older_peel_end']=end
        K=ob.data.shape_keys.key_blocks;actual=[points(x)for x in K];expected=[shape(row['thin']),shape(row['full']),shape(row['curl'])];drs=list(ob.data.shape_keys.animation_data.drivers)
        print('V45 exact broad primary source shape and simple driver '+json.dumps(dict(name=name,actual_sha=[H(x)for x in actual],expected_sha=[H(x)for x in expected],actual_driver_rows=[dict(path=f.data_path,expression=f.driver.expression,simple=bool(f.driver.is_simple_expression))for f in drs]),sort_keys=True),flush=True)
        assert actual==expected and K[1].relative_key==K[0] and K[2].relative_key==K[1]
        assert len(drs)==2 and all(f.driver.is_simple_expression for f in drs)
        results.append(dict(name=name,actual_three_literal_geometry_keys_sha256=[H(points(x))for x in K],actual_source_island=row['actual_island_seed_id'],actual_source_native_hook_owner_count=len(groups)))
    assert original_keys==[[H(points(x))for x in o.data.shape_keys.key_blocks]for o in prior]
    fact=dict(scope='Actual additional mature paper source native author only; no stock/optical or complete shedding acceptance.',actual_independent_source_receipt_sha256=H((source/'source-proof.json').read_bytes()),actual_new_source_sheet_byte_sha256=H(raw),actual_original_97_native_keys_untouched=True,actual_new_source_sheet_count=len(rows),actual_source_new_peel_native_rows=results)
    D.texts.new('V45 broad primary physical cortex geometry receipt').write(json.dumps(fact,sort_keys=True,indent=2));return fact
