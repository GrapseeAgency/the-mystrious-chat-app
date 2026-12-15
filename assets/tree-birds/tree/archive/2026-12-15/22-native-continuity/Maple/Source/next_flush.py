"""Short and long shoots from surveyed Paired Buds sites; all coordinates in metres."""
from first_green_utils import *
from collars import split_vector,NS
from mathutils import Euler,Quaternion,Matrix
from math import pi,sin,cos
import random,json,math
X=V((1.,0.,0.));Y=V((0.,1.,0.));Z=V((0.,0.,1.))
def growth(roots):
    g,a,b=group(NS+'Taking the light',[('Local form','Geometry')],[('After winter','Geometry')],-5661,3774)
    g.is_modifier=True
    lib=new(g,'GeometryNodeObjectInfo','Roots on the moving branch',-5710,3588);lib.transform_space='RELATIVE'
    attach(g,lib,'Object',roots);attach(g,lib,'As Instance',False)
    index=attr(g,'ar_index','FLOAT',-5651,2451)
    signals=[]
    for i,name in enumerate(('ar_seat','ar_x','ar_z')):
        y=3200-i*657
        axis=attr(g,name,'FLOAT_VECTOR',-5339,y+97)
        t=new(g,'GeometryNodeSampleIndex','Follow '+name,-4822,y)
        t.data_type='FLOAT_VECTOR';t.domain='POINT';t.clamp=False
        for k,v in [('Geometry',lib.outputs['Geometry']),('Value',axis),('Index',index)]:attach(g,t,k,v)
        signals.append(t.outputs['Value'])
    root,across,tangent=signals
    basis=new(g,'FunctionNodeAxesToRotation','Along the paired shoot',-4112,2391)
    basis.primary_axis='Z';basis.secondary_axis='X'
    attach(g,basis,'Primary Axis',tangent);attach(g,basis,'Secondary Axis',across)
    now=new(g,'GeometryNodeInputSceneTime','Tree calendar',-4738,616).outputs['Frame']
    time=attr(g,'ar_open','FLOAT_VECTOR',-4899,-95)
    start,span,u=split_vector(g,time,'Birth, duration, normalized distance',-4459,-322)
    days=op(g,'SUBTRACT',now,start,'Time after bud scales part',-3969,646)
    rise=ramp(g,days,-1.,span,.0,1.,'Internode length',-3653,471)
    near=op(g,'SUBTRACT',1.,u,'Earlier at the base',-3652,-149)
    head=op(g,'MULTIPLY',op(g,'SUBTRACT',1.,rise,'Remaining reach',-3416,-702),near,'Growth wave',-3079,-295)
    speed=op(g,'MULTIPLY',head,.57,'Nearer tissue sooner',-2753,-42)
    extra=op(g,'ADD',1.,speed,'Front of growth',-2384,-90)
    shift=op(g,'MULTIPLY',rise,extra,'Growing length',-2038,376)
    p=new(g,'GeometryNodeInputPosition','Final form in bud space',-3035,1264).outputs[0]
    axis=attr(g,'ar_mid','FLOAT_VECTOR',-3092,1615)
    limb=vec(g,'SCALE',axis,shift,'Toward the next leaf pair',-1441,1594)
    rim=vec(g,'SUBTRACT',p,axis,'Normal distance',-2604,1234)
    settle=op(g,'MULTIPLY',span,u,'Hardening advances',-3168,-1244)
    since=op(g,'SUBTRACT',days,op(g,'MULTIPLY',settle,.43,'Upright before hardening',-2697,-1283),'Age of the segment',-2280,-1180)
    girth=ramp(g,since,-1.,63.,.39,1.,'Stem thickens after the flush',-1974,-1009)
    swell=ramp(g,days,-2.,4.,0.,1.,'Within the scales',-1848,-421)
    rad=op(g,'MULTIPLY',swell,girth,'Building wood',-1430,-484)
    skin=vec(g,'SCALE',rim,rad,'Current diameter',-906,926)
    length=vec(g,'ADD',limb,skin,'From the actual bud',-371,1730)
    # Gentle bending of a green tip over the wind already carried by its parent.
    phase=op(g,'ADD',op(g,'MULTIPLY',now,.253,'Wind travels',-1326,-1981),op(g,'MULTIPLY',index,.717,'Delay between shoots',-1411,-2276),'Breeze',-976,-2092)
    wind=op(g,'SINE',phase,None,'Sway',-656,-1899)
    bend=op(g,'MULTIPLY',wind,op(g,'MULTIPLY',u,.021,'Softest at tip',-841,-2441),'Small turn',-244,-1866)
    angle=combo(g,[bend,0.,0.],'Free tip',-28,-1364)
    drift=new(g,'ShaderNodeVectorRotate','Summer breeze',295,1308);drift.rotation_type='EULER_XYZ'
    attach(g,drift,'Vector',length);attach(g,drift,'Rotation',angle)
    rotate=new(g,'FunctionNodeRotateVector','Axil alignment',751,1767)
    attach(g,rotate,'Vector',drift.outputs[0]);attach(g,rotate,'Rotation',basis.outputs[0])
    world=vec(g,'ADD',root,rotate.outputs[0],'A shoot carried by last year’s tip',1187,2058)
    pos=new(g,'GeometryNodeSetPosition','Branch and leaf mounts',1582,1640)
    attach(g,pos,0,a.outputs[0]);attach(g,pos,'Position',world)
    aging=new(g,'GeometryNodeStoreNamedAttribute','Tissue colour',2000,1630);aging.data_type='FLOAT';aging.domain='POINT'
    attach(g,aging,0,pos.outputs[0]);attach(g,aging,'Name','fg_days');attach(g,aging,'Value',since)
    attach(g,b,0,aging.outputs[0]);return g

def make(s,sel,roots,studio):
    source=D.objects['First green | extending wood']
    field=D.objects['First green | four pairs to a shoot']
    palette=D.objects['Opposite | scales at the leaf bases']
    table=json.loads(D.texts['First green | new wood ledger'].as_string())
    dirs=read(palette,'pb_out');sizes=read(palette,'pb_form');pairs=read(palette,'pb_site')
    v0=read(source,'fg_axis')
    live=np.array([i for i,x in enumerate(sel)if x>=0])
    rng=random.Random(104467);U=rng.uniform
    rings=[0.,.043,.107,.194,.28,.39,.493,.58,.72,.831,.947,1.]
    nodes=[3,7,11]
    stem=[];coord=[];furrow=[];rind=[];faces=[];leaves=[];specs=[];sites=[];lens=[];support=[];ledger=[]
    for j,i0 in enumerate(live):
        i=int(i0);m=sel[i];node=i%8//2;lonely=sel[i^1]<0
        q=int(pairs[i,0]);center=V(v0[q]);up=(center-V(v0[q-8])).normalized()
        x=V(dirs[i]);x=(x-up*x.dot(up)).normalized();B=Matrix((x,up.cross(x),up)).transposed()
        # Shoot length and orientation are correlated, not isotropic.
        terminal=node==3
        age=2834.+5.*m
        vigor=table['points'][i//8]['span']
        span=U(.081,.183)*(.53+1.32*vigor)*(1.26 if terminal else .64)
        if not lonely and i%2:span*=.726
        if center.z>4.30:span*=.72
        duration=U(21.,34.)+span*45.
        radius=float(sizes[i,0])*(.183+U(.0,.041))
        radius=min(radius,.000625 if terminal else .000513)
        left=U(-.161,.156);drift=U(-.246,.234);rise=U(.082,.264)
        lead=V((.284 if terminal else .481,.038,1.)).normalized()
        reach=V((.377 if terminal else .89,left,.694)).normalized()+B.transposed()@Z*rise
        rad=U(-.93,.836)
        order=[]
        for u in rings:
            p=(lead*(1.-.73*u)+reach*.73*u)*(u*span)
            p.y+=drift*span*u**2*(1.-.4*sin(4.26*u))
            order.append(p)
        record=dict(source=i,wave=m,line=i//8,pair=node,tip=terminal,length_m=round(span,7),duration=round(duration,7),first_vertex=len(stem),
                    first_leaf=len(leaves),base=age,world_base=list(center),rest_axis=[list(v) for v in order])
        ledger.append(record)
        for k,(u,p) in enumerate(zip(rings,order)):
            axial=(order[min(k+1,len(rings)-1)]-order[max(0,k-1)]).normalized()
            L=axial.cross(Y).normalized();R=axial.cross(L)
            thick=radius*(1.-.343*u)*((1.15 if k in nodes else 1.) if k else .93)
            base=len(stem)
            for w in range(8):
                a=w*pi*.25+rad+u*.38
                stem.append(p+(L*cos(a)+R*sin(a))*thick*(1.+.051*cos(3.*a+u)))
                coord.append((i,p[:],(age,duration,u)))
                furrow.append(.61 if k in nodes else .0)
                rind.append((cos(a),sin(a),u*span))
                if k:
                    aa=base+w;ab=base+(w+1)%8
                    faces.append((aa-8,ab-8,ab,aa))
            if k==0:faces.append(tuple(reversed(range(base,base+8))))
            if k==11:faces.append(tuple(range(base,base+8)))
            if k not in nodes:continue
            a=rad+nodes.index(k)*pi*.5+U(-.115,.127)
            out=(L*cos(a)+R*sin(a)).normalized()
            birth=age+duration*(.085+.331*u)+U(-.44,.61)
            chord=U(.039,.056)*(.82+.69*span)*(1.02-.124*u)
            for side in (-1,1):
                id0=len(leaves)
                f=(B@out)*side;main=B@axial
                direction=(f+.35*main)
                direction.z=0.
                if direction.length<.015:direction=Y.copy()
                front=direction.normalized()
                rot=Matrix((front.cross(Z),front,Z)).transposed().to_quaternion()@Quaternion(X,U(.07,.49)+f.z*.29)@Quaternion(Y,U(-.32,.29))
                bud=(f*.95+.81*main).normalized()
                resting=rot.to_euler()
                pose=resting.copy();pose.x+=.67
                young=(main*.96+f*.236).normalized()
                opening=((pose.to_matrix()@Y).rotation_difference(young)@pose.to_quaternion()).to_euler('XYZ',pose)
                deposit=V((center.x+U(-.21,.43),center.y+U(-.27,.24),U(.009,.023)))
                ready=birth+U(-.31,.36)
                leaves.append(p);support.append((i,p[:],(age,duration,u)))
                specs.append(dict(first_flush=ready-1800.,last_flush=1208.5,bud_break=ready-2829.,abscission=U(137.,156.),
                   float_days=U(6.,11.),rest_facing=resting[:],sway=U(-pi,pi),amplitude=U(.026,.097),
                   ground_facing=(U(-.13,.16),U(-.14,.1),U(-pi,pi)),landing_delta=(deposit-center-B@p)[:],landing_point_m=deposit[:],
                   retention=U(15.,28.),chord_m=chord*U(.891,1.1),variant=rng.randrange(19),bud_birth=ready-1805.,
                   bud_mask=0.,bud_facing=bud.to_track_quat('Z','Y').to_euler()[:],shoot_id=600000+j,
                   wr_touch=deposit[:],wr_slide=(0.,0.,0.),wr_shelter=.52,wr_age_limit=33.,fg_socket=k,fg_compact=opening[:]))
                sites.append(((base,ready,float(k==11)),f[:],(U(.00149,.00216)*(1.245 if k==11 else .917),U(-1.2,6.01),float(side==-1))))
    # The two carriers are independent meshes, driven by one evaluated vector field.
    fresh=source.data.materials[0].copy();fresh.name=NS+'Tender bark'
    nt=fresh.node_tree
    attach(nt,nt.nodes['Principled BSDF'],0,nt.nodes['Collar of the new pair'].outputs[0])
    tube=obj(studio,NS+'Sixth-year internodes',stem,faces,[fresh])
    stamp(tube,'fg_ring',furrow);stamp(tube,'fg_rind',rind)
    blade=obj(studio,NS+'Three pairs on new wood',leaves,[],[])
    for k in specs[0]:stamp(blade,k,[r[k]for r in specs])
    grow=growth(roots)
    for ob,rows in [(tube,coord),(blade,support)]:
        for name,seq in zip(('ar_index','ar_mid','ar_open'),zip(*rows)):stamp(ob,name,seq)
        ob.modifiers.new('Bud to wood','NODES').node_group=grow
        active(ob,2832)
    blade.modifiers.new('Leaf pairs','NODES').node_group=field.modifiers[-1].node_group
    # A third set of bud initials forms in the new summer, never before the leaf.
    holder=obj(studio,NS+'New summer axils',leaves,[],[])
    for key,p in zip(('pb_site','pb_out','pb_form'),zip(*sites)):stamp(holder,key,p)
    src=palette.modifiers[0].node_group.copy();src.name=NS+'Next year in the making'
    attach(src,src.nodes['Existing wood after all its growth and wind'],'Object',tube)
    # This carrier has fresh buds only; no release scars or spring opening in this year.
    for name in ['Scars on the tips']+[tag+' · '+str(k)for tag in ['An axil','At the tip']for k in range(3)]:
        src.nodes.remove(src.nodes[name])
    for tag in ['At the tip','An axil']:
        mo=src.nodes[tag];attach(src,mo,'Selection',src.nodes['Select | '+tag].outputs[0])
    used=set()
    def trace(o):
        if o in used:return
        used.add(o)
        for i in o.inputs:
            for l in i.links:trace(l.from_node)
    trace(next(o for o in src.nodes if o.type=='GROUP_OUTPUT'))
    for n in list(src.nodes):
        if n not in used:src.nodes.remove(n)
    holder.modifiers.new('Next leaf cushions','NODES').node_group=src
    active(holder,2835)
    info=dict(shoots=ledger,live_indices=live.tolist(),pairs=nodes,rings=rings,field=blade.name,stem=tube.name,buds=holder.name,parents=roots.name)
    s['ar_leaf_count']=len(leaves);s['ar_bud_count']=len(sites)
    D.texts.new(NS+'Bud history').from_string(json.dumps(info,separators=(',',':')))
    return info
