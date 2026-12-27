"""Actual independent Maple raw native source f43 candidate. Fixed saved
portrait camera or fixed .22m basal macro (identical across V141 and V16).
Read-only diagnostic after exact native static/date stock. Never save."""
import argparse,json,hashlib,struct,sys,math
from pathlib import Path
import bpy
from mathutils import Vector
def H(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def get(p,h):
    assert p.is_file() and not p.is_symlink() and H(p)==h;return json.loads(p.read_bytes())
def main():
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('master','static','date','out')];[a.add_argument(k)for k in ('master_sha','static_sha','date_sha','version','mode')];a.add_argument('--permit',required=True);q=a.parse_args(sys.argv[sys.argv.index('--')+1:]);assert q.permit=='ROOT_COORDINATED_INDEPENDENT_MAPLE_EXACT_F43_SCOUT_ONLY' and q.version=='v178' and q.mode in ('portrait','basal')
    assert H(q.master)==q.master_sha and bpy.data.filepath==str(q.master.resolve()) and not bpy.context.preferences.filepaths.use_scripts_auto_execute and q.out.is_dir()and not(q.out/'actual.png').exists()
    s=get(q.static,q.static_sha);d=get(q.date,q.date_sha);assert s['actual_native_master_sha256']==d['actual_native_master_sha256']==q.master_sha and s['actual_31824_raw_vertex_count']==31824 and s['actual_34805_temporal_face_count']==34805 and s['actual_all_2648_literal_physical_leaf_meshes_exact'] and s['actual_two_first_opposite_living_edge_source_attachment_fields_exact'] and s['actual_all_38_real_terminal_cap_bud_hosts_and_faces_exact'] and s['actual_all_native_age_drivers_simple']
    assert d['actual_frame']==43 and abs(d['actual_clock_age_years']-.85)<2e-5 and abs(d['actual_local_day']-160)<1e-5 and d['actual_wood_face_id_set_exact'] and d['actual_wood_max_source_vertex_error_m']<.00057 and d['actual_palmate_blade_source_vertex_max_error_m']<.00059
    assert s['actual_v1752_all_old560_literal_native_keys_exact'] and s['actual_v1752_noneligible_old_raw_source_vertices_exact'] and s['actual_native_shape_key_count']==596 and s['actual_v1751_literal_curve_donor_face_vertex_ids_exact'] and d['actual_live_terminal_bud_tip_beyond_cap_m']>.002 and d['actual_v1751_visible_new_curved_face_count']==128 and d['actual_v1751_true_actual_welded_visible_edge_pairing'] and d['actual_v1751_actual_source_curve_amplitude_m']>.002 and d['actual_live_terminal_bud_source_error_m']<.00059
    assert s['actual_v178_two_new_physical_leaf_source_vertices']==4840 and s['actual_v178_two_new_physical_leaf_source_faces']==9664 and s['actual_v178_original_actor_fields_exact']and s['actual_v178_old_original_leaf_raw_source_preserved']and s['actual_v178_all920_existing_habitat_source_material_fields_exact']and s['actual_v178_packed_actual_coherent_loam_field_exact'] and d['actual_visible_physical_leaf_widget_vertex_count']>=4840
    S=bpy.context.scene;S.frame_set(43);bpy.context.view_layer.update();C=bpy.data.objects['Independent Acer local yearly clock'];assert abs(float(C['Years'])-.85)<2e-5 and abs(float(C['Day'])-160)<1e-5
    old=S.camera;assert old and old.data.type=='ORTHO';source_matrix=[list(r)for r in old.matrix_world];source_scale=float(old.data.ortho_scale)
    if q.mode=='portrait':camera=old;size=(432,832)
    else:
        # Exact source fixed macro: same rear azimuth as portrait and
        # physical rooted seedling scale, independent of candidate bounds.
        c=bpy.data.cameras.new('Exact fixed 22cm basal source witness');o=bpy.data.objects.new(c.name,c);S.collection.objects.link(o);target=Vector((0,0,.041));v=Vector((.35,-7.,0.)).normalized();o.location=target+v*math.cos(math.radians(32))*2+Vector((0,0,math.sin(math.radians(32))*2));o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler();c.type='ORTHO';c.ortho_scale=.22;c.clip_start=.002;c.clip_end=20;camera=o;size=(432,432)
    S.camera=camera;bpy.context.view_layer.update();S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=8;S.cycles.seed=291;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.render.resolution_x,S.render.resolution_y=size;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.film_transparent=False;camera.data.dof.use_dof=False
    dst=q.out/'actual.png';S.render.filepath=str(dst);bpy.ops.render.render(write_still=True);assert H(q.master)==q.master_sha;hdr=dst.read_bytes()[:33];assert hdr[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>II',hdr[16:24])==size and hdr[24:26]==b'\x08\x02'
    z=dict(scope='Actual independent Maple candidate f43 fixed source portrait/basal diagnostic. Reduced samples, not artistic or lifecycle acceptance.',actual_native_master_sha256=q.master_sha,actual_static_stock_sha256=q.static_sha,actual_date_stock_sha256=q.date_sha,actual_version=q.version,actual_mode=q.mode,actual_source_frame=43,actual_source_portrait_camera_matrix=source_matrix,actual_source_portrait_ortho_m=source_scale,actual_diagnostic_camera_matrix=[list(r)for r in camera.matrix_world],actual_diagnostic_ortho_m=float(camera.data.ortho_scale),actual_size=size,actual_samples=8,actual_image_bytes=dst.stat().st_size,actual_image_sha256=H(dst))
    (q.out/'receipt.json').write_text(json.dumps(z,sort_keys=True,indent=2)+'\n');print(json.dumps(z,sort_keys=True),flush=True)
if __name__=='__main__':main()
