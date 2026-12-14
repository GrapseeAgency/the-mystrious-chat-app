"""A fine corky bloom with raised margins over older smooth skin."""
from first_green_utils import *
def bark(s):
    W=next(o for o in D.collections['Source woody axes'].objects if o['source_organ_id']==s['tree_root_id'])
    g=W.data.materials[0].node_tree;N=g.nodes
    grain=N['outer_grain'].outputs['Vector'];wood=N['Wood and skin'].outputs[0]
    def pattern(v,a,d,r,dr,name,x,y):
        p=new(g,'ShaderNodeTexNoise',name,x,y)
        for k,z in [('Vector',v),('Scale',a),('Detail',d),('Roughness',r),('Distortion',dr)]:attach(g,p,k,z)
        return p.outputs[0]
    form=vec(g,'MULTIPLY',grain,(15.21,16.,12.9),'Patches in still air',-5011,-13167)
    base=pattern(form,1.85,7.5,.691,.427,'Cork bloom | shade along a fork',-4503,-13263)
    wet=pattern(form,.675,4.46,.612,.185,'Cork bloom | pockets',-4536,-13756)
    pale=vec(g,'MULTIPLY',grain,(381.,389.,316.),'Dusting',-4931,-14340)
    grainy=pattern(pale,1.79,3.46,.58,.242,'Cork bloom | plate edges',-4555,-14345)
    dots=ramp(g,grainy,.28,.70,-.062,.051,'Chalk and gaps',-4112,-14421)
    patches=op(g,'ADD',base,dots,'Fine flecks',-3761,-13222)
    sheltered=ramp(g,wet,.304,.643,.03,.923,'Folds stay damp longer',-3639,-13550)
    season=N['Calendar of the shoot'].outputs[0]
    slow=ramp(g,season,1320.,2831.,.728,.56,'Years on the branch',-3815,-14133)
    old=op(g,'MULTIPLY',wood,sheltered,'Hardened and sheltered',-3103,-13726)
    edge=op(g,'SUBTRACT',patches,slow,'Gradual spreading at the edge',-3184,-13223)
    growth=ramp(g,edge,-.021,.011,0.,.85,'Powder on the surface',-2809,-13161)
    core=ramp(g,edge,.008,.059,0.,.79,'Older flake',-2800,-13544)
    stain=blend(g,grainy,(.073,.105,.064,1),(.349,.354,.225,1),'Powdery olive',-2526,-13918)
    hue=blend(g,core,(.328,.349,.309,1),stain,'A grey margin retreats',-2092,-13581)
    strength=op(g,'MULTIPLY',old,growth,'Edge stays silver',-2286,-13284)
    bsdf=N['Principled BSDF'];skin=bsdf.inputs['Base Color']
    dry=blend(g,strength,skin.links[0].from_socket,hue,'Cork bloom | old grey and sage',-1510,-13388)
    attach(g,bsdf,'Base Color',dry)
    hard=op(g,'SUBTRACT',growth,core,'Crusted rim',-2355,-14342)
    granular=op(g,'MULTIPLY',growth,grainy,'Crumbling centre',-2051,-14725)
    relief=op(g,'ADD',hard,granular,'Low, irregular cushion',-1576,-14599)
    bump=new(g,'ShaderNodeBump','Dry raised flecks',-814,-14233)
    level=op(g,'MULTIPLY',old,.51,'Stay within the old skin',-1489,-13917)
    for sk,value in [('Distance',.000449),('Strength',level),('Height',relief),('Normal',bsdf.inputs['Normal'].links[0].from_socket)]:attach(g,bump,sk,value)
    attach(g,bsdf,'Normal',bump.outputs[0])
    s['fg_cork_surface']='Bound to the original grain, denser in small pockets as wood ages.'
    old=D.objects['Acer | annual wood 4']
    original=old.data.materials[0]
    if original!=W.data.materials[0]:
        g=original.node_tree;N=g.nodes
        bsdf=next((p for p in N if p.type=='BSDF_PRINCIPLED'),None)
        if bsdf is None:
            m=D.materials.new('First green | a second year');m.use_nodes=True
            old.data.materials.append(m);old.data.polygons.foreach_set('material_index',np.full(len(old.data.polygons),len(old.data.materials)-1,'i'))
            g=m.node_tree;N=g.nodes;bsdf=N['Principled BSDF']
        season=new(g,'ShaderNodeValue','Time through the second summer',-5283,-15823).outputs[0]
        keys(season,'default_value',[(1.,101.),(2772.,2872.)])
    from leader import ring_positions
    s.frame_set(2693)
    positions=ring_positions(old).reshape(-1,8,3).mean(1)
    index=read(old,'shoot_id')[::8]
    run=np.linalg.norm(np.diff(positions,axis=0,prepend=positions[:1]),axis=1)
    run[1:][index[1:]!=index[:-1]]=0.
    axis=np.cumsum(run)
    heads=np.flatnonzero(np.r_[True,index[1:]!=index[:-1]])
    lengths=np.diff(np.r_[heads,len(index)])
    along=axis-np.repeat(axis[heads],lengths)
    along+=.051*(index%73)
    q=np.arange(8)*np.pi*.25
    p=np.column_stack((np.tile(np.cos(q),len(index)),np.tile(np.sin(q),len(index)),np.repeat(along,8)))
    stamp(old,'fg_prev',p);old.data.update()
    v=paint(g,'fg_prev',-6636,-16321).outputs['Vector']
    radius=new(g,'ShaderNodeVectorMath','Only on old terminal wood',-6035,-16360);radius.operation='LENGTH';attach(g,radius,0,v)
    shown=ramp(g,radius.outputs['Value'],.08,.80,0.,1.,'Time on this layer',-5711,-16111)
    streak=vec(g,'MULTIPLY',v,(3.19,3.24,58.),'A longitudinal haze',-6109,-17038)
    stain=pattern(streak,1.26,3.4,.61,.08,'Uneven ripening',-5741,-16781)
    dot=vec(g,'MULTIPLY',v,(1.56,1.56,360.),'Short cross lines',-6109,-17624)
    fleck=pattern(dot,2.7,2.6,.49,.041,'Flecks between nodes',-5572,-17416)
    run=ramp(g,stain,.291,.674,.0,1.,'Wine to amber',-5291,-16822)
    bronze=blend(g,run,(.087,.024,.017,1.),(.375,.095,.042,1.),'Sienna under older wood',-4981,-16693)
    olive=blend(g,run,(.065,.031,.014,1.),(.203,.186,.066,1.),'Olive through ageing red',-4640,-17257)
    harden=ramp(g,season,2586.,2845.,0.,1.,'First year to second',-4754,-16049)
    change=blend(g,harden,bronze,olive,'Age of a reddish twig',-4316,-16574)
    crumb=ramp(g,fleck,.656,.703,.0,.841,'Pale cork markings',-4743,-17905)
    pores=blend(g,crumb,change,(.589,.435,.233,1.),'Pores beneath the bud',-3862,-16952)
    amount=op(g,'MULTIPLY',shown,.84,'Weight on fourth-year wood',-3413,-16498)
    pigment=blend(g,amount,bsdf.inputs['Base Color'].links[0].from_socket if bsdf.inputs['Base Color'].is_linked else (.102,.055,.025,1),pores,'Later twigs',-2921,-16586)
    attach(g,bsdf,'Base Color',pigment)
    soft=new(g,'ShaderNodeBump','Flecks | shallow lift',-2474,-17102)
    for k,m in [('Distance',.00006),('Strength',amount),('Height',crumb),('Normal',bsdf.inputs['Normal'].links[0].from_socket if bsdf.inputs['Normal'].is_linked else None)]:attach(g,soft,k,m)
    attach(g,bsdf,'Normal',soft.outputs[0])
