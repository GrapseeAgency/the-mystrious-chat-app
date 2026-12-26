"""Independent actual existing V15 mesh/terrain root physical witness.
One real source frame; no render/save. Reuse actual evaluated root topology,
original ground, exact actual source body/camera and root native input pins.
Old V11 matched actual ray prerequisite already bound by combined author.
"""
import json,sys,hashlib,importlib.util,math
from pathlib import Path
import numpy as np
from mathutils import Vector
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(HERE))
import maple_persistent_growth_native as G
assert Path(G.__file__).resolve()==HERE/'maple_persistent_growth_native.py'
def H(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(n,p,h):
    assert H(p)==h;s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main(bpy,frame,cp,mp,ap,out):
    frame=int(frame);assert frame in (1,20,40,64,366,845,1085)
    out=Path(out);assert out==G.ROOT/f'root-{frame:03d}'/'proof.json' and not out.exists()
    c=G.setup(bpy,cp,True,mp,ap);S=c['S'];wood=c['wood'];terrain=bpy.data.objects['Rolling shaded loam'];assert terrain.matrix_world.is_identity and wood.matrix_world.is_identity
    cc=c['cc'];base=cc['actual_original_8_root_base_ids'];loops=cc['actual_real_22_64_root_loops'];bottom=cc['actual_original_root_bottom_id'];ids=set(sum(loops,[]));allowed=ids|set(base)
    assert len(loops)==22 and all(len(a)==64 for a in loops) and len(ids)==1408
    M=load('v23_actual_root_math',BASE/'maple-v13-curved-root-rib-v23/derive_curved_embedded_root_ribs_dormant_fixed.py','81b6eb2f5c9d20faf137a7d10eb00b6e48522191a75fe2c0f205ff955b60393d');U=load('exact_v13_grade',BASE/'maple-v13-root-rib-study-v1/maple_v13_root_rib_source_finite.py','a6f850026bcdc88c6649f2aabee880f52ecc82a11012d355848c071a5b5aa54b')
    # Exact real source terrain is unchanged. Use vectorized existing grid
    # and independently compare real native terrain rays at representative
    # source root positions before applying to full actual root samples.
    Vt=np.asarray([tuple(v.co)for v in terrain.data.vertices],'f8');Ft=[tuple(f.vertices)for f in terrain.data.polygons];grade=U.grade_grid(Vt,Ft)
    S.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();e=wood.evaluated_get(dg);m=e.to_mesh();assert len(m.vertices)==53505 and len(m.polygons)==49971
    try:
        v=np.asarray([tuple(e.matrix_world@z.co)for z in m.vertices],'f8');m.calc_loop_triangles();T=np.asarray([tuple(t.vertices)for t in m.loop_triangles if set(t.vertices)<=allowed and set(t.vertices)&ids],'i4')
        assert len(T)==2760;P=v[T];N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);area=np.linalg.norm(N,axis=1)*.5;root=v[list(sorted(ids))];C=v[base].mean(0);out0=v[loops[-1]];bottom0=v[bottom]
        if frame==1:
            assert float(np.max(area))<1e-12 and float(np.max(np.linalg.norm(root-C,axis=1)))<2e-6 and np.linalg.norm(bottom0-C)<2e-6
            result=dict(actual_true_dormant_generated_root_collapsed_at_exact_original_base=True,actual_root_native_triangle_count=len(T),actual_max_collapsed_root_surface_area_m2=float(np.max(area)))
        else:
            positive=area>1e-13;assert np.all(positive)and int(np.sum(N[:,2]<=1e-16))==0
            B=np.asarray([(i/3,j/3,1-(i+j)/3)for i in range(4)for j in range(4-i)],'f8');p=np.einsum('ij,tjk->tik',B,P);floor,ok=M.floor_fan(p,out0,bottom0);assert np.all(ok) and float(np.min(p[:,:,2]-floor))>=-2e-6
            for q in np.concatenate([v[base],v[loops[7]][::4],out0[::4]]):
                good,h,_,_=terrain.ray_cast(Vector((q[0],q[1],4.)),Vector((0,0,-1)),distance=12.);assert good and abs(float(h.z)-float(grade(q)))<2e-6
            above=p[:,:,2]-grade(p);rad=np.linalg.norm(p[:,:,:2]-C[:2],axis=2);visible=above>0.;far=visible&(rad>.22);crest=float(np.max(root[:,2]-grade(root)));outer=float(np.max(out0[:,2]-grade(out0)));fararea=float(np.sum(area*far.mean(1)))
            if frame in (366,845,1085):assert crest>.055 and fararea<.034 and outer<-.001
            result=dict(actual_root_native_triangle_count=len(T),actual_all_top_triangle_projection_positive=True,actual_whole_native_root_underfan_samples=int(above.size),actual_all_root_samples_inside_exact_underground_outer_fan=True,actual_min_actual_root_surface_above_closed_underfan_m=float(np.min(p[:,:,2]-floor)),actual_real_terrain_ray_correspondences_valid=True,actual_native_raised_root_crest_m=crest,actual_native_buried_tip_max_height_m=outer,actual_native_visible_root_area_outside_22cm_m2=fararea,actual_native_visible_root_surface_area_m2=float(np.sum(area*visible.mean(1))),actual_no_new_root_zero_area=True)
    finally:e.to_mesh_clear()
    S.frame_set(484);bpy.context.view_layer.update();assert c['A']['camera_digest'](S)==c['old_author']['original_exact_camera_sha256']and H(G.MASTER)==mp and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    q=dict(scope='Actual V15 native physical root/grade/topology from same original tree, not an optical acceptance.',native_sha256=mp,source_author_sha256=ap,source_V12_full_acceptance_sha256=cp,actual_root_frame=frame,actual_real_evaluated_root_terrain_source_proof=result,actual_independent_native_root_physical_gate=True)
    with out.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    import bpy
    main(bpy,*sys.argv[sys.argv.index('--')+1:])
