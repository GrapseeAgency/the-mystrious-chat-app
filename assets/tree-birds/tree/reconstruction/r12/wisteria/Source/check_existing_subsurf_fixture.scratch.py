"""Render-equivalent settings on a detached single native evaluated leaf; never renders or saves."""
from pathlib import Path
import bpy,sys,json,math,hashlib,struct
POD='89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5'
RAW='5d6a9180b4b138d39ed05c45a6d2dd1711c43f7709436b1d57af33c7f6bbf955'
NAME='A · arm2.side2.shoot0__n5__leaf__9'
MOD='Aoba • waterline'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def coords(p):return hashlib.sha256(b''.join(struct.pack('<3f',*a) for a in p)).hexdigest()
PROPS=('subdivision_type','quality','uv_smooth','boundary_smooth','use_limit_surface','use_creases','use_custom_normals','use_recursive','use_crease','show_only_control_edges','use_adaptive_subdivision')
def snap(ob):
    me=ob.to_mesh()
    try:
        return {'vertices':[list(v.co) for v in me.vertices],
                'faces':[[p.material_index,list(p.vertices)] for p in me.polygons],
                'materials':[m.name if m else None for m in me.materials],
                'attributes':sorted((a.name,a.domain,a.data_type) for a in me.attributes)}
    finally:ob.to_mesh_clear()
def props(m):return {p:getattr(m,p) for p in PROPS if hasattr(m,p)}
def main():
    raw,dst=map(Path,sys.argv[sys.argv.index('--')+1:]);src=Path(bpy.data.filepath)
    assert not dst.exists() and bpy.app.version==(4,3,2) and sha(src)==POD and sha(raw)==RAW
    data=json.loads(raw.read_bytes())
    prior=next(r for r in data['samples'] if r['leaf']==NAME)
    s=bpy.data.scenes[data['scene']];bpy.context.window.scene=s
    before_cameras=[(o.name,o.data.name) for o in s.objects if o.type=='CAMERA']
    leaf=s.objects[NAME];orig=leaf.modifiers[MOD]
    assert orig.type=='SUBSURF' and orig.show_render and not orig.show_viewport
    original_settings={**props(orig),'levels':orig.levels,'render_levels':orig.render_levels,'show_viewport':orig.show_viewport,'show_render':orig.show_render}
    s.frame_set(832);dg=bpy.context.evaluated_depsgraph_get()
    evaluated=leaf.evaluated_get(dg);baseline=snap(evaluated)
    assert coords(baseline['vertices'])==prior['local_geometry_sha256']
    assert baseline['faces']==prior['faces'] and baseline['materials']==prior['mesh_material_slots']
    matrix=evaluated.matrix_world.copy()
    level=min(orig.render_levels,s.render.simplify_subdivision_render) if s.render.use_simplify else orig.render_levels
    assert 0<=level<=3
    assert not original_settings.get('use_adaptive_subdivision') and not getattr(leaf.cycles,'use_adaptive_subdivision',False),"adaptive screen dependent topology not equivalent to independent object geometry"
    pulled=evaluated.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
    try:fixture_mesh=pulled.copy()
    finally:evaluated.to_mesh_clear()
    fx=bpy.data.objects.new('No-save exact native leaf Subsurf fixture',fixture_mesh)
    s.collection.objects.link(fx)
    fixture=fx.modifiers.new('Existing authored render-level settings (detached fixture)','SUBSURF')
    for k,v in props(orig).items():
        if not getattr(fixture.bl_rna.properties[k],'is_readonly',False):setattr(fixture,k,v)
    assert props(orig)==props(fixture)
    fixture.levels=int(level);fixture.render_levels=int(level)
    bpy.context.view_layer.update();e2=fx.evaluated_get(bpy.context.evaluated_depsgraph_get());smooth=snap(e2)
    assert smooth['materials']==baseline['materials']
    assert len(smooth['vertices'])>=len(baseline['vertices'])
    assert all(abs(e2.matrix_world[i][j]-float(i==j))<1e-7 for i in range(4) for j in range(4))
    fxmat=[list(v) for v in matrix]
    adapter_attrs=sorted((a.name,a.domain,a.data_type) for a in fixture_mesh.attributes)
    bpy.data.objects.remove(fx,do_unlink=True);bpy.data.meshes.remove(fixture_mesh)
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    check=snap(leaf.evaluated_get(dg))
    assert check==baseline and original_settings=={**props(orig),'levels':orig.levels,'render_levels':orig.render_levels,'show_viewport':orig.show_viewport,'show_render':orig.show_render}
    assert sha(src)==POD and before_cameras==[(o.name,o.data.name) for o in s.objects if o.type=='CAMERA']
    with dst.open('x') as f:json.dump({'source_sha256':POD,'source_original_readback_sha256':RAW,'leaf':NAME,'native_frame':832,
       'original_modifier':original_settings,'explicit_existing_stage_level_matched':level,'source_render_simplify':s.render.use_simplify,
       'original_camera_unmodified':True,'source_leaf_modifier_unmodified':True,'master_saved':False,'image_rendered':False,
       'original_world_transform':fxmat,'retained_mesh_layer_inventory':adapter_attrs,'input_match':prior['local_geometry_sha256'],
       'baseline':baseline,'native_existing_render_level_modifier_detached':smooth},f,ensure_ascii=False,allow_nan=False)
    print('WISTERIA_DETACHED_SUBSURF',level,len(baseline['vertices']),len(smooth['vertices']),sha(dst),flush=True)
if __name__=='__main__':main()
