"""Read-only actual V65 matched mature and independent young root source
scouts after separate exact native stock domains and sampled date.
The mature image uses exactly original V611 detail camera/render settings.
Young macro uses a fixed physical 52cm context, not candidate fit."""
import argparse,hashlib,json,math,struct,sys
from pathlib import Path
import bpy
from mathutils import Vector
def H(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def get(p,h):
    assert p.is_file()and not p.is_symlink()and H(p)==h;return json.load(open(p))
def main():
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('master','lineage','physical','date','out')];[a.add_argument(k)for k in ('master_sha','lineage_sha','physical_sha','date_sha','kind')];a.add_argument('frame',type=int);a.add_argument('--permit',required=True);q=a.parse_args(sys.argv[sys.argv.index('--')+1:]);assert q.permit=='ROOT_COORDINATED_EUC_V65_EXACT_STOCK_SCOUT_ONLY'and (q.kind,q.frame)in (('original-bark-detail',423),('young-root',43),('young-portrait',43)) and H(q.master)==q.master_sha and bpy.data.filepath==str(q.master.resolve())and not bpy.context.preferences.filepaths.use_scripts_auto_execute
    l=get(q.lineage,q.lineage_sha);p=get(q.physical,q.physical_sha);d=get(q.date,q.date_sha);assert all(x['actual_candidate_ready']and x['actual_native_master_sha256']==q.master_sha for x in (l,p,d))and [x['actual_v65_scope']for x in (l,p,d)]==['lineage','physical','date']
    assert l['actual_v65_original_fifteen_bole_keys_exact']and l['actual_v65_young_root_literal_key_and_driver_exact']and l['actual_v65_old_109_paper_source_keys_exact']and l['actual_v65_old_packed_image_bytes_exact']and l['actual_v65_old_raw_source_mesh_and_group_preserved'] and l['actual_v65_old_group_exact_staged_copy_except_single_output_edge']
    assert p['actual_v65_refined_raw_vertex_count']==67362 and p['actual_v65_refined_raw_face_count']==127828 and p['actual_v65_literal_refined_source_faces_weights_and_fibres_exact']and p['actual_v65_actual_three_role_metric_material_palettes_and_clocks_exact']
    assert d['actual_frame']==q.frame and d['actual_all_22913_evaluated_bole_vertices_max_error_m']<.0005 and d['actual_64_outer_root_tip_max_above_terrain_m']<.006 and d['actual_v65_actual_refined_source_vertex_error_m']<.00004 and d['actual_v65_visible_source_clock_conflict_count']==0
    assert d['actual_source_inputs']==l['actual_source_inputs']==p['actual_source_inputs']
    if q.frame==423:assert d['original_native_age_years']>=27.49 and d['actual_v65_visible_source_shell_count']>=8 and d['actual_v65_actual_visible_source_closed_edge_pairing']and d['actual_v65_young_root_source_weight']==0.
    else:assert abs(d['original_native_age_years']-2.8)<1e-5 and d['actual_v65_young_root_source_weight']>.9999 and d['actual_v65_visible_source_shell_count']==0
    S=bpy.context.scene;S.frame_set(q.frame);bpy.context.view_layer.update();C=next(x for x in S.objects if x.name.startswith('Clock · plant age apart from local weather'));clock={k:float(C[k])for k in ('Years','Day','Wind')};assert abs(clock['Years']-d['original_native_age_years'])<1e-6 and abs(clock['Day']-d['original_native_local_day'])<1e-6
    original=bpy.data.objects['Detail · trunk sheets and fine dry lips'];assert original.data.type=='ORTHO' and abs(original.data.ortho_scale-2.84)<1e-5
    if q.kind=='original-bark-detail':o=original;size=(432,832)
    elif q.kind=='young-portrait':o=bpy.data.objects['Profile · same root in the whole portrait'];size=(432,832)
    else:
        target=Vector((0.,0.,.112));v=Vector((1.05,-3.6,0.)).normalized();cam=bpy.data.cameras.new('Temporary fixed 52cm young root source context');o=bpy.data.objects.new(cam.name,cam);S.collection.objects.link(o);o.location=target+v*math.cos(math.radians(32))*2+Vector((0,0,math.sin(math.radians(32))*2));o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO';cam.ortho_scale=.52;cam.clip_start=.002;cam.clip_end=20.;size=(432,432)
    S.camera=o;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=8;S.cycles.seed=579;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.render.resolution_x,S.render.resolution_y=size;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.film_transparent=False;o.data.dof.use_dof=False
    assert q.out.is_dir()and not(q.out/'actual.png').exists()and not(q.out/'receipt.json').exists()
    dst=q.out/'actual.png';S.render.filepath=str(dst);bpy.ops.render.render(write_still=True);assert H(q.master)==q.master_sha and {k:float(C[k])for k in clock}==clock;head=dst.read_bytes()[:33];assert head[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>II',head[16:24])==size and head[24:26]==b'\x08\x02'
    r={'scope':'Actual V65 native source art diagnostic only, no final naturalness or lifecycle acceptance.','actual_native_master_sha256':q.master_sha,'actual_lineage_static_stock_sha256':q.lineage_sha,'actual_physical_static_stock_sha256':q.physical_sha,'actual_date_stock_sha256':q.date_sha,'actual_frame':q.frame,'actual_kind':q.kind,'actual_clock':clock,'actual_camera_matrix':[list(x)for x in o.matrix_world],'actual_camera_name':o.name,'actual_ortho_scale':float(o.data.ortho_scale),'actual_render_size':size,'actual_samples':8,'actual_seed':579,'actual_scout_exposure':float(S.view_settings.exposure),'actual_visible_shells':d['actual_v65_visible_source_shell_count'],'actual_visible_clock_conflict_count':d['actual_v65_visible_source_clock_conflict_count'],'actual_image_sha256':H(dst),'actual_image_bytes':dst.stat().st_size}
    (q.out/'receipt.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(json.dumps(r,sort_keys=True),flush=True)
if __name__=='__main__':main()
