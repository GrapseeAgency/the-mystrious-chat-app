"""Individual buds driving the phase, width, local angle and tint of a leaf."""
from first_green_utils import *
from mathutils import Euler
import math
Y=V((0.,1.,0.));Z=V((0.,0.,1.))
def compact(n):
    out=[];rot=read(n,'rest_facing');bud=read(n,'bud_facing')
    for i,row in enumerate(rot):
        v=Euler(tuple(float(k)for k in row));v.x+=.67
        axis=Euler(tuple(float(k)for k in bud[i])).to_matrix()@Z
        q=(v.to_matrix()@Y).rotation_difference(axis)@v.to_quaternion()
        out.append(q.to_euler('XYZ',v)[:])
    stamp(n,'fg_compact',out);n.data.update()
def eclosion(shells):
    g,a,b=group('First green | from the scale to the lamina',
        [('Old wood','Geometry'),('Old leaf field','Geometry'),('Terminal sites','Float'),('Local frame','Float'),('Since break','Float'),('Live chord','Float'),('In the air','Vector')],
        [('Leaves','Geometry'),('Valves','Geometry'),('Scale','Vector'),('Open','Vector'),('Inner size','Float'),('Inner sites','Float')],-4200,3150)
    shaft,leaves,masked,frame,days,chord,rotation=a.outputs[:7]
    time=op(g,'ADD',days,40.,'Preceding winter',-3910,3167)
    year=op(g,'FLOORED_MODULO',time,180.,'An annual clock at this bud',-3670,3166)
    d=op(g,'SUBTRACT',year,40.,'From the pause to the opening',-3420,3170)
    fresh=attr(g,'first_flush','FLOAT',-4034,742)
    since=op(g,'SUBTRACT',frame,fresh,'Age of a new site',-3718,816)
    age=op(g,'MINIMUM',days,since,'Later of branch and bud',-3455,788)
    old=attr(g,'last_flush','FLOAT',-3911,2722)
    active=op(g,'LESS_THAN',frame,old,'No buds after a shoot retires',-3578,2798)
    allowed=op(g,'MULTIPLY',masked,active,'Only on the original bud seats',-3339,2797)
    born=op(g,'SUBTRACT',frame,attr(g,'bud_birth','FLOAT',-4010,2372),'Site on the young branch',-3650,2456)
    appear=ramp(g,born,0.,5.2,0.,1.,'Ripening over the node',-3346,2392)
    length=attr(g,'chord_m','FLOAT',-3117,2011)
    vigour=ramp(g,length,.014,.074,.763,1.195,'The blade contained inside',-2862,1952)
    swell=ramp(g,d,-7.75,3.1,.80,1.298,'Late winter swelling',-2997,3525)
    drop=ramp(g,d,6.8,16.,1.,0.,'Withering of the scales',-2995,3187)
    form=ramp(g,d,44.,119.,0.,.80,'The scales of the following winter',-2730,2872)
    size0=op(g,'MULTIPLY',swell,drop,'Current scales',-2609,3323)
    size1=op(g,'ADD',size0,form,'Two successive sets',-2282,3150)
    size2=op(g,'MULTIPLY',appear,size1,'At active shoots',-2016,3099)
    size=op(g,'MULTIPLY',size2,vigour,'Scale of the closed bud',-1782,2979)
    present=op(g,'GREATER_THAN',size,.007,'No invisible layers',-1420,2807)
    chosen=op(g,'MULTIPLY',allowed,present,'Bud sites in use',-1196,2726)
    inside=ramp(g,d,1.,7.6,.335,.0,'The last green point',-1827,3823)
    hidden=op(g,'ADD',inside,ramp(g,d,42.,105.,0.,.335,'In summer',-1807,3523),'An inner bud',-1427,3650)
    heart=op(g,'MULTIPLY',size,hidden,'Behind both valves',-970,3610)
    h=op(g,'GREATER_THAN',heart,.003,'Inner bud present',-706,3597)
    p=op(g,'MULTIPLY',chosen,h,'Visible inner buds only',-405,3546)
    attach(g,b,'Inner size',heart);attach(g,b,'Inner sites',p)
    fold=ramp(g,d,-.57,10.,0.,1.,'Unwrap',-2274,4179)
    fan=ramp(g,d,40.,51.,1.,0.,'Closed when the new bud is formed',-1947,4190)
    openness=op(g,'MULTIPLY',fold,fan,'Scale hinges',-1666,4177)
    up=attr(g,'fg_compact','FLOAT_VECTOR',-914,2308)
    k=attr(g,'variant','INT',-1233,2197)
    num=op(g,'MODULO',k,3.,'Three variations on a shell',-932,2036)
    j=new(g,'GeometryNodeJoinGeometry','Each half stays separate',1888,2882)
    for i,(col,z) in enumerate(zip(shells,(1,-1))):
        lift=op(g,'MULTIPLY',openness,1.19*z,'Valve %d | lifting'%i,-301,3996-i*1034)
        offset=combo(g,(lift,0.,0.),'Valve %d | around the foot'%i,-28,3962-i*1034)
        axis=vec(g,'ADD',up,offset,'Valve %d | same axis as the blade'%i,371,3988-i*1034)
        lib=new(g,'GeometryNodeCollectionInfo','Valve %d | three individual forms'%i,362,3607-i*1034)
        for name,val in [('Collection',col),('Separate Children',True),('Reset Children',True)]:attach(g,lib,name,val)
        inst=new(g,'GeometryNodeInstanceOnPoints','Valve %d | from the bud seat'%i,1023,3730-i*1034)
        for name,val in [('Points',shaft),('Selection',chosen),('Instance',lib.outputs[0]),('Pick Instance',True),('Instance Index',num),('Rotation',axis),('Scale',size)]:attach(g,inst,name,val)
        attach(g,j,0,inst.outputs[0])
    attach(g,b,'Valves',j.outputs[0])
    across=ramp(g,age,3.1,17.8,.204,1.,'After the central fold opens',-2772,1077)
    lean=ramp(g,age,3.2,13.7,.536,1.,'Release across the midrib',-2396,748)
    x=op(g,'MULTIPLY',chord,across,'Width at the petiole',-1856,1038)
    z=op(g,'MULTIPLY',chord,lean,'Volume between folds',-1805,737)
    size3=combo(g,[x,chord,z],'Length before width',-1221,865)
    attach(g,b,'Scale',size3)
    start=ramp(g,age,3.,14.1,1.,0.,'Stay within the scales',-2522,92)
    relax=ramp(g,age,6.,14.,0.,.286,'A soft petiole',-2454,-418)
    lift=ramp(g,age,14.,28.,1.,0.,'Green and firm',-2001,-676)
    dip=op(g,'MULTIPLY',relax,lift,'Weight of the opening palm',-1564,-385)
    fall=combo(g,[dip,0.,0.],'Flex only at the petiole',-1192,-438)
    down=vec(g,'SUBTRACT',rotation,fall,'Below the resting angle',-795,-533)
    shift=vec(g,'SUBTRACT',up,down,'Local difference',-605,72)
    short=vec(g,'SCALE',shift,start,'Unwinding outward',-321,130)
    newpose=vec(g,'ADD',down,short,'Shared origin, lifting blade',-60,194)
    attach(g,b,'Open',newpose)
    tone=op(g,'ADD',age,120.,'Offset to distinguish inherited organs',-1090,-865)
    stamp=new(g,'GeometryNodeStoreNamedAttribute','Pigment from the date of this bud',1311,1145)
    stamp.data_type='FLOAT';stamp.domain='POINT'
    for key,value in [(0,leaves),('Name','fg_after_break'),('Value',tone)]:attach(g,stamp,key,value)
    attach(g,b,'Leaves',stamp.outputs[0]);return g
def connect(groups,g):
    for graph in groups:
        n=graph.nodes
        leaf=n['Current cohort · never realize'];old=n['Persistent axillary buds']
        shell=new(graph,'GeometryNodeGroup','First green | a fan at its own bud',687,4920);shell.node_tree=g
        batch=[n['Group Input'].outputs[0],leaf.inputs['Points'].links[0].from_socket,old.inputs['Selection'].links[0].from_socket,
               n['Local frame · retain the clearing calendar'].outputs[0],n['Math.003'].outputs[0],n['Live chord'].outputs[0],n['Sum · settle at original angle'].outputs[0]]
        for i,q in enumerate(batch):attach(graph,shell,i,q)
        for i,q,key in [(leaf,'Points','Leaves'),(leaf,'Scale','Scale'),(leaf,'Rotation','Open'),(old,'Scale','Inner size'),(old,'Selection','Inner sites')]:
            attach(graph,i,q,shell.outputs[key])
        before=len(n['Join Geometry'].inputs[0].links)
        attach(graph,n['Join Geometry'],0,shell.outputs['Valves'])
        assert len(n['Join Geometry'].inputs[0].links)==before+1
