"""Keep the original one-hundred-and-one node objects and all their pith
pivots. Preserve each mechanism that transfers a leaf from branch to air.
Drive the bud scales and traces from the leaf's own clocks, not global dates.
"""
import functools
@functools.lru_cache(None)
def forms(form):
    a,faces,slots,ranges=sheath(form,0,0)
    q=sheath(form,1,0)[0]
    h=sheath(form,0,1)[0]
    return a,q,h,faces,slots,ranges
def curve(o,name,index,values):
    if o.animation_data is None:o.animation_data_create()
    if not o.animation_data.action:o.animation_data.action=D.actions.new('Fuyume · '+o.name)
    act=o.animation_data.action
    old=act.fcurves.find(name,index=index)
    if old:act.fcurves.remove(old)
    c=act.fcurves.new(data_path=name,index=index)
    entries=sorted(dict(values).items())
    k=c.keyframe_points;k.add(len(entries))
    k.foreach_set('co',np.array(entries,dtype='f').ravel())
    for pt in k:pt.interpolation='LINEAR'
    c.update()
def keys(o,name,values):
    for i in range(len(values[0][1])):
        curve(o,name,i,[(f,a[i])for f,a in values])
def rotate_cell(arm,j,leaf):
    p=coords(arm.data.shape_keys.reference_key.data).reshape(-1,6,3)
    C=p.mean(1);u=(.092+.147*j)*38;k=int(u)
    Z=V(C[k+1]-C[k]).normalized()
    t=531.;q=Quaternion([fc(leaf,'rotation_quaternion',i).evaluate(t)for i in range(4)]).normalized()
    mid=coords(leaf.data.shape_keys.reference_key.data)[:10].reshape(2,5,3).mean(1)
    ray=q@V(mid[1]-mid[0]).normalized()
    Y=Z.cross(ray).normalized();X=Y.cross(Z)
    R=Matrix((X,Y,Z)).transposed().to_euler()
    d=float(np.linalg.norm(p[k:k+2]-C[k:k+2,None,:],axis=2).mean())*1000
    return R,d
def clocks(o,leaf,juvenile):
    if juvenile:
        windows=json.loads(leaf['Ibuki attachment intervals'])
        birth=windows[0][0]
        seasons=[w[0]for w in windows]
        drops=[int(leaf['Ibuki release'])]if 'Ibuki release' in leaf else []
        last=o['Mizue • times'][1]
        factor=.964-.275*leaf['Ibuki station'] if 'On lateral' in leaf else (1.416 if leaf['Ibuki stem height']<.34 else 1.18)
        size=[(birth,1. if birth==1 else .059),(min(last-4,birth+9),.87)]
    else:
        seasons=[p.co.x for p in fc(leaf,'hide_render').keyframe_points if p.co.y<.5]
        drops=[int(leaf['Hikari departure contact end'][i])for i in (0,3)]
        birth=seasons[0]+3;last=1093
        j=int(leaf.name.split('.')[-1])
        rot,radius=rotate_cell(o.parent,j,leaf)
        assert o.animation_data.action.fcurves.find('rotation_euler') is None
        o.rotation_mode='XYZ';o.rotation_euler=rot
        factor=max(.734-.037*j,min(1.26,.44*radius+.229))
        size=[(birth,.016),(birth+12,.741),(min(birth+43,drops[0]-4),.889)]
    pad=[(birth,1.)];wake=[(birth,0.)];hue=[(birth,.91)];mark=[(birth,0.)]
    for i,t in enumerate(drops):
        assert t<last
        pad.extend([(t,1.),(t+.66,.39),(t+1.72,0.)])
        hue.extend([(t-26,.803),(t-7,.431),(t+3,.112),(t+22,0.)])
        mark.extend([(t-1,0.),(t+.8,1.),(t+8,.695),(t+22,.033)])
        size.extend([(t-1,.95),(t+7,.99)])
        if i+1>=len(seasons):continue
        start=seasons[i+1]
        # Swelling precedes the return of the short stalk. The inner leaf
        # unfurls above the old scar while the scale margins splay sideways.
        span=1. if juvenile else 1.74
        pad.extend([(start+1.*span,0.),(start+4.1*span,.36),(start+9.*span,1.)])
        wake.extend([(start-12*span,0.),(start-6.*span,.131),(start-1.1*span,.77),
            (start+.44*span,1.),(start+1.*span,.973),(start+4.1*span,.524),
            (start+8.32*span,0.)])
        hue.extend([(start-11*span,.017),(start-3.8*span,.325),(start+1.4*span,.895),(start+9*span,1.)])
        size.extend([(start-16*span,1.0),(start-.731*span,1.092),(start+11*span,.977)])
    if juvenile:
        size=[(t,x)for t,x in size if t<=last-2]+[(last-2,1.0),(last,.017)]
    factor*=1.+(.054*math.sin(19.*sum(map(ord,o.name))))
    # The old leaf base rides almost flush with the bark. Fit its depth
    # to this particular stem, rather than giving every joint a cut stub.
    if 'On lateral'in leaf:
        branch=D.objects['Training lateral • %02d'%leaf['On lateral']]
        pts=coords(branch.data.shape_keys.reference_key.data).reshape(-1,9,3)
        radii=1000*np.linalg.norm(pts-pts.mean(1,keepdims=True),axis=2).mean(1)
        radius=float(np.interp(leaf['Ibuki station'],np.linspace(0,1,len(pts)),radii))
        extent=.925*radius
    elif not juvenile:
        extent=.847*radius
    else:
        extent=None
    depth=.949 if extent is None else float(np.clip((extent+.637*factor)/(factor*4.15),.637,.932))
    o['Fuyume • seat projection']=depth
    keys(o,'scale',[(t,(v*factor*depth,v*factor,v*factor))for t,v in size])
    curve(o,'color',0,mark);curve(o,'color',1,hue)
    curve(o,'color',2,[(birth,.415+.33*math.sin(173.718*sum(map(ord,o.name))))])
    o['Fuyume • leaf']=leaf.name;o['Fuyume • drops']=json.dumps(drops)
    o['Fuyume • starts']=json.dumps(seasons)
    return pad,wake
def slope(o,leaf,juvenile):
    # Resting exit of the old stalk in the node's own frame. Preserve a
    # fixed seat rather than making the wood rock with the tip of a leaf.
    if juvenile:
        a,b=json.loads(leaf['Ibuki attachment intervals'])[0]
        t=min(a+17,b-2)
        if 'Ibuki release' in leaf:t=max(a,b-4)
    else:t=531
    def angle(item):
        prop='rotation_quaternion' if item.rotation_mode=='QUATERNION' else 'rotation_euler'
        v=[c.evaluate(t) if (c:=fc(item,prop,j)) else x for j,x in enumerate(getattr(item,prop))]
        return Quaternion(v).normalized() if len(v)==4 else Euler(v).to_quaternion()
    mid=coords(leaf.data.shape_keys.reference_key.data)[:10].reshape(2,5,3).mean(1)
    direction=angle(o).inverted()@angle(leaf)@V(mid[1]-mid[0]).normalized()
    tangent=float(np.clip(direction.z/max(.15,direction.x),-.93,.93))
    return t,round(3.*tangent)*.183
def bud(o,leaf,juvenile,materials,variant):
    pad,wake=clocks(o,leaf,juvenile)
    mesh=o.data
    assert mesh.users==1 and mesh.shape_keys is None and not list(o.modifiers)
    a,q,h,faces,slots,ranges=forms(variant)
    t,dz=slope(o,leaf,juvenile)
    o['Fuyume • old exit']=float(t);o['Fuyume • rake']=float(dz)
    if o.name in heroes:log('Depth fit',o.name,o['Fuyume • seat projection'],'rake',dz)
    def grain(raw):
        v=raw.copy();v[:,2]+=v[:,0]*dz;return v
    a,q,h=map(grain,(a,q,h))
    mesh.clear_geometry();mesh.materials.clear()
    mesh.from_pydata(a.tolist(),[],faces)
    for m in materials:mesh.materials.append(m)
    mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    mesh.polygons.foreach_set('material_index',np.array(slots,dtype='i'));mesh.update()
    basis=o.shape_key_add(name='Winter • vacated leaf seat',from_mix=False)
    for label,p,values in [('Petiole • old cushion',q,pad),('Spring • scales part',h,wake)]:
        k=o.shape_key_add(name=label,from_mix=False);write(k.data,p)
        curve(mesh.shape_keys,k.path_from_id('value'),0,values)
    sd=o.modifiers.new(name='Fuyume • paper edges',type='SUBSURF');sd.show_viewport=False
    sd.render_levels=2 if o.name in heroes else 1
    sd.boundary_smooth='PRESERVE_CORNERS'
    o['Fuyume • form']=variant;o['Fuyume • cane']=o.parent.name if not juvenile else ('Training lateral • %02d'%leaf['On lateral'] if 'On lateral'in leaf else 'A · stem / Leader · extension 0')
def grain_flow(arm,sites):
    # The fibres flow up and around each actual insertion. Borrow the
    # vine's undeformed pith distance so the grain does not swim as a
    # shoot twists or the old leaf drops. Nothing here moves the cage.
    m=arm.data
    young=arm.name.startswith('Training lateral')
    sides=9 if young else 6
    pos=coords(m.shape_keys.reference_key.data).reshape(-1,sides,3)
    center=pos.mean(1);rad=pos-center[:,None]
    unit=rad/np.maximum(np.linalg.norm(rad,axis=2)[:,:,None],1.e-8)
    station=m.attributes['Kioku • pith coordinates']
    tmp=np.empty(pos.size,'f');station.data.foreach_get('vector',tmp)
    local=tmp.astype('d').reshape(pos.shape)
    lift=np.zeros(local.shape[:2])
    offset=np.zeros_like(local)
    angles=(np.arange(sides)*np.pi*2./sides)[None]
    count=0
    def axis(o,t):
        a=[c.evaluate(t) if (c:=fc(o,'rotation_euler',i))else v for i,v in enumerate(o.rotation_euler)]
        return Euler(tuple(a)).to_matrix()
    for node in sites:
        if node['Fuyume • cane']!=arm.name:continue
        owner=D.objects[node['Fuyume • leaf']]
        t=node['Fuyume • old exit']
        side=axis(node,t)@V((1.,0.,0.))
        if young:side=axis(arm,t).transposed()@side
        alpha=float(owner['Ibuki station'] if young else owner['Hikari node'])*(len(center)-1)
        exposed=np.clip(.072+.928*(unit@np.array(side)),0.,1.)**1.56
        distance=(np.arange(len(center))-alpha)[:,None]
        bend=exposed*np.exp(-np.square((distance+.17)/1.041))
        lift=np.maximum(lift,bend)
        # Curl to each side of the heel, leaving the far side quiet.
        shift=(np.roll(exposed,1,axis=1)-np.roll(exposed,-1,axis=1))
        swing=.001118*shift*np.exp(-np.square(distance/1.28))
        offset[:,:,0]-=np.sin(angles)*swing
        offset[:,:,1]+=np.cos(angles)*swing
        offset[:,:,2]+=(.00162+.00088*distance)*bend
        count+=1
    assert count
    m.attributes.new('Fuyume • current','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.asarray(local+offset,dtype='f').ravel())
    m.attributes.new('Fuyume • lift','FLOAT','POINT').data.foreach_set('value',np.asarray(lift,dtype='f').ravel())
    # Preserve the end rings; a purely optical rounding of these six- and
    # nine-sided canes must not draw them away from the parent wood.
    cap=m.attributes.new('crease_edge','FLOAT','EDGE')
    values=np.array([1. if max(e.vertices)<sides or min(e.vertices)>=len(m.vertices)-sides else 0. for e in m.edges],dtype='f')
    cap.data.foreach_set('value',values)
    arm['Fuyume • sites']=count
    sub=arm.modifiers.new(name='Fuyume • rounded young wood',type='SUBSURF')
    sub.show_viewport=False;sub.render_levels=2
    m.update()
def author_nodes():
    juvenile=sorted([o for o in plant.all_objects if 'Mizue • leaf' in o],key=lambda k:k.name)
    adult=sorted([o for o in plant.all_objects if o.name.startswith('Axillary bud • ')],key=lambda k:k.name)
    assert len(juvenile)==77 and len(adult)==24
    materials=skins();count=0
    for i,o in enumerate(juvenile+adult):
        j='Mizue • leaf' in o
        leaf=D.objects[o['Mizue • leaf']] if j else D.objects['Unfurling pinna • '+o.name.split(' • ')[1]]
        bud(o,leaf,j,materials,((i//3)*5+sum(map(ord,leaf.name)))%4);count+=1
    log('Surface and two controls:',count)
    twigs=[D.objects['Training lateral • %02d'%i]for i in range(8)]+[D.objects['Aerial runner • %02d'%i]for i in range(10,14)]
    lookup={}
    for o in twigs:
        m=o.data;assert len(m.materials)==1 and 'Kioku • pith coordinates' in m.attributes
        grain_flow(o,juvenile+adult)
        old=m.materials[0]
        if old not in lookup:lookup[old]=twig(old)
        m.materials[0]=lookup[old]
        o['Fuyume • grain']=old.name
    log('Twelve existing shoots:',[m.name for m in lookup])
