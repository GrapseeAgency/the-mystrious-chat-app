"""Maple V9 understory source-only. Curve the exact original small nearby blade
stations; do not place arbitrary new grass, obscure tree, or alter prior ground.
All far source triangle coordinates/indices remain identical.
"""
import math,hashlib,collections
import numpy as np
OLD_VERTEX_SHA='45093fc740e005d846361effd20f6e63e9ea2b53c7673e017de339e3bfa2522e'
OLD_CORNERS_SHA='3639478807d0242e96119f493c6d9acba4e214c2ebad41f146a2412ac9a357c5'
OLD_OFFSETS_SHA='21906e3ee002ace3259f96177fcc09eaa41071f7f97b5cd656c185f079893943'
def H(b):return hashlib.sha256(b).hexdigest()
def faces_hash(f):return H(b''.join(np.asarray((len(q),*q),dtype='<u4').tobytes()for q in f))
def plant(V,F):
    V=np.asarray(V,dtype='f4').reshape(-1,3)
    assert V.shape==(34500,3) and H(V.astype('<f4').tobytes())==OLD_VERTEX_SHA
    assert len(F)==11500 and all(tuple(q)==(3*i,3*i+1,3*i+2)for i,q in enumerate(F))
    assert H(np.asarray(F,dtype='<u4').tobytes())==OLD_CORNERS_SHA
    out=V.astype('f8').tolist();faces=[];source=[];tone=[];selected=[];rows=[];bases=[]
    for i,(a,b,c) in enumerate(F):
        p0,p1,tip=V[[a,b,c]].astype('f8');base=(p0+p1)*.5
        if np.linalg.norm(base[:2])>=1.75:
            faces.append(tuple((a,b,c)));source.append(i);tone.append(-1);continue
        selected.append(i);width=np.linalg.norm(p1-p0);assert .01199<width<.01201
        axis=(p1-p0)/width;horizontal=tip-base;horizontal[2]=0.;h=tip[2]-base[2];assert .025<h<.13
        # same exact essential blade seat and tip height; curved, narrow
        # waxy lamina instead of one triangular spear across its full length.
        phase=(i*.7548776662466927)%1.;off=axis*(.006+.009*(phase-.5))*math.sin(i*.719)
        begin=len(out);centers=[]
        for j in range(6):
            u=j/6.;center=base+horizontal*u**1.85+np.asarray((0.,0.,h*u))+off*math.sin(math.pi*u)**1.3
            centers.append(center.tolist());w=width*(.32+.19*phase)*(1-u)**.72
            out.extend(((center-axis*w*.5).tolist(),(center+axis*w*.5).tolist()))
        out.append(tip.tolist());assert np.max(np.abs(np.mean(np.asarray(out[begin:begin+2]),axis=0)-base))<1e-10
        for j in range(5):faces.append((begin+2*j,begin+2*j+1,begin+2*j+3,begin+2*j+2));source.append(i);tone.append(int(phase*3))
        faces.append((begin+10,begin+11,begin+12));source.append(i);tone.append(int(phase*3))
        bases.append(dict(original=i,new_first=begin,source_exact_base=base.tolist(),source_tip=tip.tolist()))
        rows.append(dict(i=i,physical_height_m=float(h),new_base_width_m=float(width*(.32+.19*phase)),measured_max_mid_curve_offset_m=float(max(np.linalg.norm(np.asarray(c)-base-u*(tip-base))for c,u in zip(centers,np.arange(6)/6.)))))
    V2=np.asarray(out,dtype='<f4');assert set(selected)=={q['original']for q in bases} and len(selected)==573
    assert len(V2)==41949 and len(faces)==14365 and len(source)==len(tone)==len(faces)
    assert V2[:34500].tobytes()==V.astype('<f4').tobytes()
    assert all(tuple(q)==tuple(F[i])for q,i,v in zip(faces,source,tone)if v==-1)
    for q in bases:
        i=q['new_first'];assert np.max(np.abs((V2[i].astype('f8')+V2[i+1].astype('f8'))*.5-q['source_exact_base']))<1e-7 and V2[i+12].tobytes()==V[3*q['original']+2].tobytes()
    proof=dict(original_station_count=11500,near_blades_reshaped=573,far_original_triangles_unchanged=10927,new_vertex_count=len(V2),new_face_count=len(faces),exact_original_vertices_sha256=OLD_VERTEX_SHA,new_position_sha256=H(V2.tobytes()),new_face_index_sha256=faces_hash(faces),actual_base_width_range_m=[min(q['new_base_width_m']for q in rows),max(q['new_base_width_m']for q in rows)],actual_height_range_m=[min(q['physical_height_m']for q in rows),max(q['physical_height_m']for q in rows)],same_original_near_bases_and_tips=True,maximum_original_blade_height_unchanged=True,maximum_mid_blade_curvature_m=max(q['measured_max_mid_curve_offset_m']for q in rows))
    return V2,faces,source,tone,proof
