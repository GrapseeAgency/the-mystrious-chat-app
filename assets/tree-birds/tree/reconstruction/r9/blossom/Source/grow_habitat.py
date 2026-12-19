"""Grow a single real Yoshino adult shoot on an existing living native branch.

The thin outer twig is an additional living growth organ, not a studio perch:
it starts at the native bark site, thickens into mature seasons, and reads the
parent's exact deformed mesh every frame. Bird mounting is a separate audit.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from survey_perch import ring_sections
from build_crown import Nodes, GROUP as CROWN

NAME='Yoshino R9 | Living outer lateral'
GROUP='Yoshino R9 | Native bark attachment'
COLLECTION='Yoshino R9 | Crown renewal and habitat'
FRAMES=(1,928,1050,1180,1374,1397,1430,1567,1625)
LENGTH=.286
NS=53
NR=12

def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def get_points(mesh):
    p=np.empty(len(mesh.vertices)*3,'f');mesh.vertices.foreach_get('co',p)
    return p.reshape(-1,3).astype('d')

def unit(p):
    d=float(np.linalg.norm(p))
    if d<1.e-10:raise ValueError('Degenerate live bark frame')
    return p/d

def at(scene,f):
    scene.frame_set(f);bpy.context.view_layer.update()
    return bpy.context.evaluated_depsgraph_get()

def current_parent(parent,ring_ids,outer,graph):
    e=parent.evaluated_get(graph)
    assert np.array_equal(np.asarray(e.matrix_world),np.eye(4))
    old=get_points(e.data)
    ring=old[np.asarray(ring_ids)]
    C=ring.mean(0); S=old[outer]; R=float(np.linalg.norm(S-C))
    assert .009<R<.080,(parent.name,R)
    direction=unit(S-C)
    return C,S,R,direction

def pick_parent(scene):
    f=1374;dg=at(scene,f);results=[]
    camera=np.asarray(scene.camera.matrix_world.translation)
    for o in bpy.data.collections['01 Woody organs'].objects:
        if o.type!='MESH' or len(o.data.vertices)<45 or not (o.name.startswith('B') and o.name[1:3].isdigit()) or o.name.count('.') not in (0,1,2):continue
        if o.hide_viewport or o.hide_render:continue
        rings=ring_sections(o)
        if rings is None:continue
        p=get_points(o.evaluated_get(dg).data)
        c=p[rings].mean(1)
        for i in range(1,len(rings)-1):
            center=c[i]
            radial=float(np.linalg.norm(center[:2]))
            z=float(center[2])
            if not (1.28<radial<3.1 and 3.5<z<5.9):continue
            r=float(np.median(np.linalg.norm(p[rings[i]]-center,axis=1)))
            if not (.014<r<.042):continue
            T=c[i+1]-c[i-1]
            if np.linalg.norm(T)<.016:continue
            outer=np.array([*unit(center[:2]),0.])
            view=camera-center;view[2]=0.
            seek=unit(.7*outer+.3*unit(view))
            surface=p[rings[i]]
            index=int(np.argmax((surface-center)@seek))
            S=surface[index];U=unit(S-center)
            if float(np.linalg.norm(U[:2]))<.62 or float(U@seek)<.54:continue
            zero=(center+.67*(S-center))
            exit_direction=unit(np.r_[U[:2],0.])
            # Favor a living outward face visible from the existing garden camera.
            score=.6*float(outer@unit(view))+radial*.20-abs(z-4.55)*.15+float(U@seek)*.35
            results.append((score,o.name,rings[i].tolist(),int(rings[i,index]),
                            rings[i-1].tolist(),rings[i+1].tolist(),zero,exit_direction))
    if not results:raise RuntimeError('No suitable original mature branch for a living shoot')
    # A host has to be fully rooted before the new lateral begins to grow.
    # Confirm the same real bark ring and direction at early adult onset.
    d0=at(scene,1050); cache={}
    chosen=None
    for score,n,ring,outer,prev,nxt,p,v in sorted(results,key=lambda row:-row[0])[:100]:
        o=bpy.data.objects[n]
        if n not in cache:cache[n]=get_points(o.evaluated_get(d0).data)
        pp=cache[n];c=pp[ring].mean(0);ss=pp[outer]
        r=float(np.linalg.norm(ss-c))
        if not (.0095<r<.080) or float(np.linalg.norm(pp[nxt].mean(0)-pp[prev].mean(0)))<.011:continue
        u=unit(np.r_[(ss-c)[:2],0.])
        if float(u@v)<.75:continue
        chosen=(o,ring,outer,prev,nxt);break
    if chosen is None:raise RuntimeError('No mature native candidate persists back to lateral growth onset')
    at(scene,f)
    return chosen

def build_attach(parent,ring,outer):
    g=bpy.data.node_groups.new(GROUP,'GeometryNodeTree');k=Nodes(g)
    g.description='Grow a real stem from one original parent ring, transported by the parent crown and wind.'
    for mode in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=mode,socket_type='NodeSocketGeometry')
    inp=k.new('NodeGroupInput','Real tapered bark tube before its lifetime growth',-1300,520)
    out=k.new('NodeGroupOutput','One native adult continuation, not a stage prop',1650,520)
    o=k.new('GeometryNodeObjectInfo','Exact currently evaluated R8/R9 native parent bough',-1340,60)
    o.transform_space='ORIGINAL'
    o.inputs['Object'].default_value=parent
    o.inputs['As Instance'].default_value=False
    original=k.new('GeometryNodeInputPosition','Actual evaluated coordinates',-1340,-160).outputs['Position']
    def vector(op,a,b,label,x,y):
        n=k.new('ShaderNodeVectorMath',label,x,y); n.operation=op
        k.feed(a,n.inputs[0])
        if b is not None: k.feed(b,n.inputs['Scale'] if op=='SCALE' else n.inputs[1])
        return n.outputs['Value' if op=='LENGTH' else 'Vector']
    def sample(i,x,y):
        n=k.new('GeometryNodeSampleIndex',f'Original host ring vertex {i}',x,y);n.data_type='FLOAT_VECTOR';n.domain='POINT'
        k.feed(o.outputs['Geometry'],n.inputs['Geometry']);k.feed(original,n.inputs['Value']);n.inputs['Index'].default_value=i
        return n.outputs['Value']
    total=None
    for j,i in enumerate(ring):
        val=sample(i,-1100,200-j*148)
        total=val if total is None else vector('ADD',total,val,'Same native cross-section sum',-884,200-j*145)
    center=vector('SCALE',total,1./len(ring),'Actual native bark-ring center',-675,255)
    outerp=sample(outer,-1100,430)
    radial=vector('SUBTRACT',outerp,center,'Observed native outward bark vector',-475,365)
    inset=vector('SCALE',radial,.67,'First ring beneath actual bark, never floating',-286,480)
    base=vector('ADD',center,inset,'Rooted native incision point',-80,480)
    sep=k.new('ShaderNodeSeparateXYZ','Exit in branchward horizontal direction',-282,215)
    k.feed(radial,sep.inputs[0])
    flat=k.xyz(sep.outputs[0],sep.outputs[1],0.,'Native bough outward direction',-102,210)
    X=vector('NORMALIZE',flat,None,'Gentle outward reach',106,220)
    Y=vector('CROSS_PRODUCT',(0.,0.,1.),X,'Twig rightward normal',290,200)
    clock=k.new('GeometryNodeInputSceneTime','Original lifetime continues unchanged',-455,-200).outputs['Frame']
    grow=k.map(clock,(1015.,1320.),False,'One adult extension; retain early sapling',-230,-180)
    p=k.new('GeometryNodeInputPosition','Editable tapered stem in its local frame',124,-190).outputs['Position']
    v=k.new('ShaderNodeSeparateXYZ','Existing authored stem coordinates',326,-150);k.feed(p,v.inputs[0])
    xx=vector('SCALE',X,v.outputs['X'],'Stem reach based on actual moving host',508,290)
    yy=vector('SCALE',Y,v.outputs['Y'],'Slight graceful sidestep',508,0)
    zz=k.xyz(0.,0.,v.outputs['Z'],'Small relaxed upward bend',500,-195)
    xyz=vector('ADD',xx,yy,'Natural stem axis, not a horizontal rail',690,240)
    xyz=vector('ADD',xyz,zz,'Soft rise then tip release',805,40)
    e=vector('SCALE',xyz,grow,'Material grows out of the same living root',985,75)
    w=vector('ADD',base,e,'Transport across original branch sway',1175,380)
    n=k.new('GeometryNodeSetPosition','Real geometry following living branch',1420,540)
    k.feed(inp.outputs['Geometry'],n.inputs['Geometry']);k.feed(w,n.inputs['Position'])
    k.feed(n.outputs['Geometry'],out.inputs['Geometry'])
    return g

def generate(scene,parent,radius):
    verts=[];faces=[]
    for i in range(NS):
        u=i/(NS-1)
        x=LENGTH*u; y=.009*math.sin(math.pi*u)**2+.011*u*u
        z=.027*(1.-math.exp(-4.2*u))-.019*max(0.,(u-.73)/.27)**2
        r=float(np.interp(u,[0,.11,.24,.43,.60,.69,.82,1],
                          [min(.009,radius*.53),.0084,.0059,.00405,.00382,.00369,.00302,.0019]))
        for j in range(NR):
            a=2.*math.pi*j/NR
            taper=r*(1.+.018*math.sin(a*3.0+11.*u)+.012*math.sin(a+7.*u))
            verts.append((x,y+taper*math.cos(a),z+taper*math.sin(a)))
            if i:
                a0=(i-1)*NR+j; b0=(i-1)*NR+(j+1)%NR
                faces.append((a0,b0,b0+NR,a0+NR))
        # A slight first harmonic adds real bark asymmetry, but must not move
        # the anatomical ring center when the shoot first emerges.
        start=i*NR
        dy=sum(v[1]-y for v in verts[start:start+NR])/NR
        dz=sum(v[2]-z for v in verts[start:start+NR])/NR
        for j in range(start,start+NR):
            vx,vy,vz=verts[j]
            verts[j]=(vx,vy-dy,vz-dz)
    faces.append(tuple(reversed(range(NR))))
    faces.append(tuple(range((NS-1)*NR,NS*NR)))
    m=bpy.data.meshes.new(NAME); m.from_pydata(verts,[],faces);m.update()
    bark=next((a for a in parent.data.materials if a is not None),None)
    assert bark is not None
    m.materials.append(bark)
    for poly in m.polygons:poly.use_smooth=len(poly.vertices)==4
    uv=m.uv_layers.new(name='UVMap')
    for poly in m.polygons:
        for ix in poly.loop_indices:
            i=int(m.loops[ix].vertex_index)
            uv.data[ix].uv=(i%NR/NR,i//NR/(NS-1))
    c=bpy.data.collections.new(COLLECTION);scene.collection.children.link(c)
    twig=bpy.data.objects.new(NAME,m);c.objects.link(twig)
    twig['native_parent']=parent.name
    twig['habitat_check_only']=False
    for f,hidden in ((1,True),(1015,True),(1016,False),(1808,False)):
        twig.hide_render=twig.hide_viewport=hidden
        twig.keyframe_insert('hide_render',frame=f);twig.keyframe_insert('hide_viewport',frame=f)
    return twig

def author(args):
    src=Path(bpy.data.filepath)
    source_hash=sha(src)
    receipt=json.loads(args.crown_receipt.read_text())
    if args.live_native_audit:
        assert receipt['parent_sha256']==source_hash and len(receipt['native_geometry_readback'])==9
        assert not receipt.get('generated_sha256')
    else:
        assert receipt['generated_sha256']==source_hash
    assert CROWN in bpy.data.node_groups and GROUP not in bpy.data.node_groups and NAME not in bpy.data.objects
    assert COLLECTION not in bpy.data.collections
    scene=bpy.context.scene
    orig=(scene.frame_current,scene.frame_subframe)
    parent,ring,outer,before,after=pick_parent(scene)
    dg=bpy.context.evaluated_depsgraph_get()
    C,S,R,U=current_parent(parent,ring,outer,dg)
    twig=generate(scene,parent,R)
    modifier=twig.modifiers.new(GROUP,'NODES');modifier.node_group=build_attach(parent,ring,outer)
    proof=[]
    for f in FRAMES:
        dg=at(scene,f)
        if f<=1015:
            assert twig.hide_render and twig.hide_viewport,(f,'early twig visible')
            proof.append(dict(frame=f,visible=False))
            continue
        C,S,R,U=current_parent(parent,ring,outer,dg)
        q=get_points(twig.evaluated_get(dg).data)
        assert len(q)==NS*NR
        root=q[:NR].mean(0);tip=q[-NR:].mean(0)
        expected=C+.67*(S-C)
        d=float(np.linalg.norm(root-expected))
        assert d<3.e-6 and float((tip-root)@np.r_[unit(U[:2]),0.])>0.,(f,parent.name,d)
        bvh=BVHTree.FromObject(parent,dg,deform=True)
        hit,norm,_,dist=bvh.ray_cast(Vector(S+U*.025),Vector(-U),.055)
        assert hit is not None and norm is not None,(f,'parent bark not found')
        inset=float((np.asarray(hit)-root)@U)
        assert .001<inset<.030 and float(np.asarray(norm)@U)>.40,(f,parent.name,inset)
        assert not twig.hide_render and not twig.hide_viewport
        proof.append(dict(frame=f,visible=True,distance_to_native_calculated_root_m=d,
                          measured_inset_below_parent_bark_m=inset,grown_twig_span_m=float(np.linalg.norm(tip-root))))
        print('YOSHINO_REAL_TWIG_ROOT',f,parent.name,inset,flush=True)
    scene.frame_set(orig[0],subframe=orig[1])
    out=dict(yoshino_crown_source_sha256=source_hash,original_wood_host=parent.name,
             native_ring_indices=ring,native_ring_outward_vertex=outer,native_neighbour_rings=[before,after],
             new_woody_mesh=NAME,root_and_growth=proof,live_native_audit=args.live_native_audit,
             scope='One genuinely developed and bark-rooted late shoot; no perch or load claim before separate actual foot tests.')
    if args.write:
        dst=args.write.resolve()
        assert dst.suffix=='.blend' and dst!=src.resolve() and not dst.exists()
        bpy.context.preferences.filepaths.save_version=0
        assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,check_existing=False)
        out.update(generated=dst.name,generated_sha256=sha(dst),generated_bytes=dst.stat().st_size)
    with args.report.open('x') as h:json.dump(out,h,indent=2);h.write('\n')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--report',required=True,type=Path)
    p.add_argument('--crown-receipt',required=True,type=Path)
    p.add_argument('--live-native-audit',action='store_true')
    p.add_argument('--write',type=Path)
    author(p.parse_args(sys.argv[sys.argv.index('--')+1:]))
