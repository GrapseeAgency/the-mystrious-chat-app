"""Root-only actual stocked asymmetric root/two connected collars with
true rooted herb cover and proposed prior-season physical litter, shared
source compound leaf adaxial/abaxial correction, exact 15 recovered
original adult actors. Existing original data/material preserved and
full old stock explicitly restored for identical independent verification."""
from pathlib import Path
import sys,json,hashlib,importlib.util
import numpy as np
import bpy
from mathutils import Matrix
D=Path(__file__).resolve().parent;R=D.parent.parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def need(p,h):assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
BASE=D/'dec29-silk-asymmetric-root-two-qualified-collars-native-v1';BM=BASE/'Persian-Silk-Asymmetric-Root-Two-Qualified-Collars-v1.blend';BA=BASE/'fresh-native-author-receipt.json';BS=BASE/'fresh-native-stock-receipt.json';BMS='ee7dea08da84cd79345ac56d5953e77dc042725d955c24e58a2041a7724ee7b0';BAS='da629084ca7796eb8c85bbb14963e7553cfeb2ae52bedbfbc534bcaecb45ebda';BSS='10f3c367b4f4fda7820bebff550e5ccedd8c256f26d8c6f52040c253012a5bd6'
C=D/'dec29-silk-fresh-adult-nonterminal-canopy-recovery-v1';CP=C/'fresh-silk-adult-nonterminal-canopy-recovery.npz';CR=C/'fresh-silk-adult-nonterminal-canopy-recovery-receipt.json';CPS='ad700a65fc7444913b0e5d035188068df70ca4a44bd9be68d4bbc6639e122e7d';CRS='01d438902d684bf834f87ac2878e922dc999d9712b3f2cfcb4b3c8a07c616387'
H=D/'dec29-silk-mature-graded-patchy-herbaceous-habitat-v1';HP=H/'fresh-silk-mature-graded-patchy-habitat.npz';HR=H/'fresh-silk-mature-graded-patchy-habitat-receipt.json';HPS='d14e3730d43abb7f987dd32c7678ce62bd3500cb85bc9b26eecf1ed820fbc7ae';HRS='7a76ad32ed8e380cbfd939a62f0eb8f28530893ed9a605e4e216910b58aee663'
L=D/'dec29-silk-actual-settled-leaf-rachis-habitat-litter-v1';LP=L/'silk-actual-settled-leaf-rachis-habitat-litter.npz';LR=L/'silk-actual-settled-leaf-rachis-habitat-litter-receipt.json';LPS='d2b1e04a6469cafd5a2f9b204eb0fcff8e968c2d31c20a2f5091d65688b2ecd8';LRS='4e3ae37b43ebed82af067fbe71334c4777c72566b750eeccf9b7db0db1857936'
M=D/'dec29-silk-mature-actual-bipinnate-surface-material-v1';MP=M/'silk-mature-actual-bipinnate-surface-material.npz';MR=M/'silk-mature-actual-bipinnate-surface-material-receipt.json';MPS='bdd770b5c17c0e79eee166e2e3d493436398f23c5ddafe2aa8725cad4b33a90d';MRS='4dabbe66e0a516ea6138f0b5b1953a984e4cdca9cf523a6dca75db2659469d9e'
helper=need(D/'native_dec29_silk_asymmetric_root_two_qualified_collars_author_stock_v1.py','130dded0a27ea84a6336f62ca19d0c503c5ed5c1f302b7fc3a094c262a9326a9');spec=importlib.util.spec_from_file_location('actual_stocked_silk_combined_root',helper);N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
Leaf=N.N.N.N.N
COL='Actual grass litter and fifteen recovered leaf actors';GRASS='Actual 8378 rooted temperate grass blades';LITTER='Proposed older-season 700 real settled fragments';GM='Fresh Albizia physical herbaceous material';LM='Actual source dry lamina and rachis pigment';GREEN='Actual grass source green factor';LCLR='Actual dry organ pigment linear';
def oldname(k):return f'donor_{k} | shared entire physical compound organ'
def newname(k):return f'Silk mature donor {k} differentiated physical surfaces'
def objname(i,id):return f'Fresh adult compound leaf {int(id):04d}' if i<2690 else f'Fresh recovered original compound leaf {int(id):04d}' if i<2835 else f'Fresh original nonterminal compound leaf {int(id):04d}'
def rootname(i,id):return f'Fresh true material pulvinus root {int(id):04d}' if i<2690 else f'Fresh recovered original material pulvinus {int(id):04d}' if i<2835 else f'Fresh original nonterminal material pulvinus {int(id):04d}'
def inputs():
 for p,h in ((BM,BMS),(BA,BAS),(BS,BSS)):need(p,h)
 a=json.loads(BA.read_bytes());b=json.loads(BS.read_bytes());assert a['actual_fresh_native_author_pass']and b['actual_fresh_native_stock_pass']and a['actual_master_sha256']==BMS==b['actual_master_sha256']and b['actual_author_receipt_sha256']==BAS
 cr=json.loads(need(CR,CRS).read_bytes());c=dict(np.load(need(CP,CPS),allow_pickle=False));hr=json.loads(need(HR,HRS).read_bytes());h=dict(np.load(need(HP,HPS),allow_pickle=False));lr=json.loads(need(LR,LRS).read_bytes());l=dict(np.load(need(LP,LPS),allow_pickle=False));mr=json.loads(need(MR,MRS).read_bytes());m=dict(np.load(need(MP,MPS),allow_pickle=False));assert cr['actual_new_source_qualified_count']==2850 and cr['actual_new_recovered_original_actor_count']==15 and hr['actual_source_pass']and hr['actual_blade_count']==8378 and lr['actual_source_pass']and lr['actual_old_previous_season_prospective_fragment_count']==700 and mr['actual_source_pass']
 for rec in(cr,hr,lr,mr):
  for p,hs in rec['source_hashes'].items():need(R/p,hs)
 for x,rec in((h,hr),(l,lr),(m,mr)):
  for k,v in x.items():assert hd(v)==rec['actual_array_hashes'][k]
 P=D/'dec28-silk-fresh-mature-leaf-instancing-partition-v1/fresh-silk-mature-leaf-instancing-partition-source.npz';part=dict(np.load(need(P,'0cf2581967b60fd42c3dcbe01844de931ae2411f63897e6aed592a231093b83a'),allow_pickle=False));assert np.array_equal(c['source_actor_ids'],m['actual_source_actor_ids'])and np.all(c['source_actor_gate'][0])and np.all(c['source_actor_open_fraction'][0]==1)and l['actual_litter_settled_gate'][0,:700].all()and not l['actual_litter_settled_gate'][0,700:].any()
 old=N.inputs();oldc=dict(np.load(need(D/'dec28-silk-fresh-adult-canopy-original-terminal-recovery-v1/fresh-silk-adult-canopy-original-terminal-recovery.npz','ace1c6a06327d3a08828ec56fd2bdae58639cfb405370f1bd6e9aaf5ff7d45b9'),allow_pickle=False));assert np.array_equal(c['source_actor_ids'][:2835],oldc['source_actor_ids'])
 for k in('source_actor_world_locations','source_actor_world_basis','source_actor_parent_radius_and_petiole_base'):assert np.array_equal(c[k][:,:2835],oldc[k])
 root=old[3]['vertices'];g=h['actual_grass_vertices'][0].reshape(-1,28,3);low=root[root[:,2]<=g[:,:,2].max()];assert not np.any(np.all((g.max(1)>=low.min(0))&(g.min(1)<=low.max(0)),axis=1))
 return a,b,c,h,l,m,part,old
def pigmentmat(old):
 mat=old.copy();mat.name='Silk physical differentiated '+old.name;t=mat.node_tree;bs=t.nodes.get('Principled BSDF');assert not bs.inputs['Base Color'].is_linked;base=tuple(bs.inputs['Base Color'].default_value);info=t.nodes.new('ShaderNodeObjectInfo');info.name='Exact actor encoded pigment';scale=t.nodes.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.name='Decode actor pigment x1.10';scale.inputs['Scale'].default_value=1.10;t.links.new(info.outputs['Color'],scale.inputs[0]);mix=t.nodes.new('ShaderNodeMixRGB');mix.name='Source exact actor pigment multiplier';mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.;mix.inputs[1].default_value=base;t.links.new(scale.outputs['Vector'],mix.inputs[2]);t.links.new(mix.outputs['Color'],bs.inputs['Base Color'])
 for n in t.nodes:
  if n.type=='BSDF_TRANSLUCENT':t.links.new(mix.outputs['Color'],n.inputs['Color'])
 return mat
def grassmat():
 mat=bpy.data.materials.new(GM);mat.use_nodes=True;t=mat.node_tree;bs=t.nodes.get('Principled BSDF');a=t.nodes.new('ShaderNodeAttribute');a.name=a.attribute_name=GREEN;mix=t.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.22,.15,.065,1);mix.inputs[2].default_value=(.061,.20,.031,1);t.links.new(a.outputs['Fac'],mix.inputs[0]);t.links.new(mix.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.67;return mat
def littermat():
 mat=bpy.data.materials.new(LM);mat.use_nodes=True;t=mat.node_tree;bs=t.nodes.get('Principled BSDF');a=t.nodes.new('ShaderNodeAttribute');a.name=a.attribute_name=LCLR;t.links.new(a.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.85;return mat
def encoded(m,i):return tuple(float(v)/1.10 for v in m['actual_actor_leaf_pigment_multiplier'][0,i])+(1.,)
def add(c,h,l,m,part):
 S=bpy.context.scene;col=bpy.data.collections.new(COL);S.collection.children.link(col);new={};orig={k:bpy.data.meshes[oldname(k)]for k in range(2,7)};greens=list(orig[2].materials);assert len(greens)==6;materials=[pigmentmat(mat)for mat in greens]
 for k in range(2,7):
  o=orig[k];o.use_fake_user=True;z=o.copy();z.name=newname(k);z.materials.clear();[z.materials.append(q)for q in materials];Leaf.matidx(z,m[f'donor_{k}_distal_material_indices']);new[k]=z
 for i,id in enumerate(c['source_actor_ids']):
  k=int(c['source_actor_donor_variants'][i]);tag=f'donor_{k}';M=Matrix(Leaf.pose(c,i))
  if i<2835:
   o=bpy.data.objects[objname(i,id)];assert o.data==orig[k] and tuple(o.color)==(1.,1.,1.,1.);o.data=new[k]
  else:
   o=bpy.data.objects.new(objname(i,id),new[k]);col.objects.link(o);o.matrix_world=M;p=Leaf.obj(rootname(i,id),Leaf.root_patch(part,c,i),part[tag+'_root_triangles'].tolist(),greens,col);Leaf.matidx(p.data,part[tag+'_root_material_indices']);p.matrix_world=M
  o.color=encoded(m,i)
 o=Leaf.obj(GRASS,h['actual_grass_vertices'][0],h['actual_grass_triangles'].tolist(),[grassmat()],col);a=o.data.attributes.new(GREEN,'FLOAT','POINT');a.data.foreach_set('value',np.repeat(h['actual_grass_green_factor'][0],28).astype('f4'))
 end=int(l['actual_litter_fragment_vertex_offsets'][700]);F=l['actual_litter_triangles'];F=F[np.all(F<end,axis=1)];o=Leaf.obj(LITTER,l['actual_litter_vertices'][0,:end],F.tolist(),[littermat()],col);a=o.data.color_attributes.new(name=LCLR,type='FLOAT_COLOR',domain='POINT');v=np.repeat(l['actual_litter_fragment_linear_color'][:700],np.diff(l['actual_litter_fragment_vertex_offsets'][:701]),axis=0);rgba=np.column_stack((v,np.ones(len(v),'f4'))).astype('f4');a.data.foreach_set('color',rgba.reshape(-1));bpy.context.view_layer.update()
def verify(a,b,c,h,l,m,part,old):
 S=bpy.context.scene;col=bpy.data.collections[COL];assert len(col.objects)==32;orig={k:bpy.data.meshes[oldname(k)]for k in range(2,7)};new={k:bpy.data.meshes[newname(k)]for k in range(2,7)};assert all(o.use_fake_user for o in orig.values());origactors=[];newactors=[]
 for i,id in enumerate(c['source_actor_ids']):
  k=int(c['source_actor_donor_variants'][i]);o=bpy.data.objects[objname(i,id)];assert o.data==new[k] and np.max(abs(np.asarray(o.color)-encoded(m,i)))<2e-6;newactors.append((i,id,k,o));
  if i<2835:origactors.append((i,k,o))
 S.collection.children.unlink(col)
 for i,k,o in origactors:o.data=orig[k];o.color=(1.,1.,1.,1.)
 bpy.context.view_layer.update()
 try:proof=N.verify(*old);assert proof==a['actual_stock_observations']==b['actual_stock_observations']
 finally:
  for i,k,o in origactors:o.data=new[k];o.color=encoded(m,i)
  S.collection.children.link(col);bpy.context.view_layer.update()
 def exact(mesh,V,F):
  x=np.empty(len(mesh.vertices)*3,'f4');mesh.vertices.foreach_get('co',x);assert np.array_equal(x.reshape(-1,3),V)and [list(q.vertices)for q in mesh.polygons]==F.tolist()
 for k,z in new.items():
  tag=f'donor_{k}';exact(z,part[tag+'_distal_vertices'],part[tag+'_distal_triangles']);assert np.array_equal(Leaf.readmat(z),m[tag+'_distal_material_indices'])and len(z.materials)==6
  for mat,omat in zip(z.materials,orig[k].materials):
   t=mat.node_tree;assert mat.name=='Silk physical differentiated '+omat.name and t.nodes['Source exact actor pigment multiplier'].blend_type=='MULTIPLY' and abs(t.nodes['Decode actor pigment x1.10'].inputs['Scale'].default_value-1.10)<1e-6 and t.nodes.get('Principled BSDF').inputs['Base Color'].is_linked
 err=0.
 for i,id,k,o in newactors:
  p=bpy.data.objects[rootname(i,id)];tag=f'donor_{k}';assert o.data==new[k] and np.max(abs(np.asarray(o.color)-encoded(m,i)))<2e-6;target=Leaf.pose(c,i);err=max(err,float(np.max(abs(np.asarray(o.matrix_world)-target))),float(np.max(abs(np.asarray(p.matrix_world)-target))))
  if i>=2835:exact(p.data,Leaf.root_patch(part,c,i),part[tag+'_root_triangles']);assert np.array_equal(Leaf.readmat(p.data),part[tag+'_root_material_indices'])
 assert err<3e-6;g=bpy.data.objects[GRASS].data;exact(g,h['actual_grass_vertices'][0],h['actual_grass_triangles']);v=np.empty(len(g.vertices),'f4');g.attributes[GREEN].data.foreach_get('value',v);assert np.array_equal(v,np.repeat(h['actual_grass_green_factor'][0],28));z=bpy.data.objects[LITTER].data;end=int(l['actual_litter_fragment_vertex_offsets'][700]);F=l['actual_litter_triangles'];exact(z,l['actual_litter_vertices'][0,:end],F[np.all(F<end,axis=1)]);v=np.repeat(l['actual_litter_fragment_linear_color'][:700],np.diff(l['actual_litter_fragment_vertex_offsets'][:701]),axis=0);rgba=np.column_stack((v,np.ones(len(v),'f4'))).astype('f4');actual=np.empty_like(rgba);z.color_attributes[LCLR].data.foreach_get('color',actual.reshape(-1));assert np.array_equal(actual,rgba)
 return dict(actual_previous_complete_stock_exact=proof,actual_total_original_source_actor_count=2850,actual_existing_actor_count_unchanged_pose=2835,actual_new_recovered_original_actor_count=15,actual_shared_corrected_distal_donors=5,actual_exact_original_donor_geometry=True,actual_leaf_surface_material_and_actor_pigment=True,actual_exact_mature_pose_error=err,actual_grass_blades=8378,actual_proposed_older_settled_fragments=700,actual_current_source_abscission_litter_not_visible_at_f451=True,actual_old_donor_meshes_retained=True,actual_old_ground_and_root_exact=True,actual_full_continuous_and_artist_held=True)
def main(mode,out,ms,ars,permit):
 assert mode in('author','stock')and permit=='ROOT_COORDINATED_DEC29_SILK_MATURE_GROUND_LITTER_DIFFERENTIATED_CANOPY_V1_'+mode.upper()+'_ONLY'and out==D/'dec29-silk-mature-ground-litter-differentiated-canopy-native-v1'and bpy.app.version[:3]==(4,3,2)
 a,b,c,h,l,m,part,old=inputs();master=out/'Persian-Silk-Mature-Ground-Litter-Differentiated-Canopy-v1.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir())and Path(bpy.data.filepath).resolve()==BM;assert N.verify(*old)==a['actual_stock_observations'];add(c,h,l,m,part);proof=verify(a,b,c,h,l,m,part,old);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False);need(BM,BMS);ar.write_text(json.dumps(dict(scope='Actual differentiated mature original leaf canopy and grass/litter habitat on exact stocked rooted two-collar geometry. Prior-season litter proposed; future shedding candidates invisible. No native visual/art claim.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_canopy_source_sha256=CPS,actual_habitat_source_sha256=HPS,actual_litter_source_sha256=LPS,actual_leaf_material_source_sha256=MPS,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(master,ms);need(ar,ars);A=json.loads(ar.read_bytes());assert Path(bpy.data.filepath).resolve()==master and not sr.exists()and A['actual_fresh_native_author_pass']and A['actual_master_sha256']==ms;proof=verify(a,b,c,h,l,m,part,old);assert proof==A['actual_stock_observations'];need(master,ms);need(BM,BMS);sr.write_text(json.dumps(dict(scope='Independent exact mature canopy and grounded habitat stock; no save/render/art claim.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_canopy_source_sha256=CPS,actual_habitat_source_sha256=HPS,actual_litter_source_sha256=LPS,actual_leaf_material_source_sha256=MPS,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
