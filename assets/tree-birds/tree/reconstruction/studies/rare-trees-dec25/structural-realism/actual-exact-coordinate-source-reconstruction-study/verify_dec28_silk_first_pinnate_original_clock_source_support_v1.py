"""Cold pure source replay of existing Leaf0000 orientation and opening.
The old native action receipt is not present on main: no native byte-match
or actor replacement claim. Source clock and yaw are not invented.
"""
from pathlib import Path
import json,random,math,sys
import numpy as np
from derive_dec28_silk_actual_070_cambial_fan_reseat_v1 import load_inputs,split,candidate,faces2tris,need,sha,D,R,unit,hits
from scipy.spatial.transform import Rotation
def smooth(x):x=min(1.,max(0.,x));return x*x*(3.-2.*x)
def ramp(x,a,b):return smooth((x-a)/(b-a))
def window(x,a,b,c,d):return ramp(x,a,b)*(1-ramp(x,c,d))
def main(out):
    assert not out.exists()
    src=need(R/'author_native_tree.py','7fa6aea85a77d03c1e3a31a2ee1fb62489fa7381c3a58ddd4e65281a4c747837')
    v3=need(R/'persian-silk-tree/v3-1-fruit-binding-source/author_living_crown_v3_1.py','6f0d0302f57f6b675b2390539594602a06234c1c8ab4dc1799d83aae2e8b034d')
    v4=need(D.parent/'persian-jacaranda-reviewed-v4-v3/author_structural_continuity.py','7cf5d5c7e9eda25c99c6eb28f362ad9c9ff9a72fd5dc48f4d089aa0309b3a83b')
    kernel=need(v4.parent/'living_structural_axes.py','3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4')
    support=need(D.parent/'persian-v41-supported-emergence/pure_supported_emergence.py','8bbb035f4c1185e6483649436643c65f6e41c13a88558d34d581ac685bcb0eb9')
    ap=need(R/'persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json','0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe')
    proof=need(D/'DEC28-SILK-ACTUAL-070-CAMBIAL-FAN-RESEAT-v1.json','52ca64758574915739e537bc0b2fd5750f6c3f5153ed4742c9369a2d58083a89')
    # Literal first root actor branch in original author; preserving exact
    # Random draws, including the unused provisional branch orientation.
    A=json.loads(ap.read_bytes());seed=A['seed'];assert seed==20537;F=np.asarray(A['physical_pose_frames'],dtype='f8');assert len(F)==55
    actor=A['leaf_anchor_witnesses'][0];assert actor['station']==.07 and actor['first']==1
    frames=np.array([1,48,108,175,245,315,380,451,840]);ages=np.array([.032,.077,.147,.245,.431,.632,.867,1.,1.])
    def age(f):return float(np.interp(f,frames,ages))
    def elong(f):return min(1.,max(0.,age(f)/.46))**.79
    assert next(f for f in range(1,480)if elong(f)>.07-.009)==1
    R0=random.Random(seed);phase=R0.uniform(0,2*math.pi)
    r=random.Random(seed*23);phi=r.uniform(-.75,.75);r.uniform(-.28,.27);factor=r.uniform(.74,1.19);orientation=r.uniform(-.14,.14);variant=r.randrange(2)
    scale=[];rot=[]
    for f in F:
        vis=.005+.995*ramp(f,-1,32)
        if f>=452:vis*=1-.999*window(f,637.+r.random()*12,673.+r.random()*14,752.,791.+r.random()*14)
        vis*=1-.999*ramp(f,261,335)
        span=factor*vis
        hinge=math.sin(.138*f+phase)
        roll=.23*math.sin(phi*2.7)+.072*hinge
        tip=.11+.21*math.sin(phi)+.072*math.sin(.162*f+phi)
        yaw=orientation+.033*math.sin(.127*f)
        scale.append(span);rot.append((tip,roll,yaw))
    old=np.asarray(scale,dtype='f4');rot=np.asarray(rot,dtype='f4').astype('f8')
    corrected=old.copy()
    for i,f in enumerate(F):
        if 3<=f<=102 and elong(f)>=.07-.009:corrected[i]=max(corrected[i],min(.95,.32+.55*ramp(f,1,21)))
    # Execute only the exact historical standalone scalar organ function;
    # no Blender or source author script execution.
    K={'__name__':'exact_source_definitions'};exec(compile(kernel.read_bytes(),kernel.name,'exec'),K)
    scale4=K['organ_scales']('leaf',True,F,np.repeat(corrected[:,None],3,axis=1),np.ones(len(F),dtype=bool),1,0).astype('f4')
    growth=K['ramp'](F,0,31);fade=1-K['ramp'](F,110,175);rot[:,0]+=fade*(.31*(1-growth)+.12);rot=rot.astype('f4')
    live=np.max(scale4,axis=1)>0;on=live|np.r_[live[1:],False]
    gates=[(int(F[0]),not bool(on[0]))]+[(int(F[i]),not bool(on[i]))for i in range(1,len(F))if on[i]!=on[i-1]]
    rows=[];E=load_inputs();fs,edges,_=split(E.F,len(E.V[0]));fans=[faces2tris(fs,k)for k in (0,1)]
    for f in(1.,2.,15.,22.,43.5,70.,90.,115.,170.,221.):
        sc=np.array([np.interp(f,F,scale4[:,j])for j in range(3)]);rr=np.array([np.interp(f,F,rot[:,j])for j in range(3)])
        g0=next(b for b in E.field['rows']if b['frame']==f)['actual_aboveground_vertical_growth_scale']
        vis=not next(v for t,v in reversed(gates)if t<=f)
        oldmesh,mesh,c,ax,g,blend,alpha=candidate(E,f,edges);assert g==g0
        normal=Rotation.from_euler('xyz',rr).apply([0.,1.,0.]);normal[2]*=g;outward=unit(normal-ax*(normal@ax))
        e=[]
        for t in fans:
            tri=mesh[t];dist=(tri-c)@ax;tri=tri[(dist.min(1)<=1e-10)&(dist.max(1)>=-1e-10)]
            r=hits(tri,c,outward);e.append(dict(crossings=len(r),first_exit_m=float(r[0])if len(r)else None))
        inside=all(x['crossings']%2==1 for x in e);radius=.00072*float(max(sc[0],sc[2]));need_r=1.8*radius
        radial_support=inside and min(x['first_exit_m']for x in e)>need_r
        rows.append(dict(frame=f,source_replayed_scale_xyz=sc.tolist(),source_replayed_rotation_xyz_rad=rr.tolist(),source_replayed_visibility=bool(vis),source_actual_opening_nonzero=bool(vis and max(sc)>0),source_original_local_donor_variant=variant,source_projected_original_azimuth_unit=outward.tolist(),sampled_exact_host_fan_radial_exit=e,conservative_first_pinnate_petiole_root_radius_m=radius,source_radial_requirement_1p8_m=need_r,source_radial_support_only=bool(radial_support)))
    data=dict(scope='Pure source re-evaluation of first true leaf original V1 clock and yaw, exact V3 first-scale correction, exact V4 organ scale/rotation rules, with root0 supported emergence preserving action scale/location. Historical native action receipt not found on main; no native exact-array assertion. No actor replacement, clock change, source cotyledon identity, full donor contact or native art claim.',input_source_hashes={str(x.relative_to(R)):sha(x)for x in(src,v3,v4,kernel,support,ap,proof)},source_actor=actor,source_original_leaf_variant=variant,source_original_rotational_seed_phi=phi,source_original_nominal_leaf_factor=factor,source_original_yaw_offset_rad=orientation,source_original_axis_phase_rad=phase,source_replayed_keyframes=[dict(frame=int(f),scale_xyz=scale4[i].tolist(),rotation_xyz_rad=rot[i].tolist())for i,f in enumerate(F)],source_replayed_visibility_gates=gates,source_only_radial_support_samples=rows)
    out.write_text(json.dumps(data,indent=2)+'\n');print(sha(out),len(rows))
if __name__=='__main__':main(Path(sys.argv[1]))
