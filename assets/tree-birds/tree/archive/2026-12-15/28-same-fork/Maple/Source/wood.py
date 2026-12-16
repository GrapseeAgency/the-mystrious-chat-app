"""Make a thin, asymmetric living shoulder on the two existing fork sites."""
import math
from mathutils import Matrix
from first_green_utils import *
from seats import NS,mod

def vcheck(k,geo,source,direction,length,label):
    n=k.node('GeometryNodeRaycast',label);n.data_type='FLOAT';n.mapping='INTERPOLATED'
    for key,v in (('Target Geometry',geo),('Source Position',source),('Ray Direction',direction),('Ray Length',length)):k.put(n,key,v)
    return n.outputs

def narrow(folder,parent,child,station,birth=None):
    # A template only: every visible point is fitted to the live signed wood.
    v=[];faces=[];s=[];j=[]
    for row in range(10):
        for k in range(16):
            a=k*math.tau/16
            v.append((.001*math.cos(a),.001*math.sin(a),.005*row/9))
            s.append(row/9.);j.append(float(k))
            if row:
                b=row*16
                faces.append((b-16+k,b-16+(k+1)%16,b+(k+1)%16,b+k))
    mat=child.data.materials[0]
    ob=obj(folder,NS+'Original wood shoulder '+child.name.split()[-1][:7],v,faces,[mat])
    ob.parent=child;ob.matrix_parent_inverse=Matrix.Identity(4)
    stamp(ob,'same_fork_shoulder_phase',s);stamp(ob,'same_fork_ring_vertex',j)
    k,g,out=mod(ob,'Living waist on '+child.name.split()[-1][:7])
    A=k.info(parent,'RELATIVE','The parent surface, as it is now')['Geometry']
    B=k.info(child,'RELATIVE','The exact child wood, as it is now')['Geometry']
    Pa=k.ring(A,station,'Permanent parent seat')
    pa=k.ring(A,station-1,'Original parent section below')
    pb=k.ring(A,station+1,'Original parent section above')
    up=k.unit(k.sub(pb,pa,'Across this living internode'),'Parent direction')
    pR=k.dist(Pa,k.spot(A,station*16,'Parent live cortex radius'),'Current parent width')
    c0=k.ring(B,0,'Child first cross-section')
    c1=k.ring(B,1,'Child second cross-section')
    ds=k.sub(c1,c0,'Original new branch direction')
    Dr=k.unit(k.sub(ds,k.mul(up,k.dot(ds,up,'Component alongside the parent'),'Follow original fork curvature'),'Where the side shoot leaves'),'Radial direction out')
    Cr=k.dist(c0,k.spot(B,0,'Original child cortex'),'Current first branch radius')
    l=k.m('ADD',.004,k.m('MULTIPLY',pR,4.,'Four parent radii'),'Ray depth in both directions')
    inm=k.mul(Dr,-1.,'Cast back into the parent')
    front=k.mul(Dr,l,'Outside the parent wood')
    x=vcheck(k,A,k.add(Pa,front,'Outer limit'),inm,k.m('MULTIPLY',l,2.,'Both directions'),'Parent bark at the real junction')
    px=x['Hit Position']
    # Use the true child ring (including its bark thickness and tangent), not a synthetic cylinder.
    dist0=k.dot(k.sub(px,c0,'Current exit from the parent'),Dr,'How much shaft remains sheltered')
    u=k.m('DIVIDE',k.m('ADD',dist0,k.m('MULTIPLY',Cr,1.63,'Collar length follows the branch diameter'),'Past the parent into the living branch'),
          k.m('MAXIMUM',.00020,k.dot(ds,Dr,'Outward growth per source ring'),'Avoid division at zero growth'),'Live ring interval')
    u=k.m('MINIMUM',10.72,k.m('MAXIMUM',.44,u,'Do not fold onto the same section'),'Do not pass the end of this branch')
    ui=k.m('FLOOR',u,None,'First of the original ring pair')
    weight=k.m('SUBTRACT',u,ui,'Position between the native rings')
    ang=k.att('same_fork_ring_vertex','FLOAT')
    i=k.m('MULTIPLY',ui,16.,'Ring base address')
    def samp(base,index,label):return k.spot(B,k.m('ADD',base,index,label+' vertex address'),label)
    j0=k.m('ADD',i,16.,'Next native cross-section')
    def across(i0,label):return k.mix(samp(i,i0,label+' first section'),samp(j0,i0,label+' next section'),weight,label)
    w=[across(t,'Original branch centre quadrant '+str(t))for t in (0,4,8,12)]
    C=k.mul(k.add(k.add(w[0],w[1],'First two quadrants'),k.add(w[2],w[3],'Second two quadrants'),'Their total'),.25,'Actual child centre at the visible join')
    V=across(ang,'The actual individual bark point')
    rv=k.sub(V,C,'The child cortex outward')
    End=k.sub(V,k.mul(rv,.035,'Tuck imperceptibly beneath the actual child skin'),'Flush with the child bark')
    rd=k.unit(rv,'Across the shoulder')
    spread=k.m('ADD',1.04,k.m('MULTIPLY',-.18,k.dot(rd,up,'Lower parts broaden a little'),'Only the underside forms the bigger shoulder'),'Subtle unequal spread')
    offset=k.mul(k.sub(rv,k.mul(Dr,k.dot(rv,Dr,'Across the parent surface'),'Do not change the ray start height'),'Project into parent flank'),spread,'Local parent skin footprint')
    sh=vcheck(k,A,k.add(k.add(Pa,front,'At the outer bark'),offset,'Place each native contact'),inm,k.m('MULTIPLY',l,2.,'Reach skin in both directions'),'Exact parent skin around the fork')
    N=sh['Hit Normal'];H=sh['Hit Position']
    p0=k.sub(H,k.mul(N,k.m('MULTIPLY',Cr,.013,'Root only just beneath bark'),'No floating rim'),'In the true parent skin')
    d0=k.sub(End,p0,'Across the two actual surfaces')
    L=k.dist(End,p0,'Live length of the junction')
    shift=k.unit(k.sub(d0,k.mul(N,k.dot(d0,N,'Normal component at the parent rim'),'Projection from the parent'),'Keep the first part tangent to parent skin'),'Basal saddle')
    p1=k.add(p0,k.mul(shift,k.m('MULTIPLY',L,.28,'Shape of the parent-side shoulder'),'Along the living parent flank'),'Down to the fork')
    p2=k.sub(End,k.mul(k.unit(ds,'Original child axis'),k.m('MULTIPLY',L,.36,'Blend into the old child surface'),'Follow child direction'),'Back along the original child')
    t=k.att('same_fork_shoulder_phase','FLOAT')
    a=k.mix(p0,p1,t,'Basal tangent');b=k.mix(p1,p2,t,'Natural centre');c=k.mix(p2,End,t,'Child tangent')
    A0=k.mix(k.mix(a,b,t,'Parent half'),k.mix(b,c,t,'Child half'),t,'The live saddle between bark surfaces')
    w0=k.m('SINE',k.m('MULTIPLY',t,math.pi,'Only the middle gently swells'),None,'Local thickening')
    amount=k.m('MULTIPLY',k.m('MULTIPLY',w0,w0,'Softly blend at both edges'),k.m('MULTIPLY',Cr,.18,'Narrow living bark, not a cuff'),'Final small relief')
    final=k.add(A0,k.mul(rd,amount,'Small surface relief below the departure'),'The actual fork shoulder')
    fitted=k.set(g,final)
    # Keep an auditable report on the geometry. If an old twig is entirely inside
    # the mature stem, do not draw an external connector or invent an extension.
    fitted=k.st(fitted,'same_fork_parent_hit',sh['Is Hit'],'BOOLEAN')
    active=k.m('GREATER_THAN',k.dot(k.sub(C,px,'How much of the original twig is outside'),Dr,'Read old stem coverage'),
               k.m('MULTIPLY',Cr,.16,'Minimum exposed portion'),'The original twig is actually exposed')
    active=k.m('MULTIPLY',active,x['Is Hit'],'There is a real parent surface')
    fitted=k.st(fitted,'same_fork_exposed',active,'FLOAT')
    k.put(out,0,fitted)
    # Small lateral in the later tree is engulfed; fully stow invisible shapes
    # without deleting the old slender axis or changing its render visibility.
    # Collapse the entire optional mesh if covered, rather than leave stray faces.
    switch=k.node('GeometryNodeSwitch','No collar when the original twig is covered');switch.input_type='VECTOR'
    k.put(switch,'Switch',active);k.put(switch,'True',k.p);k.put(switch,'False',(0.,0.,0.))
    k.put(out,0,k.set(fitted,switch.outputs[0]))
    out.location=(3600,1550)
    if birth is not None:
        from growth import vis
        vis(ob,birth)
    return dict(name=ob.name,parent=parent.name,child=child.name,station=station,birth=birth,vertices=len(v),facets=len(faces))
