"""One continuous world-space field for the early stems, leaf seats and blades."""
import math
from first_green_utils import *
NS='Still Under the Sky | '
def air(scene):
    g,i,f=group(NS+'One breeze crosses the first shoot',[('Exact inherited tissue','Geometry')],[('Tissue in the same air','Geometry')],-1280,560)
    g.is_modifier=True
    obj0=new(g,'GeometryNodeSelfObject','This actual plant organ',-1890,230)
    origin=new(g,'GeometryNodeObjectInfo','Read the organ transform only',-1670,230);origin.transform_space='ORIGINAL';attach(g,origin,'Object',obj0.outputs['Self Object'])
    m=origin.outputs
    p=new(g,'GeometryNodeInputPosition','The real surface in local metres',-1690,-15).outputs[0]
    s=vec(g,'MULTIPLY',p,m['Scale'],'Apply the existing organ scale',-1500,-35)
    q=new(g,'FunctionNodeRotateVector','Place the mesh in the common clearing',-1310,-30)
    attach(g,q,'Vector',s);attach(g,q,'Rotation',m['Rotation'])
    P=vec(g,'ADD',q.outputs['Vector'],m['Location'],'Same world coordinate for every attachment',-1115,-30)
    q=new(g,'ShaderNodeSeparateXYZ','Seedbed coordinate',-915,-12);attach(g,q,0,P);x,y,z=q.outputs
    t=new(g,'GeometryNodeInputSceneTime','The native origin frame',-1680,-400).outputs['Frame']
    def M(a,b,n,x,y):return op(g,'MULTIPLY',a,b,n,x,y)
    def A(a,b,n,x,y):return op(g,'ADD',a,b,n,x,y)
    def W(a,b,n,x,y):return op(g,'SUBTRACT',a,b,n,x,y)
    u=ramp(g,t,37.,64.,0.,1.,'Wind enters only after a shoot rises',-1490,-465)
    v=ramp(g,t,134.,158.,1.,0.,'Wind eases before the exact match',-1490,-620)
    amt=M(u,v,'One time envelope',-1270,-480)
    h=op(g,'MAXIMUM',W(z,.004,'A still collar under the first stem',-730,-100),0.,'Nothing pushes the buried part',-549,-100)
    w=M(.068,op(g,'POWER',h,1.41,'Increasing leverage higher up',-360,-100),'Centimetres at the longest reach',-180,-100)
    w=M(amt,w,'Common strength',5,-115)
    phase=A(M(.194,t,'Wind travels',-1270,-665),A(M(4.1,x,'Across the branch',-725,-280),
                     M(1.18,y,'Belated on the far side',-725,-386),'Across the clearing',-535,-330),'Continuous phase',-346,-380)
    a=op(g,'SINE',phase,None,'Main push',-159,-404)
    b=op(g,'SINE',A(M(1.93,phase,'A smaller pulse',-159,-520),1.2,'Delayed pulse',22,-520),None,'The shorter pulse',201,-520)
    dx=M(w,A(a,M(.24,b,'Second pulse is small',400,-520),'Never a random jump',580,-462),'Along the meadow',756,-420)
    y0=op(g,'COSINE',A(phase,.38,'Soft lean at an angle',19,-650),None,'An angled return',200,-650)
    dy=M(w,M(.48,y0,'A narrower motion across',400,-650),'Across the meadow',756,-620)
    dz=M(w,M(-.16,M(a,a,'Bending shortens the tip',30,-842),'Never lift the roots',400,-847),'Along vertical',756,-824)
    d=combo(g,(dx,dy,dz),'One wind in world metres',943,-510)
    inv=new(g,'FunctionNodeInvertRotation','Return to each organ’s local axes',965,-711);attach(g,inv,'Rotation',m['Rotation'])
    loc=new(g,'FunctionNodeRotateVector','Local direction but same world push',1143,-469);attach(g,loc,'Vector',d);attach(g,loc,'Rotation',inv.outputs['Rotation'])
    local=vec(g,'DIVIDE',loc.outputs['Vector'],m['Scale'],'Remove local scale again',1330,-454)
    setp=new(g,'GeometryNodeSetPosition','Move the attached tissue together',1522,355)
    attach(g,setp,'Geometry',i.outputs[0]);attach(g,setp,'Offset',local);attach(g,f,0,setp.outputs[0]);f.location=(1712,355)
    acts=[]
    for o in scene.objects:
        if o.type!='MESH' or not o.name.startswith('Where the Wing Fell | '):continue
        if not any(k in o.name for k in ('Inherited shaft','True leaf','Seed leaf','Triangular first leaf')):continue
        m0=o.modifiers.new(NS+'Early air, in common world space','NODES');m0.node_group=g;acts.append(o.name)
    assert len(acts)==23
    return dict(node_group=g.name,actors=sorted(acts),start=37,fade=134,zero=158)
def displacement(t,P):
    # Numerical reference for the world-space node graph.
    P=np.asarray(P);x,y,z=P.T
    clamp=lambda q:max(0.,min(1.,q))
    ease=lambda q:clamp(q)**2*(3.-2.*clamp(q))
    w=.068*np.maximum(z-.004,0.)**1.41*ease((t-37.)/27.)*(1.-ease((t-134.)/24.))
    p=.194*t+4.1*x+1.18*y;a=np.sin(p)
    return np.array([w*(a+.24*np.sin(1.93*p+1.2)),w*.48*np.cos(p+.38),w*-.16*a*a]).T
