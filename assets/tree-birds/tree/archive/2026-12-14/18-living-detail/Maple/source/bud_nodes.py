"""Opposite Buds | read the live deformed shoot; never duplicate its animation."""
from first_green_utils import *
from side_veins import splitvec,sample_node,vector_length
from mathutils import Euler
import json,random,math
def replacement():
    # On the final flush only, replace the simulated future two valve shells
    # with the new paired scales. The old bud break and all prior years stay.
    g=D.node_groups['First green | from the scale to the lamina']
    total=g.nodes['Two successive sets']
    original=total.inputs[1].links[0].from_socket
    younger=attr(g,'shoot_id','INT',-2918,4372)
    retain=op(g,'LESS_THAN',younger,499999.5,'Older leaf sites retain their next buds',-2467,4155)
    revised=op(g,'MULTIPLY',original,retain,'New paired buds only on the last shoots',-2137,4263)
    attach(g,total,1,revised)
def mean(g,rim,y,label):
    layer=rim
    for i in range(3):
        layer=[vec(g,'ADD',layer[k],layer[k+1],label+' | add %d.%d'%(i,k//2),-4941+i*285,y-354*k)for k in range(0,len(layer),2)]
    return vec(g,'SCALE',layer[0],.125,label+' | eight points at this date',-4065,y)
def tree(stem,forms):
    g,a,b=group('Opposite | borne at the last leaf pairs',[('Parent points','Geometry')],[('Next summer','Geometry')],-6976,4486)
    g.is_modifier=True
    loc=attr(g,'pb_site','FLOAT_VECTOR',-7318,3440)
    j,opening,end=splitvec(g,loc,'Ring ID, opening and type',-6979,3470)
    along=attr(g,'pb_out','FLOAT_VECTOR',-3223,2232)
    x0=attr(g,'pb_form','FLOAT_VECTOR',-2626,-467)
    gauge,lag,right=splitvec(g,x0,'Age, variation and node side',-2250,-536)
    lib=new(g,'GeometryNodeObjectInfo','Existing wood after all its growth and wind',-7006,3071)
    lib.transform_space='RELATIVE'
    attach(g,lib,'Object',stem);attach(g,lib,'As Instance',False)
    position=new(g,'GeometryNodeInputPosition','Surface of the branch',-6838,2168).outputs[0]
    rings=[]
    for m,label in enumerate(['This node','Ring below']):
        y=3101-3162*m
        rim=[]
        for k in range(8):
            ix=op(g,'ADD',j,k-8*m,label+' | index %d'%k,-5732,y-373*k)
            rim.append(sample_node(g,lib.outputs['Geometry'],position,ix,label+' | point %d'%k,-5365,y-373*k))
        rings.append((mean(g,rim,y,label),rim))
    seat,R=rings[0];below=rings[1][0]
    tangent=vec(g,'SUBTRACT',seat,below,'Toward the end of this shoot',-3598,3224)
    axis=vec(g,'NORMALIZE',tangent,None,'Axis after the wind',-3171,3194)
    across=vec(g,'CROSS_PRODUCT',axis,along,'Across the leaf base',-2771,2666)
    out=vec(g,'NORMALIZE',vec(g,'CROSS_PRODUCT',across,axis,'Facing the petiole',-2481,2527),None,'Leaning outward',-2112,2351)
    rot=new(g,'FunctionNodeAxesToRotation','Z reaches the tip, X faces the blade',-1441,2687)
    rot.primary_axis='Z';rot.secondary_axis='X'
    attach(g,rot,'Primary Axis',axis);attach(g,rot,'Secondary Axis',out)
    diam=vector_length(g,vec(g,'SUBTRACT',R[0],R[4],'Across the cambium',-3420,1415),'Wood diameter',-3028,1565)
    radius=op(g,'MULTIPLY',diam,.5,'Living radius',-2636,1709)
    present=op(g,'GREATER_THAN',radius,.000064,'The shoot has substance',-2219,1441)
    clock=new(g,'GeometryNodeInputSceneTime','Wood calendar',-4078,-1701).outputs['Frame']
    days=op(g,'SUBTRACT',clock,opening,'From the opening of the leaf',-3665,-1803)
    grown=ramp(g,days,-5.,10.,.0,1.,'Swelling at the pair',-3069,-1841)
    firm=op(g,'GREATER_THAN',grown,.037,'After the base appears',-2433,-1741)
    used=op(g,'MULTIPLY',present,firm,'Strong enough to support a node',-1818,805)
    swell=op(g,'MULTIPLY',radius,grown,'The node catches the bark',-1230,996)
    beared=op(g,'MULTIPLY',right,used,'One shoulder spanning both sides',-847,1338)
    # Avoid flickering intersections in the first few days: the node starts
    # inside the branch and grows a ridge naturally as the leaf unfolds.
    age=op(g,'SUBTRACT',days,lag,'Each axil sets at its own time',-1597,-1031)
    later=ramp(g,age,14.,77.,0.,1.,'A protected point by late summer',-1266,-917)
    growth=op(g,'MULTIPLY',later,gauge,'Scale elongation',-872,-755)
    ripe=op(g,'GREATER_THAN',growth,.000034,'A young bud',-495,-611)
    chosen=op(g,'MULTIPLY',used,ripe,'Buds do not precede the leaf',-114,-673)
    # Lateral meristem just forward of a petiole. The terminal slot has
    # two sites at the opposing faces, never a solitary centre spike.
    root=op(g,'MULTIPLY',radius,.779,'Inside the bark',-1065,87)
    height=op(g,'MULTIPLY',radius,.491,'Above the opposed pair',-1030,-243)
    lateral=vec(g,'SCALE',out,root,'Along the local radius',-602,131)
    forward=vec(g,'SCALE',axis,height,'A step ahead of the blade',-583,-187)
    shift=vec(g,'ADD',lateral,forward,'Protected by the petiole',-115,72)
    place=vec(g,'ADD',seat,shift,'Each bud has one root',254,162)
    other=op(g,'SUBTRACT',1.,end,'On all but the last pair',532,2115)
    join=new(g,'GeometryNodeJoinGeometry','Shoulders and scales',3621,1331)
    for kind,(template,name)in enumerate(zip(forms,['At the node','The last cuff','An axil','At the tip'])):
        y=2900-kind*1129;bud=kind>=2
        gate=op(g,'MULTIPLY',chosen if bud else beared,end if kind%2 else other,'Select | '+name,1277,y+88)
        move=new(g,'GeometryNodeSetPosition','Moving seat | '+name,1671,y+168)
        attach(g,move,'Geometry',a.outputs[0]);attach(g,move,'Position',place if bud else seat)
        library=new(g,'GeometryNodeObjectInfo','Reference | '+name,1959,y-367)
        attach(g,library,'Object',template);attach(g,library,'As Instance',True)
        inst=new(g,'GeometryNodeInstanceOnPoints',name,2509,y)
        for key,v in [('Points',move.outputs[0]),('Selection',gate),('Instance',library.outputs['Geometry']),('Rotation',rot.outputs[0]),('Scale',growth if bud else swell)]:attach(g,inst,key,v)
        attach(g,join,0,inst.outputs[0])
    attach(g,b,0,join.outputs[0]);return g
def make(s,folder,forms):
    ledger=json.loads(D.texts['First green | new wood ledger'].as_string())
    stem=D.objects[ledger['stem']];source=D.objects[ledger['station']]
    ring=read(source,'fg_socket');timing=read(source,'first_flush')+1800.
    birth=read(source,'fg_time');cell=read(source,'shoot_id')-500000
    facing=read(source,'bud_facing')
    coords=[v.co.copy()for v in source.data.vertices]
    rng=random.Random(22871)
    stamp0=[];fr=[];spread=[]
    for i,p in enumerate(coords):
        j=cell[i];k=ring[i];hub=int(j*120+k*8)
        assert k==ledger['sockets'][(i//2)%4] and j==i//8
        end=bool(k==14)
        stamp0.append((hub,float(timing[i]),float(end)))
        fr.append(Euler(facing[i]).to_matrix()@V((0.,0.,1.)))
        span=ledger['points'][j]['span']
        vigour=.859+.483*span
        size=vigour*(.00276 if end else .00207)*rng.uniform(.897,1.099)
        spread.append((size,rng.uniform(-1.2,7.5),float(i%2==0)))
    carrier=obj(folder,'Opposite | scales at the leaf bases',coords,[],[])
    for name,arr in [('pb_site',stamp0),('pb_out',fr),('pb_form',spread)]:stamp(carrier,name,arr)
    carrier.modifiers.new('Resting buds and swollen leaf cushions','NODES').node_group=tree(stem,forms)
    active(carrier,2653)
    replacement()
    s['pb_templates']=len(forms);s['pb_buds']=len(coords)
    return carrier

