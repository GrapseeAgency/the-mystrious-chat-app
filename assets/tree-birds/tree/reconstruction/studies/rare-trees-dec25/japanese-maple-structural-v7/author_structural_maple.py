"""Japanese Maple structural V7, additive to exact Final Garden V5 native ancestry; V6 hold preserved.
Never launches or renders Blender. This is separately reviewed source; author only with assigned guard.
Existing source tree, growth clock, 3306 opposing leaf mounts and cameras remain intact.
"""
import hashlib,json,math,sys
from pathlib import Path
import numpy as np
MASTER_SHA="fb6bb918c1dc1f1ceffcc068078d0830ee2fa83c31fea318b7ebc754a7d72012"
DONOR_SHA="d736387b4351199787e559cde7b13ef6c6ee1ee411cbbf667b8545fa3ec5892b"
ROOT="1c73bbb2b483902c68e1709e"
PROVENANCE_TEXT_SHA="7ae70eeef73ff3965e8f4cff876325e63022702d96344625ad9bddd843ad4c06"
FULL_ORDER_SHA="ca5b5301cfac406678968454088f6216a4425446095128c2021afe662ebc14e0"
CORNER_SHA="eedcc9868f13de980ff7a746a075b41c437fc213dc550724d3ad3f5b039f9b75"
FACE_OFFSET_SHA="665d92a765e65dadf42638bdfbe8dce063c3b287ba28310c0992d76143af63e4"
ACTUAL_LAYOUT_SHA="d13072c82c3aaf39fbc3c9134bad0a9ae2e5814f0c3c1f0d15c59829ab43ca44"
OLD_POSE_COORD_SHA="03eaaa434d18c24a95b6cb19232b59e5ec868ab2acb3049c81026c260242f04e"
V4_APPEND_POSE_SHA="4c05a2fde8aa35012905d7fa393af5262efa74a8f2932ca00a5c9b8398a112f2"
ORIGINAL_N=980;FAN_N=60;ORIGINAL_V=49412
def sha(b):return hashlib.sha256(b).hexdigest()
def disksha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def smooth(x):
    x=np.clip(x,0.,1.);return x*x*(3-2*x)
def unique(seq,prefix):
    q=[x for x in seq if x.name.startswith(prefix)];assert len(q)==1,(prefix,len(q));return q[0]
def donor(path):
    b=Path(path).read_bytes();assert len(b)==1892260 and sha(b)==DONOR_SHA
    d=json.loads(b);assert d["rootId"]==ROOT and len(d["stems"])==980
    return d
def layout(polys,vertex_count,axes):
    """Infer actual final pose mesh ring runs, NEVER reuse old V3 vertex offsets."""
    out=[];vo=fo=0
    for i,a in enumerate(axes):
        assert fo<len(polys);f=polys[fo];assert len(f)==4 and f[0]==vo and f[1]==vo+1
        s=f[3]-vo;assert s in ((4,6,8)if i<ORIGINAL_N else (5,)) and f[2]==vo+s+1
        n=1
        while fo+s<=len(polys):
            j=n-1
            want=[(vo+j*s+k,vo+j*s+(k+1)%s,vo+(j+1)*s+(k+1)%s,vo+(j+1)*s+k)for k in range(s)]
            if polys[fo:fo+s]!=want:break
            fo+=s;n+=1
        assert n>=3,(i,n)
        if i>=ORIGINAL_N:assert n==7
        out.append((vo,n,s));vo+=n*s
    assert fo==len(polys) and vo==vertex_count,(fo,vo,len(polys),vertex_count)
    return out
def directions(d):
    out=[]
    for g in d["seedGroups"]:
        if g["kind"]!="root":continue
        p=np.asarray(g["p"],dtype='f8').reshape(-1,3);q=p[np.argmax(np.linalg.norm(p[:,[0,2]],axis=1))]
        r=math.hypot(q[0],q[2])
        if r<.008:continue
        a=math.atan2(-q[2],q[0])
        found=next((j for j,(t,_)in enumerate(out)if abs((a-t+math.pi)%math.tau-math.pi)<.36),None)
        if found is None:out.append((a,r))
        elif out[found][1]<r:out[found]=(a,r)
    assert 3<=len(out)<=8
    return sorted(out)
def getpts(k):
    q=np.empty(len(k.data)*3,dtype='f4');k.data.foreach_get('co',q);return q.reshape(-1,3).astype('f8')
def keydigest(o):
    h=hashlib.sha256()
    for k in o.data.shape_keys.key_blocks:h.update(k.name.encode());h.update(getpts(k).astype('<f4').tobytes())
    act=o.data.shape_keys.animation_data.action
    for c in act.fcurves:
        h.update(c.data_path.encode())
        for p in c.keyframe_points:h.update(repr((tuple(p.co),p.interpolation,tuple(p.handle_left),tuple(p.handle_right))).encode())
    for a in o.data.attributes:
        if a.domain=='POINT' and a.data_type=='FLOAT':
            v=np.empty(len(a.data),dtype='f4');a.data.foreach_get('value',v);h.update(a.name.encode());h.update(v.tobytes())
    return h.hexdigest()
def camera_digest(sc):
    w=[(o.name,tuple(x for row in o.matrix_world for x in row),o.data.type,o.data.lens,o.data.ortho_scale)for o in sc.objects if o.type=='CAMERA']
    return sha(json.dumps([sorted(w),[(m.name,m.frame,m.camera.name if m.camera else None)for m in sc.timeline_markers]],sort_keys=True).encode())
def rings(V,L,i):
    v,n,s=L[i];return V[v:v+n*s].reshape(n,s,3)
def rescale_ring(R,fac):
    p=R.mean(axis=0);Z=(R-p)*fac[:,None];return p+Z-Z.mean(axis=0)
def refine(V,L,A,D,frame):
    target=V.copy();centers=[rings(V,L,i).mean(axis=1)for i in range(len(L))]
    age=min(1.,max(0.,(frame-1)/347));grow=float(smooth((frame-48)/300))
    flares=collars=joins=0
    angles=np.asarray([a for a,r in D])
    for i,a in enumerate(A):
        R=rings(target,L,i);old=rings(V,L,i);C=centers[i]
        if a.get("leader") and grow>0:
            for j,(p,rr) in enumerate(zip(C,old)):
                h=max(0.,float(p[2]));w=float(1-smooth(h/.56))*grow
                if w<=0:continue
                radial=rr-p;q=np.arctan2(radial[:,1],radial[:,0])
                ribs=np.maximum(0.,np.cos(q[:,None]-angles[None,:]))**8
                fac=1+w*(.04+.16*np.max(ribs,axis=1))
                R[j]=rescale_ring(rr,fac);flares+=1
        if i==0:continue
        par=A[a["pa"]];c0=centers[a["pa"]]
        # Measured actual geometry, same donor parent. Modify only substantial attached branch sockets.
        radii=np.linalg.norm(old-C[:,None,:],axis=2).mean(axis=1);r0=radii[0]
        if r0<.0015:continue
        jmin=int(np.argmin(np.linalg.norm(c0-C[0],axis=1)))
        host=rings(target,L,a["pa"])[jmin];pr=np.linalg.norm(host-host.mean(axis=0),axis=1).mean()
        if not a.get("leader") and (par.get("leader") or a["depth"]<4) and np.linalg.norm(c0[jmin]-C[0])<max(.04,pr*1.4):
            maturation=float(smooth((age-a["birth"])/max(.045,a["duration"]*3)))
            for j in range(min(len(R),max(3,len(R)//2))):
                u=j/max(1,min(len(R),max(3,len(R)//2))-1)
                factor=1+.26*maturation*(1-float(smooth(u)))
                R[j]=rescale_ring(old[j],np.full(len(old[j]),factor));collars+=1
        # The donor's exact end-on leader continuations share a measured ring profile, not a cap.
        if a.get("leader") and par.get("leader") and abs(a["attach"]-1.)<1e-9 and len(R[0])==len(host):
            P=rings(target,L,a["pa"])[-1]
            if np.linalg.norm(P.mean(axis=0)-C[0])<5e-5 and age>=a["birth"] and np.linalg.norm(P-P.mean(axis=0),axis=1).mean()>1e-6:
                s=len(P);z=P-P.mean(axis=0);o=old[0]-C[0]
                opts=[np.roll(q,k,axis=0)for q in (z,z[::-1])for k in range(s)]
                best=min(opts,key=lambda q:np.sum((q-o)**2))
                w=float(smooth((age-a["birth"])/max(a["duration"],.003)))
                # Keep original axis center, avoid moving any leaf or support station.
                R[0]=C[0]+(1-w)*(R[0]-C[0])+w*best;joins+=int(w>.98)
    err=max(np.max(np.linalg.norm(rings(target,L,i).mean(axis=1)-centers[i],axis=1))for i in range(len(L)))
    assert err<2e-7 and np.isfinite(target).all()
    return target,dict(frame=frame,root_flared_rings=flares,branch_collar_rings=collars,matched_leader_continuations=joins,maximum_axial_center_delta_m=float(err))
def root_surface(V,L,D,frame,grade):
    C=rings(V,L,0)[0].mean(axis=0);o=rings(V,L,0)[0];R=float(np.linalg.norm(o-C,axis=1).mean())
    g=float(smooth((frame-26)/322));vs=[];fs=[];contacts=[];S=16;N=16
    for a,donor_r in D:
        direction=np.array((math.cos(a),math.sin(a),0.));side=np.array((-math.sin(a),math.cos(a),0.))
        reach=max(.0001,R*(2.1+17.*donor_r)*g);base=len(vs)
        for j in range(N):
            u=j/(N-1);pt=C+direction*(R*.36+reach*u)+side*(.045*reach*math.sin(2.7*u))
            r=R*g*(.42*(1-u)**1.55+.017);z=grade(float(pt[0]),float(pt[1]))
            pt[2]=z+R*g*(.22*(1-u)**1.4-.13*u*u)
            for k in range(S):
                t=k*math.tau/S;vs.append(tuple(pt+r*(math.cos(t)*side+np.array((0.,0.,.78*math.sin(t))))))
            if j==N-1:contacts.append(float(pt[2]+r*.78-z))
        for j in range(N-1):
            for k in range(S):fs.append((base+j*S+k,base+j*S+(k+1)%S,base+(j+1)*S+(k+1)%S,base+(j+1)*S+k))
        fs.extend((tuple(base+k for k in range(S-1,-1,-1)),tuple(base+(N-1)*S+k for k in range(S))))
    assert max(contacts)<1e-6
    return np.asarray(vs,dtype='f4'),fs,contacts
def native_pose_hashes(w):
    whole=hashlib.sha256();tail=hashlib.sha256()
    for k in w.data.shape_keys.key_blocks:
        v=getpts(k).astype('<f4');whole.update(k.name.encode());whole.update(v.tobytes());tail.update(k.name.encode());tail.update(v[ORIGINAL_V:].tobytes())
    return whole.hexdigest(),tail.hexdigest()
def authority(bpy,d,original=False):
    w=unique(bpy.data.objects,"Authored living maple x980")
    leaf=unique(bpy.data.objects,"Opposite leaf pairs · authored mounts")
    text=unique(bpy.data.texts,"MAPLE • exact provenance")
    payload=text.as_string();assert sha(payload.encode('utf8'))==PROVENANCE_TEXT_SHA
    provenance=json.loads(payload);actual=provenance["original_authored_organ_order"]
    expect=[[a["id"],a["pa"],a["attach"]]for a in d["stems"]]
    assert len(actual)==ORIGINAL_N+FAN_N and actual[:ORIGINAL_N]==expect and provenance["root"]==ROOT
    assert sha(json.dumps(actual,separators=(',',':')).encode())==FULL_ORDER_SHA
    assert len({a[0]for a in actual})==len(actual) and all(0<=a[1]<i and a[0].startswith("new-maple-fan-")for i,a in enumerate(actual[ORIGINAL_N:],ORIGINAL_N))
    assert provenance["wood_vertices"]==51512 and provenance["leaf_instances"]==3306 and provenance["inputs"]["scaffold_rig_sha"]==DONOR_SHA
    assert len(w.data.vertices)==51512 and len(w.data.polygons)==46912 and len(w.data.shape_keys.key_blocks)==15
    assert len(leaf.data.vertices)==3306 and len(leaf.data.shape_keys.key_blocks)==27
    assert w.matrix_world.is_identity and leaf.matrix_world.is_identity
    assert len(w.modifiers)==1 and w.modifiers[0].node_group.name=="Natural common stem/leaf wind"
    polys=[tuple(f.vertices)for f in w.data.polygons]
    assert all(len(f)==4 for f in polys)
    assert sha(np.asarray(polys,dtype='<u4').reshape(-1).tobytes())==CORNER_SHA
    assert sha(np.arange(0,4*(len(polys)+1),4,dtype='<u4').tobytes())==FACE_OFFSET_SHA
    L=layout(polys,len(w.data.vertices),actual)
    assert sha(json.dumps(L,separators=(',',':')).encode())==ACTUAL_LAYOUT_SHA
    assert L[ORIGINAL_N][0]==ORIGINAL_V and sum(s*(n-1)for _,n,s in L[:ORIGINAL_N])==45112
    assert all(n==len(a["ring"]) and s==(8 if a.get("leader")else 6 if a["size"]>.006 else 4)for (off,n,s),a in zip(L[:ORIGINAL_N],d["stems"]))
    assert L[-1][0]+L[-1][1]*L[-1][2]==51512
    whole,tail=native_pose_hashes(w)
    assert tail==V4_APPEND_POSE_SHA
    if original:assert whole==OLD_POSE_COORD_SHA
    return w,leaf,L
def author(bpy,d,out,receipt):
    from mathutils import Vector
    p=Path(bpy.data.filepath);assert p.is_file()and disksha(p)==MASTER_SHA and not out.exists() and not receipt.exists()
    w,leaf,L=authority(bpy,d,original=True);sc=bpy.context.scene;before_leaves=keydigest(leaf);before_camera=camera_digest(sc)
    old=unique(bpy.data.objects,"Root collar · source compass");assert not old.hide_render
    terrain=unique(bpy.data.objects,"Rolling shaded loam");assert terrain.matrix_world.is_identity
    def grade(x,y):
        hit,co,normal,face=terrain.ray_cast(Vector((x,y,4.)),Vector((0.,0.,-1.)),distance=12.)
        assert hit,(x,y);return float(co.z)
    D=directions(d);A=d["stems"];keys=list(w.data.shape_keys.key_blocks);profiles=[];newroots=[];topo=None;checks=[]
    for k in keys:
        f=1 if k.name=="Basis" else int(k.name.split()[-1]);V=getpts(k)
        Z,r=refine(V,L[:ORIGINAL_N],A,D,f)
        assert Z[ORIGINAL_V:].astype('<f4').tobytes()==V[ORIGINAL_V:].astype('<f4').tobytes()
        r['actual_original_f32_vertices_changed']=int(np.count_nonzero(np.any(Z[:ORIGINAL_V].astype('<f4')!=V[:ORIGINAL_V].astype('<f4'),axis=1)))
        k.data.foreach_set('co',Z.astype('f4').reshape(-1));profiles.append(r)
        Q,F,contact=root_surface(Z,L[:ORIGINAL_N],D,f,grade)
        assert topo is None or topo==F;topo=F;newroots.append(Q);checks.append(dict(frame=f,highest_root_tip_above_soil_m=max(contact)))
    assert profiles[-1]["root_flared_rings"]>0 and profiles[-1]["branch_collar_rings"]>0 and profiles[-1]["matched_leader_continuations"]>=20
    m=bpy.data.meshes.new("Revised planted radial roots · same f74 compass")
    m.from_pydata(newroots[0].tolist(),[],topo);m.update();m.materials.append(w.data.materials[0])
    for f in m.polygons:f.use_smooth=len(f.vertices)==4
    o=bpy.data.objects.new(m.name,m);w.users_collection[0].objects.link(o);o["native_parent_root_id"]=ROOT;o["actual_seed_root_directions"]=len(D)
    o.shape_key_add(name="Basis")
    for oldkey,Q in zip(keys[1:],newroots[1:]):
        k=o.shape_key_add(name=oldkey.name,from_mix=False);k.data.foreach_set("co",Q.reshape(-1))
    o.data.shape_keys.animation_data_create();o.data.shape_keys.animation_data.action=w.data.shape_keys.animation_data.action
    mod=o.modifiers.new(w.modifiers[0].name,"NODES");mod.node_group=w.modifiers[0].node_group
    old.hide_render=True;old.hide_viewport=True
    assert keydigest(leaf)==before_leaves and camera_digest(sc)==before_camera
    after_pose,after_tail=native_pose_hashes(w);assert after_tail==V4_APPEND_POSE_SHA and after_pose!=OLD_POSE_COORD_SHA
    proof=dict(scope="Additive Japanese Maple source; native pose/source verification only, no visual completion",parent_sha256=MASTER_SHA,donor_sha256=DONOR_SHA,stable_axes=len(L),refined_donor_axes=ORIGINAL_N,untouched_v4_fan_axes=FAN_N,untouched_v4_pose_sha256=after_tail,source_provenance_text_sha256=PROVENANCE_TEXT_SHA,complete_ancestry_sha256=FULL_ORDER_SHA,corner_vertex_sha256=CORNER_SHA,actual_ring_layout_sha256=ACTUAL_LAYOUT_SHA,original_native_pose_coordinates_sha256=OLD_POSE_COORD_SHA,revised_native_pose_coordinates_sha256=after_pose,mesh_ring_counts=[n for _,n,_ in L],root_directions=D,poses=profiles,root_ground=checks,leaves_sha256=before_leaves,cameras_sha256=before_camera,revised_wood_sha256=keydigest(w),new_root_sha256=keydigest(o),unchanged_leaf_mounts=3306,unchanged_leaf_shape_keys=27,old_flare_hidden=old.name)
    bpy.data.texts.new("MAPLE · Structural V7 proof").write(json.dumps(proof,sort_keys=True))
    assert not bpy.utils.blend_paths(absolute=False,packed=False)
    bpy.context.preferences.filepaths.save_version=0
    assert bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,check_existing=False)=={"FINISHED"}
    proof.update(native_sha256=disksha(out),native_bytes=out.stat().st_size)
    with receipt.open("x")as f:json.dump(proof,f,indent=2);f.write("\n")
def verify(bpy,d,receipt):
    w,leaf,L=authority(bpy,d);sc=bpy.context.scene
    proof=json.loads(bpy.data.texts["MAPLE · Structural V7 proof"].as_string());assert proof["parent_sha256"]==MASTER_SHA and proof["donor_sha256"]==DONOR_SHA
    root=unique(bpy.data.objects,"Revised planted radial roots");old=bpy.data.objects[proof["old_flare_hidden"]]
    assert old.hide_render and old.hide_viewport and root["native_parent_root_id"]==ROOT
    assert root.data.shape_keys.animation_data.action==w.data.shape_keys.animation_data.action and root.modifiers[0].node_group==w.modifiers[0].node_group
    assert keydigest(leaf)==proof["leaves_sha256"] and camera_digest(sc)==proof["cameras_sha256"]
    assert keydigest(w)==proof["revised_wood_sha256"] and keydigest(root)==proof["new_root_sha256"]
    whole,tail=native_pose_hashes(w);assert whole==proof['revised_native_pose_coordinates_sha256'] and tail==proof['untouched_v4_pose_sha256']==V4_APPEND_POSE_SHA
    assert proof['complete_ancestry_sha256']==FULL_ORDER_SHA and proof['actual_ring_layout_sha256']==ACTUAL_LAYOUT_SHA and proof['stable_axes']==1040 and proof['untouched_v4_fan_axes']==60
    from mathutils import Vector
    terrain=unique(bpy.data.objects,"Rolling shaded loam");obs=[]
    def grade(x,y):
        hit,co,normal,face=terrain.ray_cast(Vector((x,y,4.)),Vector((0.,0.,-1.)),distance=12.)
        assert hit;return float(co.z)
    original_frame=sc.frame_current
    for f in (40,112,280,366,484,624,720):
        sc.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();rw=root.evaluated_get(dg);ww=w.evaluated_get(dg);rm=rw.to_mesh();wm=ww.to_mesh()
        try:
            assert len(rm.vertices)==len(root.data.vertices) and len(wm.vertices)==len(w.data.vertices)
            C=sum((v.co for v in list(wm.vertices)[:L[0][2]]),Vector((0,0,0)))/L[0][2]
            radius=max((v.co-C).length for v in list(wm.vertices)[:L[0][2]])
            tip=-1.;seat=0.
            for j in range(int(root["actual_seed_root_directions"])):
                i=j*16*16;end=i+15*16
                p=sum((v.co for v in list(rm.vertices)[i:i+16]),Vector((0,0,0)))/16
                seat=max(seat,math.hypot(p.x-C.x,p.y-C.y)-radius)
                for v in list(rm.vertices)[end:end+16]:
                    z=v.co;tip=max(tip,z.z-grade(z.x,z.y))
            assert tip<.004 and seat<.004,(f,tip,seat)
            obs.append(dict(frame=f,maximum_root_endpoint_above_grade_m=tip,maximum_radial_root_socket_outside_bole_m=seat))
        finally:rw.to_mesh_clear();ww.to_mesh_clear()
    sc.frame_set(original_frame)
    result=dict(proof,independent_reopen=True,root_season_and_age_native_readback=obs,native_sha256=disksha(bpy.data.filepath),native_bytes=Path(bpy.data.filepath).stat().st_size)
    with receipt.open("x")as f:json.dump(result,f,indent=2);f.write("\n")
if __name__=="__main__":
    import bpy
    mode,donor_path,*args=sys.argv[sys.argv.index("--")+1:];d=donor(donor_path)
    if mode=="author":assert len(args)==2;author(bpy,d,Path(args[0]),Path(args[1]))
    elif mode=="verify":assert len(args)==1;verify(bpy,d,Path(args[0]))
    else:raise ValueError("unknown exact mode")
