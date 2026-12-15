"""The parent side of the old pod stalk remains on its own native spur.
A tiny corked closure, derived from the original pedicel, is not a new shoot."""
import random, math
from mathutils import Matrix,Vector as V

def scar_materials():
    D=bpy.data
    arr=[]
    for i,name in enumerate(('Bark at the retained edge','Pale cork','Dark vascular centre','Old tear in cork')):
        m=D.materials.new('Nodo · '+name);m.use_nodes=True
        n=m.node_tree.nodes;k=m.node_tree.links.new
        ino=n.new('ShaderNodeObjectInfo');ino.location=(-700,210);ino.label='Each stalk is on its own clock'
        co=n.new('ShaderNodeTexCoord');co.location=(-885,-110)
        a=n.new('ShaderNodeVectorMath');a.operation='MULTIPLY';a.location=(-715,-110)
        a.inputs[1].default_value=(1.2,1.2,.69)
        k(co.outputs['Generated'],a.inputs[0])
        grain=n.new('ShaderNodeTexNoise');grain.location=(-480,-90)
        k(a.outputs[0],grain.inputs['Vector'])
        grain.inputs['Scale'].default_value=24.7+3.8*i
        grain.inputs['Detail'].default_value=3.2
        selected=[(.30,.234,.128,1),(.54,.41,.256,1),(.076,.048,.025,1),(.128,.069,.035,1)][i]
        mix=n.new('ShaderNodeMixRGB')
        mix.location=(-245,200);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.5
        k(ino.outputs['Color'],mix.inputs[1]);mix.inputs[2].default_value=selected
        noise=n.new('ShaderNodeBump');noise.location=(-245,-64)
        k(grain.outputs['Fac'],noise.inputs['Height'])
        noise.inputs['Strength'].default_value=.225
        noise.inputs['Distance'].default_value=.00004
        p=n['Principled BSDF']
        p.inputs['Roughness'].default_value=.72+.032*i
        p.inputs['Specular IOR Level'].default_value=.199
        k(noise.outputs[0],p.inputs['Normal']);k(mix.outputs[0],p.inputs['Base Color'])
        arr.append(m)
    return arr

def retain_stalks(s):
    D=bpy.data
    branch=D.collections.new('06  /  Nodo · Fruit stalk scars')
    s.collection.children.link(branch)
    materials=scar_materials()
    hero=None
    pods=sorted([o for o in s.objects if 'Grain · floral axis'in o],key=lambda o:o.name)
    assert len(pods)==68
    for ix,old in enumerate(pods):
        base=[a.co.copy()for a in old.data.vertices[:10]]
        a=sum(base[:5],V((0,0,0)))/5.
        b=sum(base[5:],V((0,0,0)))/5.
        normal=(b-a).normalized();r=(base[0]-a).length
        assert .0004<r<.008, (old.name,r)
        assert .0001<(b-a).length<.13
        cross=(base[0]-a);cross=(cross-normal*cross.dot(normal)).normalized()
        side=normal.cross(cross).normalized()
        assert side.length>.99
        die=int(old['Grain · transfer'])
        local=(world(old.parent,die).inverted()@world(old,die))
        # The root of the whole scar is not a freshly added control point:
        # its axis and ring are from the actual mother's first five points.
        # Around four-tenths of the former short stalk left as a healed lip.
        l=max(.00135,min(.0041,(b-a).length*.42))
        m=D.meshes.new('Nodo scar %02d'%ix)
        noise=random.Random(301204+ix)
        n=17;v=[];f=[];mat=[];factors=[]
        rings=[(0.0,1.),(.21,.916),(.66,.79),(1.,.67),(.94,.59),(.79,.236),(.77,.018)]
        for i,(z,k) in enumerate(rings):
            for j in range(n):
                phase=j*math.tau/n
                wobble=.966+.096*noise.random()+.023*math.sin(3*phase+ix*.38)
                axial=z+(.06*math.sin(phase+.73*ix)+.027*math.cos(3*phase+ix))*min(1.,z*3)
                patch=cross*math.cos(phase)*(.94+.04*math.sin(ix)) + side*math.sin(phase)*(.81+.10*math.cos(ix))
                q=a+patch*(r*k*wobble)+normal*(l*axial)
                v.append(q[:]);factors.append(axial)
        for i in range(len(rings)-1):
            for j in range(n):
                q=(j+1)%n;lft=n*i+j;right=n*i+q
                f.append((lft,right,right+n,lft+n))
                mat.append(0 if i<2 else (3 if i==2 and (j+ix)%11 in (0,1) else 1 if i<5 else 2))
        f.append(tuple(range(n-1,-1,-1)));mat.append(0)
        f.append(tuple((len(rings)-1)*n+j for j in range(n)));mat.append(2)
        m.from_pydata(v,[],f)
        for ma in materials:m.materials.append(ma)
        for p,slot in zip(m.polygons,mat):
            p.material_index=slot;p.use_smooth=True
        m.update()
        node=D.objects.new('Nodo · stalk remnant %02d'%ix,m)
        node.parent=old.parent;node.matrix_parent_inverse=Matrix.Identity(4);node.matrix_basis=local
        branch.objects.link(node)
        node['Nodo · fruit']=old.name
        node['Nodo · flower']=old['Grain · floral axis']
        node['Nodo · root']=list(a)
        node['Nodo · direction']=list(normal)
        node['Nodo · drop']=die
        node['Nodo · remnant length metres']=l
        # The pod and dry shell separate one pose before the stump is
        # exposed, so one view cannot display two coplanar neck surfaces.
        for prop in ('hide_viewport','hide_render'):
            for f0,value in [(1,True),(die+2,False)]:
                setattr(node,prop,value);node.keyframe_insert(prop,frame=f0)
        for f0,col in [(1,(.288,.192,.106,1)),(die+2,(.315,.232,.149,1)),(die+20,(.276,.196,.113,1)),(min(1092,die+71),(.214,.181,.132,1))]:
            node.color=col;node.keyframe_insert('color',frame=f0)
        over=node.shape_key_add(name='Exposed end',from_mix=False)
        healed=node.shape_key_add(name='Shallow corked seat',from_mix=False)
        for j,(p0,axis_step) in enumerate(zip(v,factors)):
            ret=V(p0)-a
            v0=a+ret-l*normal*(.52*axis_step)
            healed.data[j].co=v0
        for j,z in [(die+2,0.),(die+20,.69),(min(1092,die+71),1.)]:
            healed.value=z;healed.keyframe_insert('value',frame=j)
        for c in node.animation_data.action.fcurves:
            if c.data_path.startswith('hide_'):
                for k in c.keyframe_points:k.interpolation='CONSTANT'
        if old.name=='A · arm2.side2.shoot1__n6__pod__9':hero=(node,old,a,normal,die)
    assert hero
    return hero

def scar_lenses(s,hero):
    D=bpy.data; rem,old,a,b,drop=hero
    stage=next(c for c in D.collections if c.name.startswith('02  /  Photography'))
    # A ray check of the actual native crown found this open view of
    # the cap both under the leafless canopy and in the next spring.
    ray=V((-.64807409,.64807409,.4)).normalized()
    for code,w,title in [
        (82,.092,'A trace after the last pod'),
        (83,.029,'The old fruit seat')]:
        data=D.cameras.new('Nodo · '+title);o=D.objects.new(str(code)+' · '+title,data)
        stage.objects.link(o);o['Width']=1160;o['Height']=924;o['Nodo · stem']=rem.name
        data.sensor_width=36.;data.lens=104.;radius=w*data.lens/data.sensor_width
        data.clip_start=.001;data.dof.use_dof=True;data.dof.focus_distance=radius;data.dof.aperture_fstop=47
        o.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
        for f in range(drop-16,1093,3):
            anchor=world(rem,f)
            center=anchor@(a+b*.00064)
            o.location=center+ray*radius
            o.keyframe_insert('location',frame=f)
        for c in o.animation_data.action.fcurves:
            for k in c.keyframe_points:k.interpolation='LINEAR'
            c.update()
    print('STALK',rem.name,old.name,drop,rem['Nodo · remnant length metres'],flush=True)
