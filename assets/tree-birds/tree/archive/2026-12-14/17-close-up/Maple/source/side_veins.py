"""Follow every inherited shape key through the margin and the lateral veins."""
from first_green_utils import *
import edge_pattern as ep
import json
def splitvec(g,n,label,x,y):
    s=new(g,'ShaderNodeSeparateXYZ',label,x,y);attach(g,s,0,n)
    return list(s.outputs)
def sample_node(g,geometry,data,at,label,x,y):
    r=new(g,'GeometryNodeSampleIndex',label,x,y)
    r.data_type='FLOAT_VECTOR';r.domain='POINT';r.clamp=False
    for k,v in [('Geometry',geometry),('Value',data),('Index',at)]:attach(g,r,k,v)
    return r.outputs['Value']
def vector_length(g,p,label,x,y):
    n=new(g,'ShaderNodeVectorMath',label,x,y);n.operation='LENGTH';attach(g,n,0,p)
    return n.outputs['Value']
def layer(g,geometry,template,coordinates,position,centre,title,y):
    anchors=sample_node(g,geometry,coordinates,template,title+' | guides',-5407,y)
    ids=splitvec(g,anchors,title+' | sinus, shoulder and tip',-5150,y)
    weights=splitvec(g,attr(g,'sv_curve','FLOAT_VECTOR',-5650,y-811),title+' | blend along the edge',-5184,y-763)
    ends=[];parts=[]
    for j,(label,idx,v) in enumerate(zip(('cleft','flank','tip'),ids,weights)):
        hit=sample_node(g,geometry,position,idx,title+' | '+label,-4670,y+161-j*444)
        ends.append(hit)
        shift=vec(g,'SUBTRACT',hit,centre,title+' | away from the petiole %d'%j,-4274,y+144-j*442)
        part=vec(g,'SCALE',shift,v,title+' | weight %d'%j,-3954,y+153-j*439)
        parts.append(part)
    first2=vec(g,'ADD',parts[0],parts[1],title+' | into the lobe',-3576,y+10)
    surface=vec(g,'ADD',first2,parts[2],title+' | curve',-3212,y+31)
    return surface,ends[2]
def cage(source):
    g,a,b=group('Side Veins | follow the old lamina',[('Old lamina','Geometry')],[('With new edges','Geometry')],2664,3120)
    a.location=(-7060,1250)
    mesh=a.outputs[0]
    g.is_modifier=True
    lib=new(g,'GeometryNodeObjectInfo','Radial stencil · not an independent leaf',534,2280)
    lib.transform_space='ORIGINAL'
    attach(g,lib,'Object',source)
    attach(g,lib,'As Instance',False)
    marks=attr(g,'sv_guide','FLOAT_VECTOR',-6852,-49)
    position=new(g,'GeometryNodeInputPosition','All the original deformations',-6990,-490).outputs[0]
    zero=sample_node(g,mesh,position,0,'The exact petiole centre',-6540,-368)
    cur,nxt,weight=splitvec(g,attr(g,'sv_slot','FLOAT_VECTOR',-6400,1869),'Current and outer ring',-6054,1775)
    sleeve=attr(g,'sv_relief','FLOAT_VECTOR',-440,2781)
    t,r,inleaf=splitvec(g,attr(g,'sv_bands','FLOAT_VECTOR',-6051,-3120),'Along lobe · from petiole · blade',-5771,-3115)
    upper,ridge=layer(g,mesh,cur,marks,position,zero,'Local fold',1522)
    rim,ridge5=layer(g,mesh,nxt,marks,position,zero,'Outline',-255)
    straight=vec(g,'SCALE',rim,r,'Run out to the tip',-2858,-162)
    edge=vec(g,'SUBTRACT',straight,upper,'Planar correction',-2411,431)
    flat=vec(g,'MULTIPLY',edge,(.91,.91,0.),'Keep the full original cup',-1991,372)
    use=vec(g,'SCALE',flat,weight,'Never alter stalk registration',-1609,441)
    mid=vec(g,'ADD',upper,use,'Align the centre rays',-1194,1310)
    lay=vec(g,'ADD',mid,zero,'Stem junction',-765,1602)
    final=vec(g,'ADD',lay,sleeve,'Teeth, rib relief and tuft',-303,1726)
    move=new(g,'GeometryNodeSetPosition','Curve the whole margin',999,1797)
    attach(g,move,'Geometry',lib.outputs['Geometry']);attach(g,move,'Position',final)
    # A lamina's old central vertex can sit 8% of the blade length off
    # the new rib when the blade cups. Reproject the rib through the very
    # same fold/outline blend, then measure across it, not along it.
    p0=vec(g,'SUBTRACT',ridge,zero,'Inner rib',-2789,-2092)
    p5=vec(g,'SUBTRACT',ridge5,zero,'Ray to the outer tip',-2808,-2559)
    p1=vec(g,'SCALE',p5,r,'Along the taper',-2493,-2530)
    offset=vec(g,'SUBTRACT',p1,p0,'Bend of the midline',-2222,-2213)
    xy=vec(g,'MULTIPLY',offset,(.91,.91,0.),'The same fold as the lamina',-1913,-2182)
    primary=vec(g,'ADD',p0,xy,'Primary vein in the actual fold',-1591,-2112)
    rib=vec(g,'NORMALIZE',primary,None,'Follow the moving vein',-1337,-2038)
    loc=vec(g,'CROSS_PRODUCT',mid,rib,'Perpendicular to the primary rib',-780,-1410)
    span=vector_length(g,loc,'Width from the centre ray',-475,-1480)
    void=op(g,'SUBTRACT',1.,inleaf,'Outside a lobe',-413,-831)
    floor=op(g,'MULTIPLY',void,.087,'Avoid a false rib by the stalk',-119,-817)
    clear=op(g,'ADD',span,floor,'A clean margin',228,-456)
    depth=vector_length(g,mid,'Along the living blade',178,-10)
    xyz=combo(g,[clear,depth,weight],'Pigment stays at the vein',745,208)
    store=new(g,'GeometryNodeStoreNamedAttribute','Pass on the inherited vein field',1536,1658)
    store.domain='POINT';store.data_type='FLOAT_VECTOR'
    for k,v in [('Geometry',move.outputs['Geometry']),('Name','palmate_ray'),('Value',xyz)]:attach(g,store,k,v)
    b.location=(1935,1658)
    attach(g,b,0,store.outputs['Geometry']);return g
def stat(mesh,t):
    m=mesh.data
    assert len(m.vertices)==694 and len(m.polygons)==622 and len(m.loops)==2383,(mesh.name,len(m.vertices))
    assert not any(n.type=='NODES' for n in mesh.modifiers)
    stamp(mesh,'sv_guide',t)
    m.update()
def mesh_table(s):
    cut=ep.create()
    live=sorted(D.collections['07 | Inherited leaf palette · hidden in scene'].objects,key=lambda x:x.name)
    litter={x['from_lamina']:x for x in D.collections['21 | In the litter · nineteen folded fans'].objects}
    assert len(live)==len(litter)==19
    g0=raw(live[0]);ref,points=ep.landmarks(g0)
    fol=D.collections.new('24 | Side Veins · shared stencils');fol.use_fake_user=True
    down=D.materials.new('Side Veins | short tawny hairs')
    down.use_nodes=True
    p=down.node_tree.nodes['Principled BSDF']
    p.inputs[0].default_value=(.338,.191,.063,1.);p.inputs['Roughness'].default_value=.71
    qs=np.array(cut['refs'])
    st_map=np.column_stack((qs,np.where(qs<210,qs%42+168,qs),np.where(qs<210,1.,0.)))
    groups=[]
    p0=ep.sample(g0,ref,cut)
    for j,model in enumerate((live[0],litter[live[0].name])):
        tag=['on the branch','after release'][j]
        mats=[model.data.materials[0],model.data.materials[1],down]
        marks=obj(fol,'Side Veins | stencil '+tag,p0,cut['faces'],mats,cut['mats'])
        for key,data in [('sv_slot',st_map),('sv_curve',cut['weights']),('sv_relief',cut['lift']),('sv_path',cut['vein']),('sv_bands',cut['collars']),('sv_surface',cut['features'])]:stamp(marks,key,data)
        marks.data.update()
        layer0=cage(marks);layer0.name='Side Veins | '+tag
        groups.append(layer0)
    pairing=[]
    for blade in live:
        past=litter[blade.name]
        shape=raw(blade).astype('d')
        for k in blade.data.shape_keys.key_blocks[1:]:
            if not k.mute and k.value:
                shape+=k.value*(raw(blade,k.name)-raw(blade,k.relative_key.name))
        guide,info=ep.landmarks(shape)
        for i,tissue in enumerate((blade,past)):
            stat(tissue,guide)
            mark=tissue.modifiers.new('Side Veins | petiole to the last tooth','NODES')
            mark.node_group=groups[i]
        pairing.append(dict(leaf=blade.name,litter=past.name,**info))
    report=dict(templates=pairing,rays=cut['width'],faces=len(cut['faces']),points=len(cut['refs']),
        teeth=2*sum(ep.counts),base=cut['petiole'],tuft=cut['fuzz'])
    D.texts.new('Side Veins | the margin ledger').from_string(json.dumps(report,ensure_ascii=False))
    return live[0].data.materials[0],litter[live[0].name].data.materials[0]
def backlight(mat,winter):
    g=mat.node_tree;n=g.nodes
    surfaces=[q for q in n if q.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT') and q.outputs[0].is_linked and q.inputs[0].is_linked]
    if not surfaces:
        print('MAT',mat.name,'no primary surface',flush=True);return
    where=paint(g,'sv_path',-5101,-21324).outputs['Vector']
    marks=paint(g,'sv_bands',-5094,-22451).outputs['Vector']
    a,phase,u=splitvec(g,where,'Veins leave the central rib',-4793,-21124)
    t,r,yes=splitvec(g,marks,'Lobe coordinates',-4759,-22732)
    # Secondary lines terminate at the longer teeth. A paler fork ends at the
    # subsidiary point, but never continues into a neighbouring lobe.
    def distance(coord,offset,k):
        y=-21871-655*k
        x=op(g,'SUBTRACT',coord,offset,'At the tooth %d'%k,-4412,y)
        y0=op(g,'ADD',x,.5,'Wrap %d'%k,-4052,y)
        frac=op(g,'FRACT',y0,None,'Across one vein %d'%k,-3677,y)
        sep=op(g,'SUBTRACT',frac,.5,'Toward the midline %d'%k,-3314,y)
        return op(g,'ABSOLUTE',sep,None,'Either side %d'%k,-2942,y)
    near=distance(a,phase,0)
    off=op(g,'SUBTRACT',1.,r,'Distance from rim',-4585,-19838)
    split=op(g,'MULTIPLY',off,2.66,'Short return towards the secondary',-4177,-19838)
    twig=op(g,'ADD',a,split,'Tertiary branch',-3728,-19711)
    far=distance(twig,.364,1)
    vein0=ramp(g,near,.013,.087,.813,0.,'A raised line',-2472,-21255)
    vein1=ramp(g,far,.007,.052,.51,0.,'The smaller fork',-2417,-21855)
    ends=ramp(g,r,.759,.958,0.,1.,'Only at the edge',-2391,-22635)
    fork=op(g,'MULTIPLY',vein1,ends,'Stop at the small point',-2018,-21955)
    veins=op(g,'MAXIMUM',vein0,fork,'The branching line',-1664,-21412)
    clear=ramp(g,t,.03,.148,0.,1.,'Away from the sinus',-1620,-22395)
    axis=ramp(g,t,.963,1.,1.,.16,'On the mid-rib',-1504,-23030)
    keep=op(g,'MULTIPLY',clear,axis,'Away from the seam',-1274,-22359)
    here=op(g,'MULTIPLY',yes,keep,'Inside the lobe',-854,-21920)
    v=op(g,'MULTIPLY',veins,here,'Tissue beside each rib',-441,-21829)
    edge=ramp(g,r,.981,.998,0.,.432,'Pale, thin rim',-320,-22523)
    rim=op(g,'MULTIPLY',edge,yes,'Lamina only',125,-22320)
    high=op(g,'MAXIMUM',v,rim,'Paler ribs and fine margin',501,-21498)
    for j,q in enumerate(surfaces):
        x=800+j*802
        src=q.inputs[0].links[0].from_socket
        color=blend(g,high,src,(1.509,1.441,1.196,1.)if not winter else(1.372,1.36,1.19,1.),'Faint line %d'%j,x,-20988,'MULTIPLY')
        attach(g,q,0,color)
        bump=new(g,'ShaderNodeBump','Lateral veins %02d'%j,x,-21923)
        for k,t in [('Strength',.318),('Distance',.000034),('Height',v)]:attach(g,bump,k,t)
        if q.inputs['Normal'].is_linked:attach(g,bump,'Normal',q.inputs['Normal'].links[0].from_socket)
        attach(g,q,'Normal',bump.outputs[0])
    print('MARGIN MATERIAL',mat.name,len(surfaces),flush=True)
def make(s):
    live,dry=mesh_table(s)
    backlight(live,False)
    backlight(dry,True)


