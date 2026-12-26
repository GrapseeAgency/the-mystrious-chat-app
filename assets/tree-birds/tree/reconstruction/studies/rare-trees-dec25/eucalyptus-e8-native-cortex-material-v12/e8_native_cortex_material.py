"""Future E8 native shader author source. Actual same original RG exposure
clock samples, physical phase-edge weather atlas, genuine physical old/new
sheet masks and softly weathered juvenile/mature living cortex. No native
execution/save/CLI. Original E7 materials retained. Same original camera
and actual existing biological clock; new layer material only true sheets."""
import math,sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(HERE));sys.path.insert(0,str(BASE/'eucalyptus-e6-structural-v1'));sys.path.insert(0,str(BASE/'eucalyptus-e7-cortex-id-fixed-v1'))
from e6_material import material,driver,ramp,helpers,UV
from e8_cortex_palette import PALETTE,OXIDE
from e7_cortex_material import OLD_IMAGES,UNDER,phase_value,texture
WEATHER='E8 true cortex phase rim and physical weather'
NEW_MASK='E8 true new lamina exposed cortex footprint'
LIVING='E8 deglupta living layered weathered cortex'
OUTER='E8 deglupta lifting weathered outer lamina'
INNER='E8 deglupta pale fibrous inner lamina'
RIM='E8 deglupta thin oxidized torn lamina rim'
MATS=(LIVING,OUTER,INNER,RIM)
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
    a=t.nodes.new('ShaderNodeBump');a.label='Actual smooth bark overlapping tissue terrace, millimetres';a.inputs['Strength'].default_value=.81;a.inputs['Distance'].default_value=.0027;t.links.new(coarse,a.inputs['Height'])
    n=t.nodes.new('ShaderNodeBump');n.label='Subtle actual cortical pore / fibrous texture, not deep fissures';n.inputs['Strength'].default_value=.72;n.inputs['Distance'].default_value=.00095;t.links.new(a.outputs['Normal'],n.inputs['Normal']);t.links.new(fine,n.inputs['Height']);t.links.new(n.outputs['Normal'],bsdf.inputs['Normal'])
def living(bpy,images,oldmask,weather,newmask,clock):
    assert tuple(i.name for i in images)==OLD_IMAGES and oldmask.name==UNDER and weather.name==WEATHER and newmask.name==NEW_MASK
    m,t,p=material(bpy,LIVING,(.115,.145,.084,1),.78);mn,sc,no,mix,smooth,attr=helpers(t)
    pos=attr('bark_rest_position',True);height=attr('E6 actual rest height above local soil');node=t.nodes.new('ShaderNodeUVMap');node.uv_map=UV;uv=node.outputs['UV']
    # Two exact old RG source phases and actual existing original local day.
    # No phase interpolation/no extra calendar or invented color bands.
    day=t.nodes.new('ShaderNodeValue');day.label='E8 exact original local elapsed day';driver(day.outputs[0],clock,'Day','d/365+1','d');d=day.outputs[0]
    a0,b0,w0=texture(t,images[0],uv,'Closest','Exact old local exposure primary phase bytes');a1,b1,w1=texture(t,images[1],uv,'Closest','Exact old neighboring physical phase bytes')
    age0=phase_value(t,a0,b0,d,mn);age1=phase_value(t,a1,b1,d,mn)
    edge,mo,ridge,powder=packed_fields(t,weather,uv,'Linear','Real previous exposure interfaces, mottled oxidation and physical ridge field; no phase averaging')
    c0=ease_ramp(t,age0,PALETTE,'Real successive exposed jade, slate, purple-brown, rust and maroon');c1=ease_ramp(t,age1,PALETTE,'Same real age pigments for physically neighboring exposure')
    f=mn('MAXIMUM',0.,mn('MINIMUM',1.,mn('ADD',w0,mn('MULTIPLY',mn('MULTIPLY',mn('SUBTRACT',.5,w0),edge),.90))))
    col=mix(c0,c1,f);age=mn('ADD',mn('MULTIPLY',age0,mn('SUBTRACT',1.,f)),mn('MULTIPLY',age1,f))
    fresh=mn('SUBTRACT',1.,smooth(age,.035,.205));mature=smooth(age,.10,.78)
    # Measured source mottles and varied local longitudinal fibre at real
    # physical centimetre scale. Clear at phone and closer without noise
    # speckles restarting the exposure age.
    fiber=no(sc(pos,(3.9,3.9,.84)),16.,3.,.65,'Interrupted fine longitudinal cortex fibres in actual metres')
    micro=no(sc(pos,(2.1,2.1,2.7)),64.,2.4,.62,'Minute smooth cortex surface detail')
    vor=t.nodes.new('ShaderNodeTexVoronoi');vor.feature='F1';vor.label='Sparse tiny natural cortex pore witnesses';vor.inputs['Scale'].default_value=66.;t.links.new(sc(pos,(1.1,1.1,3.2)),vor.inputs['Vector'])
    pore=mn('MAXIMUM',0.,mn('SUBTRACT',1.,mn('DIVIDE',vor.outputs['Distance'],.18)))
    shade=mn('ADD',.79,mn('ADD',mn('MULTIPLY',mo,.38),mn('MULTIPLY',fiber,.14)));col=mix(col,shade,1.,'MULTIPLY')
    oxide=ease_ramp(t,powder,OXIDE,'Age-related mineral grey, pale tan, ochre oxidation pockets')
    ageweather=mn('MULTIPLY',mature,mn('ADD',.12,mn('ADD',mn('MULTIPLY',powder,.29),mn('MULTIPLY',mo,.10))))
    edgeweather=mn('MULTIPLY',mn('MULTIPLY',edge,mn('ADD',.10,mn('MULTIPLY',powder,.20))),mn('SUBTRACT',1.,mn('MULTIPLY',fresh,.65)))
    oxideweight=mn('MINIMUM',.46,mn('ADD',ageweather,edgeweather));col=mix(col,oxide,oxideweight)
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
    damp=mn('SUBTRACT',1.,smooth(mn('ADD',height,mn('MULTIPLY',mn('SUBTRACT',mo,.5),.095)),.004,.23))
    soil=ease_ramp(t,powder,[(.04,(.028,.021,.013,1)),(.35,(.050,.037,.023,1)),(.67,(.105,.078,.048,1)),(.96,(.156,.122,.078,1))],'Organic humid dark irregular root skin and weathered cork at true grade')
    stain=mn('MULTIPLY',damp,mn('ADD',.52,mn('MULTIPLY',mo,.22)));col=mix(young.outputs[0],soil,stain);t.links.new(col,p.inputs['Base Color'])
    rough=mn('MINIMUM',.94,mn('ADD',.57,mn('ADD',mn('MULTIPLY',oxideweight,.43),mn('ADD',mn('MULTIPLY',fiber,.12),mn('MULTIPLY',damp,.08)))))
    t.links.new(rough,p.inputs['Roughness']);p.inputs['Specular IOR Level'].default_value=.16
    relief=mn('ADD',mn('MULTIPLY',ridge,.55),mn('ADD',mn('MULTIPLY',fiber,.39),mn('MULTIPLY',mo,.28)));fine=mn('ADD',mn('MULTIPLY',micro,.63),mn('ADD',mn('MULTIPLY',fiber,.23),mn('MULTIPLY',pore,-.22)));bump(t,p,relief,fine)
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
def inside_or_rim(bpy,kind):
    assert kind in ('inside','rim');name=INNER if kind=='inside'else RIM;m,t,p=material(bpy,name,(.17,.12,.072,1),.85);mn,sc,no,mix,smooth,attr=helpers(t);v=attr('bark_rest_position',True)
    f=no(sc(v,(4.2,4.2,.79)),18.,3.,.67,'Distinct pale inner paperlike fibres of physical layer');n=no(sc(v,(2.1,2.1,1.5)),28.,3.,.66,'Natural fine torn rind grain')
    pal=[(.0,(.097,.065,.039,1)),(.32,(.162,.121,.075,1)),(.65,(.232,.191,.124,1)),(1.,(.341,.289,.194,1))]if kind=='inside'else[(.0,(.048,.029,.017,1)),(.35,(.102,.065,.036,1)),(.72,(.165,.115,.064,1)),(1.,(.234,.179,.108,1))]
    col=ease_ramp(t,mn('ADD',mn('MULTIPLY',f,.66),mn('MULTIPLY',n,.34)),pal,'Actual distinct inner lamina or oxidized torn edge');t.links.new(col,p.inputs['Base Color']);p.inputs['Roughness'].default_value=.87;p.inputs['Specular IOR Level'].default_value=.12
    b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.75;b.inputs['Distance'].default_value=.0009;t.links.new(f,b.inputs['Height']);t.links.new(b.outputs['Normal'],p.inputs['Normal']);return m
