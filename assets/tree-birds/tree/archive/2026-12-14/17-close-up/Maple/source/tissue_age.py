"""How fresh tissue tinsels, hardens and ages on the retained wood and flowers."""
from first_green_utils import *
import math
def wood(s):
    stem=D.objects['First green | extending wood']
    g=stem.modifiers[0].node_group;N=g.nodes
    # The same radial support already used on all 216 growing shoots.
    along=N['Start, duration, distance along'].outputs[2]
    section=N['Changing cross section'];original=section.inputs['Scale'].links[0].from_socket
    # The first extension was all but invisible at its last pair. The diameter
    # is determined by tissue age, the pairs it has to support, and local length.
    # No camera-dependent scale. Preserve the point centres exactly.
    now=N['Time here on the shoot'].outputs[0]
    ripen=ramp(g,now,2.,35.,.0,1.,'Load after the first pair',-2873,-840)
    target=op(g,'MULTIPLY',along,.32,'Taper beneath the distal pair',-2897,-1105)
    want=op(g,'SUBTRACT',1.05,target,'Cross-section under load',-2538,-1072)
    taper=op(g,'MULTIPLY',along,.65,'Lighter contour',-2901,-1401)
    old=op(g,'SUBTRACT',1.,taper,'Bare taper',-2547,-1395)
    phi=op(g,'MULTIPLY',along,math.pi,'Along the arm',-2924,-1643)
    swell=op(g,'SINE',phi,None,'A slight bow',-2507,-1678)
    belly=op(g,'MULTIPLY',swell,.071,'The original centre support',-2238,-1564)
    lower=op(g,'ADD',old,belly,'Original section',-1861,-1452)
    ratio=op(g,'DIVIDE',want,lower,'Taper of living wood',-1497,-1296)
    inc=op(g,'SUBTRACT',ratio,1.,'Additional support',-1285,-1301)
    span=op(g,'MULTIPLY',inc,ripen,'Follows the expansion of the leaves',-894,-1188)
    sector=op(g,'ADD',span,1.,'Preserve the unextended state',-655,-1165)
    factor=op(g,'MULTIPLY',original,sector,'Two shoots meet at one point',-377,-953)
    attach(g,section,'Scale',factor)
    # The shortest side shoots remain finer than the parent extension.
    # Darker pigment below the opposite pair, not a heavier stroke in silhouette.
    g=stem.data.materials[0].node_tree
    srf=g.nodes['Principled BSDF'];p=srf.inputs[0]
    vein=paint(g,'fg_rind',-2817,-2229).outputs['Vector']
    bump=paint(g,'fg_ring',-2777,-2923).outputs['Fac']
    skew=vec(g,'MULTIPLY',vein,(4.8,4.8,34.),'Fine skin between the pores',-2421,-2310)
    cell=new(g,'ShaderNodeTexNoise','Cork around the petiole',-1989,-2286)
    for k,b in [('Vector',skew),('Scale',1.46),('Detail',3.28),('Distortion',.163)]:attach(g,cell,k,b)
    strip=ramp(g,cell.outputs[0],.37,.66,.115,.67,'Local pigmentation',-1630,-2241)
    near=op(g,'MAXIMUM',bump,strip,'Shadow beside the new scale',-1287,-2375)
    dark=blend(g,near,p.links[0].from_socket,(.071,.026,.011,1.),'The woody side of the node',-831,-2141)
    attach(g,srf,0,dark)
    srf.inputs['Roughness'].default_value=.431
    s['sv_taper']='At full size the ring before a leaf pair tapers from 1.05 to .73 of the old nominal base. Nodes retain their own local swelling.'
def old_skin(s):
    W=next(o for o in D.collections['Source woody axes'].objects if o['source_organ_id']==s['tree_root_id'])
    g=W.data.materials[0].node_tree;N=g.nodes
    grain=N['outer_grain'].outputs['Vector']
    wood=N['Wood and skin'].outputs[0]
    time=N['Calendar of the shoot'].outputs[0]
    age=ramp(g,time,405.,2638.,.148,.971,'Silver bloom on older skin',-6419,-19721)
    site=op(g,'MULTIPLY',age,wood,'Pores persist with growth',-5944,-19788)
    minute=vec(g,'MULTIPLY',grain,(122.,122.,282.),'A shorter axis along the branch',-6512,-17867)
    n=new(g,'ShaderNodeTexNoise','A wrinkling surface',-6254,-17363)
    for tag,b in [('Vector',minute),('Scale',2.31),('Detail',5.18),('Roughness',.63)]:attach(g,n,tag,b)
    wrinkles=vec(g,'SCALE',n.outputs['Color'],.268,'Irregular edges of cork',-5771,-17458)
    porous=vec(g,'ADD',minute,wrinkles,'Born in the grain',-5452,-17604)
    pore=new(g,'ShaderNodeTexVoronoi','The short, horizontal pore',-5141,-17707)
    pore.feature='F1';pore.voronoi_dimensions='3D'
    attach(g,pore,'Vector',porous);attach(g,pore,'Scale',1.)
    dist=pore.outputs['Distance']
    micro=ramp(g,dist,.043,.131,1.,0.,'Point of exchange',-4635,-17440)
    edge=ramp(g,dist,.138,.21,1.,0.,'Pale lip',-4550,-18045)
    mask=ramp(g,pore.outputs['Color'],.24,.72,.07,1.,'Uneven spread',-4543,-18763)
    level=op(g,'MULTIPLY',site,mask,'Age and exposure',-4182,-18923)
    rim=op(g,'MULTIPLY',level,edge,'Thin flecks',-3908,-18176)
    dot=op(g,'MULTIPLY',level,micro,'A recessed point',-3598,-17674)
    pale=blend(g,n.outputs[0],(.221,.202,.17,1.),(.591,.551,.461,1.),'Warm outer layer',-3451,-18566)
    bsdf=N['Principled BSDF'];old=bsdf.inputs[0].links[0].from_socket
    fresh=blend(g,rim,old,pale,'A slight thickening',-2993,-18015)
    color=blend(g,dot,fresh,(.023,.014,.009,1.),'A darker pore',-2244,-17676)
    attach(g,bsdf,0,color)
    shade=op(g,'MULTIPLY',dot,1.77,'Inset centre',-3063,-19161)
    relief=op(g,'SUBTRACT',rim,shade,'A small step',-2647,-19064)
    bump=new(g,'ShaderNodeBump','Submillimetre rim',-2181,-18763)
    for k,z in [('Distance',.000381),('Strength',.451),('Height',relief),('Normal',bsdf.inputs['Normal'].links[0].from_socket)]:attach(g,bump,k,z)
    attach(g,bsdf,'Normal',bump.outputs[0])
def spring(s):
    old=D.collections['18 | Under the leaves · bloom and flight']
    family={o.data.name:o for o in old.objects if o.name.startswith('Calyx ')}
    assert len(family)==10
    for name,o in sorted(family.items()):
        family_id=int(name.split()[2])
        base=raw(o)
        next_day=base.copy()
        detail=np.zeros_like(base)
        for part in range(10):
            # A slight fan of veins in each pale petal and red sepal, as it cups.
            k=143+part*35
            plane=base[k:k+35].reshape(7,5,3)
            q=next_day[k:k+35].reshape(7,5,3)
            for i,z in enumerate((0.,.18,.37,.61,.84,.965,1.)):
                for j,u in enumerate((-1.,-.46,0.,.46,1.)):
                    h=math.sin(part*2.43+family_id*1.749)
                    detail[k+5*i+j]=[u,z,h]
                    if i<2:continue
                    q[i,j,2]+=z*z*((1.18*u*u-.45)*.000120+.000072*u*h)
                    axis=plane[i,j,:2]-plane[i-1,j,:2]
                    axis=axis/max(1.e-8,np.linalg.norm(axis))
                    q[i,j,:2]-=axis*float(i==6)*(abs(u)**2.4*.000086+.000025*(j==2))
        # Two sacs at each filament. Their centre of attachment does not move.
        for k in range(8):
            ix=493+k*62
            centres=base[ix+12:ix+62].reshape(2,5,5,3)
            target=next_day[ix+12:ix+62].reshape(2,5,5,3)
            c=centres.mean((1,2))
            delta=c[1]-c[0];along_sacs=delta/max(1.e-9,np.linalg.norm(delta))
            for side in (0,1):
                shift=(side*2-1)*(.000047+.000008*math.cos(2.2*k+family_id))
                for z in range(5):
                    a=(z-2.)/2.
                    for w in range(5):
                        u=2.*math.pi*w/5.
                        j=ix+12+25*side+5*z+w
                        detail[j]=[math.sin(u),math.cos(u),a]
                        target[side,z,w]+=shift*along_sacs*(a*a-.5)
        stamp(o,'sv_flower',detail)
        k=o.shape_key_add(name='Side Veins | petals cup and pollen sacs part',from_mix=False)
        k.data.foreach_set('co',next_day.ravel().astype('f'))
        keys(k,'value',[(spring+d+.82*family_id,v) for spring in (2469.,2649.)for d,v in [(7,0.),(11,.12),(16,.82),(19,1.),(24,.89),(34,.51),(64,0.)]])
    for mat,grains in [('Acer | wine-red sepals',False),('Acer | pale petals',False),('Acer | anthers',True)]:
        g=D.materials[mat].node_tree
        axis=paint(g,'sv_flower',-2121,-1991).outputs['Vector']
        n=new(g,'ShaderNodeSeparateXYZ','Folds in the living tissue',-1823,-1987);attach(g,n,0,axis)
        x,y,z=list(n.outputs)
        if grains:
            strand=op(g,'ABSOLUTE',x,None,'The face of each sac',-1512,-1944)
            edge=ramp(g,strand,.004,.291,1.,0.,'Along the opening',-1155,-1914)
            grain=vec(g,'MULTIPLY',axis,(8.,8.,15.),'Pollen grains',-2075,-2985)
            n=new(g,'ShaderNodeTexNoise','Amber and gold',-1662,-2931)
            for tag,v in [('Vector',grain),('Scale',1.97),('Detail',1.8)]:attach(g,n,tag,v)
            q=op(g,'MULTIPLY',n.outputs[0],.61,'A fleck of yellow',-1272,-2841)
            seam=op(g,'MAXIMUM',edge,q,'Along the cut',-812,-2434)
        else:
            var=op(g,'MULTIPLY',z,.039,'Each petal curves differently',-1492,-2446)
            slight=op(g,'MULTIPLY',y,var,'Moving towards the edge',-1080,-2397)
            step=op(g,'ADD',x,slight,'A curved crease',-813,-2188)
            line=op(g,'MULTIPLY',step,9.41,'Three pairs of fine lines',-493,-2155)
            fade=op(g,'COSINE',line,None,'The fan',-178,-2154)
            seam=ramp(g,fade,.59,.997,.0,.39,'Light through a fine crease',109,-2150)
        surfaces=[p for p in g.nodes if p.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT') and p.inputs[0].is_linked]
        for j,v in enumerate(surfaces):
            p=v.inputs[0].links[0].from_socket
            shade=blend(g,seam,p,(1.283,1.21,.95,1.)if grains else(1.41,1.31,1.29,1.),'A fine trace %d'%j,749+j*812,-1942,'MULTIPLY')
            attach(g,v,0,shade)
            lift=new(g,'ShaderNodeBump','Down the folds %d'%j,694+j*826,-2629)
            for k,a in [('Distance',.000009 if grains else .000012),('Strength',.29),('Height',seam),('Normal',v.inputs['Normal'].links[0].from_socket)]:attach(g,lift,k,a)
            attach(g,v,'Normal',lift.outputs[0])
    s['sv_study']=len(family)
def make(s):
    wood(s)
    old_skin(s)
    spring(s)

