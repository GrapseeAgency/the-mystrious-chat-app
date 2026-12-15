"""Refine the same deformed leaflet after its inherited geometry nodes.
No original mesh bases, attachment anchors or shape keys are replaced.
"""
from first_green_utils import *
from math import sin,cos,pi
NS='Between the Lobes | '
def split(g,s,label,x,y):
    n=new(g,'ShaderNodeSeparateXYZ',label,x,y);attach(g,n,0,s)
    return n.outputs[:3]
def index(g,mesh,p,i,label,x,y):
    n=new(g,'GeometryNodeSampleIndex',label,x,y);n.data_type='FLOAT_VECTOR';n.domain='POINT';n.clamp=False
    for k,b in [('Geometry',mesh),('Value',p),('Index',i)]:attach(g,n,k,b)
    return n.outputs['Value']
def pigmented(mat, dry):
    c=mat.copy();c.name=NS+('Dried petiole cuticle' if dry else 'Living petiole cuticle')
    if not c.use_nodes:return c
    g=c.node_tree
    a=paint(g,'bl_fibre',-2400,944).outputs['Vector']
    site=vec(g,'MULTIPLY',a,(4.3,4.3,29.7),'Uneven lengths in the cuticle',-2187,914)
    noise=new(g,'ShaderNodeTexNoise','Very fine strand',-1985,891);attach(g,noise,'Vector',site)
    for label,value in [('Scale',1.6),('Detail',2.8),('Roughness',.56),('Distortion',.16)]:attach(g,noise,label,value)
    a0,_,y=split(g,a,'The underside and the run',-2412,524)
    shine=ramp(g,a0,-.55,.83,.16,.67,'A thinner cuticle on one face',-2035,152)
    dark=ramp(g,noise.outputs['Fac'],.27,.757,0.,.454,'Pale interruptions in the pigment',-1673,726)
    mixed=op(g,'MULTIPLY',shine,dark,'Faint microtexture',-1391,478)
    base_tint=(.344,.150,.050,1.) if dry else (.391,.138,.062,1.)
    for j,v in enumerate(n for n in list(g.nodes) if n.type=='BSDF_PRINCIPLED' and n.outputs[0].is_linked):
        source=v.inputs[0]
        old=source.links[0].from_socket if source.is_linked else tuple(source.default_value)
        reflected=blend(g,mixed,old,base_tint,'Uneven fruitwood pigment '+str(j),-977,482-170*j)
        attach(g,v,0,reflected)
        rough=ramp(g,noise.outputs['Fac'],.248,.795,.46 if not dry else .64,.66 if not dry else .87,'Not a polished wire '+str(j),-827,27-194*j)
        attach(g,v,'Roughness',rough)
        relief=new(g,'ShaderNodeBump','Fine longitudinal grain '+str(j),-520,-604-192*j)
        for key,val in [('Strength',.16),('Distance',.000011),('Height',noise.outputs['Fac'])]:attach(g,relief,key,val)
        if v.inputs['Normal'].is_linked:attach(g,relief,'Normal',v.inputs['Normal'].links[0].from_socket)
        attach(g,v,'Normal',relief.outputs[0])
    return c
def spline(folder, material, begin, dry):
    # Adjacent rows of the old 7×8 tube remain the guide controls.
    # The same 8 meridians acquire twelve additional rows. The 8
    # points at either end are strict identity samples, not blends.
    label=('Ground'if dry else'Living')+' petiole loft'
    data=[];seq=[];rings=19
    for j in range(rings):
        s=j/3.;k=min(5,int(s));u=s-k
        id0=(max(0,k-1),k,k+1,min(6,k+2))
        w0=(-.5*u+u*u-.5*u**3,1.-2.5*u*u+1.5*u**3,.5*u+2.*u*u-1.5*u**3,-.5*u*u+.5*u**3)
        for p in range(8):
            angle=pi*.25*p
            idx=tuple(begin+8*z+p for z in id0)
            data.append(((cos(angle)*.015,s*.04,sin(angle)*.015),idx[:3],w0[:3],(idx[3],w0[3],j/18.),
                (cos(angle),sin(angle),j/18.)))
            if j:
                a=j*8+p;b=j*8+(p+1)%8;seq.append((a-8,b-8,b,a))
    seq.append(tuple(reversed(range(8))))
    new0=obj(folder,NS+label,[m[0]for m in data],seq,[pigmented(material,dry)])
    for idx,tag in enumerate(('bl_source','bl_mix','bl_remaining','bl_fibre'),1):stamp(new0,tag,[r[idx]for r in data])
    stamp(new0,'sv_bands',[(0.,0.,0.)]*len(data));stamp(new0,'sv_path',[(0.,0.,0.)]*len(data))
    stamp(new0,'palmate_ray',[(.087,1.-r[3][2],0.)for r in data])
    return new0
def network(stencil,begin,finish,dry):
    g,a,b=group(NS+('Time in fallen leaves' if dry else 'An old leaf, a continuous petiole'),[('Inherited deformed leaf','Geometry')],[('Refined leaf','Geometry')],-4938,4079)
    g.is_modifier=True
    old=a.outputs[0]
    p=new(g,'GeometryNodeInputPosition','The previous animated surface',-4832,623).outputs[0]
    original_index=new(g,'GeometryNodeInputIndex','Exact terminal positions',-4726,2336).outputs[0]
    greater=op(g,'GREATER_THAN',original_index,begin-.5,'First old tube vertex',-4399,2266)
    less=op(g,'LESS_THAN',original_index,finish-.5,'Last old tube vertex',-4399,1892)
    delete=op(g,'MULTIPLY',greater,less,'Only the old standalone tubular faces',-4005,2220)
    spare=new(g,'GeometryNodeDeleteGeometry','Retain blade and hairs without the old petiole',-3430,1610);spare.domain='POINT'
    attach(g,spare,'Geometry',old);attach(g,spare,'Selection',delete)
    # The leaf blade and tuft keep their own original anatomy. Very
    # small radial easing rounds needle-like tips without removing them.
    reference=index(g,old,p,0,'The lamina origin is still the same',-4438,-630)
    pos=vec(g,'SUBTRACT',p,reference,'Each lobe around the blade origin',-4124,-800)
    _,rad,lamina=split(g,attr(g,'sv_bands','FLOAT_VECTOR',-4800,69),'Position on the inherited lobe',-4480,129)
    tooth,_,_=split(g,attr(g,'sv_surface','FLOAT_VECTOR',-4780,-1713),'The inherited small tooth',-4459,-1632)
    tooth=op(g,'MULTIPLY',tooth,lamina,'Only the original toothed edge',-4039,-1605)
    tooth=op(g,'MULTIPLY',tooth,-.289,'A shallower red edge, not an erased margin',-3711,-1603)
    radial=vec(g,'MULTIPLY',pos,(1.,1.,0.),'Use the old plane under the fold',-3790,-1039)
    fixed=vec(g,'SCALE',radial,tooth,'Ease the marginal spike',-3385,-1189)
    # In spring the young lamina remains slightly pleated. The same
    # shallow edge roll returns at the beginning of drydown. The dry
    # litter form keeps a constant fold contribution, never rehydrates.
    xx,yy,_=split(g,pos,'Along the existing palm',-3755,-2285)
    phase0=op(g,'ADD',op(g,'MULTIPLY',xx,17.,'Across the palm',-3453,-2457),op(g,'MULTIPLY',yy,8.1,'Along the blade',-3453,-2877),'Local bending',-3070,-2583)
    w=op(g,'SINE',phase0,None,'A slight variation over the surface',-2763,-2452)
    scale=ramp(g,rad,.23,1.,0.,1.,'Never shift the petiole joint',-3235,-3307)
    clock=new(g,'GeometryNodeInputSceneTime','The original annual clock',-4643,-3710).outputs['Frame']
    yr=op(g,'FLOORED_MODULO',op(g,'ADD',clock,51.,'Same winter boundary',-4338,-3422),180.,'A temperate cycle',-3967,-3513)
    pliable=ramp(g,yr,4.,51.,.02,.0045,'Thin tissue becomes firm',-3636,-3548)
    curl=ramp(g,yr,100.,154.,.0039,.013,'Dry edges begin to curl',-3636,-4073)
    strength=op(g,'ADD',pliable,curl,'Two times when the tips are less flat',-3275,-3988)
    local=op(g,'MULTIPLY',w,op(g,'MULTIPLY',scale,lamina,'Only the blade and not its hairs',-2586,-2963),'Near the lobe ends',-2355,-2428)
    wave=op(g,'MULTIPLY',local,.011 if dry else strength,'Slight relief after the original deformations',-2010,-2683)
    off=vec(g,'ADD',fixed,combo(g,[0.,0.,wave],'In the blade normal',-1974,-1525),'A less corrugated margin',-1529,-1162)
    # Evaluate position context on the original mesh, before deleting
    # any index. Named fields on the remaining lamina retain all data.
    blade=new(g,'GeometryNodeSetPosition','Handle the same lamina and leave its root in place',-1050,1484)
    attach(g,blade,'Geometry',old);attach(g,blade,'Offset',off)
    attach(g,spare,'Geometry',blade.outputs[0]);spare.location=(387,1932)
    incoming=new(g,'GeometryNodeObjectInfo','Petiole meridians and the original 7 guide rows',-1900,1149)
    incoming.transform_space='ORIGINAL';attach(g,incoming,'Object',stencil);attach(g,incoming,'As Instance',False)
    row=attr(g,'bl_source','FLOAT_VECTOR',-1830,573)
    mix0=attr(g,'bl_mix','FLOAT_VECTOR',-1810,96)
    remainder=attr(g,'bl_remaining','FLOAT_VECTOR',-1800,-372)
    ids=split(g,row,'Rows along the old centerline',-1480,591)
    weights=split(g,mix0,'The smooth direction across rings',-1480,107)
    i,w0,_=split(g,remainder,'Last source sample',-1480,-337)
    vectors=[]
    for j,(loc,share) in enumerate(zip(list(ids)+[i],list(weights)+[w0])):
        q=index(g,old,p,loc,'Moving original meridian '+str(j),-980,644-j*362)
        vectors.append(vec(g,'SCALE',q,share,'Spline contribution '+str(j),-611,609-j*363))
    pos0=vec(g,'ADD',vec(g,'ADD',vectors[0],vectors[1],'First tangent',-229,557),vec(g,'ADD',vectors[2],vectors[3],'Second tangent',-229,-101),'The same roots, a continuous curve',112,841)
    setp=new(g,'GeometryNodeSetPosition','A fine sheath along the evaluated connection',544,1356)
    attach(g,setp,'Geometry',incoming.outputs['Geometry']);attach(g,setp,'Position',pos0)
    join=new(g,'GeometryNodeJoinGeometry','The inherited lamina and refined petiole',907,1633)
    attach(g,join,0,spare.outputs[0]);attach(g,join,0,setp.outputs[0]);attach(g,b,0,join.outputs[0]);b.location=(1265,1633)
    return g
def make(s,private):
    import json
    tally=json.loads(D.texts['Side Veins | the margin ledger'].as_string())
    lo,hi=tally['base'],tally['tuft'];assert hi-lo==56
    slots=[('07 | Inherited leaf palette · hidden in scene',False),('21 | In the litter · nineteen folded fans',True)]
    templates=[]
    for key,dry in slots:
        list0=sorted((o for o in D.collections[key].objects if o.type=='MESH'),key=lambda o:o.name)
        assert len(list0)==19
        mat=D.objects['Side Veins | stencil '+('after release'if dry else'on the branch')].data.materials[1]
        assert mat
        profile=spline(private,mat,lo,dry)
        graph=network(profile,lo,hi,dry)
        for o in list0:
            assert o.modifiers[-1].type=='NODES' and o.modifiers[-1].node_group.name.startswith('Side Veins |')
            m=o.modifiers.new(NS+'Follow the same stalk and blade','NODES');m.node_group=graph
            templates.append(o.name)
    s['bl_templates']=len(templates);s['bl_stencil_start']=lo;s['bl_stencil_tip']=hi;s['bl_rows']=19
    D.texts.new(NS+'Tissue ledger').from_string(json.dumps(dict(source_templates=templates,former_tube=[lo,hi],rowsBefore=7,rowsAfter=19,
        medial_columns=8,former_blade_vertices=tally['points']-56,new_blade_total=tally['points']-56+152),ensure_ascii=False))
