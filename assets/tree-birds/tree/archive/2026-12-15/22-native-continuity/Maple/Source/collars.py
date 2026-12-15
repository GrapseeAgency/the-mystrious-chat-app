"""Persistent paired buds, axillary scars, trajectories from the original branch."""
from first_green_utils import *
from math import pi,sin,cos
from mathutils import Euler
import random,json
NS='After the Rain | '
def find(g,k):return g.nodes[k].outputs[0]
def cut(g,n,k):
    old=n.inputs[k].links[0];src=old.from_socket;g.links.remove(old);return src
def surface(mat,name,a,b):
    m=mat.copy();m.name=NS+name
    g=m.node_tree;p=g.nodes['Principled BSDF']
    col=p.inputs[0].links[0].from_socket
    q=blend(g,.81,col,(*b,1.),'Dry tissue',-248,-1732)
    attach(g,p,0,q)
    return m
def shield(folder):
    # The little patch left just below a bud. Its rim blends into the
    # branch, with three non-identical bundle marks across the exposed face.
    stem=D.materials['Opposite | wood folds around the leaf base']
    pale=surface(stem,'Dry cushion',None,(.243,.107,.032))
    heart=surface(stem,'Traces',None,(.066,.025,.011))
    mats=[stem,pale,heart]
    pts=[];faces=[];marks=[];slots=[];uv=[]
    def disc(front,off,h,w,grid,slot):
        n=24
        for k,(t,x) in enumerate(grid):
            r=len(pts)
            for j in range(n):
                a=j*2*pi/n;y=cos(a)*t;z=sin(a)*t
                pts.append((front+x+.018*z-.23*(off+y*w)**2+.013*sin(5.*a)*t,off+w*y*(.98-.18*z+.073*cos(5*a)),-.354+h*(z+.52*y*y)+.032*sin(4*a)*t+.294*off*off))
                marks.append((.11,.485*(1.-t),t));uv.append((y*.27,z*.3,x*.42))
                if k:
                    b=r+(j+1)%n;faces.append((r+j-n,b-n,b,r+j));slots.append(0 if k<=1 else slot)
        faces.append(tuple(range(r,r+n)));slots.append(slot)
    disc(1.097,0.,.467,.822,[(1.26,-.312),(1.04,.094),(.887,.166),(.768,.139),(.48,.133),(.223,.126)],1)
    for j in range(3):
        x=(j-1)*.346
        disc(1.097,x,.092 if j!=1 else .128,.065+(.018 if j==1 else 0.),[(1.19,.076),(.984,.136),(.792,.177),(.491,.148)],2)
    scar=obj(folder,NS+'Scar and three traces',pts,faces,mats,slots)
    stamp(scar,'pb_join',marks);stamp(scar,'pb_grain',uv);return scar

def burst(template,folder,wave,start):
    # Each of the five opposite scale pairs hinges from a different row.
    # A hair follows its own marginal vertex. Shape keys preserve every base.
    name=NS+('Terminal' if template.name.endswith('Upper pair')else 'Lateral')+' wave '+str(wave)
    bud=template.copy();bud.data=template.data.copy();bud.name=name;bud.data.name=name;folder.objects.link(bud)
    bud.shape_key_add(name='Resting',from_mix=False)
    basis=raw(bud).astype(float)
    assert len(basis)==108+10*(77+54)
    curl=.205 if 'Terminal' in name else .411
    S=np.array([0,0,1.])
    outer=[]
    for phase in (0,1):
        block=bud.shape_key_add(name='Outer pair lifts' if not phase else 'Inner scales separate',from_mix=False)
        xyz=basis.copy()
        for j in range(10):
            pair=j//2
            if not ((pair<2)==(phase==0)):continue
            k=108+131*j
            ring=basis[k:k+77].reshape(7,11,3)
            center=ring[0,5]
            t=center[2];offset=center-np.array([t*(curl+.082*t),.021*sin(t*4.32),t])
            normal=offset/np.linalg.norm(offset)
            radius=1.+.113*sin(pair*2.71+wave)
            for i,u in enumerate([0.,.122,.314,.616,.809,.944,1.]):
                for l in range(11):
                    a=(l-5)/5;cell=k+11*i+l
                    delta=(normal*(.42+.059*pair)*radius*u**1.47-S*(.107+.036*pair)*u**1.96)
                    xyz[cell]+=delta*(1.-.147*abs(a))
            for l in range(1,10):
                edge=k+66+l
                p=k+77+6*(l-1)
                xyz[p:p+6]+=xyz[edge]-basis[edge]
        if phase==1:
            z=xyz[:108,2]
            xyz[:108,:2]*=(1.-.66*np.clip(z/.97,0.,1.))[:,None]
            xyz[:108,2]-=.74*np.maximum(z,0.)
        block.data.foreach_set('co',xyz.astype('f').ravel())
        keys(block,'value',[(1,0.),(start-5+phase*2,0.),(start-1+phase*2,.156),(start+4+phase*2,.846),(start+8+phase*2,1.)])
    return bud
def split_vector(g,s,node,x,y):
    p=new(g,'ShaderNodeSeparateXYZ',node,x,y);attach(g,p,0,s);return p.outputs[:]
def root_positions(g,f):
    mesh=f
    for j,(name,key,mode)in enumerate([('seat','Each bud has one root','FLOAT_VECTOR'),('x','Leaning outward','FLOAT_VECTOR'),('z','Axis after the wind','FLOAT_VECTOR')]):
        n=new(g,'GeometryNodeStoreNamedAttribute','Retained '+name,3514,4076-384*j)
        n.data_type=mode;n.domain='POINT';attach(g,n,0,mesh);attach(g,n,'Name','ar_'+name);attach(g,n,'Value',find(g,key));mesh=n.outputs[0]
    return mesh
def schedule(owner,field,s):
    ref=read(field,'fg_time')
    rng=random.Random(97753);sel=[];st=[]
    for i,r in enumerate(ref):
        index=i//8;pair=i%8//2
        if i%8==0:leading=rng.randint(0,1)
        live=(pair==3 and i%2==leading)or rng.random()<[.047,.148,.282,.397][pair]
        if index==16:live=i%8 in (2,3,6,7)
        wave=(rng.choice([0,0,1]) if pair==3 else rng.choice([0,1,1,2,2]))if live else -1
        if index==16 and live:wave={2:0,3:2,6:1,7:0}[i%8]
        sel.append(wave)
        st.append((wave,2834.+5.*wave if live else 0.,2649.+float(field.data.attributes['abscission'].data[i].value)))
    stamp(owner,'ar_year',st);s['ar_new_shoots']=sum(i>=0 for i in sel)
    return sel
def inst(g,join,name,place,src,rot,gate,scale,y):
    lib=new(g,'GeometryNodeObjectInfo','Form | '+name,3833,y-323)
    attach(g,lib,'Object',src);attach(g,lib,'As Instance',True)
    ins=new(g,'GeometryNodeInstanceOnPoints',name,4328,y+36)
    for k,v in [('Points',place),('Selection',gate),('Instance',lib.outputs['Geometry']),('Rotation',rot),('Scale',scale)]:attach(g,ins,k,v)
    attach(g,join,0,ins.outputs[0])
def make(s,studio,masters):
    buds=D.objects['Opposite | scales at the leaf bases']
    field=D.objects['First green | four pairs to a shoot']
    sel=schedule(buds,field,s)
    graph=buds.modifiers[0].node_group
    # Make a tiny point seat carrier for the subsequent shoot lengthening.
    newwood=buds.copy();newwood.name=NS+'Bud seats after wind';studio.objects.link(newwood)
    basis=graph.copy();basis.name=NS+'Moving eyes on paired wood'
    newwood.modifiers[0].node_group=basis
    src=next(n for n in basis.nodes if n.type=='GROUP_INPUT')
    dst=next(n for n in basis.nodes if n.type=='GROUP_OUTPUT')
    shift=root_positions(basis,src.outputs[0])
    attach(basis,dst,0,shift)
    # Strip the now-unused instance emitters from this non-rendering data carrier.
    used=set()
    def trace(n):
        if n in used:return
        used.add(n)
        for i in n.inputs:
            for link in i.links:trace(link.from_node)
    trace(dst)
    for n in list(basis.nodes):
        if n not in used:basis.nodes.remove(n)
    g=graph
    attr0=attr(g,'ar_year','FLOAT_VECTOR',-1243,-2983)
    wave,open0,drop=split_vector(g,attr0,'Wave, opening, departure',-946,-2934)
    clock=g.nodes['Wood calendar'].outputs['Frame']
    post=op(g,'SUBTRACT',clock,drop,'Time since petiole departure',-98,-2608)
    age=op(g,'SUBTRACT',clock,open0,'Time since the second opening',-98,-3017)
    open_mask=op(g,'GREATER_THAN',wave,-.5,'Buds released from dormancy',219,-2941)
    bump=ramp(g,age,-12.,1.,1.,1.438,'Pressure at the seams',221,-3351)
    spent=ramp(g,age,7.,21.,1.,0.,'Dry tissue behind the new shoot',214,-3796)
    factor=op(g,'MULTIPLY',bump,spent,'Size in the new spring',581,-3605)
    keep=op(g,'GREATER_THAN',factor,.034,'Only remaining scales',1011,-3664)
    growth=find(g,'Scale elongation')
    size=op(g,'MULTIPLY',factor,growth,'Late winter increase',971,-3194)
    change=op(g,'GREATER_THAN',clock,2810.,'In the dormant interval',1474,-3210)
    opened=op(g,'MULTIPLY',change,open_mask,'The next extension cohort',1840,-3241)
    keep_old=op(g,'SUBTRACT',1.,opened,'Other points stay closed',2208,-3237)
    r=g.nodes['Z reaches the tip, X faces the blade'].outputs[0]
    join=g.nodes['Shoulders and scales']
    # Scars appear only at the abscission time of that leaf.
    pos=g.nodes['Moving seat | At the node'].outputs[0]
    scar=shield(masters)
    sig=ramp(g,post,.05,.87,0.,1.,'Expose the petiole scar',3337,-1267)
    scar_size=op(g,'MULTIPLY',sig,find(g,'Living radius'),'Leaf cushion expands with bark',3583,-1409)
    inst(g,join,'Scars on the tips',pos,scar,r,op(g,'GREATER_THAN',sig,.02,'After detachment',3659,-811),scar_size,-1180)
    for j,tag in enumerate(['An axil','At the tip']):
        proto=D.objects['Opposite | '+('Upper pair'if j else'Lateral scales')]
        old=g.nodes[tag];gating=cut(g,old,'Selection')
        attach(g,old,'Selection',op(g,'MULTIPLY',gating,keep_old,'Waiting | '+tag,2077,222-1066*j))
        now=op(g,'MULTIPLY',gating,opened,'Spring | '+tag,2756,-2619-691*j)
        here=op(g,'MULTIPLY',now,keep,'During separation | '+tag,3055,-2830-693*j)
        for k in range(3):
            a=burst(proto,masters,k,2834.+5.*k)
            y=-2410-(j*3+k)*876
            mask=new(g,'FunctionNodeCompare',tag+' | time '+str(k),3228,y)
            mask.data_type='FLOAT';mask.operation='EQUAL'
            attach(g,mask,'A',wave);attach(g,mask,'B',float(k));attach(g,mask,'Epsilon',.01)
            select=op(g,'MULTIPLY',here,mask.outputs[0],tag+' | wave '+str(k),3716,y)
            inst(g,join,tag+' · '+str(k),old.inputs['Points'].links[0].from_socket,a,r,select,size,y)
    return sel,newwood
