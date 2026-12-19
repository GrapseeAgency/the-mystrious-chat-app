"""Fujidana: one native white-eye landing on a measured original Wisteria twig.
Sources: Japan Tourism Agency, https://www.mlit.go.jp/tagengo-db/en/R4-00456.html
and Cornell Lab, https://www.allaboutbirds.org/guide/Warbling_White-eye
Use from the R9 author on the same scene before save. Meter units.
"""
import math
import re

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

TAG="Fujidana · Mejiro · "
SHOW, LAND, RELEASE, CLEAR = 708, 720, 749, 762
MARK=726
UP=Vector((0,0,1))


def material(name,rgb,rough=.72):
    m=bpy.data.materials.new(TAG+name)
    m.diffuse_color=(*rgb,1)
    m.use_nodes=True
    p=m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value=(*rgb,1)
    p.inputs["Roughness"].default_value=rough
    return m


def rings(obj):
    if obj.modifiers or obj.constraints:
        return
    action=obj.animation_data.action if obj.animation_data else None
    paths=[action.fcurves.find(q) if action else None for q in ("hide_render","hide_viewport")]
    for f in (SHOW,LAND,MARK,RELEASE,CLEAR):
        if any(curve and curve.evaluate(f)>.5 for curve in paths):
            return
    e=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    vertices=[e.matrix_world @ v.co for v in e.data.vertices]
    if not (60 <= len(vertices) <= 3000):
        return
    edges={tuple(sorted(edge.vertices)) for edge in e.data.edges}
    def cycle(a,n):
        return all(tuple(sorted((a+i,a+(i+1)%n))) in edges for i in range(n))
    # Find measured circumferential rings, not eyeballed model coordinates.
    for n in (8,10,12,6,9,14,16,7,11,13,15,18,20,24):
        for offset in (0,1,2):
            starts=[a for a in range(offset,len(vertices)-n+1,n) if cycle(a,n)]
            if len(starts)<6:
                continue
            centers=[sum(vertices[a:a+n],Vector())/n for a in starts]
            for i in range(2,len(starts)-2):
                if not .27<=i/(len(starts)-1)<=.81:
                    continue
                c=centers[i];axis=centers[i+1]-centers[i-1]
                if axis.length<.014:
                    continue
                axis.normalize()
                r=max((v-c).length for v in vertices[starts[i]:starts[i]+n])
                if .0045<=r<=.014 and abs(axis.z)<.30 and 3.85<c.z<5.18:
                    # The feet straddle two positions along the same continuous twig.
                    if (centers[-1]-c).length>.028 and (c-centers[0]).length>.028:
                        yield c,axis,r
            if len(starts)>8:
                return


def component(collection, parent, name, coords,faces, materials, indices=None):
    mesh=bpy.data.meshes.new(TAG+name)
    mesh.from_pydata(coords,[],faces)
    mesh.update()
    ob=bpy.data.objects.new(TAG+name,mesh)
    collection.objects.link(ob)
    ob.parent=parent
    for m in materials:
        mesh.materials.append(m)
    for n,p in enumerate(mesh.polygons):
        p.use_smooth=True
        if indices is not None:
            p.material_index=indices[n]
    return ob


def pivot(collection,parent,name,loc=(0,0,0)):
    ob=bpy.data.objects.new(TAG+name,None)
    collection.objects.link(ob)
    ob.empty_display_size=.018
    ob.parent=parent
    ob.location=loc
    return ob


def loft(collection,parent,rings,body_z,name,mats):
    n=20;vs=[];fs=[];ids=[]
    for y,sx,sz,dz in rings:
        vs.extend((sx*math.cos(t),y,body_z+dz+sz*math.sin(t))
                  for i in range(n) for t in [math.tau*i/n])
    for k in range(len(rings)-1):
        for j in range(n):
            f=(j+1)%n
            fs.append((k*n+j,(k+1)*n+j,(k+1)*n+f,k*n+f))
            t=math.sin(math.tau*(j+.5)/n)
            ids.append(0 if t>.22 else 1 if t<-.38 else 2)
    fs.extend([tuple(range(n)), tuple(range(len(rings)*n-1,(len(rings)-1)*n-1,-1))])
    ids.extend((2,0))
    return component(collection,parent,name,vs,fs,mats,ids)


def feather(vs,fs,start,end,half):
    a,b=Vector(start),Vector(end);axis=(b-a).normalized()
    side=UP.cross(axis).normalized()
    idx=len(vs)
    for t,w,h in ((0,.3,0),(.28,1,.0016),(.67,.9,.0013),(.90,.58,.0006),(1,.12,0)):
        c=a.lerp(b,t)+UP*h
        vs.extend((c-side*w*half,c+UP*.0009,c+side*w*half))
    for j in range(0,12,3):
        fs.extend(((idx+j,idx+j+3,idx+j+4,idx+j+1),(idx+j+1,idx+j+4,idx+j+5,idx+j+2)))


def wing(c,parent,side,olive,flight):
    vs=[];fs=[];ids=[]
    # Covered inner layers sit over the darker narrow outer flight feathers.
    for i in range(11):
        j=len(fs)
        feather(vs,fs,(side*(.001+i*.00065),.008-i*.00135,.002),
                (side*(.0052+i*.0007),-.039+i*.0021,-.008+i*.00035),
                .0032-i*.000065)
        ids.extend([1]*(len(fs)-j))
    for i in range(10):
        j=len(fs)
        feather(vs,fs,(side*(.002+i*.0006),.014-i*.00110,.0036),
                (side*(.0042+i*.0009),-.018+i*.0012,-.003+i*.00026),
                .0039-i*.00008)
        ids.extend([0]*(len(fs)-j))
    return component(c,parent,f"layered wing {side:+d}",vs,fs,(olive,flight),ids)


def eyes(c, parent, z, ring, pupil):
    vs=[];fs=[];ids=[]
    for side in (-1,1):
        x=side*.0136; y=.032; eye=z+.019
        base=len(vs)
        for i in range(28):
            t=math.tau*i/28
            for rr in (.00385,.00301):
                vs.append((x+side*.00018,y+rr*math.cos(t),eye+rr*math.sin(t)))
        for i in range(28):
            j=(i+1)%28
            face=(base+2*i,base+2*j,base+2*j+1,base+2*i+1)
            fs.append(face if side>0 else face[::-1]);ids.append(0)
        base=len(vs)
        vs.append((x+side*.001,y,eye))
        for i in range(28):
            t=math.tau*i/28
            vs.append((x+side*.00042,y+.00265*math.cos(t),eye+.00265*math.sin(t)))
        for i in range(28):
            face=(base,base+1+i,base+1+(i+1)%28)
            fs.append(face if side>0 else face[::-1]);ids.append(1)
    return component(c,parent,"white feather rings and dark eyes",vs,fs,(ring,pupil),ids)


def claws(c,parent,r,material,seat_surface):
    transfer=[]
    for side in (-1,1):
        x=side*.010;leg_z=r+.017
        cr=bpy.data.curves.new(TAG+f"toe tendons {side:+d}","CURVE")
        cr.dimensions="3D";cr.bevel_depth=.00053;cr.bevel_resolution=2;cr.use_fill_caps=True
        lines=[[(x,-.007,leg_z),(x,-.003,r+.006),(x,0,r+.001)]]
        for sp,sign,arc in ((-.0035,1,1.24),(0,1,1.59),(.0035,1,1.28),(-.0010,-1,1.43)):
            path=[]
            for i in range(11):
                t=arc*i/10
                path.append((x+sp*i/10,sign*(r+.00068)*math.sin(t),(r+.00068)*math.cos(t)))
            lines.append(path)
        lines[0][-1]=seat_surface(Vector(lines[1][0]))[0]
        for i,path in enumerate(lines):
            if i:
                # A real cone of contact points wraps the exact woody surface.
                fitted=[]
                for xyz in path:
                    p,dist=seat_surface(Vector(xyz))
                    assert dist < .008, "toe projection picked a different site"
                    fitted.append(p);transfer.append(dist)
                path=fitted
            q=cr.splines.new("POLY")
            q.points.add(len(path)-1)
            for point,co in zip(q.points,path):
                point.co=(*co,1.0)
        ob=bpy.data.objects.new(TAG+f"natural grip {side:+d}",cr)
        c.objects.link(ob);ob.parent=parent;cr.materials.append(material)
    return {"native_toe_points":len(transfer),"max_toe_fit_mm":round(max(transfer)*1000,4),
            "toe_surface_offset_mm":.68}


def keys(obj,prop,entries):
    for f,value in entries:
        setattr(obj,prop,value)
        obj.keyframe_insert(data_path=prop,frame=f)


def build(collection=None):
    s=bpy.context.scene;current=s.frame_current;s.frame_set(MARK)
    c=collection or s.collection
    assert not bpy.data.objects.get(TAG+"native perch frame")
    candidates=[]
    for obj in s.objects:
        if obj.type!="MESH" or not re.fullmatch(r"A · arm[0-5]\.side[0-9]+(?:\.shoot[0-9]+)?",obj.name):
            continue
        if obj.hide_render or obj.hide_viewport:
            continue
        for center,axis,radius in rings(obj):
            # Front outer living wood, away from the central cedar frame.
            score=abs(center.y+.46)+.4*abs(center.x+1.04)+15*abs(radius-.008)+.3*abs(axis.z)
            candidates.append((score,obj.name,center,axis,radius))
    assert candidates, "no measured, visible, native twig adequate for a white-eye"
    _,name,seat,x,r=min(candidates,key=lambda row:(row[0],row[1],*row[2]))
    branch=bpy.data.objects[name]
    if x.x>0:x=-x
    y=UP.cross(x).normalized()
    z=x.cross(y).normalized()
    align=Matrix((x,y,z)).transposed().to_4x4()
    align.translation=seat
    root=pivot(c,branch,"native perch frame")
    root.matrix_parent_inverse=branch.matrix_world.inverted()
    root.matrix_basis=align
    body=pivot(c,root,"small feathered body")
    z0=r+.030
    olive=material("olive crown and back",(.238,.258,.060))
    flank=material("warm grey underparts",(.49,.47,.385))
    yellow=material("yellow green wash",(.39,.388,.078))
    umber=material("smoke primary feathers",(.091,.091,.045),.81)
    ivory=material("white orbital feathers",(.84,.819,.707))
    black=material("cornea and fine bill",(.015,.013,.010),.32)
    toe=material("horn grey toe scale",(.148,.104,.084),.7)
    loft(c,body,[(-.036,.002,.002,-.005),(-.031,.010,.008,0),(-.018,.016,.014,.002),
                 (-.004,.018,.016,.003),(.010,.016,.014,.006),(.019,.013,.013,.010),
                 (.028,.014,.014,.014),(.036,.011,.012,.015),(.044,.003,.003,.013)],
         z0,"breast to crown",(olive,flank,yellow))
    eyes(c,body,z0,ivory,black)
    loft(c,body,[(.042,.0038,.0027,.012),(.049,.0025,.00165,.0113),(.056,.0005,.0006,.010)],
         z0,"beak",(black,black,black))
    vs=[];fs=[]
    for i in range(7):
        a=(.0014*(i-3),-.028,z0-.006)
        b=(.00275*(i-3),-.064+.0013*abs(i-3),z0-.019)
        feather(vs,fs,a,b,.0036)
    component(c,body,"narrow tail fan",vs,fs,(umber,))
    wings=[]
    for sign in (-1,1):
        hinge=pivot(c,body,f"wing hinge {sign:+d}",(sign*.0133,.008,z0+.003))
        wing(c,hinge,sign,olive,umber);wings.append((hinge,sign))
    feet=pivot(c,root,"branch contact, tucked in flight")
    deps=bpy.context.evaluated_depsgraph_get()
    tree=BVHTree.FromObject(branch,deps)
    branch_world=branch.matrix_world.copy()
    branch_inverse=branch_world.inverted()
    inverse=align.inverted()
    def surface_contact(point):
        sought=align @ point
        local_point, normal, _, local_distance=tree.find_nearest(branch_inverse @ sought, .020)
        assert local_point is not None and normal is not None and local_distance is not None
        hit=branch_world @ local_point
        n=(branch_inverse.transposed().to_3x3() @ normal).normalized()
        radial=align.to_3x3() @ Vector((0,point.y,point.z))
        if n.dot(radial)<0:
            n=-n
        return inverse @ (hit+n*.00068),(sought-hit).length
    grip=claws(c,feet,r,toe,surface_contact)
    # Arrive and depart on actual arcs. Both feet share the measured twig
    # anchor for the full landed interval instead of drifting with the body.
    keys(root,"location",[(SHOW,seat-y*1.18-z*.19),(713,seat-y*.47+z*.13),
          (717,seat-y*.13+z*.074),(LAND,seat),(RELEASE,seat),
          (752,seat+y*.10+z*.15),(756,seat+y*.52+z*.26),(CLEAR,seat+y*1.37+z*.32)])
    keys(feet,"location",[(SHOW,(0,.006,.011)),(716,(0,.002,.006)),(LAND,(0,0,0)),
          (RELEASE,(0,0,0)),(753,(0,.004,.010)),(CLEAR,(0,.006,.011))])
    keys(body,"rotation_euler",[(SHOW,(.21,0,-.13)),(715,(-.14,0,.041)),
         (LAND,(0,0,0)),(728,(0,.014,.033)),(738,(0,-.013,-.008)),
         (RELEASE,(0,0,0)),(753,(.28,0,.057)),(CLEAR,(.12,0,.10))])
    for hinge,side in wings:
        keys(hinge,"rotation_euler",[(f,(0,side*a,side*b))for f,a,b in
             ((SHOW,.69,.59),(711,-.52,.75),(714,.68,.98),(716,-.39,.57),(718,.45,.50),
              (LAND,0,0),(732,.039,.01),(735,0,0),(RELEASE,0,0),
              (751,.72,.57),(754,-.50,.62),(756,.55,.84),(759,-.51,.86),(CLEAR,.58,.92))])
    birds=[root]+list(root.children_recursive)
    for obj in birds:
        for prop in ("hide_render","hide_viewport"):
            keys(obj,prop,[(1,True),(SHOW,False),(CLEAR+1,True)])
        for fc in obj.animation_data.action.fcurves:
            if fc.data_path in ("hide_render","hide_viewport"):
                for k in fc.keyframe_points:k.interpolation="CONSTANT"
    s.frame_set(current)
    return {"species":"Zosterops japonicus","native_twig":name,"perch_center_world_m":list(seat),
            "radius_m":r,"frames":{"arrival":[SHOW,LAND],"landed":[LAND,RELEASE],
                                   "departure":[RELEASE,CLEAR]},
            "grip":grip,"source_original_bird":False}
