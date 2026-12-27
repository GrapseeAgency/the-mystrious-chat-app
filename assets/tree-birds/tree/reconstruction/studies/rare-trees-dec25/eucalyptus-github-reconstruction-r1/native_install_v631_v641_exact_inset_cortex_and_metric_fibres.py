"""Source-only native stage: physical convex trimming of exact original V61
evaluated shell, metric fibres and role-specific age optics. Original
V61 raw source data and all old109 papers preserved. No author/save/run."""
import hashlib,json
from pathlib import Path
import numpy as np
from native_install_v61_temporally_separated_host_bound_cortex import mn,vec,attr,combine,att
def H(x):return hashlib.sha256(x).hexdigest()
def source_field(g,name,kind='Fac'):
    n=g.nodes.new('ShaderNodeAttribute');n.attribute_name=name;n.attribute_type='GEOMETRY';return n.outputs[kind]
def shader_ramp(g,x,rows,label):
    n=g.nodes.new('ShaderNodeValToRGB');n.label=label;r=n.color_ramp;r.interpolation='LINEAR'
    while len(r.elements)>2:r.elements.remove(r.elements[-1])
    r.elements[0].position=rows[0][0];r.elements[0].color=(*rows[0][1],1.);r.elements[1].position=rows[-1][0];r.elements[1].color=(*rows[-1][1],1.)
    for p,c in rows[1:-1]:r.elements.new(p).color=(*c,1.)
    g.links.new(x,n.inputs[0]);return n.outputs[0]
def shader_mix(g,f,a,b,blend='MIX'):
    n=g.nodes.new('ShaderNodeMixRGB');n.blend_type=blend
    for i,x in enumerate((f,a,b)):
        if isinstance(x,(tuple,float,int)):n.inputs[i].default_value=x
        else:g.links.new(x,n.inputs[i])
    return n.outputs[0]
def shader_metric_noise(g,chart,scale,detail,label):
    z=g.nodes.new('ShaderNodeVectorMath');z.operation='MULTIPLY';g.links.new(chart,z.inputs[0]);z.inputs[1].default_value=scale
    n=g.nodes.new('ShaderNodeTexNoise');n.label=label;n.inputs['Scale'].default_value=1.;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.66;g.links.new(z.outputs[0],n.inputs['Vector']);return n.outputs['Fac']
def material_variants(D,source_names,p):
    result=[]
    for i,name in enumerate(source_names):
        old=D.materials[name];m=old.copy();m.name='V64 real metric longitudinal paper fibre '+('outer','underside','torn edge')[i];g=m.node_tree;P=next(n for n in g.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled')
        # Original material has exact local source cohort day driver and
        # opacity mix already wired. The new optical surfaces use the same
        # phase and use that identical existing driven Value.
        values=[n for n in g.nodes if n.bl_idname=='ShaderNodeValue'];assert len(values)==1;day=values[0].outputs[0];phase=source_field(g,'peel_phase');a=mn(g,'FRACT',mn(g,'ADD',phase,day))
        chart=source_field(g,'V64 actual metric fibre chart','Vector');edge=source_field(g,'V64 physical free margin distance');lip=source_field(g,'peel_lip')
        rows=p[('actual_outer_palette','actual_under_palette','actual_edge_palette')[i]];color=shader_ramp(g,a,rows,'Actual same old cortex phase, warm oxidized surface')
        fib=shader_metric_noise(g,chart,(54.,4.5,7.),2.3,'Actual longitudinal fibre metric, 18.5mm transverse')
        fine=shader_metric_noise(g,chart,(190.,22.,11.),2.2,'Actual fine separated paper fibres, 5.3mm transverse')
        weather=shader_metric_noise(g,chart,(18.,4.,6.),2.0,'Broken older paper weathering along actual strip')
        # Near actual cut edge only, pale abraded fibres; keep outer material
        # copper/weathered brown, underside pale paper, edge dark ochre.
        e=mn(g,'MAXIMUM',0.,mn(g,'SUBTRACT',1.,mn(g,'DIVIDE',edge,.011)))
        powder=mn(g,'MULTIPLY',mn(g,'POWER',e,1.8),mn(g,'ADD',.10,mn(g,'MULTIPLY',fine,.67)))
        stains=mn(g,'MULTIPLY',weather,.32 if i==0 else .13)
        color=shader_mix(g,stains,color,(.291,.244,.168,1.) if i==0 else (.315,.265,.190,1.))
        color=shader_mix(g,1.,color,mn(g,'ADD',.68,mn(g,'ADD',mn(g,'MULTIPLY',fib,.38),mn(g,'MULTIPLY',fine,.12))),'MULTIPLY')
        color=shader_mix(g,mn(g,'MULTIPLY',powder,.66 if i==0 else .37),color,(.394,.343,.258,1.))
        g.links.new(color,P.inputs['Base Color']);g.links.new(mn(g,'MINIMUM',.98,mn(g,'ADD',.74 if i==0 else .82,mn(g,'ADD',mn(g,'MULTIPLY',weather,.15),mn(g,'MULTIPLY',powder,.09)))),P.inputs['Roughness']);P.inputs['Specular IOR Level'].default_value=.08
        # Actual paper thickness .36mm; shader fibre relief remains a
        # small optical microstructure, not 6mm fake extruded bark.
        b=g.nodes.new('ShaderNodeBump');b.label='True paper-fibre optical microrelief';b.inputs['Distance'].default_value=.00034 if i!=2 else .00018;b.inputs['Strength'].default_value=.84;g.links.new(mn(g,'ADD',mn(g,'MULTIPLY',fib,.68),mn(g,'MULTIPLY',fine,.32)),b.inputs['Height']);g.links.new(b.outputs['Normal'],P.inputs['Normal'])
        result.append(m)
    return result
def install_refined_paper(bpy,S,D,C,source,refined,fibres):
    source,refined,fibres=map(Path,(source,refined,fibres));raw=(source/'new-host-bound-cortical-shell-source.json').read_bytes();r=(refined/'actual-refined-real-shell-source.json').read_bytes();c=(fibres/'actual-refined-metric-fibre-fields.json').read_bytes();a=json.load(open(refined/'source-proof.json'));p=json.load(open(fibres/'source-proof.json'));assert a['actual_candidate_ready'] and p['actual_candidate_ready'] and H(raw)==a['actual_parent_source_sha256']==p['actual_parent_geometry_source_sha256'] and H(r)==a['actual_refined_source_sha256']==p['actual_refined_source_sha256'] and H(c)==p['actual_refined_chart_sha256'];assert a['actual_corrected_exact_positive_support_failed_faces']==0;proof=json.load(open(refined/'independent-exact-inherited-sweep-proof.json'));assert proof['actual_candidate_ready'] and proof['actual_refined_source_sha256']==H(r) and proof['actual_fibre_source_sha256']==H(c) and proof['actual_all_new_face_supports_checked']==a['actual_new_faces']
    original=json.loads(raw);R=json.loads(r);C0=json.loads(c);assert len(original)==len(R)==len(C0)==45
    o=D.objects['V61 actual host bound cortical paper shells'];assert len(o.data.vertices)==10710 and len(o.data.polygons)==10620 and len(o.modifiers)==1
    old=o.modifiers[0].node_group;assert old.name=='V61 actual living cortex host-bound shell field';old.use_fake_user=True
    old_roles=[x.name for x in o.data.materials];assert len(old_roles)==3 and all(x.startswith('V61 actual retained host-bound ')for x in old_roles)
    # Keep the original V61 group data untouched. Distinct copy exposes
    # indexed evaluated original shell before old opacity deletion, retaining
    # all original attributes and shape positions for exact interpolation.
    staged=old.copy();staged.name='V63 preserved V61 full index source before opacity delete';out=next(n for n in staged.nodes if n.bl_idname=='NodeGroupOutput');old_delete=out.inputs['Geometry'].links[0].from_node;assert old_delete.bl_idname=='GeometryNodeDeleteGeometry'
    store=old_delete.inputs['Geometry'].links[0].from_node;assert store.bl_idname=='GeometryNodeStoreNamedAttribute'and store.inputs['Name'].default_value=='actual_v61_cortex_opacity'
    staged.links.new(store.outputs['Geometry'],out.inputs['Geometry']);o.modifiers[0].node_group=staged
    X=[];F=[];M=[];I=[];W=[];U=[];E=[];L=[];P=[];patch=[];local=[];base=0
    for old0,row,chart in zip(original,R,C0):
        assert old0['patch_id']==row['patch_id']==chart['patch_id'];assert row['actual_original_phase']==old0['phase'] and row['actual_original_intervals']==old0['actual_global_nonoverlap_visibility_intervals']
        x=row['actual_preview_full_refined'];f=row['actual_refined_closed_faces'];i=np.asarray(row['actual_original_source_indices'],'i4');w=np.asarray(row['actual_convex_source_weights'],'<f4');assert i.min()>=0 and i.max()<len(old0['actual_preview_full']) and i.shape==w.shape and np.max(abs(w.sum(1)-1))<1e-6
        j=len(X);X.extend(x);F.extend(tuple(j+k for k in z)for z in f);M.extend(row['actual_face_roles']);I.extend((i+base).tolist());W.extend(w.tolist());U.extend(chart['metric_chart']);E.extend(chart['free_margin_distance_m']);L.extend(chart['real_lip']);P.extend([old0['phase']]*len(x));patch.extend([row['patch_id']]*len(x));local.extend(range(len(x)));base+=len(old0['actual_preview_full'])
    assert base==len(o.data.vertices) and len(X)==a['actual_new_vertices']and len(F)==a['actual_new_faces']
    me=D.meshes.new('V63 literal physical inset torn cortex source');me.from_pydata(X,[],F);me.update();prototype=D.objects.new(me.name,me);D.collections['02 · continuous stem sections'].objects.link(prototype)
    # Source placed far outside any camera; geometric modifier overrides
    # every position using actual original evaluated shell samples.
    prototype.location=(1200,1200,1200)
    mats=material_variants(D,old_roles,p)
    for mat in mats:me.materials.append(mat)
    for j,f in enumerate(me.polygons):f.material_index=M[j];f.use_smooth=True
    I=np.asarray(I,'i4');W=np.asarray(W,'f4')
    for i in range(3):att(me,'V63 actual old evaluated index '+str(i),'INT',I[:,i]);att(me,'V63 actual convex weight '+str(i),'FLOAT',W[:,i])
    att(me,'V64 actual metric fibre chart','FLOAT_VECTOR',U);att(me,'V64 physical free margin distance','FLOAT',E);att(me,'peel_lip','FLOAT',L);att(me,'peel_phase','FLOAT',P);att(me,'V63 actual source shell patch','INT',patch);att(me,'V63 actual source shell local','INT',local)
    g=D.node_groups.new('V63 convex original evaluated triangle real torn margin','GeometryNodeTree');g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    inp=g.nodes.new('NodeGroupInput').outputs['Geometry'];output=g.nodes.new('NodeGroupOutput').inputs['Geometry'];mod=o.modifiers.new('V63 real cut edge and V64 actual fibre roles','NODES');mod.node_group=g
    ob=g.nodes.new('GeometryNodeObjectInfo');ob.transform_space='ORIGINAL';ob.inputs['Object'].default_value=prototype;mesh=ob.outputs['Geometry'];pos=g.nodes.new('GeometryNodeInputPosition').outputs[0]
    def sample(i,typ,value):
        s=g.nodes.new('GeometryNodeSampleIndex');s.data_type=typ;s.domain='POINT';s.clamp=False;g.links.new(inp,s.inputs['Geometry']);available=[x for x in s.inputs if x.name=='Value'and x.enabled and not getattr(x,'is_unavailable',False)];assert len(available)==1;g.links.new(value,available[0]);g.links.new(attr(g,'V63 actual old evaluated index '+str(i),'INT'),s.inputs['Index']);v=[x for x in s.outputs if x.name=='Value'and x.enabled and not getattr(x,'is_unavailable',False)];assert len(v)==1;return v[0]
    V=[vec(g,'SCALE',sample(i,'FLOAT_VECTOR',pos),attr(g,'V63 actual convex weight '+str(i),'FLOAT'))for i in range(3)];n=g.nodes.new('GeometryNodeSetPosition');g.links.new(mesh,n.inputs['Geometry']);g.links.new(combine(g,V),n.inputs['Position'])
    alpha=sample(0,'FLOAT',attr(g,'actual_v61_cortex_opacity','FLOAT'))
    s=g.nodes.new('GeometryNodeStoreNamedAttribute');s.data_type='FLOAT';s.domain='POINT';s.inputs['Name'].default_value='actual_v61_cortex_opacity';g.links.new(n.outputs[0],s.inputs['Geometry']);g.links.new(alpha,s.inputs['Value'])
    de=g.nodes.new('GeometryNodeDeleteGeometry');de.domain='POINT';de.mode='ALL';g.links.new(s.outputs[0],de.inputs['Geometry']);g.links.new(mn(g,'LESS_THAN',alpha,.001),de.inputs['Selection']);g.links.new(de.outputs[0],output)
    assert old_delete.id_data==staged and not old_delete.outputs[0].is_linked and out.inputs['Geometry'].links[0].from_node==store
    fact={'scope':'V63 real physical convex trim of exact source shell and V64 actual arc-length fibre role graphs; original V61 raw data and original group preserved, no native stock or visual acceptance.','actual_original_geometry_source_sha256':H(raw),'actual_new_refined_geometry_source_sha256':H(r),'actual_new_metric_fibre_field_sha256':H(c),'actual_original_raw_10710_vertices_unchanged':len(o.data.vertices)==10710,'actual_old_source_group_preserved':old.name,'actual_new_refined_vertices':len(X),'actual_new_refined_faces':len(F),'actual_new_material_names':[x.name for x in mats],'actual_corrected_strict_swept_source_receipt_sha256':H((refined/'independent-exact-inherited-sweep-proof.json').read_bytes()),'actual_source_needs_independent_native_stock':True}
    S['actual_v63_v64_source_candidate_only']=True;D.texts.new('V63 V64 exact source physical cortex custody').write(json.dumps(fact,sort_keys=True));return fact
