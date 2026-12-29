"""Root-only native child for exact V706 f423 material variant and same-camera
matched close. Do not invoke independently; wrapper verifies prior source,
actual parent stock, exact new source artifacts, one root permit per mode.
"""
from pathlib import Path
import hashlib,json,struct,sys
HERE=Path(__file__).resolve().parent;NEXT=HERE.parent/'next';ORIG=Path('/workspace/shared/rare-trees-dec25/eucalyptus-github-reconstruction-r1');sys.dont_write_bytecode=True;sys.path[:0]=[str(HERE),str(NEXT),str(ORIG)]
import bpy
from native_eucalyptus_v7382_exact_efficient_custody import install_exact,fingerprint_geometry,read_image,ident,drivers,MASTER_SHA,PRIMARY,NEIGHBOR,OLD,NEW,IMAGE_NAMES,EXPECTED
from native_v706_current_f423_three_lip_specimen import reopen,clock_screen,pins
W=Path('/workspace/scratch/95c7f6fd97aa');B=W/'euc-dec28-v706-fresh-current-f423-specimen-v1';M=B/'Eucalyptus-V706-Three-Admitted-Lips-F423-Installed432.blend';AA=B/'current-specimen-author-seal.json';ST=B/'current-specimen-reopen-seal.json';BASE=W/'euc-dec28-v703-fresh-installed432-baseline-v1/fresh-f423-stock-scope-fix-v1-seal.json';A_SHA='83a037041be94ebb10782d4e40cadbb66e3a7a47e4b460b7cbde5fdcee89307b';ST_SHA='9688bf42c2fa60a34fe0b7e0f72126fbd65b23c5a05194b8cddbadff41a2acb7';BASE_SHA='53540dbbd6bdce9e5f9c0597ea418cb330d531ac9cdb15ca8745d14bf6f1d70e';DELTA='3ece273dd81e572f544082bed617e67bd2a023737258b25f65a9b9dcb77542c1';PROOF=NEXT/'v738-proof/eucalyptus-coherent-living-cortex-v738-proof.json';PRIMARY_RAW=NEXT/'v738-proof/eucalyptus-coherent-living-cortex-v738-primary.raw';NEIGHBOR_RAW=NEXT/'v738-proof/eucalyptus-coherent-living-cortex-v738-neighbor.raw';PSHA='8cade181da3b14707a295b8290f3f9db621e976f6a8105e2237aa3b3f6954737'

def H(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def exact(p,h):
    p=Path(p);assert p.is_file()and not p.is_symlink()and H(p)==h;return p

def gate():
    exact(M,MASTER_SHA);exact(AA,A_SHA);exact(ST,ST_SHA);exact(BASE,BASE_SHA);exact(PROOF,PSHA);exact(PRIMARY_RAW,EXPECTED[0]);exact(NEIGHBOR_RAW,EXPECTED[1]);a=json.loads(AA.read_bytes());s=json.loads(ST.read_bytes());b=json.loads(BASE.read_bytes());p=json.loads(PROOF.read_bytes());assert M.stat().st_size==38205279 and a['actual_specimen_author_pass'] and s['actual_independent_specimen_reopen_pass'] and a['actual_specimen_sha256']==s['actual_specimen_sha256']==MASTER_SHA and s['author_seal_sha256']==A_SHA and s['baseline_stock_seal_sha256']==BASE_SHA and s['same_date_only'] and b['actual_fresh_independent_f423_stock_pass'] and not s['art_accepted'];assert p['old_physical_sheet_source_texels_exact']and p['old_weather_field_exact'];return a,s,b,p

def graph(g,replacements=None):
    """Compare complete relevant node defaults/ramp/drivers and link topology,
    normalizing only the two explicitly changed physical source images."""
    replacements=replacements or {};nodes=[]
    for n in sorted(g.nodes,key=lambda z:z.name):
        p={k:ident(getattr(n,k))for k in ('operation','blend_type','attribute_name','attribute_type','uv_map','interpolation','extension','use_clamp','noise_dimensions','noise_type','normalize')if hasattr(n,k)}
        if hasattr(n,'image')and n.image is not None:p['image']=replacements.get(n.image.name,n.image.name)
        if hasattr(n,'color_ramp'):p['ramp']=[n.color_ramp.interpolation,[(x.position,tuple(x.color))for x in n.color_ramp.elements]]
        nodes.append([n.name,n.bl_idname,n.label,p,[(s.identifier,ident(s.default_value))for s in n.inputs if hasattr(s,'default_value')]])
    links=sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in g.links)
    return hashlib.sha256(json.dumps([nodes,drivers(g),links],sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()

def verify_material(D,report,p):
    old=D.materials[OLD];new=D.materials[NEW];assert old.use_fake_user and new!=old and D.objects['Wood continuous bole · shared annual rings'].data.materials[0]==new
    for j,name in enumerate((PRIMARY,NEIGHBOR)):
        im=D.images[name];assert hashlib.sha256(read_image(im)).hexdigest()==p[('old_primary_sha256','old_neighbor_sha256')[j]]
        new_im=D.images[IMAGE_NAMES[j]];assert hashlib.sha256(read_image(new_im)).hexdigest()==EXPECTED[j]
    assert graph(old.node_tree)==report['actual_old_material_full_graph_sha256'];assert graph(new.node_tree,{IMAGE_NAMES[0]:PRIMARY,IMAGE_NAMES[1]:NEIGHBOR})==report['actual_old_material_full_graph_sha256']
    for name,j in report['changed_image_nodes']:assert new.node_tree.nodes[name].image.name==IMAGE_NAMES[j] and old.node_tree.nodes[name].image.name==(PRIMARY,NEIGHBOR)[j]
    for name,i,a,b in report['changed_material_slots']:assert a==OLD and b==NEW and D.meshes[name].materials[i]==new
    actual=sorted((m.name,j)for m in D.meshes for j,x in enumerate(m.materials)if x==new);assert actual==sorted((n,i)for n,i,a,b in report['changed_material_slots']);return actual

def main():
    assert bpy.app.version==(4,3,2)and not bpy.context.preferences.filepaths.use_scripts_auto_execute;pins();a,s,base,p=gate();argv=sys.argv[sys.argv.index('--')+1:];mode=argv[0];S=bpy.context.scene;D=bpy.data
    if mode=='author':
        raise AssertionError('V7382 verification-only route: no duplicate material author')
        assert len(argv)==3 and argv[2]=='ROOT_COORDINATED_EUC_V7381_SOURCE_MATERIAL_AUTHOR_ONLY';dst=Path(argv[1]);assert not dst.exists()and not dst.is_symlink()and bpy.data.filepath==str(M.resolve());clock_screen(bpy,S,D);old_graph=graph(D.materials[OLD].node_tree)
        fact=install_exact(bpy,PROOF,PRIMARY_RAW,NEIGHBOR_RAW);fact['actual_old_material_full_graph_sha256']=old_graph;verify_material(D,fact,p);snap=fingerprint_geometry(bpy,S,D);assert snap['geometry_sha256']==fact['unchanged_raw_geometry_and_clocks'];fact['actual_snapshot']=snap;fact['original_source_master_sha256']=MASTER_SHA;fact['original_source_stock_sha256']=ST_SHA;fact['art_accepted']=False;gate()
        assert not bpy.utils.blend_paths(absolute=False,packed=False);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(dst.resolve()),compress=True,check_existing=False);gate();fact.update(actual_material_author_pass=True,actual_material_master_sha256=H(dst),actual_material_master_bytes=dst.stat().st_size);print(json.dumps(fact,sort_keys=True),flush=True)
    elif mode=='reopen':
        assert len(argv)==5 and argv[4]=='ROOT_COORDINATED_EUC_V7382_EFFICIENT_EXACT_REOPEN_ONLY';dst=Path(argv[1]);h=argv[2];seal=Path(argv[3]);q=json.loads(seal.read_bytes());assert q['actual_material_author_pass']and q['actual_material_master_sha256']==h and H(dst)==h and bpy.data.filepath==str(dst.resolve());r=q['actual_author_report'];clock_screen(bpy,S,D);verify_material(D,r,p);z=fingerprint_geometry(bpy,S,D);assert z==r['actual_snapshot']
        native=reopen(bpy,S,D,a['actual_author_report']);assert native['actual_native_candidate_ready']and native['actual_same_delta_source_float32_sha256']==DELTA and native['actual_same_delta_source_float32_sha256']==a['actual_author_report']['actual_delta_source_float32_sha256'];assert fingerprint_geometry(bpy,S,D)==z;verify_material(D,r,p);gate();assert H(dst)==h and not bpy.utils.blend_paths(absolute=False,packed=False)
        print(json.dumps(dict(actual_independent_material_stock_pass=True,actual_material_master_sha256=h,actual_efficient_exact_custody_hash_same_as_author=True,actual_snapshot=z,actual_native_physical_stock=native,actual_same_date_only=True,original_source_master_sha256=MASTER_SHA,art_accepted=False),sort_keys=True),flush=True)
    elif mode=='render':
        assert len(argv)==7 and argv[6]=='ROOT_COORDINATED_EUC_V7382_F423_MATCHED_CLOSE_ONLY';dst=Path(argv[1]);h=argv[2];au=Path(argv[3]);stock=Path(argv[4]);out=Path(argv[5]);aut=json.loads(au.read_bytes());st=json.loads(stock.read_bytes());assert aut['actual_material_author_pass']and st['actual_independent_material_stock_pass'] and st['author_seal_sha256']==H(au)and st['actual_material_master_sha256']==aut['actual_material_master_sha256']==h and H(dst)==h and bpy.data.filepath==str(dst.resolve());stockreport=st['actual_stock_report'];native=stockreport['actual_native_physical_stock'];assert native['actual_native_candidate_ready']and native['actual_same_delta_source_float32_sha256']==DELTA
        screen=native['actual_native_reopened_contact_screen'];assert set(map(int,screen['three_current_date_checks']))=={1001875,1002483,1001761}and len(screen['native_visible_refined_actor_ids'])==11 and len(screen['native_visible_legacy_actor_ids'])==39
        for rows in screen['three_current_date_checks'].values():
            assert len(rows)==4 and {tuple(x['diags'])for x in rows}=={(0,0),(0,1),(1,0),(1,1)}
            for x in rows:assert x['host_contact_count']==0 and x['self_contact_count']==0 and x['min_signed_m']>0 and x['physical']['paired_orientation_failures']==0 and all(y[2]==0 for y in x['adjacent'])and x['peer_count']==49
        verify_material(D,aut['actual_author_report'],p);assert fingerprint_geometry(bpy,S,D)==stockreport['actual_snapshot'];S.frame_set(423);bpy.context.view_layer.update();clock=next(x for x in S.objects if x.name.startswith('Clock · plant age apart from local weather'));c={k:float(clock[k])for k in ('Years','Day','Wind')};assert c=={'Years':27.5,'Day':203.,'Wind':.58};cam=D.objects['Detail · trunk sheets and fine dry lips'];mat=[list(x)for x in cam.matrix_world];prior=base['actual_f423_report'];assert cam.type=='CAMERA'and cam.data.type=='ORTHO'and abs(float(cam.data.ortho_scale)-prior['actual_camera_ortho'])<1e-7 and max(abs(x-y)for a,b in zip(mat,prior['actual_camera_matrix'])for x,y in zip(a,b))<1e-7
        assert out.is_dir()and not out.is_symlink()and not bpy.utils.blend_paths(absolute=False,packed=False);exposure=float(S.view_settings.exposure);S.camera=cam;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=8;S.cycles.seed=579;S.cycles.use_denoising=False;S.render.resolution_x=432;S.render.resolution_y=832;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.film_transparent=False;cam.data.dof.use_dof=False
        png=out/'actual-v738-f423-matched-close.png';receipt=out/'actual-v738-f423-matched-close.json';assert not png.exists()and not receipt.exists();S.render.filepath=str(png);bpy.ops.render.render(write_still=True);head=png.read_bytes()[:33];assert head[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>II',head[16:24])==(432,832)and head[24:26]==b'\x08\x02';assert H(dst)==h and {k:float(clock[k])for k in c}==c and float(S.view_settings.exposure)==exposure and [list(x)for x in cam.matrix_world]==mat;gate()
        fact=dict(scope='Actual V738 alternate mature cortex same-camera f423 close, no denoise; not full lifecycle/artist acceptance',actual_material_master_sha256=h,actual_independent_reopen_seal_sha256=H(stock),actual_author_seal_sha256=H(au),actual_baseline_stock_sha256=BASE_SHA,actual_frame=423,actual_clock=c,actual_camera_name=cam.name,actual_camera_matrix=mat,actual_ortho_scale=float(cam.data.ortho_scale),actual_render_size=[432,832],actual_samples=8,actual_seed=579,actual_exposure=exposure,actual_denoising=False,actual_image_sha256=H(png),actual_image_bytes=png.stat().st_size,actual_native_render_completed=True,art_accepted=False)
        with receipt.open('x')as f:json.dump(fact,f,sort_keys=True,indent=2);f.write('\n')
        print(json.dumps(fact,sort_keys=True),flush=True)
    else:raise SystemExit('unknown V738 native child')
if __name__=='__main__':main()
