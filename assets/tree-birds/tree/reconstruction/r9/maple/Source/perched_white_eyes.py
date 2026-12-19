"""Two restrained editable Japanese white-eye studies on the same older Maple.

Provisional source checkpoint; it expects the R9 crown field from the adjacent
`air_between_the_boughs.py` author step already installed on genuine Maple wood.
Native perch and visual acceptance are not yet complete.

Blender 4.3.x. The bird geometry, plumage, beak, eyelids and grasping feet
are authored here: no image planes, external texture or baking. The two
site studies use summer and autumn intervals and do not assert year-round
presence or simulate all bird behavior.

Species visual reference (scale, color, white eye-ring):
https://www.mlit.go.jp/tagengo-db/common/001654323.pdf#page=1
"""
from collections import Counter
from math import cos, pi, radians, sin
import json
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector

BNS="Maple R9 | Warbling White-eye"
REF="https://www.mlit.go.jp/tagengo-db/common/001654323.pdf#page=1"
PERCHES=(
    dict(name="Summer, olive in the light",frame=2897,begin=2874,end=2922,side=-1,seed=107),
    dict(name="Autumn, the copper bough",frame=2972,begin=2950,end=2997,side=1,seed=163),
)

def need(test,message):
    if not test:raise RuntimeError(message)

def material(name,color,rough,feathers=False):
    m=bpy.data.materials.new(BNS+" · "+name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    g=m.node_tree;p=g.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Roughness"].default_value=rough
    if feathers:
        n=g.nodes.new("ShaderNodeTexNoise");n.inputs["Scale"].default_value=46.
        n.inputs["Detail"].default_value=2.2
        bump=g.nodes.new("ShaderNodeBump");bump.inputs["Strength"].default_value=.18
        bump.inputs["Distance"].default_value=.00019
        g.links.new(n.outputs["Fac"],bump.inputs["Height"]);g.links.new(bump.outputs[0],p.inputs["Normal"])
    return m

def palette():
    return {
        "back":material("back · olive feather",(.247,.323,.069),.82,True),
        "mantle":material("mantle · warm olive",(.331,.373,.096),.83,True),
        "belly":material("belly · soft grey cream",(.506,.488,.398),.87,True),
        "side":material("flank · pale warm grey",(.396,.405,.312),.85,True),
        "throat":material("throat · muted citron",(.57,.53,.114),.87,True),
        "flight":material("flight feathers · deep moss",(.119,.165,.052),.83,True),
        "edge":material("secondary edges · olive-grey",(.264,.281,.089),.83,True),
        "eye":material("eye · dark brown glass",(.028,.019,.011),.23),
        "iris":material("iris · warm umber",(.135,.076,.034),.38),
        "ring":material("orbital feathers · ivory",(.76,.733,.601),.88,True),
        "lores":material("lores · undershadow",(.11,.108,.033),.91,True),
        "bill":material("bill · slate",(.092,.104,.085),.66),
        "underbill":material("lower bill · grey horn",(.168,.154,.10),.69),
        "toe":material("toes · slate grey",(.204,.186,.148),.76),
        "claw":material("horn claw · charcoal",(.076,.075,.057),.61),
    }

def empty(c,n,root=None,loc=(0.,0.,0.)):
    q=bpy.data.objects.new(BNS+" · "+n,None);c.objects.link(q)
    q.parent=root;q.location=loc;q.empty_display_size=.008
    return q

def obj(c,n,verts,faces,root,mats,regions=None):
    # Mesh.validate does not detect a closed but inward-facing shell. Audit
    # manifold winding, then orient every independent native feather/mesh
    # consistently so normal-dependent plumage and shadows read correctly.
    winding=Counter()
    for f in faces:
        for a,b in zip(f,f[1:]+f[:1]):
            winding[(a,b)]+=1
    need(all(n==1 and winding.get((b,a))==1 for (a,b),n in winding.items()),
         "authored bird surface has an open seam or inconsistent polygon winding")
    p=np.asarray(verts,dtype=np.float64)
    signed=sum(float(np.dot(p[f[0]],np.cross(p[f[j]],p[f[j+1]])))
               for f in faces for j in range(1,len(f)-1))/6.
    need(abs(signed)>1.e-16, "authored bird surface has no physical volume")
    if signed<0:faces=[tuple(reversed(f)) for f in faces]
    mesh=bpy.data.meshes.new(BNS+" · "+n)
    mesh.from_pydata(verts,[],faces)
    for m in mats:mesh.materials.append(m)
    mesh.update()
    need(not mesh.validate(verbose=False),"nonmanifold or invalid authored bird component")
    if regions is None:regions=[0]*len(mesh.polygons)
    need(len(regions)==len(mesh.polygons),"authored feather region count differs")
    for i,p in enumerate(mesh.polygons):
        p.use_smooth=True;p.material_index=regions[i]
    b=bpy.data.objects.new(BNS+" · "+n,mesh)
    c.objects.link(b);b.parent=root
    return b

def shell(c,n,root,rings,mats,colors,sections=24):
    # Loft successive transverse sections along the anatomical front (+Y).
    v=[];f=[];r=[]
    for y,z,rx,rz in rings:
        v.extend((rx*cos(2*pi*j/sections),y,z+rz*sin(2*pi*j/sections)) for j in range(sections))
    for i in range(1,len(rings)):
        for j in range(sections):
            k=(j+1)%sections
            f.append(((i-1)*sections+j,(i-1)*sections+k,i*sections+k,i*sections+j))
            r.append(colors(i,cos(2*pi*(j+.5)/sections),sin(2*pi*(j+.5)/sections)))
    f.extend([tuple(reversed(range(sections))),tuple(range((len(rings)-1)*sections,len(rings)*sections))])
    r.extend([0,0])
    return obj(c,n,v,f,root,mats,r)

def ellipsoid(c,n,root,centre,radii,mat):
    rx,ry,rz=radii;r=[]
    # Small closed poles, rather than many coincident pole vertices.
    for k in range(11):
        t=pi*(.012+.976*k/10.)
        r.append((centre[1]-ry*cos(t),centre[2],rx*sin(t),rz*sin(t)))
    o=shell(c,n,root,r,[mat],lambda *_:0,20)
    o.location.x=centre[0]
    return o

def ribbon(c,n,root,centre,end,width,mat,buoy=.0012):
    # Closed narrow feather with a longitudinal camber, smooth vanishing tip.
    a=Vector(centre);b=Vector(end);t=(b-a).normalized()
    side=t.cross(Vector((0,0,1)))
    if side.length<1e-5:side=Vector((1,0,0))
    else:side.normalize()
    normal=side.cross(t).normalized()
    v=[]
    for s in (0.,.2,.51,.79,1.):
        p=a.lerp(b,s);w=width*max(.036,sin(pi*(s*.94+.035))**.78)
        p+=normal*(buoy*sin(pi*s))
        v.extend(tuple(p+q*side*w+lift*normal) for q,lift in ((-1,0.),(0,.00037),(1,0.),(0,-.00026)))
    f=[(3,2,1,0)]
    for k in range(4):
        j=4*k
        f.extend((j+i,j+(i+1)%4,j+4+(i+1)%4,j+4+i) for i in range(4))
    f.append((16,17,18,19))
    return obj(c,n,v,f,root,[mat])

def tube(c,n,root,path,radii,mat):
    pts=[Vector(x) for x in path];v=[]
    for i,(p,r) in enumerate(zip(pts,radii)):
        axis=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        side=axis.cross(Vector((1,0,0)))
        if side.length<1e-5:side=axis.cross(Vector((0,1,0)))
        side.normalize()
        ortho=axis.cross(side).normalized()
        v.extend(tuple(p+r*(cos(2*pi*j/8)*side+sin(2*pi*j/8)*ortho)) for j in range(8))
    f=[tuple(reversed(range(8)))]
    for i in range(len(pts)-1):
        f.extend((8*i+j,8*i+(j+1)%8,8*(i+1)+(j+1)%8,8*(i+1)+j) for j in range(8))
    t=8*(len(pts)-1);f.append(tuple(range(t,t+8)))
    return obj(c,n,v,f,root,[mat])

def orbit(c,n,root,sign,M):
    # Slightly broken, matte ring round a dark eye, not a bright flat decal.
    q=(sign*.01093,.0071,.0007)
    patch=ellipsoid(c,n+" lores",root,(sign*.0097,.00915,.00065),(.0016,.0058,.00445),M["lores"])
    iris=ellipsoid(c,n+" iris",root,q,(.00112,.0024,.00228),M["iris"])
    eye=ellipsoid(c,n+" pupil",root,(sign*.01175,.00735,.00089),(.00073,.001635,.001615),M["eye"])
    v=[];f=[]
    seed=random.Random(881+sign)
    for a in range(34):
        th=2*pi*a/34;ab=1.+seed.uniform(-.047,.041)
        wrap=.00067*(.73 if sin(th)<-.64 else 1.)
        for j in range(8):
            ph=2*pi*j/8
            v.append((q[0]+sign*(.0003+wrap*sin(ph)),
                      q[1]+cos(th)*(.00266*ab+wrap*cos(ph)),
                      q[2]+sin(th)*(.00244*ab+wrap*cos(ph))))
    for a in range(34):
        for j in range(8):
            b=(a+1)%34;k=(j+1)%8
            f.append((a*8+j,a*8+k,b*8+k,b*8+j))
    ring=obj(c,n+" feather ring",v,f,root,[M["ring"]])
    return [patch,iris,eye,ring]

def animate_pose(head,body,tail,start,stop,rng):
    # Calm postural changes, tiny breathing/tail settlement and brief looks.
    # Feet are separate children of the seat and never receive this movement.
    for f,yaw,pitch,bob in ((start,0,0,0),(start+8,9,-3,.00025),(start+13,-4,2,-.00017),
                           (start+21,3,-1,.00023),(stop-8,-10,4,-.00013),(stop-1,2,0,0)):
        head.rotation_euler=(radians(pitch),radians(rng.uniform(-1.1,1.1)),radians(yaw))
        head.keyframe_insert("rotation_euler",frame=f)
        body.location.z=.027+bob;body.keyframe_insert("location",frame=f,index=2)
        tail.rotation_euler.x=radians(-.65+1.05*sin((f-start)*.34))
        tail.keyframe_insert("rotation_euler",frame=f,index=0)
    for o in (head,body,tail):
        for curve in o.animation_data.action.fcurves:
            for k in curve.keyframe_points:
                k.handle_left_type=k.handle_right_type="AUTO_CLAMPED"

def visibility(parts,f0,f1):
    for p in parts:
        for f,state in ((f0-1,True),(f0,False),(f1,False),(f1+1,True)):
            p.hide_render=state;p.keyframe_insert("hide_render",frame=f)
            p.hide_viewport=state;p.keyframe_insert("hide_viewport",frame=f)
        for ch in p.animation_data.action.fcurves:
            for k in ch.keyframe_points:k.interpolation="CONSTANT"

def sculpt(c,pin,site,r,M,spec):
    body=empty(c,"body "+site,pin,(0,-.004,.027))
    head=empty(c,"head posture "+site,body,(0,.018,.019))
    tail=empty(c,"tail settle "+site,body,(0,-.027,.002))
    parts=[]
    rbody=[(-.033,.001,.0016,.003),(-.027,.001,.0072,.0088),(-.019,-.0025,.0139,.0139),
           (-.010,-.002,.0172,.0172),(0,-.001,.0176,.0181),(.01,.0015,.0157,.016),
           (.02,.004,.0115,.0139),(.026,.006,.008,.008),(.028,.008,.0033,.0047)]
    def color(i,x,z):
        return (4 if i>=7 and z<-.2 else 2 if z<-.44 else 3 if z<.22 else 1 if z<.61 else 0)
    parts.append(shell(c,"streamlined trunk "+site,body,rbody,[M[k] for k in ("back","mantle","belly","side","throat")],color,32))
    hr=[(-.012,-.003,.002,.004),(-.009,-.001,.0084,.008),(-.003,.001,.0116,.0110),
        (.004,.0013,.0124,.0115),(.011,.001,.0097,.0087),(.015,-.001,.006,.0041)]
    parts.append(shell(c,"head "+site,head,hr,[M["back"],M["throat"],M["mantle"]],
                       lambda i,x,z:1 if i>3 and z<-.35 else (0 if z>.4 else 2),28))
    bill=[(.013,-.001,.0034,.0026),(.018,-.0014,.0024,.0018),(.024,-.0018,.00115,.00098),(.028,-.0025,.00015,.00022)]
    parts.append(shell(c,"pointed closed bill "+site,head,bill,[M["bill"],M["underbill"]],lambda i,x,z:int(z<-.32),16))
    for sign in (-1,1):
        parts.extend(orbit(c,site+" orbit "+str(sign),head,sign,M))
        # Scapular and trailing flight layers continue the body silhouette.
        for i in range(12):
            q=i/11.;sgn=sign
            start=(sgn*(.007+.0098*q),.017-.032*q,.0105-.011*q)
            end=(sgn*(.010+.007*q),-.024-.013*q,.0007-.0072*q)
            parts.append(ribbon(c,f"{site} closed flight vane {sgn:+d}/{i:02d}",body,start,end,
                                .0035-.00050*q,M["flight"] if i%4 else M["edge"],.002))
        for j in range(3):
            for k in range(5):
                q=k/4.;a=(sign*(.011+.0032*q),.011-.007*j-.015*q,.0105-.002*j-.005*q)
                b=(sign*(.014+.0027*q),-.0005-.007*j-.012*q,.0083-.0026*j-.005*q)
                parts.append(ribbon(c,f"{site} covert {sign:+d}/{j}/{k}",body,a,b,.00255,M["mantle"] if j<2 else M["edge"],.0007))
    for j in range(7):
        v=(j-3)/3.
        parts.append(ribbon(c,f"{site} tail vane {j}",tail,(.0036*v,0.,0.),
                            (.0113*v,-.045+abs(v)*.004,-.005),.0027,M["flight"] if j%3 else M["edge"]))
    for sign in (-1,1):
        x=sign*.0112
        parts.append(tube(c,f"{site} tarsus {sign:+d}",pin,
          [(x,-.0065,.026),(x,-.004,.015),(x,-.0015,.006),(x,0,.0011)],
          [.0015,.00118,.00095,.00077],M["toe"]))
        # Tangent of perch is the seat's X. Three toes clasp the front of
        # the real local branch radius; the hallux countergrips behind.
        for j in range(4):
            opp=-1. if j==3 else 1.
            dx=(j-1)*.0020 if j<3 else -.001
            path=[(x,0,.0011),(x+.55*dx,opp*r*.63,-r*.10),
                  (x+dx,opp*r*.96,-r*.48),(x+1.25*dx,opp*r*.92,-r*1.06)]
            parts.append(tube(c,f"{site} flex toe {sign:+d}/{j}",pin,path,[.00076,.00069,.00056,.00042],M["toe"]))
            parts.append(tube(c,f"{site} claw {sign:+d}/{j}",pin,
              [path[-1],(x+1.32*dx,opp*r*.84,-r*1.25),(x+1.35*dx,opp*r*.72,-r*1.28)],
              [.00043,.00029,.000044],M["claw"]))
    animate_pose(head,body,tail,spec["begin"],spec["end"],random.Random(spec["seed"]))
    visibility(parts,spec["begin"],spec["end"])
    return parts

def frame_for(scene,o,indices):
    dg=bpy.context.evaluated_depsgraph_get()
    e=o.evaluated_get(dg);m=e.to_mesh()
    need(max(indices)<len(m.vertices),"live twig lost its native ring")
    p=[e.matrix_world@m.vertices[i].co for i in indices]
    e.to_mesh_clear()
    return p

def plausible_perches(scene,spec,pool):
    dg=bpy.context.evaluated_depsgraph_get()
    best=[]
    for o in pool:
        if o.hide_render or spec["side"]*o.matrix_world.translation.x<.18:
            continue
        e=o.evaluated_get(dg);m=e.to_mesh()
        if len(m.vertices)<96 or len(m.vertices)%16:
            e.to_mesh_clear();continue
        a=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get("co",a)
        mat=np.asarray(e.matrix_world);p=(a.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]).reshape(-1,16,3)
        e.to_mesh_clear()
        centres=p.mean(axis=1)
        for ring in range(2,len(centres)-2):
            c=centres[ring];t=centres[ring+1]-centres[ring-1];length=np.linalg.norm(t)
            if length<.030 or abs(t[2]/length)>.37 or not (1.7<c[2]<3.85):continue
            norm=np.linalg.norm(p[ring]-c,axis=1);r=float(np.median(norm))
            if not (.0042<r<.0097):continue
            tang=t/length;top=np.array([0,0,1.])-tang*tang[2];top/=np.linalg.norm(top)
            idx=[int(np.argmax((p[q]-centres[q])@top)) for q in (ring-1,ring,ring+1)]
            ia=16*(ring-1)+idx[0];ib=16*(ring+1)+idx[2]
            rel=np.argmax((p[ring]-c)@np.cross(top,tang))
            ic=16*ring+int(rel)
            a,b,h=p.reshape(-1,3)[[ia,ib,ic]]
            if np.linalg.norm(np.cross(b-a,h-a))<.000042:continue
            loc=c+top*r
            # Prefer exposed, moderate outer perches with room to grasp.
            rank=abs(c[2]-2.51)*.65+abs(abs(c[0])-.82)*.33+abs(r-.0067)*80.+.39*abs(tang[2])
            best.append((rank,o.name,ring,o,(ia,ib,ic),loc,tang,top,r))
    return sorted(best,key=lambda x:x[:3])

def install(scene):
    """Run only after the common R9 tissue field is active on the supported axes."""
    need(scene.name=="Maple | Between the Lobes","birds must not enter origin seedling scenes")
    need(bpy.data.collections.get(BNS) is None,"study birds already exist")
    need(bpy.context.window.scene==scene,"activate the actual inherited mature scene first")
    c=bpy.data.collections.new(BNS);scene.collection.children.link(c)
    M=palette();quiet=[];start=scene.frame_current;sub=scene.frame_subframe
    source=bpy.data.collections["Source woody axes"]
    for spec in PERCHES:
        scene.frame_set(spec["frame"])
        pool=sorted((o for o in source.objects if o.type=="MESH" and
                     o.name.startswith("Wood ") and o.matrix_world.translation.z>1.59 and
                     getattr(o.modifiers[-1],"name","").startswith("Maple R9 | Air Between the Boughs") and
                     0.0011<float(o.get("full_collar_m",.02))<.021),
                    key=lambda o:(abs(o.matrix_world.translation.z-2.52),o.name))[:360]
        assert pool, "no fixture is permitted to substitute for the grown Maple branches"
        observed=plausible_perches(scene,spec,pool)
        need(observed,"no safe native branch seat found: "+spec["name"])
        _,_,ring,wood,vertices,p,tang,top,r=observed[0]
        X=Vector(tang);Z=Vector(top);Y=Z.cross(X)
        if spec["side"]*Y.x<0:X.negate();Y.negate()
        rest=Matrix((X,Y,Z)).transposed().to_4x4();rest.translation=Vector(p)
        seat=empty(c,spec["name"])
        seat.parent=wood;seat.parent_type="VERTEX_3";seat.parent_vertices=vertices
        bpy.context.view_layer.update()
        dep=bpy.context.evaluated_depsgraph_get();base=seat.evaluated_get(dep).matrix_world.copy()
        need(abs(base.determinant())>1e-7,"degenerate authored twig seat")
        seat.matrix_parent_inverse=base.inverted()@rest
        bpy.context.view_layer.update()
        actual=seat.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world
        err=(actual.translation-rest.translation).length
        need(err<.00035,"actual animated branch seat is not where the feet rest")
        A=frame_for(scene,wood,vertices)
        vec0=np.array(A[1]-A[0]);vec1=np.array(A[2]-A[0])
        anch=np.array(rest.translation-A[0]);basis=np.column_stack((vec0,vec1,np.cross(vec0,vec1)))
        xyh=np.linalg.solve(basis,anch)
        parts=sculpt(c,seat,spec["name"],r,M,spec)
        reach=[]
        for f in (spec["begin"]+1,spec["frame"],spec["end"]-1):
            scene.frame_set(f)
            A2=frame_for(scene,wood,vertices)
            u=np.array(A2[1]-A2[0]);v=np.array(A2[2]-A2[0]);w=np.cross(u,v)
            predicted=np.array(A2[0])+np.column_stack((u,v,w))@xyh
            dg=bpy.context.evaluated_depsgraph_get()
            q=np.array(seat.evaluated_get(dg).matrix_world.translation)
            discrepancy=float(np.linalg.norm(q-predicted))
            # Three-vertex parent uses a normalized orthonormal frame;
            # its prediction can differ slightly from this affine probe as
            # circumference changes. Validate no separation from live twig.
            need(discrepancy<.0035,(spec["name"],f,discrepancy))
            reach.append((f,discrepancy*1000))
        quiet.append(dict(subject=spec["name"],wood=wood.name,original_seed_and_leaf_source_untouched=True,
                          native_ring=ring,vertex_parent=list(vertices),radius_mm=r*1000,
                          animated_seat_local_error_mm=err*1000,live_anchor_observations=reach,
                          source_frame_interval=[spec["begin"],spec["end"]],renderable_parts=len(parts)))
    scene.frame_set(start,subframe=sub)
    main=dict(species="Zosterops japonicus",visual_reference=REF,fixed_original_timeline=True,
              scope="Two brief study intervals on older Maple with actual native branch seats and authored subtle stationary head/body/tail motion; no approach or flight simulation.",
              authorship="Native meshes, closed wing and tail vanes, orbital feathers, shaped beak and toe/grasp columns, bespoke color and surface materials; no external textures.",
              subjects=quiet)
    bpy.data.texts.new(BNS).from_string(json.dumps(main,ensure_ascii=False,indent=2))
    print("MAPLE CANOPY BIRD STUDIES",main,flush=True)
    return main
