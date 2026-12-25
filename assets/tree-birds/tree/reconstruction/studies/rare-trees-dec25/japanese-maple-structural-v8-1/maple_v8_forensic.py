"""Read-only exact native V7 source geometry + V8.1 integrated skin proof.
No Blender, file writes, new native, uploads or rendering."""
import sys,hashlib,json,struct,collections,runpy
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
def sha(b):return hashlib.sha256(b).hexdigest()
def load(p,d,helper,v7):
    assert sha(p.read_bytes())=='89d3d3ddeb3754b34eb299332d73e14178a568d82090f9338d1acb8cdd822e96'
    assert sha(d.read_bytes())=='d736387b4351199787e559cde7b13ef6c6ee1ee411cbbf667b8545fa3ec5892b'
    assert sha(helper.read_bytes())=='b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d'
    assert sha(v7.read_bytes())=='275e22fff5942cf7ed72a74814072051d5f52e370d8c1e2ed3ec433b66802ec2'
    api=runpy.run_path(str(v7),run_name='maple_v7_pure')
    m=runpy.run_path(str(helper),run_name='maple_readonly_parser');raw=m['decode'](p);assert sha(raw)=='9a5f17c93d3abc4f6e9e357dcc080d12505b4a5c0a9c87302e3305c289f3a4e4'
    B=list(m['blocks'](raw));dna=next(q for q in B if q[0]==b'DNA1');N,T,S,SS=m['sdna'](raw[dna[-2]:dna[-1]])
    idx=collections.defaultdict(list)
    for q in B:
        if q[2]:idx[q[2]].append(q)
    def ty(q):return T[SS[q[3]][0]]
    def ptr(i):return struct.unpack_from('<Q',raw,i)[0]
    def name(q):return raw[q[-2]+40:q[-2]+106].split(b'\0',1)[0].decode('utf8')
    def one(p,t):
        a=[q for q in idx[p]if ty(q)==t];assert a
        assert all(raw[q[-2]:q[-1]]==raw[a[0][-2]:a[0][-1]]for q in a)
        return a[0]
    def data(p,n):
        a=[q for q in idx[p]if q[0]==b'DATA'and q[1]==n];assert a and all(raw[q[-2]:q[-1]]==raw[a[0][-2]:a[0][-1]]for q in a);return raw[a[0][-2]:a[0][-1]]
    def text0(t):
        q=ptr(t[-2]+232);last=ptr(t[-2]+240);prev=0;lines=[];seen=set()
        while q:
            assert q not in seen;seen.add(q);x=one(q,'TextLine');assert x[1]==40 and ptr(x[-2]+8)==prev
            lp=ptr(x[-2]+16);n=struct.unpack_from('<i',raw,x[-2]+32)[0];a=[v for v in idx[lp]if v[0]==b'DATA'and v[1]>=n+1 and raw[v[-2]+n]==0];assert a;lines.append(raw[a[0][-2]:a[0][-2]+n]);prev=q;q=ptr(x[-2])
        assert prev==last;return b'\n'.join(lines)
    t=next(q for q in B if q[0]==b'TX\0\0'and name(q).startswith('TXMAPLE • exact provenance'))
    body=text0(t);assert sha(body)==api['PROVENANCE_TEXT_SHA'];j=json.loads(body);actual=j['original_authored_organ_order'];donor=json.loads(d.read_bytes());A=donor['stems']
    assert actual[:980]==[[a['id'],a['pa'],a['attach']]for a in A] and len(actual)==1040 and sha(json.dumps(actual,separators=(',',':')).encode())==api['FULL_ORDER_SHA']
    def mesh0(prefix):
        o=next(q for q in B if q[0]==b'OB\0\0'and name(q).startswith(prefix));me=one(ptr(o[-2]+392),'Mesh')
        v,e,f,l=struct.unpack_from('<4i',raw,me[-2]+240)
        la=one(ptr(me[-2]+1008),'CustomDataLayer');assert raw[la[-2]+32:la[-2]+100].split(b'\0',1)[0]==b'.corner_vert'
        fb=data(ptr(la[-2]+104),l*4);offs=data(ptr(me[-2]+256),4*(f+1));off=np.frombuffer(offs,dtype='<u4');assert np.all(np.diff(off)==4)
        faces=np.frombuffer(fb,dtype='<u4').reshape(-1,4).copy()
        return me,v,faces,fb,offs
    w,n,F,fb,offs=mesh0('OBAuthored living maple x980');assert n==51512 and len(F)==46912 and sha(fb)==api['CORNER_SHA']and sha(offs)==api['FACE_OFFSET_SHA']
    L=api['layout']([tuple(x)for x in F.tolist()],n,actual);assert sha(json.dumps(L,separators=(',',':')).encode())==api['ACTUAL_LAYOUT_SHA']
    key=one(ptr(w[-2]+224),'Key');q=ptr(key[-2]+264);last=ptr(key[-2]+272);prev=0;full=hashlib.sha256();tail=hashlib.sha256();poses=[]
    while q:
        k=one(q,'KeyBlock');assert k[1]==184 and ptr(k[-2]+8)==prev
        nm=raw[k[-2]+48:k[-2]+112].split(b'\0',1)[0].decode();assert struct.unpack_from('<i',raw,k[-2]+32)[0]==n
        a=data(ptr(k[-2]+40),n*12);full.update(nm.encode());full.update(a);tail.update(nm.encode());tail.update(a[49412*12:]);poses.append((nm,np.frombuffer(a,dtype='<f4').reshape(-1,3).astype('f8')));prev=q;q=ptr(k[-2])
    assert prev==last and len(poses)==15 and full.hexdigest()=='cb6539c03d97f8a356736beba40f7e6ad01e7cdfd8931ed1e15a21847355623f' and tail.hexdigest()==api['V4_APPEND_POSE_SHA']
    g,n,faces,fb,of=mesh0('OBRolling shaded loam');assert n==1444 and len(faces)==1369
    lay=one(ptr(g[-2]+264),'CustomDataLayer');assert raw[lay[-2]+32:lay[-2]+100].split(b'\0',1)[0]==b'position';a=data(ptr(lay[-2]+104),n*12);terrain=np.frombuffer(a,dtype='<f4').reshape(-1,3).astype('f8')
    return donor,actual,L,poses,terrain,faces,sha(a),sha(fb),api
def verify_source(p,d,helper,v7,skin):
    x=load(p,d,helper,v7);donor,ancestry,L,poses,terrain,F,th,fh,V7=x
    A=donor['stems'];g=skin.grade_function(terrain,F);D=V7['directions'](donor);adult=poses[-1][1];P=skin.build_plan(L,A,ancestry,donor['stations'],adult,D)
    poses_out=[];whole=hashlib.sha256();tail=hashlib.sha256()
    for nm,V in poses:
        frame=1 if nm=='Basis'else int(nm.split()[-1]);Z,q=skin.pose(P,L,A,V,adult,frame,g)
        seat=0.;all_seat=0.;witness=[]
        for i,gg in P['grafts'].items():
            n=L[i][1];j=gg['first_original_child_attachment']*(n-1);u=min(n-1,int(j));v=min(n-1,u+1);r=j-u
            a0=skin.centers(L,V,i);a1=skin.centers(L,Z,i);active=skin.chord(a0)/max(1e-12,gg['adult_child_chord'])
            e=float(np.linalg.norm((a1[u]-a0[u])*(1-r)+(a1[v]-a0[v])*r))
            all_seat=max(all_seat,e)
            if active>.01:seat=max(seat,e)
            if frame==88 and i in (88,195):
                off,n,s=L[i];assert V[off+2*s:off+4*s].astype('<f4').tobytes()==Z[off+2*s:off+4*s].astype('<f4').tobytes()and e==0.
                witness.append(dict(original_child=i,existing_parent=gg['parent'],original_interpolated_support_ring=j,source_active_fraction=active,actual_seat_delta_m=e,exact_original_two_support_rings=True))
        assert seat<1e-5 and all_seat<1e-7,(frame,seat,all_seat)
        a=Z.astype('<f4').tobytes();whole.update(nm.encode());whole.update(a);tail.update(nm.encode());tail.update(a[49412*12:51512*12])
        poses_out.append(dict(shape_key=nm,new_f32_sha256=sha(a),root_tip_highest_above_grade_m=q['actual_root_plate_tip_highest_above_grade_m'],root_highest_shoulder_m=q['actual_root_plate_highest_visible_shoulder_m'],smoothed_welds=q['smoothed_ring_weld_neighbourhoods'],max_active_graft_support_delta_m=seat,max_all_existing_graft_support_delta_m=all_seat,prior_failed_f88_actual_support_witnesses=witness))
    assert tail.hexdigest()==V7['V4_APPEND_POSE_SHA']
    required=[i for i,q in P['grafts'].items()if q['required_leader_redirect']];assert required==[6,14,15,23,26,171]
    weldleader=[i for i,q in P['welds'].items()if q['required_leader']];assert len(weldleader)==65
    topo=sha(json.dumps(P['faces'],separators=(',',':')).encode())
    return dict(scope='Pure actual V7 stored source skin topology and pose derivation. No native, raster or art acceptance.',exact_V7_clean_sha256=sha(p.read_bytes()),source_V7_pose_sha256='cb6539c03d97f8a356736beba40f7e6ad01e7cdfd8931ed1e15a21847355623f',source_ancestry_sha256=V7['FULL_ORDER_SHA'],source_old_appended_exact_pose_sha256=tail.hexdigest(),new_candidate_vertex_count=P['vertex_count'],new_candidate_used_vertices=P['used_vertices'],new_candidate_faces=len(P['faces']),new_candidate_edges=P['edge_count'],closed_no_boundary_edges=P['no_surface_boundary_edges'],new_candidate_topology_sha256=topo,all_65_leader_endons_welded=weldleader,all_6_actual_redirect_grafts=required,total_welded_pairs=len(P['welds']),total_true_side_grafts=len(P['grafts']),held_optional_overlapping_or_near_support=P['held_optional'],new_candidate_pose_bytes_sha256=whole.hexdigest(),source_terrain_position_sha256=th,source_terrain_corner_sha256=fh,actual_60_appended_original_face_rows_sha256=P['original_appended_face_rows_sha256'],actual_root_plate_connected_to_original_axis0=True,pose_observations=poses_out)
if __name__=='__main__':
    assert len(sys.argv)==6
    p,d,helper,v7,s=map(Path,sys.argv[1:]);import importlib.util
    spec=importlib.util.spec_from_file_location('maple_v8_skin',s);skin=importlib.util.module_from_spec(spec);spec.loader.exec_module(skin)
    print(json.dumps(verify_source(p,d,helper,v7,skin),sort_keys=True,indent=2))
