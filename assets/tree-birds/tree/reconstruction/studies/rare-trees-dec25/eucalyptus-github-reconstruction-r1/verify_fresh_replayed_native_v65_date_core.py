"""Independent root-coordinated read-only stock for fresh E5 replay native.
Never saves or renders. Static mode literal key/image/material source readback;
date mode actual selected dependency graph + terrain rays and local curl.
Native candidate (not historical master recovery, not optical acceptance).
"""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from native_rebuild_from_exact_replay_source_v42 import load,points,H,sha,saved

def smooth(q):q=min(1.,max(0.,float(q)));return q*q*(3.-2.*q)
def keys(o):return o.data.shape_keys.key_blocks
def date(bpy,S,D,q,blobs,frame,root,relief,young):
    from mathutils import Vector,Matrix
    B=q['blueprint'];from architecture import build
    P=build('eucalyptus');S.frame_set(frame);C=next(o for o in S.objects if o.name.startswith('Clock · plant age apart from local weather'));age=float(C['Years']);day=float(C['Day']);g=min(1.,max(0.,age/27.5));g=g*(.6+.4*g);rg=smooth((age-.8)/3.6);late=smooth((age-1.65)/1.15);ad=smooth((age-12)/5.5);r4,target,rolls=blobs
    K0=np.asarray(B['thin'],'f8');K1=np.asarray(B['full'],'f8');K2=np.asarray(B['root_full'],'f8');K3=np.frombuffer(r4,'<f4').reshape(-1,3).astype('f8');K4=np.frombuffer(target,'<f4').reshape(-1,3).astype('f8');K5=np.frombuffer(root,'<f4').reshape(-1,3).astype('f8');root_gain=g*smooth((age-12)/6.);expected=K0+(K1-K0)*g+(K2-K1)*g*rg+(K3-K2)*g*rg*late+(K4-K3)*g*ad+(K5-K4)*root_gain
    trunk=D.objects['Wood continuous bole · shared annual rings'];K=keys(trunk)
    assert max(abs(K[i].value-v)for i,v in enumerate([1.,g,g*rg,g*rg*late,g*ad,root_gain])if i)<2e-6
    days=np.asarray([0.,45.,90.,135.,180.,225.,270.,315.,365.]);j=min(7,max(0,int(np.searchsorted(days,day,'right')-1)));u=min(1.,max(0.,(day-days[j])/(days[j+1]-days[j])));weights=np.zeros(9);weights[j]=1-u;weights[j+1]=u;weights*=g*smooth((age-12)/5.)
    R=np.frombuffer(relief,'<f4').reshape(9,22913,3).astype('f8');expected+=np.sum((R-K5[None,:,:])*weights[:,None,None],axis=0)
    assert max(abs(K[i+6].value-float(w))for i,w in enumerate(weights))<2e-6
    young_gain=smooth((age-.78)/2.02)*(1-smooth((age-4.4)/7.6));Y=np.frombuffer(young,'<f4').reshape(-1,3).astype('f8');expected+=(Y-K3)*young_gain;assert len(K)==16 and abs(K[-1].value-young_gain)<2e-6
    dg=bpy.context.evaluated_depsgraph_get();rig={int(o['native_axis_id']):o for o in D.objects if 'native_axis_id'in o};A={i:np.array(rig[i].evaluated_get(dg).matrix_world@Matrix.Translation(-Vector(P.xyz(i))),dtype='f8')for i in P.main};owners=np.asarray(B['owner'],dtype=np.int32);pred=np.empty_like(expected)
    for i in P.main:
        ix=owners==i;m=A[i];pred[ix]=expected[ix]@m[:3,:3].T+m[:3,3]
    e=trunk.evaluated_get(dg);m=e.to_mesh()
    try:
        val=np.empty(len(m.vertices)*3,dtype='f4');m.vertices.foreach_get('co',val);val=val.reshape(-1,3);assert val.shape==pred.shape and np.isfinite(val).all();err=float(np.max(np.linalg.norm(val-pred,axis=1)));assert err<.0005
        ground=D.objects['Uneven continuous terrain under and beyond real roots'].evaluated_get(dg);root_tip=[]
        for i in B['root_outer_ring']:
            p=val[i];hit,h,normal,idx=ground.ray_cast(Vector((p[0],p[1],5.)),Vector((0,0,-1)),distance=12.);assert hit;root_tip.append(float(p[2]-h.z))
        assert age<=.8 or max(root_tip)<.006
    finally:e.to_mesh_clear()
    roll=[]
    for i,r in enumerate(B['ribbons']):
        o=D.objects[f'Actual loose bark ribbon E {i:03d}'];K=keys(o);d=day+r['phase']*365.;d-=365.*(d>=365.);alpha=min(1.,max(0.,(d-299.)/66.));assert abs(K[2].value-alpha)<2e-6 and abs(K[3].value-alpha)<2e-6 and abs(K[4].value-g)<2e-6;roll.append(dict(sheet=i,actual_old_new_curl_progress=alpha))
    return dict(scope='Actual native dependency graph from exact new replay-derived source date, no art or animation acceptance.',actual_frame=frame,original_native_age_years=age,original_native_local_day=day,actual_all_22913_evaluated_bole_vertices_max_error_m=err,actual_64_outer_root_tip_max_above_terrain_m=max(root_tip),actual_original_and_new_curl_driver_rows=roll,actual_v49_day_relief_weights=weights.tolist(),actual_v65_young_root_source_weight=young_gain)
