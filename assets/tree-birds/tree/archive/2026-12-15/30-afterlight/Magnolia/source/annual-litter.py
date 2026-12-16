"""A thin surviving fraction of the inherited annual leaf fall.
Collect actual emitted final poses, not a new random carpet. Native date
queries find the last visible interval for the same source point. One
instanced working object per planting with additive clock; no new wood.
"""
import bpy, numpy as np, math, collections
from mathutils import Matrix,Euler,Vector
def civil(y,d):return 1144+(y-2)*365+d
def group(obj):
    m=next((m for m in obj.modifiers if m.type=='NODES' and m.node_group and m.node_group.nodes.get('Rooted to the branch')),None)
    return m
def traces(sc,objs,overrides=None):
    G={}
    for o,m in objs:
        c=o.copy();c.name='Afterlight survey / '+o.name;sc.collection.objects.link(c)
        c.hide_render=True
        mod=c.modifiers[m.name];old=(overrides or {}).get(o.name,mod.node_group);t=old.copy();mod.node_group=t
        for n in ['Season • day of year']:
            prev=old.nodes.get(n)
            if not prev:continue
            # The copied tree already owns the same keyed/driver state;
            # refuse a later carrier without the terminal station output.
        ip=t.nodes['Rooted to the branch']; geo=ip.inputs[0].links[0].from_socket
        for n,out,typ in [('al live',ip.inputs['Selection'].links[0].from_socket,'FLOAT'),
                          ('al detach',t.nodes['Detach'].outputs[0],'FLOAT'),
                          ('al scale',ip.inputs['Scale'].links[0].from_socket,'FLOAT_VECTOR')]:
            a=t.nodes.new('GeometryNodeStoreNamedAttribute');a.data_type=typ;a.domain='POINT'
            t.links.new(geo,a.inputs['Geometry']);a.inputs['Name'].default_value=n;t.links.new(out,a.inputs['Value'])
            geo=a.outputs['Geometry']
        t.links.new(geo,next(n for n in t.nodes if n.type=='GROUP_OUTPUT').inputs[0])
        G[o.name]=(c,t)
    return G
def arr(e,n,w=1,attr='value'):
    a=e.attributes[n].data
    p=np.empty(len(a)*w,'f');a.foreach_get(attr,p);return p.reshape(-1,w) if w!=1 else p
def xyz(e):
    p=np.empty(len(e.vertices)*3,'f');e.vertices.foreach_get('co',p);return p.reshape(-1,3)
def state(sc,gs,f,include_instances=True):
    sc.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    allp={}
    for name,(c,t) in gs.items():
        a=c.evaluated_get(dg);e=a.data
        ix=np.flatnonzero(arr(e,'al live')>.5);hold=arr(e,'al detach')
        allp[name]=(a,ix,hold,[])
    if include_instances:
        for i in dg.object_instances:
            if i.is_instance and i.parent.name in allp and i.object.name.startswith('Blade '):
                a=allp[i.parent.name][3]
                a.append((i.object.name,i.matrix_world.copy()))
        for name,(o,ix,hold,mats) in allp.items():
            # The realized leaf part order of the original GN matches the
            # ownership order before Instance on Points. Check every pivot
            # we use, including older and nursery carriers.
            assert len(mats)==len(ix),(sc.name,f,name,len(mats),len(ix))
            if len(ix):
                P=xyz(o.data)[ix];A=np.asarray(o.matrix_world);P=P@A[:3,:3].T+A[:3,3]
                actual=np.array([tuple(M.translation)for _,M in mats])
                assert np.max(abs(P-actual))<3e-5,(sc.name,f,name,'pre-instance pivot versus actual')
    return allp
def fade_material(old,name):
    if old is None or not old.use_nodes:return old
    m=old.copy();m.name=name;m.use_fake_user=False
    t=m.node_tree;N=t.nodes;L=t.links
    principal=next((n for n in N if n.type=='BSDF_PRINCIPLED'),None)
    if not principal:return m
    out=next(n for n in N if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    if not out.inputs['Surface'].is_linked:return m
    wear=N.new('ShaderNodeAttribute');wear.attribute_type='INSTANCER';wear.attribute_name='Afterlight wear';wear.location=principal.location+Vector((-660,140))
    tc=N.new('ShaderNodeTexCoord');tc.location=principal.location+Vector((-1100,380))
    noise=N.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=7.1;noise.inputs['Detail'].default_value=2.6
    noise.location=principal.location+Vector((-870,335));L.new(tc.outputs['Generated'],noise.inputs['Vector'])
    ramp=N.new('ShaderNodeValToRGB');ramp.label='Ochre desaturates and mottles';ramp.location=principal.location+Vector((-620,380))
    ramp.color_ramp.elements[0].color=(.035,.018,.008,1);ramp.color_ramp.elements[0].position=.16
    ramp.color_ramp.elements[1].color=(.208,.113,.046,1);ramp.color_ramp.elements[1].position=.88
    L.new(noise.outputs['Fac'],ramp.inputs[0])
    target=principal.inputs['Base Color'];from0=target.links[0].from_socket if target.is_linked else None
    mix=N.new('ShaderNodeMixRGB');mix.label='Original autumn tissue into winter brown';mix.location=principal.location+Vector((-322,370))
    L.new(wear.outputs['Fac'],mix.inputs[0]);L.new(ramp.outputs[0],mix.inputs[2])
    if from0:L.new(from0,mix.inputs[1])
    else:mix.inputs[1].default_value=target.default_value
    L.new(mix.outputs[0],target)
    rough=principal.inputs['Roughness']
    dry=N.new('ShaderNodeMixRGB');dry.label='Dry matte cuticle';dry.location=principal.location+Vector((-300,100))
    L.new(wear.outputs['Fac'],dry.inputs[0])
    if rough.is_linked:L.new(rough.links[0].from_socket,dry.inputs[1])
    else:dry.inputs[1].default_value=(rough.default_value,)*3+(1.,)
    dry.inputs[2].default_value=(.86,.86,.86,1.)
    L.new(dry.outputs[0],rough)
    transparent=N.new('ShaderNodeBsdfTransparent');transparent.location=out.location+Vector((-320,-235))
    la=N.new('ShaderNodeMapRange');la.label='Patches break into soil';la.location=principal.location+Vector((-390,-320))
    la.inputs['From Min'].default_value=.71;la.inputs['From Max'].default_value=1.00
    la.inputs['To Min'].default_value=-.11;la.inputs['To Max'].default_value=1.1
    L.new(wear.outputs['Fac'],la.inputs['Value'])
    mask=N.new('ShaderNodeMath');mask.operation='GREATER_THAN';mask.location=principal.location+Vector((-130,-315))
    L.new(la.outputs[0],mask.inputs[0]);L.new(noise.outputs['Fac'],mask.inputs[1])
    # The original network mixes transmitted light and upper-surface
    # reflectance. Fade the whole network into matte dry tissue, not
    # just one Principled color socket. It is identical at the handoff.
    pigment=N.new('ShaderNodeMapRange');pigment.clamp=True;pigment.label='Ochre yields to weathered dry browns';pigment.location=principal.location+Vector((-410,-550))
    pigment.inputs['From Min'].default_value=0.;pigment.inputs['From Max'].default_value=.26
    pigment.inputs['To Min'].default_value=0.;pigment.inputs['To Max'].default_value=.93
    L.new(wear.outputs['Fac'],pigment.inputs['Value'])
    dry_surface=N.new('ShaderNodeBsdfDiffuse');dry_surface.label='Weathered leaf cuticle';dry_surface.location=out.location+Vector((-510,-475))
    dry_surface.inputs['Roughness'].default_value=.58;L.new(ramp.outputs[0],dry_surface.inputs['Color'])
    base_surface=out.inputs['Surface'].links[0].from_socket
    weathered=N.new('ShaderNodeMixShader');weathered.location=out.location+Vector((-370,44))
    L.new(pigment.outputs['Result'],weathered.inputs[0]);L.new(base_surface,weathered.inputs[1]);L.new(dry_surface.outputs[0],weathered.inputs[2])
    surface=N.new('ShaderNodeMixShader');surface.location=out.location+Vector((-103,0))
    L.new(mask.outputs[0],surface.inputs[0]); L.new(weathered.outputs[0],surface.inputs[1]);L.new(transparent.outputs[0],surface.inputs[2])
    L.new(surface.outputs[0],out.inputs['Surface'])
    return m
def GN():
    # Reused by both plantings. Donor geometry retained separately and
    # instanced by recorded index; the source blades never change.
    if bpy.data.node_groups.get('Afterlight · residual litter clock'):return bpy.data.node_groups['Afterlight · residual litter clock']
    G=bpy.data.node_groups.new('Afterlight · residual litter clock','GeometryNodeTree')
    G.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    G.interface.new_socket(name='Blades',in_out='INPUT',socket_type='NodeSocketCollection')
    G.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    N=G.nodes;L=G.links
    inp=N.new('NodeGroupInput');inp.location=(-940,180)
    out=N.new('NodeGroupOutput');out.location=(780,180)
    clock=N.new('GeometryNodeInputSceneTime');clock.location=(-930,-90)
    def named(s,t,l):
        n=N.new('GeometryNodeInputNamedAttribute');n.data_type=t;n.inputs['Name'].default_value=s;n.label=s;n.location=l
        return n.outputs[0]
    def wire(x,s):
        if isinstance(x,(float,int)):s.default_value=x
        else:L.new(x,s)
    def math_node(op,a,b,l):
        n=N.new('ShaderNodeMath');n.operation=op;n.location=l
        wire(a,n.inputs[0]);wire(b,n.inputs[1]);return n.outputs[0]
    f=clock.outputs['Frame']
    start=named('Afterlight start','FLOAT',(-720,-140))
    end=named('Afterlight retire','FLOAT',(-720,-290))
    lo=math_node('GREATER_THAN',f,math_node('SUBTRACT',start,.5,(-530,-110)),(-320,-100))
    hi=math_node('LESS_THAN',f,end,(-320,-240))
    use=math_node('MULTIPLY',lo,hi,(-80,-100))
    wear=N.new('ShaderNodeMapRange');wear.location=(-115,-330);wear.interpolation_type='SMOOTHSTEP'
    wire(f,wear.inputs['Value']);wire(start,wear.inputs['From Min']);wire(end,wear.inputs['From Max'])
    wear.inputs['To Min'].default_value=0.;wear.inputs['To Max'].default_value=1.
    st=N.new('GeometryNodeStoreNamedAttribute');st.location=(105,190);st.data_type='FLOAT';st.domain='POINT';st.inputs['Name'].default_value='Afterlight wear'
    L.new(inp.outputs['Geometry'],st.inputs['Geometry']);L.new(wear.outputs[0],st.inputs['Value'])
    coll=N.new('GeometryNodeCollectionInfo');coll.location=(110,430)
    coll.inputs['Separate Children'].default_value=True;coll.inputs['Reset Children'].default_value=True
    L.new(inp.outputs['Blades'],coll.inputs['Collection'])
    inst=N.new('GeometryNodeInstanceOnPoints');inst.location=(507,185)
    inst.inputs['Pick Instance'].default_value=True
    L.new(st.outputs[0],inst.inputs['Points']);L.new(use,inst.inputs['Selection'])
    L.new(coll.outputs[0],inst.inputs['Instance'])
    L.new(named('Afterlight tissue index','INT',(295,-80)),inst.inputs['Instance Index'])
    L.new(named('Afterlight pose','FLOAT_VECTOR',(295,-230)),inst.inputs['Rotation'])
    L.new(named('Afterlight final scale','FLOAT_VECTOR',(295,-370)),inst.inputs['Scale'])
    L.new(inst.outputs[0],out.inputs['Geometry'])
    return G

def create_library(sc):
    name='Afterlight · dry descendants of original blades'
    old=bpy.data.collections.get(name)
    if old:return old,list(sorted(old.objects,key=lambda o:o.name))
    col=bpy.data.collections.new(name)
    col.use_fake_user=True
    drafts=sorted((o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Blade ') and 'lamina and veins' in o.name),key=lambda o:o.name)
    made=[]
    for j,o in enumerate(drafts):
        # The older carriers first refer to these exact blade donor datablocks.
        # Only materials on the independent donor copy are modified.
        n=o.copy();n.name='Afterlight dry blade '+str(j).zfill(2);n.parent=None;n.matrix_world=Matrix.Identity(4);col.objects.link(n)
        n['Afterlight ancestor']=o.name
        original=list(o.data.materials)
        # Keep all donor vertices in their original datablocks. Native
        # Set Material on an evaluated copy supplies the wet/dry surface
        # on geometry instances, without treating the master as a cache.
        mat_group=bpy.data.node_groups.new(n.name+' · weather material','GeometryNodeTree')
        mat_group.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
        mat_group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        source=mat_group.nodes.new('NodeGroupInput');source.location=(-120,180)
        H=source.outputs['Geometry']
        for k,m in enumerate(original):
            if m is None:continue
            choice=mat_group.nodes.new('GeometryNodeMaterialSelection');choice.location=(k*180,-60);choice.inputs['Material'].default_value=m
            swap=mat_group.nodes.new('GeometryNodeSetMaterial');swap.location=(k*180+70,180)
            mat_group.links.new(H,swap.inputs['Geometry']);mat_group.links.new(choice.outputs['Selection'],swap.inputs['Selection'])
            swap.inputs['Material'].default_value=fade_material(m,n.name+' / '+str(k));H=swap.outputs['Geometry']
        target=mat_group.nodes.new('NodeGroupOutput');target.location=(850,180);mat_group.links.new(H,target.inputs['Geometry'])
        n.modifiers.new('Weathered tissue only','NODES').node_group=mat_group
        made.append(n)
    assert len(made)==16,(len(made),[o.name for o in drafts])
    return col,made
def install(sc,sid,items):
    col,donors=create_library(sc);known={o['Afterlight ancestor']:i for i,o in enumerate(donors)}
    assert list(donors)==sorted(donors,key=lambda o:o.name)
    coords=[];provisional=[]
    for d in items:
        if d['original_blade'] not in known:continue
        M=Matrix(d['matrix']);p,q,s=M.decompose()
        coords.append(tuple(p))
        # Carry the pose and fully settled scale. Drying starts already
        # yellow-brown. Tiny irregular portions become transparent later.
        provisional.append((d,known[d['original_blade']],tuple(q.to_euler()),tuple(s)))
    assert len(coords)>0, sid
    name=sid+' · Afterlight / annual floor record'
    me=bpy.data.meshes.new(name); me.from_pydata(coords,[],[])
    def coef(k,t,vals):
        dtype='f' if t.startswith('FLOAT') else 'i'
        seq=me.attributes.new(k,t,'POINT').data
        seq.foreach_set('vector' if t.endswith('VECTOR') else 'value',np.asarray(vals,dtype=dtype).ravel())
    coef('Afterlight tissue index','INT',[i for d,i,r,s in provisional])
    coef('Afterlight pose','FLOAT_VECTOR',[r for d,i,r,s in provisional])
    coef('Afterlight final scale','FLOAT_VECTOR',[s for d,i,r,s in provisional])
    coef('Afterlight start','FLOAT',[d['start']for d,i,r,s in provisional])
    coef('Afterlight retire','FLOAT',[d['retire']for d,i,r,s in provisional])
    coef('Afterlight year','INT',[d['year']for d,i,r,s in provisional])
    coef('Afterlight source point','INT',[d['original_index']for d,i,r,s in provisional])
    coef('Autumn per blade','FLOAT',[d.get('amber',1.) for d,i,r,s in provisional])
    coef('Fallen tissue','FLOAT',[d.get('dry_state',1.) for d,i,r,s in provisional])
    n=bpy.data.objects.new(name,me);sc.collection.objects.link(n)
    n['Afterlight']='Original ground landings, limited surviving fraction. Source point/day/shape retained in the authoring receipt.'
    G=GN();mod=n.modifiers.new('Previous season on the floor','NODES');mod.node_group=G
    k=next(i.identifier for i in G.interface.items_tree if i.name=='Blades' and i.item_type=='SOCKET')
    mod[k]=col
    return [d for d,i,r,s in provisional],n

def survey(sc,sid,years):
    """Transient proof-only node probes. Never save a file with these probes."""
    pre='Field / ' if sid=='01' else 'Profile / '
    stem='' if sid=='01' else 'P / '
    candidates=[sc.objects.get(n)for n in (stem+'Leaf • living calendar',pre+'Soft terminal leaves',pre+'Nursery flush')]
    use=[(o,group(o))for o in candidates if o is not None and group(o) and group(o).node_group.nodes.get('Detach')]
    gs=traces(sc,use)
    picked=[];coverage=[]
    for y in years:
        daybook=[];seen={}
        # Airborne objects are excluded by the original Detach field. A
        # later sample makes the picked frame as close to the handoff as
        # possible without basing a new layer on invisible instances.
        days=(313,323,333,345)
        for day in days:
            fr=civil(y,day)
            st=state(sc,gs,fr)
            for name,(ob,inds,settled,records) in st.items():
                W=arr(ob.data,'al scale',3,'vector')
                amber=arr(ob.data,'Autumn per blade')if 'Autumn per blade' in ob.data.attributes else np.ones(len(ob.data.vertices),'f')
                layer=arr(ob.data,'Fallen tissue')if 'Fallen tissue' in ob.data.attributes else np.ones(len(ob.data.vertices),'f')
                for ix,(donor,M) in zip(inds,records):
                    if not donor.startswith('Blade ') or settled[ix]<.999999:continue
                    x0,y0,z0=M.translation
                    if z0>.17 or not np.all(np.isfinite(M)) or np.min(abs(W[ix]))<.043:continue
                    k=(name,int(ix))
                    # Prefer the fullest of the same actual settled shapes.
                    # If equally open use the later exact native encounter.
                    length=float(sum(abs(W[ix])))
                    row=dict(year=y,original_carrier=name,original_index=int(ix),original_blade=donor,
                             sampled_on=fr,matrix=[list(row)for row in M],
                             size_sum=length,xy=[float(x0),float(y0)],amber=float(amber[ix]),dry_state=float(layer[ix]))
                    if k not in seen or length>=seen[k]['size_sum']*.998:
                        seen[k]=row
            daybook.append(dict(frame=fr,carrier_counts={a:len(v[1])for a,v in st.items()}))
        ordered=list(seen.values())
        max_keep=min(156, len(ordered), max(4, round((len(ordered)**.54)*2.1)))
        def score(d):
            r=float(np.linalg.norm(d['xy']))
            # Avoid a central donut around the trunk. Give some wind-edge
            # and north/east stations the same chance as the closest ones.
            rng=np.random.default_rng(y*7103+d['original_index']*31+sum(map(ord,d['original_carrier'])))
            return rng.uniform(0,1)+.12/(1.1+r)
        ordered=sorted(ordered,key=score,reverse=True)[:max_keep]
        for d in ordered:
            d['start']=int(d['sampled_on']+1)
            d['retire']=int(civil(y+1,119+((d['original_index']*17+y*11)%86)))
            picked.append(d)
        saved=sum(d['year']==y for d in picked)
        coverage.append(dict(year=y,available_original_settled=len(seen),preserved_stations=saved,dates=daybook))
        print(sc.name,y,'exact native candidates',len(seen),'held',saved,flush=True)
    for temp,t in gs.values():
        bpy.data.objects.remove(temp,do_unlink=True)
        bpy.data.node_groups.remove(t)
    return dict(stations=picked,counts=coverage)
def weather_seasons(sc,sid,capture_dir):
    import json
    from pathlib import Path
    D=Path(capture_dir)
    items=[];by=[]
    for p in sorted(D.glob('annual-'+sid+'-*.json')):
        data=json.loads(p.read_text())
        assert data['dependent_parent']=='061577bf4fed25ef280e721e75fe1d283b9f5c08badbe226250df0f0574d21b3'
        items.extend(data['stations']);by.extend(data['counts'])
    assert len(set(d['year']for d in by))==len(by)
    if not by:return dict(station_count=0,coverage=[],data_bank=None,switched_carriers=[],starts_at_exact_sample_plus_one=False)
    switched=connect_same_landing(sc,sid,items)
    allowed,new=install(sc,sid,items)
    assert len(allowed)==len(items),(sid,len(allowed),len(items),sorted(set(d['original_blade']for d in items)))
    return dict(station_count=len(allowed),coverage=by,data_bank=new.name,switched_carriers=switched,starts_at_exact_sample_plus_one=True)

def connect_same_landing(sc,sid,rows):
    """Transfer the selected source points at the next integer after their
    original emitted full-rest pose, without asking the old blade to shrink
    to zero and reappear. The old group is retained, unmodified. Only the
    Selection input of a copy gains a per-point year mask. All upstream
    original geometry and timing nodes remain editable."""
    cuts=collections.defaultdict(list)
    for r in rows:
        assert r['start']==r['sampled_on']+1
        cuts[r['original_carrier']].append(r)
    for name,poses in cuts.items():
        o=sc.objects[name];mod=group(o);old=mod.node_group
        old.use_fake_user=True
        t=old.copy();t.name='Afterlight · '+sid+' / '+name
        mod.node_group=t
        t['Afterlight original group']=old.name
        source_count=len(o.data.vertices)
        sampledays=sorted(set(r['start']-civil(r['year'],0)for r in poses))
        masks={d:np.zeros(source_count,'i')for d in sampledays}
        for r in poses:
            d=r['start']-civil(r['year'],0)
            y=r['year']-2;assert 0<=y<24
            q=r['original_index']
            assert all(not (int(x[q])&(1<<y))for x in masks.values())
            masks[d][q]|=(1<<y)
        table=bpy.data.meshes.new(t.name+' · source station switches')
        table.vertices.add(source_count)
        for d,vals in masks.items():
            table.attributes.new('cut '+str(d),'INT','POINT').data.foreach_set('value',vals)
        table.update()
        aux=bpy.data.objects.new(table.name,table);sc.collection.objects.link(aux)
        aux.hide_render=True;aux.hide_select=True;aux.display_type='WIRE'
        aux['Afterlight masks']='Bit 0 = orig. year 2; bit 23 = orig. year 25. One field per collected ground-handoff date.'
        N,L=t.nodes,t.links
        inst=N['Rooted to the branch'];base=inst.location.copy();sel=inst.inputs['Selection']
        before=sel.links[0].from_socket
        clock=N.new('GeometryNodeInputSceneTime');clock.label='Original annual calendar, absolute frames';clock.location=base+Vector((-1400,-520))
        data=N.new('GeometryNodeObjectInfo');data.label='Selected original point indices';data.location=base+Vector((-1440,-790))
        data.inputs['Object'].default_value=aux;data.inputs['As Instance'].default_value=False
        idx=N.new('GeometryNodeInputIndex');idx.location=base+Vector((-1420,-1090))
        def w(x,s):
            if isinstance(x,(int,float)):s.default_value=x
            else:L.new(x,s)
        def m(op,x,y,loc):
            a=N.new('ShaderNodeMath');a.operation=op;a.location=base+Vector(loc)
            w(x,a.inputs[0])
            if y is not None:w(y,a.inputs[1])
            return a.outputs[0]
        f=clock.outputs['Frame']
        offset=m('SUBTRACT',f,1145.,(-1180,-470))
        year=m('FLOOR',m('DIVIDE',offset,365.,(-980,-470)),None,(-790,-470))
        bitval=m('POWER',2.,year,(-600,-470))
        day=m('ADD',m('FLOORED_MODULO',offset,365.,(-980,-635)),1.,(-790,-635))
        cond=[]
        for j,d in enumerate(sampledays):
            y=-870-j*285
            n=N.new('GeometryNodeInputNamedAttribute');n.data_type='INT';n.inputs['Name'].default_value='cut '+str(d);n.location=base+Vector((-1210,y))
            p=N.new('GeometryNodeSampleIndex');p.data_type='INT';p.domain='POINT';p.location=base+Vector((-1010,y))
            L.new(data.outputs['Geometry'],p.inputs['Geometry']);L.new(idx.outputs[0],p.inputs['Index']);L.new(n.outputs[0],p.inputs['Value'])
            floor=m('FLOOR',m('DIVIDE',p.outputs[0],bitval,(-790,y)),None,(-596,y))
            has=m('FLOORED_MODULO',floor,2.,(-400,y))
            reached=m('GREATER_THAN',day,d-.5,(-596,y-141))
            cond.append(m('MULTIPLY',has,reached,(-222,y)))
        C=cond[0]
        for i,x in enumerate(cond[1:]):C=m('MAXIMUM',C,x,(-24,-870-i*205))
        valid=m('MULTIPLY',m('GREATER_THAN',f,1144.5,(-410,-626)),m('LESS_THAN',f,9904.51,(-410,-780)),(-217,-641))
        remove=m('MULTIPLY',C,valid,(160,-810))
        keep=m('SUBTRACT',1.,remove,(335,-750))
        new=m('MULTIPLY',before,keep,(520,-635))
        L.new(new,sel)
    return sorted(cuts)
