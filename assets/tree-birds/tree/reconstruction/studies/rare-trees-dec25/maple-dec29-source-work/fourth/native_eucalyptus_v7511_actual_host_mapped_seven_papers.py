"""ROOT-only exact V7381/V7382 parent plus V745 smooth age material and seven
V7463/V748 actual closed paper sources. Same-date only. Existing 50 paper bodies
independently evaluated and compared, old raw geometry fingerprint unchanged.
No unchanged prior scene reauthor, no native launch from specialist.
"""
import argparse,hashlib,json,math,sys,struct,collections
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import bpy
HERE=Path(__file__).resolve().parent;THIRD=HERE.parent/'third';R=Path('/workspace/shared/rare-trees-dec25/eucalyptus-github-reconstruction-r1');sys.dont_write_bytecode=True;sys.path[:0]=[str(THIRD),str(R),str(HERE.parent)]
import native_eucalyptus_v7382_efficient_reopen_matched_close as prev
from native_eucalyptus_v7382_exact_efficient_custody import fingerprint_geometry,read_image,packed_image,drivers
from native_v706_current_f423_three_lip_specimen import clock_screen,kernel,readmesh,actor_rows,legacy_visible
# Blender -P does not guarantee script directory on sys.path. Load only
# the exact known ordinary source helper by literal absolute pinned path.
import importlib.util
_transport_path=Path('/workspace/scratch/95c7f6fd97aa/maple-dec29-source-work/fourth/eucalyptus_actual_paper_host_chart_transport_v751.py')
assert _transport_path.is_file() and not _transport_path.is_symlink() and hashlib.sha256(_transport_path.read_bytes()).hexdigest()=='2ea641f5fd3d5216404361e2a3faa2894fec8c763bb9501fc260137f0ee6ebe8'
_spec=importlib.util.spec_from_file_location('exact_v751_native_host_chart_transport',str(_transport_path));assert _spec and _spec.loader;_transport=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_transport);map_paper=_transport.map_paper
W=HERE.parent.parent
MASTER=W/'euc-dec29-v7381-typed-broad-living-cortex-native-v1'/'Eucalyptus-V7381-Actual-Broad-Living-Cortex-F423.blend'
# Actual parent path supplied from root wrapper, exact hash independently pinned.
MH='7a848fcc5cca0398b6653d9e8dd1968d22993fd909f13401bd47f926e07b88df'
AH='efebfdc574080307adfd0b786e78df141f9d7e7ce554d0580ca63adb07b7c2ff'
SH='b8f154e636047068620a07d12c2120951b666c0000ac400c1a40158f698823dd'
PIMG=HERE/'v745-proof/eucalyptus-age-edge-continuity-v745-primary.raw';NIMG=HERE/'v745-proof/eucalyptus-age-edge-continuity-v745-neighbor.raw';P745=HERE/'v745-proof/eucalyptus-actual-age-edge-continuity-v745-proof.json'
PS=HERE/'v7463-proof/eucalyptus-actual-wide-cohort-peeling-v7463-source.json';P746=HERE/'v7463-proof/eucalyptus-actual-wide-cohort-peeling-v7463-proof.json'
NEW='V751 smooth actual living cortex age continuum';NAMES=('V751 actual continuum primary exposure phase','V751 actual continuum neighboring phase');PAPER='V751 actual broad current-date cortical paper';PAPER_IDS=(3000000,3001000,3001001,3001002,3001003,3001004,3001005);PAPER_NAMES=tuple(PAPER+' '+str(i)for i in PAPER_IDS);MATERIALS=('Replayed dry old outer physical paper rind','Replayed pale fibrous real paper underside','Replayed oxidized thin torn edge')
IMHASH=('7be9d58baf0e60dc4c9adf19f853eb85b626d934fed6d742691bea9aef55db71','33201655c1641d51c936bd067cdefd6fadc6a58493f7018459a5a6fc41f23ff1')
def H(b):return hashlib.sha256(b).hexdigest()
def sha(p):return prev.H(p)
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def exact(p,h):return prev.exact(p,h)
def read(p,h):return json.loads(exact(p,h).read_bytes())
def source():
    q=read(P745,'7031f6849c0c9c0dbe4ab73148088628aff5fc2ced7630c8b5dc4d360630ff6f');r=read(P746,'8d8edf95a6ba148e92dcd9a2feb8f61b310a264ec61b65f8bb12408c2fa6bc25')
    assert q['original_sheet_rgba_exact'] and q['actual_locked_physical_sheet_cells']==372310 and q['actual_phase_labels_from_original'] and q['actual_older_weather_fields_exact']
    assert r['actual_broad_laminae_admitted']==1 and r['actual_original_active_paper_count']==50 and r['explicit_homologous_paired_facet_topology'] and r['actual_attempted_held']==0
    a=exact(PIMG,IMHASH[0]).read_bytes();b=exact(NIMG,IMHASH[1]).read_bytes();z=read(PS,'08a5d1706f76b6216f738875c0bc7201875248d721794bbd9ef92410dfe6339f');assert len(z)==1
    t=read(HERE/'v748-proof/eucalyptus-actual-older-cohort-longitudinal-runs-v748-proof.json','495e5d262f69af863df229a38a2d6c4bc8f2a8f16706ce66cc8ecbfaa0cc8964');more=read(HERE/'v748-proof/eucalyptus-actual-older-cohort-longitudinal-runs-v748-source.json','020a99fdac15434fbf5b5f0843bf7af51b857ecb34203b60860ae768b21b8989');assert len(more)==6 and t['prior_V7463_broad_paper_preserved'] and t['actual_broad_laminae_admitted']==6 and t['actual_original_paper_unchanged'];z+=more;assert tuple(x['id']for x in z)==PAPER_IDS;return a,b,z
def original_geometry():
    S=bpy.context.scene;D=bpy.data;return fingerprint_geometry(bpy,SimpleNamespace(objects=[o for o in S.objects if o.name not in PAPER_NAMES]),SimpleNamespace(meshes=[m for m in D.meshes if m.name not in PAPER_NAMES],node_groups=D.node_groups))
def expected_geometry(stock,changed=False):
    z=json.loads(json.dumps(stock['actual_stock_report']['actual_snapshot']))
    if changed:
        for name,mats in z['material_slots'].items():z['material_slots'][name]=[NEW if x==prev.NEW else x for x in mats]
    return z
def material_install(a,b):
    D=bpy.data;old=D.materials[prev.NEW];assert D.materials.get(NEW)is None;old.use_fake_user=True;new=old.copy();new.name=NEW;assert new.name==NEW;originals=[D.images[n]for n in prev.IMAGE_NAMES];target=tuple(packed_image(D,n,x)for n,x in zip(NAMES,(a,b)))
    changes=[]
    for n in new.node_tree.nodes:
        if n.bl_idname=='ShaderNodeTexImage' and n.image in originals:
            j=originals.index(n.image);changes.append((n.name,j));n.image=target[j]
    assert len(changes)>=4 and set(j for n,j in changes)=={0,1}
    assert prev.graph(new.node_tree,{x:y for x,y in zip(NAMES,prev.IMAGE_NAMES)})==prev.graph(old.node_tree)
    for m in D.meshes:
        for j,x in enumerate(m.materials):
            if x==old:m.materials[j]=new
    assert D.objects['Wood continuous bole · shared annual rings'].data.materials[0]==new
def material_check():
    D=bpy.data;old=D.materials[prev.NEW];new=D.materials[NEW];assert old.use_fake_user and D.objects['Wood continuous bole · shared annual rings'].data.materials[0]==new
    for i,n in enumerate(NAMES):
        assert H(read_image(D.images[n]))==IMHASH[i] and H(read_image(D.images[prev.IMAGE_NAMES[i]]))==prev.EXPECTED[i]
    x=prev.graph(old.node_tree);assert prev.graph(new.node_tree,{a:b for a,b in zip(NAMES,prev.IMAGE_NAMES)})==x
    return x
def old_physical():
    S=bpy.context.scene;D=bpy.data;clock=clock_screen(bpy,S,D);ns=kernel();B=json.loads(ns['get']('cache/source-expectations.json'))['blueprint'];V,F=readmesh(bpy,D.objects['Wood continuous bole · shared annual rings']);assert len(V)==22913 and F==[tuple(f)for f in B['faces']]
    paper=D.objects['V61 actual host bound cortical paper shells'];ref,faces,ids,loc=actor_rows(bpy,paper);assert len(ref)==11 and len(faces)==31268
    oldactors={r['patch_id']:D.objects[f'Actual loose bark ribbon E {i:03d}']for i,r in enumerate(B['ribbons'])}
    for prefix,path in [('V43 additional actual mature longitudinal dry peel','independent-peel-age-layer/new-accepted-peel-source.json'),('V44 actual secondary older dry peel flake','secondary-witness/new-accepted-secondary-flake-source.json'),('V45 actual broad primary old cortex lamina','broad-witness/new-accepted-broad-primary-lamina-source.json')]:
        for i,r in enumerate(json.loads(ns['get'](path))):oldactors[r['patch_id']]=D.objects[f'{prefix} {i:03d}']
    assert len(oldactors)==109;legacy=legacy_visible(bpy,dict(oldactors=oldactors));assert len(legacy)==39
    allpaper={int(k):(v,[tuple(f)for f in ns['refs'][k]['actual_refined_closed_faces']])for k,v in ref.items()};allpaper.update(legacy);assert len(allpaper)==50
    def hashmesh(v,f):return H(v.astype('<f8').tobytes()+raw(f))
    return dict(ns=ns,clock=clock,host=V,host_faces=F,paper=allpaper,custody=dict(host=hashmesh(V,F),papers={str(k):hashmesh(*v)for k,v in sorted(allpaper.items())},refined_ids=sorted(ref),legacy_ids=sorted(legacy)))
def paper_install(r,x):
    S=bpy.context.scene;D=bpy.data;name=PAPER+' '+str(r['id']);V,transport=map_paper(r,x['ns']['bole'],x['host']);print('V751 exact physical host transport',json.dumps(transport,sort_keys=True),flush=True);F=[tuple(f)for f in r['faces']];assert V.shape==(550,3)and len(F)==1096 and D.objects.get(name)is None and D.meshes.get(name)is None
    me=D.meshes.new(name);me.from_pydata(V.tolist(),[],F);me.update();ob=D.objects.new(name,me);S.collection.objects.link(ob)
    for name in MATERIALS:me.materials.append(D.materials[name])
    roles=np.asarray([1 if j%4 in(0,1) else 0 for j in range(24*10*4)]+[2]*(len(F)-24*10*4),'i4');me.polygons.foreach_set('material_index',roles);me.polygons.foreach_set('use_smooth',np.ones(len(F),'?'))
    host=x['host'];idx=np.asarray(r['actual_host_vertex_indices'],'i4');wt=np.asarray(r['actual_host_vertex_weights'],'f8');seat=np.einsum('ijk,ij->ik',host[idx],wt);mid=(V[:275]+V[275:])*.5;rest=np.concatenate((seat,seat));lip=np.minimum(1.,np.linalg.norm(mid-seat,axis=1)/r['maximum_free_lip_lift_m']);lip=np.r_[lip,lip]
    for name,typ,field,values in [('peel_lip','FLOAT','value',lip.astype('<f4')),('peel_phase','FLOAT','value',np.full(550,r['source_phase'],'f4')),('bark_rest_position','FLOAT_VECTOR','vector',rest.astype('<f4').ravel())]:
        at=me.attributes.new(name,typ,'POINT');at.data.foreach_set(field,values)
    # Literal same-date candidate. Exact boolean simple expression, safely
    # hide outside verified physical source date; no other date claim.
    for key in ('hide_render','hide_viewport'):
        fc=ob.driver_add(key);d=fc.driver;d.type='SCRIPTED';d.expression='abs(frame-423)+abs(a-27.5)+abs(y-203)+abs(w-0.58)>0.00001'
        for name,obj,path in [('a',x['clock'],'["Years"]'),('y',x['clock'],'["Day"]'),('w',x['clock'],'["Wind"]')]:
            v=d.variables.new();v.name=name;v.type='SINGLE_PROP';v.targets[0].id=obj;v.targets[0].data_path=path
        assert d.is_simple_expression
    bpy.context.view_layer.update();return ob
def verify_paper(r,x,new):
    name=PAPER+' '+str(r['id']);ob=bpy.data.objects[name];me=ob.data;assert ob.type=='MESH'and me.name==name and tuple(ob.location)==(0,0,0)and tuple(ob.scale)==(1,1,1)and not ob.modifiers and not ob.hide_render and not ob.hide_viewport
    V,transport=map_paper(r,x['ns']['bole'],x['host']);F=[tuple(f)for f in r['faces']];actual,af=readmesh(bpy,ob);assert af==F and np.array_equal(actual.astype('<f4'),V.astype('<f4'))
    assert tuple(z.name for z in me.materials)==MATERIALS;roles=np.empty(len(F),'i4');me.polygons.foreach_get('material_index',roles);assert np.array_equal(roles,np.asarray([1 if j%4 in(0,1)else 0 for j in range(24*10*4)]+[2]*(len(F)-24*10*4),'i4'))
    d=drivers(ob);assert len(d)==2 and {z[0]for z in d}=={'hide_render','hide_viewport'};assert all(f.driver.is_valid and f.driver.is_simple_expression for f in ob.animation_data.drivers)
    ns=x['ns'];tri=ns['triang'];contacts=ns['contacts'];selfcontacts=ns['selfcontacts'];closest=ns['closest'];T=tri(F,0);A=actual[T];lo=A.min((0,1));hi=A.max((0,1));rows=[]
    # Same exact actual native two-diagonal host/peer and strict nonincident
    # self, plus positive signed host clearance along actual chart normals.
    I=np.asarray(r['actual_host_vertex_indices'],'i4');wt=np.asarray(r['actual_host_vertex_weights'],'f8');base=np.einsum('ijk,ij->ik',x['host'][I],wt);rings=x['host'][:336*64].reshape(336,64,3);cent=rings.mean(1);c=np.einsum('ijk,ij->ik',cent[I//64],wt);rad=base-c;rad/=np.maximum(np.linalg.norm(rad,axis=1,keepdims=True),1e-15);rad=np.concatenate((rad,rad))
    s0,h0=selfcontacts(actual,T,np.ones(len(actual),bool));assert h0==0
    for diag in (0,1):
        J=tri(x['host_faces'],diag);B=x['host'][J];B=B[np.all(B.max(1)>=lo-.05,axis=1)&np.all(B.min(1)<=hi+.05,axis=1)];n,h=contacts(A,B);print('V751 actual paper/wood strict',r['id'],diag,n,h,flush=True);assert h==0,(r['id'],diag,n,h)
        Q,N,k=closest(actual,B);# orient closest host normal using original paired root chart outward direction
        dot=np.einsum('ij,ij->i',N,rad);N=N*np.where(dot<0,-1,1)[:,None];signed=np.einsum('ij,ij->i',actual-Q,N);print('V751 actual paper signed minimum',r['id'],diag,float(signed.min()),flush=True);assert float(signed.min())>0,(r['id'],diag,float(signed.min()))
        peers=[];skipped=0
        for i,(p,f)in sorted({**x['paper'],**{i:v for i,v in new.items()if i!=r['id']}}.items()):
            if np.any(p.max(0)<lo)or np.any(hi<p.min(0)):skipped+=1;continue
            k,n2=contacts(A,p[tri(f,diag)]);assert n2==0,(i,diag,n2);peers.append([i,k,n2])
        assert len(peers)+skipped==56;rows.append(dict(actual_host_diag=diag,actual_host_narrow=n,actual_host_hits=h,actual_min_signed_host_clearance_m=float(signed.min()),actual_peer_count=56,actual_adjacent=peers,actual_separated_peer_count=skipped))
    a=actual[:275];b=actual[275:];thick=np.linalg.norm(b-a,axis=1);assert np.max(np.abs(thick-.00038))<1e-7
    fields={}
    for name,field,N0 in [('peel_lip','value',550),('peel_phase','value',550),('bark_rest_position','vector',1650)]:
        z=np.empty(N0,'f4');me.attributes[name].data.foreach_get(field,z);fields[name]=H(z.tobytes())
    return dict(actual_paper_id=r['id'],actual_source_to_native_host_chart_transport=transport,new_paper_geometry_sha256=H(actual.astype('<f4').tobytes()+raw(F)),actual_native_vertex_count=len(actual),actual_native_face_count=len(F),actual_paired_thickness_minmax_m=[float(thick.min()),float(thick.max())],actual_nonincident_self_contacts=h0,actual_nonincident_self_candidate_pairs=s0,actual_native_contact_rows=rows,new_paper_driver_hash=H(raw(d)),paper_material_fields=fields)

def main(mode,parent,p_author,p_stock,master,receipt,author=None,stock=None,out=None):
    a,b,rows=source();PA=read(p_author,AH);PS0=read(p_stock,SH);assert PA['actual_material_author_pass']and PS0['actual_independent_material_stock_pass'] and PA['actual_material_master_sha256']==PS0['actual_material_master_sha256']==MH and PS0['author_seal_sha256']==AH;exact(parent,MH);prev.gate();S=bpy.context.scene;D=bpy.data
    if mode=='author':
        assert sha(Path(bpy.data.filepath))==MH and not master.exists()
        assert original_geometry()==expected_geometry(PS0);prev.verify_material(D,PA['actual_author_report'],json.loads(prev.PROOF.read_bytes()));x0=old_physical()
        assert set(x0['custody']['refined_ids'])==set(PS0['actual_stock_report']['actual_native_physical_stock']['actual_native_reopened_contact_screen']['native_visible_refined_actor_ids']);assert set(x0['custody']['legacy_ids'])==set(PS0['actual_stock_report']['actual_native_physical_stock']['actual_native_reopened_contact_screen']['native_visible_legacy_actor_ids'])
        material_install(a,b)
        for row in rows:paper_install(row,x0)
        x=old_physical();assert x0['custody']==x['custody'];new={row['id']:readmesh(bpy,D.objects[PAPER+' '+str(row['id'])])for row in rows};v=[verify_paper(row,x,new)for row in rows];assert original_geometry()==expected_geometry(PS0,True);mat=material_check();assert not bpy.utils.blend_paths(absolute=False,packed=False);bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
    else:
        assert Path(bpy.data.filepath)==master.resolve()and author is not None;prior=json.loads(author.read_bytes());assert prior['actual_master_sha256']==sha(master) and prior['parent_master_sha256']==MH and prior['actual_parent_stock_seal_sha256']==SH
        x=old_physical();new={row['id']:readmesh(bpy,D.objects[PAPER+' '+str(row['id'])])for row in rows};v=[verify_paper(row,x,new)for row in rows];mat=material_check();assert x['custody']==prior['actual_original_evaluated_paper_custody'] and v==prior['actual_new_paper_stock'] and mat==prior['actual_parent_material_graph'] and original_geometry()==expected_geometry(PS0,True)
    q=dict(mode=mode,actual_master_sha256=sha(master),parent_master_sha256=MH,actual_parent_stock_seal_sha256=SH,actual_original_geometry_and_clocks_exact=True,actual_original_evaluated_paper_custody=x['custody'],actual_parent_material_graph=mat,actual_new_paper_stock=v,actual_new_paper_count=7,actual_new_living_images=list(IMHASH),same_date_only=True,art_accepted=False)
    if mode=='render':
        assert stock and out and not(out/'actual.png').exists();s=json.loads(stock.read_bytes());assert all(s[k]==q[k]for k in q if k!='mode')
        cam=D.objects['Detail · trunk sheets and fine dry lips'];p=json.loads(prev.BASE.read_bytes())['actual_f423_report'];matrix=[list(x)for x in cam.matrix_world];assert max(abs(x-y)for aa,bb in zip(matrix,p['actual_camera_matrix'])for x,y in zip(aa,bb))<1e-7 and abs(float(cam.data.ortho_scale)-p['actual_camera_ortho'])<1e-7
        S.camera=cam;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=8;S.cycles.seed=579;S.cycles.use_denoising=False;S.render.resolution_x=432;S.render.resolution_y=832;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.film_transparent=False;cam.data.dof.use_dof=False;dst=out/'actual.png';S.render.filepath=str(dst);bpy.ops.render.render(write_still=True);bb=dst.read_bytes();assert bb[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',bb[16:24])==(432,832) and bb[24:26]==b'\x08\x02' and sha(master)==q['actual_master_sha256'];q.update(actual_native_render_completed=True,actual_denoising=False,actual_samples=8,actual_image_sha256=H(bb),actual_image_bytes=len(bb),actual_stock_receipt_sha256=sha(stock),actual_camera_matrix=matrix)
    with receipt.open('xb')as f:f.write(raw(q));print(json.dumps(q,sort_keys=True),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=('author','stock','render'));[p.add_argument(x,type=Path)for x in ('parent','parent_author','parent_stock','master','receipt')];[p.add_argument('--'+x,type=Path)for x in ('author','stock','out')];p.add_argument('--permit',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert a.permit=='ROOT_EUC_V7511_'+a.mode.upper()+'_CHILD_ONLY';main(a.mode,a.parent,a.parent_author,a.parent_stock,a.master,a.receipt,a.author,a.stock,a.out)
