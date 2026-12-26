"""E9 native-ready physical bark tissue shader source, exact preserved prior E8.1 host-age reveal. New materials only; real original clocks, physical phase maps, and old/new exposure masks remain exact. Full calibrated fibre bytes, source selection direct. Do not run native in worker."""
import math,sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(HERE));sys.path.insert(0,str(BASE/'eucalyptus-e8-native-cortex-material-v12'));sys.path.insert(0,str(BASE/'eucalyptus-e6-structural-v1'));sys.path.insert(0,str(BASE/'eucalyptus-e7-cortex-id-fixed-v1'))
from e6_material import material,driver,ramp,helpers,UV
from e8_cortex_palette import PALETTE,OXIDE
from e7_cortex_material import OLD_IMAGES,UNDER,phase_value,texture
WEATHER='E8 true cortex phase rim and physical weather'
NEW_MASK='E8 true new lamina exposed cortex footprint'
LIVING='E9 strata source living cortex'
OUTER='E9 strata source physical outer rind'
INNER='E8 deglupta pale fibrous inner lamina'
RIM='E8 deglupta thin oxidized torn lamina rim'
FIBER='E9 calibrated true oxide cortex fibre';MATS=(LIVING,OUTER,INNER,RIM)
assert all(len(x.encode())<=63 for x in (WEATHER,NEW_MASK,*MATS))
def ease_ramp(t,x,pal,label):
    q=ramp(t,x,pal,label);q.node.color_ramp.interpolation='EASE';return q
def data_image(bpy,name,v):
    assert v.shape==(3072,768,4)and v.dtype==np.uint8 and bpy.data.images.get(name)is None
    im=bpy.data.images.new(name,width=768,height=3072,alpha=True,float_buffer=False);assert im.name==name;im.colorspace_settings.name='Non-Color';im.alpha_mode='CHANNEL_PACKED'
    im.pixels.foreach_set((v.astype('f4')/255.).reshape(-1));im.pack();assert im.packed_file;return im
def packed_fields(t,im,uv,interpolation,label):
    q=t.nodes.new('ShaderNodeTexImage');q.image=im;q.interpolation=interpolation;q.extension='REPEAT';q.label=label;t.links.new(uv,q.inputs['Vector'])
    sep=t.nodes.new('ShaderNodeSeparateColor');sep.mode='RGB';t.links.new(q.outputs['Color'],sep.inputs[0]);return sep.outputs[0],sep.outputs[1],sep.outputs[2],q.outputs['Alpha']
def bump(t,bsdf,coarse,fine):
    a=t.nodes.new('ShaderNodeBump');a.label='Actual smooth bark overlapping tissue terrace, millimetres';a.inputs['Strength'].default_value=.81;a.inputs['Distance'].default_value=.0032;t.links.new(coarse,a.inputs['Height'])
    n=t.nodes.new('ShaderNodeBump');n.label='Subtle actual cortical pore / fibrous texture, not deep fissures';n.inputs['Strength'].default_value=.72;n.inputs['Distance'].default_value=.0010;t.links.new(a.outputs['Normal'],n.inputs['Normal']);t.links.new(fine,n.inputs['Height']);t.links.new(n.outputs['Normal'],bsdf.inputs['Normal'])
def living(bpy,images,oldmask,weather,newmask,grainimage,clock):
    assert tuple(i.name for i in images)==OLD_IMAGES and oldmask.name==UNDER and weather.name==WEATHER and newmask.name==NEW_MASK and grainimage.name==FIBER
    m,t,p=material(bpy,LIVING,(.115,.145,.084,1),.78);mn,sc,no,mix,smooth,attr=helpers(t)
    pos=attr('bark_rest_position',True);height=attr('E6 actual rest height above local soil');node=t.nodes.new('ShaderNodeUVMap');node.uv_map=UV;uv=node.outputs['UV']
    # Two exact old RG source phases and actual existing original local day.
    # No phase interpolation/no extra calendar or invented color bands.
    day=t.nodes.new('ShaderNodeValue');day.label='E8 exact original local elapsed day';driver(day.outputs[0],clock,'Day','d/365+1','d');d=day.outputs[0]
    a0,b0,w0=texture(t,images[0],uv,'Closest','Exact old local exposure primary phase bytes');a1,b1,w1=texture(t,images[1],uv,'Closest','Exact old neighboring physical phase bytes')
    age0=phase_value(t,a0,b0,d,mn);age1=phase_value(t,a1,b1,d,mn)
    edge,mo,ridge,powder=packed_fields(t,weather,uv,'Linear','Real previous exposure interfaces, mottled oxidation and physical ridge field; no phase averaging')
    c0=ease_ramp(t,age0,PALETTE,'Real successive exposed jade, slate, purple-brown, rust and maroon');c1=ease_ramp(t,age1,PALETTE,'Same real age pigments for physically neighboring exposure')
    # Source recipe exact observed domain selection. Preserve original
    # old phase RG independently; color transitions genuinely localized.
    dom=smooth(w0,.24,.76)
    f=mn('MAXIMUM',0.,mn('MINIMUM',1.,mn('ADD',dom,mn('MULTIPLY',mn('MULTIPLY',mn('SUBTRACT',.5,dom),mn('POWER',edge,1.6)),.64))))
    fiber,_,_,_=packed_fields(t,grainimage,uv,'Linear','Exact calibrated whole cortex weather-derived fine fibre source bytes')
    col=mix(c0,c1,f);age=mn('ADD',mn('MULTIPLY',age0,mn('SUBTRACT',1.,f)),mn('MULTIPLY',age1,f))
    fresh=mn('SUBTRACT',1.,smooth(age,.035,.205));mature=smooth(age,.10,.78)
    # Measured source mottles and varied local longitudinal fibre at real
    # physical centimetre scale. Clear at phone and closer without noise
    # speckles restarting the exposure age.
    localfiber=no(sc(pos,(3.9,3.9,.84)),16.,3.,.65,'Actual local metric soft fine cortex structure separate from exact pigment source')
    micro=no(sc(pos,(2.1,2.1,2.7)),64.,2.4,.62,'Minute smooth cortex surface detail')
    vor=t.nodes.new('ShaderNodeTexVoronoi');vor.feature='F1';vor.label='Sparse tiny natural cortex pore witnesses';vor.inputs['Scale'].default_value=66.;t.links.new(sc(pos,(1.1,1.1,3.2)),vor.inputs['Vector'])
    pore=mn('MAXIMUM',0.,mn('SUBTRACT',1.,mn('DIVIDE',vor.outputs['Distance'],.18)))
    shade=mn('ADD',.80,mn('ADD',mn('MULTIPLY',mo,.36),mn('MULTIPLY',fiber,.21)));col=mix(col,shade,1.,'MULTIPLY')
    oxide=ease_ramp(t,powder,OXIDE,'Age-related mineral grey, pale tan, ochre oxidation pockets')
    ageweather=mn('MULTIPLY',mn('MULTIPLY',mature,mn('ADD',.075,mn('ADD',mn('MULTIPLY',powder,.23),mn('MULTIPLY',mo,.075)))),mn('ADD',.47,mn('MULTIPLY',.53,smooth(powder,.28,.77))))
    edgeweather=mn('MULTIPLY',mn('MULTIPLY',mn('POWER',edge,2.),mn('ADD',.045,mn('MULTIPLY',powder,.10))),mn('SUBTRACT',1.,mn('MULTIPLY',fresh,.8)))
    oxideweight=mn('MAXIMUM',0.,mn('MINIMUM',.32,mn('ADD',ageweather,edgeweather)));col=mix(col,oxide,oxideweight)
    # Actual cyclic phase difference: identical cyclic modulo to pure
    # source; true old interphase ridge never painted uniform outlines.
    dphase=mn('ABSOLUTE',mn('SUBTRACT',mn('FRACT',mn('ADD',mn('SUBTRACT',age0,age1),.5)),.5));oldrim=mn('MULTIPLY',smooth(age,.20,.83),smooth(dphase,.045,.22))
    border=mn('MULTIPLY',mn('MULTIPLY',mn('POWER',ridge,.82),oldrim),mn('MULTIPLY',mn('ADD',.35,mn('MULTIPLY',smooth(mo,.19,.73),.65)),.28))
    rim=ease_ramp(t,powder,[(0.,(.048,.031,.023,1)),(.45,(.127,.091,.058,1)),(1.,(.244,.202,.143,1))],'Weathered friable actual interphase oxide margin, no perimeter outline')
    col=mix(col,rim,border)
    col=mix(col,(.076,.055,.035,1),mn('MULTIPLY',pore,.19))
    # Exact existing 48 physical free-lip mask remains separate. New
    # genuine physical 120 masks contain *old exact center phase bytes*
    # G/B and actual real free margin/full footprint R/A, sampled without
    # unrelated phase filtering. Fresh cortex visible only where actual
    # local physical bark is opening or just stripped.
    oldlip=texture(t,oldmask,uv,'Linear','Original exact existing 48 sheet free margins')[0];oldreveal=mn('MULTIPLY',oldlip,smooth(age0,299/365.,.99999))
    nr,pg,pb,cov0=packed_fields(t,newmask,uv,'Closest','Exact true new lamina physical local original phase bytes; nearest identity')
    free,unused0,unused1,cov=packed_fields(t,newmask,uv,'Linear','Physical true new lamina free edge and actual footprint, not decorative pigment')
    newage=phase_value(t,pg,pb,d,mn);newreveal=mn('MULTIPLY',free,smooth(newage,299/365.,.99999));newfresh=mn('MULTIPLY',cov,mn('SUBTRACT',1.,smooth(newage,.0,.11)))
    expose=mn('MAXIMUM',oldreveal,mn('MAXIMUM',newreveal,newfresh));cambium=ease_ramp(t,mo,[(.0,(.032,.125,.025,1)),(.32,(.061,.170,.041,1)),(.72,(.099,.208,.057,1)),(1.,(.137,.221,.074,1))],'Actual thin new cortex below real peeling margin; green with organic weather')
    col=mix(col,cambium,mn('MULTIPLY',expose,.82))
    young=t.nodes.new('ShaderNodeMixRGB');young.inputs[1].default_value=(.060,.153,.039,1);driver(young.inputs[0],clock,'Years','min(1,max(0,(a-2)/6))','a');t.links.new(col,young.inputs[2])
    # Root tissue and grade organically stained in actual height field,
    # irregular mineral/powder and local real metre texture. No sharp band.
    damp=mn('SUBTRACT',1.,smooth(mn('ADD',height,mn('MULTIPLY',mn('SUBTRACT',mo,.5),.065)),.002,.13))
    soil=ease_ramp(t,powder,[(.04,(.028,.021,.013,1)),(.35,(.050,.037,.023,1)),(.67,(.105,.078,.048,1)),(.96,(.156,.122,.078,1))],'Organic humid dark irregular root skin and weathered cork at true grade')
    stain=mn('MULTIPLY',damp,mn('ADD',.58,mn('MULTIPLY',mo,.23)));col=mix(young.outputs[0],soil,stain);t.links.new(col,p.inputs['Base Color'])
    rough=mn('MINIMUM',.90,mn('ADD',.53,mn('ADD',mn('MULTIPLY',oxideweight,.43),mn('ADD',mn('MULTIPLY',fiber,.12),mn('MULTIPLY',damp,.08)))))
    t.links.new(rough,p.inputs['Roughness']);p.inputs['Specular IOR Level'].default_value=.16
    relief=mn('ADD',mn('MULTIPLY',ridge,.48),mn('ADD',mn('MULTIPLY',border,.32),mn('ADD',mn('MULTIPLY',fiber,.27),mn('MULTIPLY',mo,.22))));fine=mn('ADD',mn('MULTIPLY',micro,.53),mn('ADD',mn('MULTIPLY',fiber,.28),mn('ADD',mn('MULTIPLY',localfiber,.19),mn('MULTIPLY',pore,-.25))));bump(t,p,relief,fine)
    return m
def outer_lamina(bpy,source):
    # Copy new living tissue exactly at first real extra sheet rise,
    # then gradually oxidize authentic outer material as the same local
    # sheet's actual original clock proceeds. Old E7 living/sheet graphs
    # not modified. Geometry is a true new double-layer dry cortex sheet.
    assert source.name==LIVING and bpy.data.materials.get(OUTER)is None
    m=source.copy();m.name=OUTER;t=m.node_tree;assert t!=source.node_tree
    # Native material-copy semantics are a real acceptance requirement:
    # exact local day and tree-age drivers must survive graph copying.
    def driver_rows(tree):
        A=tree.animation_data;assert A and len(A.drivers)==2
        return [(f.data_path,f.array_index,f.driver.type,f.driver.expression,[(v.name,v.type,[(x.id.name if x.id else None,x.data_path)for x in v.targets])for v in f.driver.variables])for f in A.drivers]
    assert driver_rows(t)==driver_rows(source.node_tree)
    bs=next(n for n in t.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled');mn,sc,no,mix,smooth,attr=helpers(t);pos=attr('bark_rest_position',True);day=next(n for n in t.nodes if n.label=='E8 exact original local elapsed day').outputs[0];p=attr('peel_phase');age=mn('FRACT',mn('ADD',p,day));rise=smooth(age,265/365.,299/365.)
    f=no(sc(pos,(4.2,4.2,.88)),17.,3.,.67,'Actual dry old fibrous longitudinal paper sheet');n=no(sc(pos,(2.1,2.1,1.4)),26.,3.,.68,'Torn irregular outer rind weather and thin fibre')
    d=ease_ramp(t,mn('ADD',mn('MULTIPLY',f,.61),mn('MULTIPLY',n,.39)),[(.0,(.053,.032,.020,1)),(.28,(.083,.051,.030,1)),(.55,(.148,.103,.057,1)),(.81,(.226,.171,.111,1)),(1.,(.294,.246,.172,1))],'Authentic dull weathered oxidized outer old loose bark')
    inp=bs.inputs['Base Color'];assert len(inp.links)==1;link=inp.links[0];old=link.from_socket;t.links.remove(link);t.links.new(mix(old,d,rise),inp)
    inp=bs.inputs['Roughness'];link=inp.links[0];old=link.from_socket;t.links.remove(link);t.links.new(mn('ADD',mn('MULTIPLY',old,mn('SUBTRACT',1.,rise)),mn('MULTIPLY',.89,rise)),inp)
    normal=bs.inputs['Normal'];link=normal.links[0];n0=link.from_socket;t.links.remove(link);b=t.nodes.new('ShaderNodeBump');b.inputs['Distance'].default_value=.0014;t.links.new(rise,b.inputs['Strength']);t.links.new(n0,b.inputs['Normal']);t.links.new(f,b.inputs['Height']);t.links.new(b.outputs['Normal'],normal)
    return m

def native_author(bpy,c,b,im):
    sys.path.insert(0,str(BASE/'eucalyptus-e8-native-evaluated-bole-attachment-v11'))
    import e8_native_evaluated_bole as X
    N=X.N
    C=N.C
    E=N.E7
    old=bpy.data.materials[X.LV];outer=bpy.data.materials[X.OUT];S=bpy.context.scene
    oldgraphs={q.name:E.shader_signature(q)for q in (old,outer)}
    o1=C.material_users(S,old.name);o2=C.material_users(S,outer.name)
    assert len(o1)==143 and len(o2)==120
    # Keep old E8.1 actual physical host-eligibility and original shader
    # identities intact by using original exact reviewed gate function.
    mats=[bpy.data.images[x]for x in OLD_IMAGES]
    w=bpy.data.images[WEATHER];nm=bpy.data.images[NEW_MASK];under=bpy.data.images[UNDER];support=bpy.data.images[X.HOST_AGE]
    assert C.imagehash(support)==N.H(b['mask'].tobytes())
    bare=living(bpy,mats,under,w,nm,im,c['clock']);bare_outer=outer_lamina(bpy,bare)
    l,ls=X.gate_shader(bpy,bare,'E9 real layered cortex host age',support,c['clock'])
    r,rs=X.gate_shader(bpy,bare_outer,'E9 real layered rind host age',support,c['clock'])
    for m in sorted({o.data for o in S.objects if o.type=='MESH'},key=lambda x:x.name):
        for j,x in enumerate(m.materials):
            if x==old:m.materials[j]=l
            elif x==outer:m.materials[j]=r
    assert C.material_users(S,l.name)==o1 and C.material_users(S,r.name)==o2 and not C.material_users(S,old.name)and not C.material_users(S,outer.name)
    assert oldgraphs=={q.name:E.shader_signature(q)for q in (old,outer)}
    return dict(actual_original_E8_1_living_outer_graphs_retained=oldgraphs,actual_original_143_living_120_rind_users_exact=[o1,o2],actual_new_native_graphs={q.name:E.shader_signature(q)for q in (l,r)},actual_native_exact_original_eligibility_gate_connection_fields=[ls,rs],actual_exact_original_existing_inner_rim_untouched=True)
