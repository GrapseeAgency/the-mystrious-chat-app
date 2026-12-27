"""Independent material-only older living cortex source variant. Preserve
old graph, original exact phase/clocks, young tissue, soil and geometry.
Uses literal source measured-grid grain, not a new random field."""
import hashlib,json,math
from pathlib import Path
import numpy as np
from native_age_specific_strata_from_exact_fields_v50 import helpers,packed_image,E
def H(x):return hashlib.sha256(x).hexdigest()
def install(bpy,S,D,C,source):
    source=Path(source);p=json.load(open(source/'source-proof.json'));raw=(source/'actual-metric-living-cortex-mineral-grain.raw').read_bytes();assert p['actual_candidate_ready'] and p['actual_original_source_phase_clocks_unchanged']and H(raw)==p['actual_mineral_grain_source_sha256']
    names=[E.ATLAS_NAME,E.ATLAS_2,'Replayed actual phase-boundary mineral fibre and rind weather'];im=[D.images[n]for n in names]
    for im0,k in zip(im,('actual_original_primary_sha256','actual_original_neighbor_sha256','actual_original_cortex_field_sha256')):
        assert im0.packed_file and im0.colorspace_settings.name=='Non-Color';a=np.empty(len(im0.pixels),'f4');im0.pixels.foreach_get(a);assert H(np.rint(np.clip(a,0.,1.)*255).astype('u1').tobytes())==p[k]
    old=D.materials['Replayed physical rainbow cortex age strata'];old.use_fake_user=True;m=old.copy();m.name='V66 actual aged living cortex mineral grain';g=m.node_tree;P=next(n for n in g.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled')
    mn,mix,sm,stretch,noise,tex,attr=helpers(g);src=packed_image(bpy,'V66 actual old source mineral grain texture',raw)
    uv=next(n for n in g.nodes if n.bl_idname=='ShaderNodeUVMap'and n.uv_map==E.UV_NAME).outputs['UV'];v=[n for n in g.nodes if n.bl_idname=='ShaderNodeValue'];assert len(v)==1;day=v[0].outputs[0]
    ages=[]
    for im0 in im[:2]:
        a,b,_,_=tex(im0,uv,'Closest');phase=mn('DIVIDE',mn('ARCTAN2',mn('SUBTRACT',mn('MULTIPLY',b,2.),1.),mn('SUBTRACT',mn('MULTIPLY',a,2.),1.)),math.tau);ages.append(mn('FRACT',mn('ADD',phase,day)))
    _,_,w,_=tex(im[0],uv,'Linear');f=mn('ADD',mn('MULTIPLY',.94,sm(w,.43,.57)),mn('MULTIPLY',.06,w));dry,grain,rim,patch=tex(src,uv,'Linear');o0=sm(ages[0],.39,.81);o1=sm(ages[1],.39,.81);oldmask=mn('ADD',mn('MULTIPLY',o0,mn('SUBTRACT',1.,f)),mn('MULTIPLY',o1,f))
    age=g.nodes.new('ShaderNodeValue');fc=age.outputs[0].driver_add('default_value');d=fc.driver;d.type='SCRIPTED';d.expression='min(1,max(0,(a-7.5)/4.5))';v=d.variables.new();v.name='a';v.type='SINGLE_PROP';v.targets[0].id=C;v.targets[0].data_path='["Years"]';assert d.is_simple_expression
    h=attr('Replayed source actual local grade height');grade=sm(h,.12,.35);gate=mn('MULTIPLY',grade,sm(age.outputs[0],0.,1.));weather=mn('MULTIPLY',gate,mn('MULTIPLY',oldmask,mn('ADD',.11,mn('ADD',mn('MULTIPLY',.47,sm(dry,.37,.81)),mn('MULTIPLY',.11,rim)))))
    ramp=g.nodes.new('ShaderNodeValToRGB');ramp.label='Actual older source mineral oxide, no fresh green override';R=ramp.color_ramp;rows=p['actual_new_local_aged_oxide_palette'];R.interpolation='LINEAR';R.elements[0].position=rows[0][0];R.elements[0].color=(*rows[0][1],1.);R.elements[1].position=rows[-1][0];R.elements[1].color=(*rows[-1][1],1.)
    for x,c in rows[1:-1]:R.elements.new(x).color=(*c,1.)
    g.links.new(dry,ramp.inputs[0]);base=P.inputs['Base Color'].links[0].from_socket;rough=P.inputs['Roughness'].links[0].from_socket;normal=P.inputs['Normal'].links[0].from_socket
    color=mix(base,ramp.outputs[0],weather);g.links.new(color,P.inputs['Base Color']);g.links.new(mn('MINIMUM',.98,mn('ADD',rough,mn('MULTIPLY',weather,.20))),P.inputs['Roughness'])
    b=g.nodes.new('ShaderNodeBump');b.label='V66 true source metric older grain local optical relief';b.inputs['Distance'].default_value=.0018;g.links.new(mn('MULTIPLY',weather,.82),b.inputs['Strength']);g.links.new(mn('ADD',mn('MULTIPLY',grain,.68),mn('MULTIPLY',rim,.32)),b.inputs['Height']);g.links.new(normal,b.inputs['Normal']);g.links.new(b.outputs['Normal'],P.inputs['Normal'])
    names=[];seen=set()
    for o in S.objects:
        if o.type!='MESH' or o.data.name in seen:continue
        seen.add(o.data.name)
        for j,x in enumerate(o.data.materials):
            if x==old:
                assert o.data.attributes.get('Replayed source actual local grade height') is not None
                o.data.materials[j]=m;names.append((o.data.name,j))
    assert names and D.objects['Wood continuous bole · shared annual rings'].data.materials[0]==m
    fact={'scope':'Separate actual source material optical weathering on older living tissues only; no geometry change or native/optic stock claim.','actual_original_material_archived':old.name,'actual_new_material':m.name,'actual_source_mineral_grain_sha256':H(raw),'actual_original_phase_images_exact':True,'actual_changed_living_material_slots':names,'actual_new_weathering_old_tissue_only':True,'actual_new_weathering_juvenile_gate':d.expression,'actual_new_minimum_grade_height_m':.12}
    D.texts.new('V66 actual living cortex mineral source').write(json.dumps(fact,sort_keys=True));return fact
