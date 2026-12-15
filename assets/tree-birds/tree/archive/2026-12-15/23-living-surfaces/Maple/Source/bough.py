"""Short understory shoots and longer terminal extensions from the actual axillary wood."""
from first_green_utils import *
from mathutils import Matrix,Quaternion
from math import sin,cos,pi
import random
NS='Under Silver Wood | '
Z=V((0,0,1.));Y=V((0,1.,0));X=V((1.,0,0))
def limbs(pack,studio,grow,s):
    outer,world,dirs,faces_wood,position,sel,reference,old,drop=pack
    boughs=[];axis=[];rind=[];cuff=[];faces=[];tips=[];leaves=[];records=[]
    rand=random.Random(724821);U=rand.uniform
    steps=[0.,.061,.134,.2,.31,.433,.565,.66,.761,.868,.948,1.]
    for i,m in enumerate(sel):
        if m<0:continue
        pair=(i%6)//2;n=i//6;terminal=pair==2
        t=3014.+5.*m+U(-.17,.16)
        old_len=old['shoots'][n]['length_m']
        span=U(.057,.132)*(.76+1.37*old_len)*(.81 if not terminal else 1.22)
        if i in reference:span*=1.21
        duration=U(19.5,28.53)+43.*span
        thick=U(.00023,.00045)*(.85 if not terminal else 1.12)
        at=V(world[i]);up=V(dirs[i]).normalized();side=V(faces_wood[i]);side=(side-up*side.dot(up)).normalized()
        B=Matrix((side,up.cross(side),up)).transposed()
        aim=V((.36 if terminal else .55,U(-.165,.145),.97)).normalized()
        out=V((.539 if terminal else .96,U(-.277,.326),U(.38,.94))).normalized()
        out+=(B.transposed()@Z)*U(.111,.278)
        slip=U(-.15,.157);spin=U(-1.7,1.45)
        path=[(aim*(1.-.63*u)+out*.63*u)*(span*u)+Y*(slip*span*sin(4.3*u)*u*u)for u in steps]
        slots=[4,8,11] if terminal and (i in reference or rand.random()<=.46) else [5,11]
        which=len(records)
        records.append(dict(old_axil=i,support=n,lineage=old['shoots'][n]['source'],wave=m,previous_cohort_drop=float(drop[i]),
            birth=t,span=span,duration=duration,first_vertex=len(boughs), first_leaf=len(leaves), whorls=slots))
        for j,(u,p) in enumerate(zip(steps,path)):
            tangent=(path[min(j+1,11)]-path[max(j-1,0)]).normalized();xx=tangent.cross(Y).normalized();yy=tangent.cross(xx)
            width=thick*(1.-.461*u)*(1.12 if j in slots else 1.)
            if j==0:width*=.86
            elif j==11:width*=.87
            ring=len(boughs)
            for k in range(8):
                a=pi*k*.25+spin+u*.25
                skin=(cos(a)*xx+sin(a)*yy)*width*(1.+.042*cos(3*a+u))
                boughs.append(p+skin)
                axis.append((i,p[:],(t,duration,u)))
                cuff.append(.44 if j in slots else .0);rind.append((cos(a),sin(a),u*span))
                if j:
                    x1=ring+k;x2=ring+(k+1)%8
                    faces.append((x1-8,x2-8,x2,x1))
            if j==0:faces.append(tuple(reversed(range(ring,ring+8))))
            if j==11:faces.append(tuple(range(ring,ring+8)))
            if j not in slots:continue
            dirp=spin+slots.index(j)*pi*.5+U(-.1,.12)
            dout=(cos(dirp)*xx+sin(dirp)*yy).normalized()
            age=t+duration*(.031+.369*u)
            for sign0 in (-1,1):
                w=B@dout*sign0;lead=B@tangent
                hx=w+.38*lead;hx.z=0
                if hx.length<.0003:hx=Y.copy()
                h=hx.normalized()
                q=Matrix((h.cross(Z),h,Z)).transposed().to_quaternion()@Quaternion(X,U(.08,.42)+w.z*.212)@Quaternion(Y,U(-.3,.3))
                fold=q.to_euler();fold.x+=.54
                delta=((fold.to_matrix()@Y).rotation_difference((.93*lead+.274*w).normalized())@fold.to_quaternion()).to_euler('XYZ',fold)
                leaf_on=age+U(-.41,.49)
                here=V((at.x+U(-.28,.49),at.y+U(-.27,.42),U(.009,.019)))
                params=dict(first_flush=leaf_on-1800.,last_flush=1388.5,bud_break=leaf_on-3009.,abscission=U(139.,155.),
                    float_days=U(6.5,11.1),rest_facing=q.to_euler()[:],sway=U(-pi,pi),amplitude=U(.029,.12),
                    ground_facing=(U(-.16,.21),U(-.13,.15),U(-pi,pi)),landing_delta=(here-at-B@p)[:],landing_point_m=here[:],
                    retention=U(15.,28.), chord_m=U(.034,.057)*(.876+.77*span),variant=rand.randrange(19),bud_birth=leaf_on-1804.5,
                    bud_mask=0.,bud_facing=(w+.77*lead).to_track_quat('Z','Y').to_euler()[:],shoot_id=700000+which,
                    wr_touch=here[:],wr_slide=(.0,.0,.0),wr_shelter=.49,wr_age_limit=31.8,fg_socket=j,fg_compact=delta[:])
                leaves.append((p,i,p[:],(t,duration,u),params))
                tips.append(((ring,leaf_on,float(j==11)),w[:],(U(.00134,.00198)*(1.19 if j==11 else 1),U(-2.,4.81),float(sign0==-1))))
    mat=outer.data.materials[0].copy();mat.name=NS+'First year, reddish at the base'
    g=mat.node_tree;p=g.nodes['Principled BSDF'];attach(g,p,0,g.nodes['Collar of the new pair'].outputs[0])
    for line in list(p.inputs['Roughness'].links):g.links.remove(line)
    attach(g,p,'Roughness',.512)
    tube=obj(studio,NS+'Return across the exposed stem',boughs,faces,[mat])
    field=obj(studio,NS+'Paired leaves after the second winter',[q[0]for q in leaves],[],[])
    for k in leaves[0][-1]:stamp(field,k,[q[-1][k]for q in leaves])
    stamp(tube,'fg_ring',cuff);stamp(tube,'fg_rind',rind)
    modifier=grow(position);modifier.name=NS+'Wood extension after the paired scales lift'
    for o,ar in [(tube,axis),(field,[q[1:4]for q in leaves])]:
        for k,a in zip(('ar_index','ar_mid','ar_open'),zip(*ar)):stamp(o,k,a)
        o.modifiers.new('From the moving bark','NODES').node_group=modifier
        active(o,3011)
    field.modifiers.new('Leaf pairs after emergence','NODES').node_group=D.objects['After the Rain | Three pairs on new wood'].modifiers[-1].node_group
    # The future axils sit on actual newly formed rings. Do not leave blank
    # future seasonal positions at the tip in the final view.
    holder=obj(studio,NS+'Next dormant points',[q[0]for q in leaves],[],[])
    for k,items in zip(('pb_site','pb_out','pb_form'),zip(*tips)):stamp(holder,k,items)
    g=D.node_groups['After the Rain | Next year in the making']
    graph=g.copy();graph.name=NS+'Next paired axils on new wood'
    attach(graph,graph.nodes['Existing wood after all its growth and wind'],'Object',tube)
    holder.modifiers.new('Bud bases on young wood','NODES').node_group=graph;active(holder,3012)
    s['sw_new_tips']=len(records);s['sw_new_leaves']=len(leaves)
    return tube,field,holder,records
