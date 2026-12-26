"""Existing D10 exact independently loaded composable stock source scopes.
Canonical row encoding is the original full digest, not reduced scene fields.
No native save or render. Separate full new author/source/timing checks.
"""
import sys,json,hashlib
from pathlib import Path
import bpy
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import spruce_d10_native_interwhorl as M
assert Path(M.__file__).resolve()==HERE/'spruce_d10_native_interwhorl.py'
D=M.D;V=M.V;P=M.P;H=M.H;js=M.js;disk=M.disk;normalized_mesh_hash=M.normalized_mesh_hash;progress=M.progress
MP='8b97dff73a6b78b50e665d4fcdfadb4962fcb50185b4626c79b5d1b03e182a66';AP='6d8fb9cf6c72b47887fc2716335d375ec3c784c37371835b51dd6b6e92372b4e';DP='f3378429df37124cc13662e6a135c1c2ce9dc81671ea96b825db1e81a28aa541';BP='fb997766209479bddab3c33424a757bd60d0cb52e886ffff4aab33247c9eb5ff';FAIL='2b973fcf1e04a4fc376d608f431b11ae0edbb268e18c538c0ae8ce66d9f83586'
RANGE={'scene-a':(0,11000),'scene-b':(11000,17555)}
def exact_scene_chunk(bpy,x,lo,hi,rowfile):
    S=x['S'];objects=hashlib.sha256();mesh=hashlib.sha256();seen={};mats=set();groups=set();n=0;roster=[];allold=sorted((o for o in S.objects if 'd10_exact_interwhorl_host'not in o),key=lambda x:x.name);assert len(allold)==17555;assert not rowfile.exists()
    progress('full exhaustive original-scene comparison begin')
    with rowfile.open('xb')as stream:
      for o in allold[lo:hi]:
        if n%2500==0:progress('hashed '+str(n)+' objects; unique mesh count '+str(len(seen)))
        mrow=None;dat=o.data;d=dat.name_full if dat else None;scalar=D.scalar;roster.append(o.name)
        info=[o.name,o.type,o.parent.name_full if o.parent else None,o.parent_type,o.parent_bone,d,scalar(o.location),o.rotation_mode,scalar(o.rotation_euler),scalar(o.rotation_quaternion),scalar(o.rotation_axis_angle),scalar(o.scale),scalar(o.delta_location),scalar(o.delta_rotation_euler),scalar(o.delta_rotation_quaternion),scalar(o.delta_scale),scalar(o.matrix_parent_inverse),bool(o.hide_render),bool(o.hide_viewport),[q.name_full for q in o.users_collection],{str(k):scalar(o[k])for k in o.keys()},D.anim(o),[(g.name,g.index)for g in o.vertex_groups]]
        mods=[]
        for m in o.modifiers:
            try:mprop={str(k):scalar(m[k])for k in m.keys()}
            except TypeError as err:assert "doesn't support IDProperties"in str(err);mprop={'actual_RNA_rejects_IDProperties':m.bl_rna.identifier}
            values={k:scalar(getattr(m,k))for k in ('show_viewport','show_render','show_in_editmode','show_on_cage','node_group','object','vertex_group','matrix_inverse','falloff_type','strength')if hasattr(m,k)}
            if getattr(m,'node_group',None):groups.add(m.node_group.name_full)
            mods.append([m.name,m.type,mprop,values])
        info.append(mods)
        if dat and o.type=='MESH':
            if d not in seen:seen[d]=normalized_mesh_hash(dat,o==x['trunk'])
            mrow=[o.name,d,seen[d]];mesh.update(js(mrow));mats.update(m.name_full for m in dat.materials if m)
        elif dat and o.type=='CAMERA':info.append([dat.type,dat.lens,dat.ortho_scale,dat.sensor_fit,dat.shift_x,dat.shift_y,dat.clip_start,dat.clip_end,D.anim(dat)])
        elif dat and o.type=='LIGHT':info.append([dat.type,float(dat.energy),list(dat.color),D.anim(dat)])
        objects.update(js(info));stream.write(js([info,mrow])+b'\n');n+=1
    assert n==hi-lo and roster==[o.name for o in allold[lo:hi]]
    progress('object and mesh full source hashes complete; original graph signatures')
    material={name:V.graph_signature(bpy.data.materials[name].node_tree)if bpy.data.materials[name].use_nodes else js(list(bpy.data.materials[name].diffuse_color)).hex()for name in sorted(mats)};graphs={name:V.graph_signature(bpy.data.node_groups[name])for name in sorted(groups)}
    return dict(actual_row_range=[lo,hi],actual_record_file_bytes=rowfile.stat().st_size,actual_record_file_sha256=disk(rowfile),scene_object_count=n,actual_all_inherited_object_source_sha256=objects.hexdigest(),actual_all_inherited_mesh_source_sha256=mesh.hexdigest(),actual_inherited_unique_mesh_count=len(seen),actual_original_material_graphs=material,actual_original_native_modifier_groups=graphs,actual_all_original_object_names_sha256=H(js(roster)))

def main(mode,out):
    assert mode in ('scene-a','scene-b','new-source') and out==M.VERIFY_ROOT/mode/'proof.json' and not out.exists()
    assert Path(bpy.data.filepath)==M.MASTER and disk(M.MASTER)==MP and disk(M.AUTH)==AP and disk(M.DIAG)==DP and disk(M.ROOT/'baseline-raw/proof.json')==BP
    assert disk(M.SROOT/'native-reopen-d10-material-canonical-v1/verify-source/native.log')==FAIL
    a=json.loads(M.AUTH.read_bytes());assert a['native_sha256']==MP and all(a[k]==v for k,v in json.loads(bpy.data.texts[M.TEXT].as_string()).items())
    base=json.loads((M.ROOT/'baseline-raw/proof.json').read_bytes());assert base['complete']and base['actual_exact_full_raw_D9_ledger_with_roster']==a['actual_original_D9_full_normalized_scene']
    M.bind_material_diagnostic(DP,MP,AP);S=bpy.context.scene;assert S.frame_current==43 and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    if mode in RANGE:
        trunk=bpy.data.objects['Wood continuous bole · shared annual rings'];assert trunk.name=='Wood continuous bole · shared annual rings' and len(trunk.data.vertices)==9792
        assert {o.name for o in S.objects if 'd10_exact_interwhorl_host'in o}=={v['object']for v in a['actual_new_native_twigs']} and len(S.objects)==17555+18
        names=sorted(o.name for o in S.objects if 'd10_exact_interwhorl_host'not in o);assert H(js(names))==a['actual_original_D9_full_normalized_scene']['actual_all_original_object_names_sha256']
        lo,hi=RANGE[mode];result=dict(actual_exact_old_scene_row_chunk=exact_scene_chunk(bpy,dict(S=S,trunk=trunk),lo,hi,out.parent/'exact-canonical-rows.jsonl'),actual_full_original_scene_roster_matches_baseline=True)
    else:
        x=M.source(bpy,True);M.verify_taper(x,a['actual_new_taper_keys']);assert M.verify_twigs(bpy,x,a);assert V.timing_ledger(bpy)==a['actual_exact_original_timing']
        result=dict(actual_all_old_D9_linked_5488_60_native_carriers_exact_through_existing_checks=True,actual_all_new_native_twig_meshes_and_driver_source_exact=True,actual_all_16_exact_new_taper_key_shapes_and_drivers=True,actual_all_18_new_native_twigs_and_501_source_needles_exact=True,actual_all_5_actual_shader_materials_and_canonical_driver_rows_exact=True,actual_old_source_roster_and_full_parent_clock_exact=True,actual_exact_original_timing_sha256=a['actual_exact_original_timing'])
    assert disk(M.MASTER)==MP and disk(M.AUTH)==AP and disk(M.DIAG)==DP and S.frame_current==43 and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    result.update(complete=True,mode=mode,native_sha256=MP,author_sha256=AP,source_pure_sha256=M.PURE,original_D9_native_sha256=P.D9,actual_material_canonical_diagnostic_sha256=DP,actual_original_independent_raw_baseline_sha256=BP)
    with out.open('x')as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    mode,out=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out))
