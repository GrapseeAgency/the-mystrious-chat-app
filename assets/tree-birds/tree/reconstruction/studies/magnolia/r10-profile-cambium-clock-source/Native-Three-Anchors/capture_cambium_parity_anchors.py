"""Authorized native-only probe: three true post-stack Profile samples, no playback/render."""
import array
import hashlib
import json
import math
import os
from pathlib import Path
import struct
import sys
import time
import zipfile
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

MASTER='9f25761bc645c631be460fcfbd079863273f24b2512f6dea591a36654ef557b7'
CAMBIUM='17b9c87b2d4b52a317857386a8f316a7a53610d930adaf2d2c8baf69134e7ce7'
SCENE='04 • Anuxeve | Light-trained form'
ROOT=[-1.,8.742277657347586e-8,0.,0.,-8.742277657347586e-8,-1.,0.,0.,0.,0.,1.,-0.04399999976158142,0.,0.,0.,1.]
FRAMES=(3430,3473,3516)
OWNERS=('main-stem','first-bough')
ROLES={'main-stem':('P / trunk','trunk','soil','OBJECT','Imprint | Silver Skin • living bark'),
       'first-bough':('P / trunk-0','trunk-0','trunk','DATA','Silver Skin • living bark')}
MAX_TRI=50000
MAX_PAIRS=150000
MAX_ACTOR_ROWS=80000
CAP=12*1024**2
DECODED=24*1024**2
EPS=1e-6
T0=time.monotonic()

def require(x,msg):
    if not x:raise RuntimeError(msg)
def sha(x):return hashlib.sha256(x).hexdigest()
def digest(p):
    with p.open('rb') as z:return hashlib.file_digest(z,'sha256').hexdigest()
def encoded(x):return (json.dumps(x,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n').encode()
def matrix(m):
    out=[float(x) for row in m for x in row]
    require(len(out)==16 and all(map(math.isfinite,out)),'non-finite matrix')
    return out
def label(i):
    if i is None:return None
    require(i.original.library is None,'external datablock')
    return i.original.name_full
def phase(p, frame=0, **values):
    print("CAMBIUM_ANCHOR_PHASE "+encoded({'phase':p,'frame':frame,'elapsed_s':round(time.monotonic()-T0,3),**values}).decode().strip(),flush=True)
def vector_stream(c, attr, w, t):
    require(len(c)*w*4<=DECODED and len(c)>0,'attribute count cap/empty')
    a=array.array(t,[0])*(len(c)*w)
    require(a.itemsize==4,'RNA format')
    c.foreach_get(attr,a)
    if t=='f':require(all(math.isfinite(x) for x in a),'non-finite float stream')
    if sys.byteorder!='little':a.byteswap()
    return a.tobytes()
def unpack(b,t='f'):return struct.unpack('<'+str(len(b)//4)+t,b)
def rows(v,width):return [v[i:i+width] for i in range(0,len(v),width)]
def archive_pin(path):
    require(path.stat().st_size==136649 and digest(path)==CAMBIUM,'wrong exact cambium package')
    with zipfile.ZipFile(path) as z:
        require(len(z.namelist())==13 and sum(q.file_size for q in z.infolist())==263118,'cambium record bound')
        s=json.loads(z.read('channel.json'))
        require(s['schema']=='magnolia-r10-profile-two-owner-absolute-cambium-source-v1' and s['scene']==SCENE
                and s['archive_binding']['master_sha256']==MASTER and s['clock']=={'fps':30,'fps_base':1,'first_frame':1,'last_frame':9904}
                and tuple(sorted(s['owners']))==tuple(sorted(OWNERS)),'cambium binding')
        return s

def authored(obj, q, key):
    require(label(obj)==q['owner'] and obj.parent and label(obj.parent)==q['parent'] and label(obj.data)==q['mesh'],'owner/source mesh/parent')
    k=obj.data.shape_keys
    require(label(k)==q['key'] and not k.use_relative and len(k.key_blocks)==24,'absolute key identity')
    for b,t in zip(k.key_blocks,q['stored_key_blocks']):
        require(b.name==t['name'] and len(b.data)==q['counts']['vertices'],'authored key-block binding')
        # Blender RNA exposes absolute key timing in 100× the saved SDNA position.
        # The independently pinned eval_time handles below are compared byte-exact,
        # so no RNA timing conversion is needed for the exported parity anchors.
    ad=k.animation_data; clock=q['continuous_clock']
    require(ad and ad.action and label(ad.action)==clock['action'] and not ad.drivers and not ad.nla_tracks,'authored clock wrapper')
    fc=[f for f in ad.action.fcurves if f.data_path=='eval_time' and f.array_index==0]
    require(len(fc)==1 and not fc[0].modifiers and len(fc[0].keyframe_points)==72,'authored FCurve')
    modes={2:'BEZIER'}
    for bp,c in zip(fc[0].keyframe_points,clock['curves']['eval_time']['keys']):
        ref=struct.unpack('<9f',bytes.fromhex(c['vec3x3_f32le']))
        require(tuple(bp.handle_left)==ref[:2] and tuple(bp.co)==ref[3:5] and tuple(bp.handle_right)==ref[6:8] and bp.interpolation==modes[c['interpolation']],'authored key/handles mismatch')
    want=[z['name'] for z in q['operative_stack']]
    require([m.name for m in obj.modifiers]==want and all(m.show_viewport for m in obj.modifiers),'source modifier order/enablement')
    for mo,mr in zip(obj.modifiers,q['operative_stack']):
        if 'node_group' in mr:
            require(mo.type=='NODES' and label(mo.node_group)==mr['node_group'],'original modifier node group')
        else:
            require(mo.type=='SUBSURF' and dict(levels=mo.levels,renderLevels=mo.render_levels)==mr['levels'],'authored viewport/render subdiv')
    return fc[0]

def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,s):return tuple(x*s for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def segment_interior(a,b,x,y,z):
    d=sub(b,a);e=sub(y,x);f=sub(z,x);h=cross(d,f);det=dot(e,h)
    scale=math.sqrt(dot(d,d)*dot(e,e)*dot(f,f))
    if scale==0 or abs(det)<=scale*1e-10:return None
    s=sub(a,x);u=dot(s,h)/det;q=cross(s,e);v=dot(d,q)/det;t=dot(f,q)/det
    if min(u,v,1-u-v,t,1-t)<=EPS:return None
    return (t,u,v,add(a,mul(d,t)))

def seat(stem,bough):
    v,T,_=stem; w,U,mark=bough
    B=BVHTree.FromPolygons(v,T,all_triangles=True,epsilon=0)
    pairs=set()
    # Bound each native overlap call before allocating its result. Only branch
    # triangles with positive original heel weight at a corner can qualify.
    active=[j for j,u in enumerate(U) if any(mark[k]>0 for k in u)]
    for off in range(0,len(active),8):
        ii=active[off:off+8]
        H=BVHTree.FromPolygons(w,[U[j] for j in ii],all_triangles=True,epsilon=0)
        hits=B.overlap(H)
        require(len(hits)<=8*MAX_TRI,'seat overlap chunk cap')
        pairs.update((i,ii[j]) for i,j in hits)
        require(len(pairs)<=MAX_PAIRS,'seat candidate-pair cap')
    proper=heel=0; evidence=[]
    for i,j in sorted(set(pairs)):
        t=T[i];u=U[j];a=[v[k] for k in t];b=[w[k] for k in u]
        hit=False;hit_heel=False;example=None
        for bough_edge in (False,True):
            edges=b if bough_edge else a
            target=a if bough_edge else b
            for k in range(3):
                g=(k+1)%3;h=segment_interior(edges[k],edges[g],*target)
                if h is None:continue
                p,x,y,xyz=h;hit=True
                weight=((1-p)*mark[u[k]]+p*mark[u[g]]) if bough_edge else ((1-x-y)*mark[u[0]]+x*mark[u[1]]+y*mark[u[2]])
                if weight>0:
                    hit_heel=True
                    if example is None:example={'stem_triangle':i,'bough_triangle':j,'source_edge_on_bough':bough_edge,
                       'source_triangle_edge':k,'edge_parameter':p,'target_barycentric':[1-x-y,x,y],
                       'world_xyz_m':xyz,'interpolated_native_heel':weight}
        proper+=hit;heel+=hit_heel
        if example is not None and len(evidence)<12:evidence.append(example)
    positive=[k for k,x in enumerate(mark) if x>0]
    near=[]
    for k in positive:
        point,_,stem_id,d=B.find_nearest(Vector(w[k]))
        if point is not None and math.isfinite(d):near.append((float(d),k,int(stem_id)))
    return {'bvh_candidate_pairs_on_heel_weighted_triangles':len(pairs),'strict_triangle_crossing_pairs':proper,'strict_crossing_pairs_in_positive_native_heel_field':heel,
        'positive_heel_vertices':len(positive),'sampled_min_heel_vertex_to_stem_surface_m':min(near)[0] if near else None,
        'witnesses':evidence,'strict_witness':bool(heel),
        'scope':'Actual surface crossings only. No welded union, physical-load proof, or zero-gap inference if no strict crossing. Nearest values sample positive-heel vertices only.'}

def run():
    argv=sys.argv[sys.argv.index('--')+1:]
    require(len(argv)==3 and not bpy.data.filepath and bpy.app.version==(4,3,2),'authorized factory runtime only')
    source,auth,out=map(Path,argv); partial=out.with_suffix(out.suffix+'.partial')
    require(not out.exists() and not partial.exists(),'private target exists')
    require(source.stat().st_size==103964138 and digest(source)==MASTER,'wrong original')
    S=archive_pin(auth)
    phase('load_begin')
    require(bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=True,use_scripts=False)=={'FINISHED'},'read original failed')
    phase('load_end')
    sc=bpy.data.scenes[SCENE];bpy.context.window.scene=sc
    require(bpy.context.view_layer.name=='ViewLayer' and sc.render.fps==30 and sc.render.fps_base==1. and sc.unit_settings.scale_length==1.,'Profile layer/clock/units')
    direct={k:sc.objects.get(ROLES[k][0]) for k in OWNERS}
    require(all(direct.values()),'authored direct owners missing')
    clocks={k:authored(direct[k],S['owners'][k],k) for k in OWNERS}
    md={'schema':'magnolia-profile-cambium-native-parity-anchors-v1','scene':SCENE,'view_layer':'ViewLayer','depsgraph':'VIEWPORT','master_sha256':MASTER,
        'authored_cambium_source_sha256':CAMBIUM,'authored_cambium_source_commit':'c615a0c6901223646081ae890f409d2c554ff9b4','samples':[],'frames_are_not_continuous_playback':True}
    decoded=0
    with zipfile.ZipFile(partial,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as pack:
        def write(p,b):
            nonlocal decoded
            decoded+=len(b);require(decoded<=DECODED,'expanded output cap')
            pack.writestr(p,b);require(pack.fp.tell()<=CAP,'packed output cap')
            return {'path':p,'bytes':len(b),'sha256':sha(b)}
        anchors_local={k:[] for k in OWNERS}
        for f in FRAMES:
            phase('frame_begin',f);sc.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
            require(dg.mode=='VIEWPORT' and sc.frame_current==f,'exact native frame/depsgraph')
            vals={k:float(direct[k].data.shape_keys.evaluated_get(dg).eval_time) for k in OWNERS}
            for k in OWNERS:
                require(vals[k]==float(clocks[k].evaluate(f)) and math.isfinite(vals[k]),'live evaluated clock not original saved FCurve')
                require({3430:vals[k]==50.,3473:50.<vals[k]<60.000003814697266,3516:vals[k]==60.000003814697266}[f],'unexpected live clock phase')
            require(vals['main-stem']==vals['first-bough'],'source clock desynchronized')
            phase('depsgraph_ready',f,eval_time=vals['main-stem'])
            cam=sc.camera.evaluated_get(dg);r=sc.render
            require(label(cam)=='Grove • full profile' and cam.data.type=='ORTHO' and [r.resolution_x,r.resolution_y]==[752,1482],'original camera identity')
            sample={'frame':f,'authored_eval_time':vals,'camera':{'name':label(cam),'raster':[752,1482],'world_matrix':matrix(cam.matrix_world),
              'projection_matrix':matrix(cam.calc_matrix_camera(dg,x=r.resolution_x,y=r.resolution_y,scale_x=r.pixel_aspect_x,scale_y=r.pixel_aspect_y))},'owners':{}}
            solids={}
            for i,it in enumerate(dg.object_instances):
                require(i<MAX_ACTOR_ROWS,'direct actor walk cap')
                if it.is_instance:continue
                ob=it.object
                k=next((key for key,n in ROLES.items() if ob.original==direct[key]),None)
                if k is None:continue
                require(k not in solids and it.show_self and ob.visible_camera and not ob.hide_render and not ob.hide_viewport and ob.type=='MESH','selected owner not unique/visible')
                want=ROLES[k];require((label(ob),ob.original.get('V67 ID'),ob.original.get('support'))==want[:3],'original actor/support ID')
                mat=[(s.link,label(s.material)) for s in ob.material_slots];require(mat==[want[3:]],'unexpected evaluated source role')
                w=matrix(it.matrix_world);require(w==ROOT,'selected owner world not exact original Profile')
                m=ob.data;require(ob.is_evaluated and m is not None,'evaluated geometry required')
                m.calc_loop_triangles(); nt=len(m.loop_triangles)
                require(0<nt<=MAX_TRI and 0<len(m.vertices)<=MAX_TRI and 0<len(m.loops)<=MAX_TRI*4,'two-owner geometry cap')
                body={}
                def n(key,col,prop,width,t):
                    b=vector_stream(col,prop,width,t);body[key]=write(f'{f}/{k}/{key}',b);return b
                c=n('corner-vertex.i32',m.loops,'vertex_index',1,'i')
                n('corner-edge.i32',m.loops,'edge_index',1,'i')
                n('edge-vertices.i32',m.edges,'vertices',2,'i')
                n('face-loop-start.i32',m.polygons,'loop_start',1,'i')
                n('face-loop-total.i32',m.polygons,'loop_total',1,'i')
                role=n('face-role.i32',m.polygons,'material_index',1,'i')
                require(set(unpack(role,'i'))=={0},'evaluated role membership mismatch')
                v=n('position.f32',m.vertices,'co',3,'f')
                tc=n('triangle-corner.i32',m.loop_triangles,'loops',3,'i');n('triangle-face.i32',m.loop_triangles,'polygon_index',1,'i')
                require(len(m.corner_normals)==len(m.loops),'corner normals')
                n('corner-normal.f32',m.corner_normals,'vector',3,'f')
                uv=[]
                for j,t in enumerate(m.uv_layers):
                    require(len(t.uv)==len(m.loops),'UV not exact original corner domain')
                    fn=f'uv-{j}.f32';n(fn,t.uv,'vector',2,'f');uv.append([t.name,fn])
                heal=None
                if k=='first-bough':
                    h=m.attributes.get('The heel')
                    require(h is not None and h.domain=='POINT' and h.data_type=='FLOAT' and len(h.data)==len(m.vertices),'native heel field missing')
                    heal=unpack(n('heel-native.f32',h.data,'value',1,'f'))
                scalar_positions=unpack(v)
                anchors_local[k].append(scalar_positions)
                local=rows(scalar_positions,3)
                world=[tuple(sum(w[4*i+j]*x[j] for j in range(3))+w[4*i+3] for i in range(3)) for x in local]
                cv=unpack(c,'i'); tris=rows(tuple(cv[j] for j in unpack(tc,'i')),3)
                require(all(0<=i<len(world) for t in tris for i in t),'triangle vertex indices')
                solids[k]=(world,tris,heal)
                stable_keys=('corner-vertex.i32','corner-edge.i32','edge-vertices.i32','face-loop-start.i32','face-loop-total.i32','face-role.i32','triangle-corner.i32','triangle-face.i32')
                sample['owners'][k]={'original':want[:3],'effective_slots':mat,'world_matrix':w,'prototype_streams':body,'uv_layers':uv,
                     'native_counts':[len(world),len(m.polygons),len(m.loops),nt],'ordered_topology_and_role_sha256':sha(encoded({j:body[j]['sha256'] for j in stable_keys}))}
                if len(solids)==2:break
            require(set(solids)==set(OWNERS),'evaluated owner missing')
            sample['seat']=seat(solids['main-stem'],solids['first-bough'])
            md['samples'].append(sample)
            phase('seat_complete',f,triangles=sum(len(x[1]) for x in solids.values()),strict_heel_pairs=sample['seat']['strict_crossing_pairs_in_positive_native_heel_field'])
            del solids
        md['same_ordered_topology_and_roles_on_all_three_samples']={k:len({x['owners'][k]['ordered_topology_and_role_sha256'] for x in md['samples']})==1 for k in OWNERS}
        midpoint={}
        for k in OWNERS:
            if not md['same_ordered_topology_and_roles_on_all_three_samples'][k]:
                midpoint[k]={'available':False,'reason':'ordered topology or roles changed; do not align or reindex'}
                continue
            a,b,c=anchors_local[k]
            require(len(a)==len(b)==len(c),'position array parity')
            d=[math.sqrt(sum((b[x]-(a[x]+c[x])*.5)**2 for x in range(i,i+3))) for i in range(0,len(a),3)]
            midpoint[k]={'available':True,'native_vs_linear_endpoint_half_lerp_max_m':max(d),
                         'native_vs_linear_endpoint_half_lerp_rms_m':math.sqrt(sum(x*x for x in d)/len(d)),
                         'scope':'Diagnostic against f3473 at the exact halfway timestamp; interpolated coordinates are never emitted.'}
        md['midpoint_diagnostic']=midpoint
        md['strict_native_heel_crossing_on_all_three_samples']=all(x['seat']['strict_witness'] for x in md['samples'])
        md['motion_admission']='HOLD: three independent evaluated anchors only; no continuous topology/contact guarantee or playback export'
        write('anchors.json',encoded(md))
    require(partial.stat().st_size<=CAP,'final pack cap')
    with zipfile.ZipFile(partial) as z:require(z.testzip() is None,'archive CRC')
    os.link(partial,out);partial.unlink()
    phase('sealed',bytes=out.stat().st_size)
if __name__=='__main__':run()
