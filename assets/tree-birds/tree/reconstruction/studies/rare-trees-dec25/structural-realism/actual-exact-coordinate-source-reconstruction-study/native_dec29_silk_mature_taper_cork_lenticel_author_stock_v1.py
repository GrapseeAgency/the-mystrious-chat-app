"""Root-only actual mature Albizia V5 true inter-collar bole taper and
1100 physical shallow raised cork lenticels on exact prior combined stock.
Preserve old physical cortex source, old original canopy/roots and all new
crown/habitat. No generic fissure shader, no camera change or art claim."""
import json,sys,hashlib,importlib.util
from pathlib import Path
import numpy as np
import bpy
D=Path(__file__).resolve().parent;R=D.parent.parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def need(p,h):assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
def module(p,h,name):s=importlib.util.spec_from_file_location(name,need(p,h));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
N=module(D/'native_dec29_silk_mature_physical_cortex_crown_habitat_author_stock_v1.py','24b2e528498ef8cf54d521c39673e58c73cbfe526b83770eb857e970b43c4dd5','actual_stocked_combined_albizia');P=N.N
BASE=D/'dec29-silk-mature-physical-cortex-crown-habitat-native-v1';BM=BASE/'Persian-Silk-Mature-Physical-Cortex-Crown-Habitat-v1.blend';BA=BASE/'fresh-native-author-receipt.json';BS=D/'dec29-silk-mature-physical-cortex-crown-habitat-canonical-stock-v2'/'fresh-native-stock-receipt.json';BMS='f6ecb5250c099293b02fe33b088a887e4f9a3bffc99af36fd3844bee4ffa7552';BAS='6dc928a7a27bfa8de148959a37f147bfda35731ecd96562e2d7859df1dbfea9b';BSS='cf5b3c96ea4300316f5df2f3fc83e8e17a41d15bdf1563449652393cdd2a5ddb'
T=D/'dec29-silk-mature-bole-source-coherent-radial-growth-v5';TP=T/'silk-mature-bole-source-coherent-radial-growth.npz';TR=T/'silk-mature-bole-source-coherent-radial-growth-receipt.json';TPS='12dbd325e953540f8977e8214ae75978c5cecb004f94306399a428b698ffb3e5';TRS='106ab5810785f9e8f1336b77f9309c86ee885ffadb7a0e7952a8fc4c4987dfd7'
SELF=['d7ec1f51cbc569d2241997b9a9c995344315485d421cd31481d7c4d25fcf276e','5a00161d2390bdcdae0c523133f10d2d4f53f71cbd0d651ebc3e555983ddabf3','a0abd46ff0f55c9d09837beb8d0a5fad106c53114ed2177932bc2d97cd563be8','5401335d73687a925ee4a7e3f203ef2443b09c716fcb3a51f1b98ba6405594a1']
WR=D/'dec29-silk-coherent-radial-growth-wood-external-v2/silk-coherent-radial-growth-wood-external-receipt.json';WRS='07efaf73d60615d45b0b673be683859e59cfa4635ea6a237f6c3a108d9bde931';LR=D/'dec29-silk-coherent-radial-growth-leaf-external-v1/silk-coherent-radial-growth-leaf-external-receipt.json';LRS='5d68a6691cf84ce2fa193a23b1d7c8424f60907a282786067a10cbc44256c901'
K=D/'dec29-silk-actual-mature-bole-cork-lenticels-v1';KP=K/'silk-actual-mature-bole-cork-lenticels.npz';KR=K/'silk-actual-mature-bole-cork-lenticels-receipt.json';KPS='014adc877ad6f8e1186e6b8f679fb75f5944ec7fe49e292c903760e4489599db';KRS='9676930edf33f941a3d2ab29eb22d766db7720ac145261b66c75280af2565b98'
COL='Albizia actual mature taper and cork lenticels';ROOT='Albizia V5 true taper cortex';CORK='1100 actual raised cork dots and dashes';MAT='Albizia natural cork lenticel material';CLR='Actual cork pigment linear'
def inputs():
 for p,h in((BM,BMS),(BA,BAS),(BS,BSS)):need(p,h)
 a=json.loads(BA.read_bytes());b=json.loads(BS.read_bytes());assert a['actual_fresh_native_author_pass']and b['actual_fresh_native_stock_pass']and a['actual_master_sha256']==BMS==b['actual_master_sha256']and b['actual_author_receipt_sha256']==BAS and b['actual_original_stock_proof_tuple_projection_count']==16
 j=json.loads(need(TR,TRS).read_bytes());t=dict(np.load(need(TP,TPS),allow_pickle=False));assert j['actual_archive_sha256']==TPS and j['actual_selected_amplitude']==1 and j['actual_new_cortex_changed_points']==6514 and j['actual_affected_complete_old_leaf_rows']==[] and [x['actual_axis']for x in j['actual_changed_raw_axes']]==[0]
 for p,h in j['source_hashes'].items():need(R/p,h)
 for k,v in t.items():assert hd(v)==j['actual_array_hashes'][k]
 parts=[]
 for i,h in enumerate(SELF):
  q=json.loads(need(D/f'dec29-silk-coherent-radial-growth-self-v2-{i}'/'silk-coherent-radial-growth-self-partition-receipt.json',h).read_bytes());assert q['actual_partition']==[i,4]and q['actual_mode']=='relief'and q['actual_partition_pass']and q['actual_strict_hits']==0;parts.append(q)
 assert sum(q['actual_broad_unique_pairs']for q in parts)==99579 and sum(q['actual_exact_nonincident_narrow_pairs']for q in parts)==6208
 for p,h in((WR,WRS),(LR,LRS)):
  w=json.loads(need(p,h).read_bytes());assert w['actual_changed_external_no_introduced_pairs']and w['actual_new_pair_count']==0 and not w['actual_rows']
 k=json.loads(need(KR,KRS).read_bytes());z=dict(np.load(need(KP,KPS),allow_pickle=False));assert k['actual_source_pass']and k['actual_lenticel_count']==1100 and k['actual_all_patches_closed']and k['actual_complete_old_wood_leaf_broad_exclusion']and len(z['actual_lenticel_vertices'])==24200 and len(z['actual_lenticel_triangles'])==44000 and sum(x['actual_narrow_pairs']for x in k['actual_rows'])==84018 and sum(x['actual_intended_own_triangle_contacts']for x in k['actual_rows'])==22000 and all(x['actual_nonown_triangle_contacts']==0 for x in k['actual_rows'])
 for p,h in k['source_hashes'].items():need(R/p,h)
 for n,v in z.items():assert hd(v)==k['actual_array_hashes'][n]
 old=N.inputs();phys=old[6][2];assert np.array_equal(phys['vertices'],t['actual_old_physical_cortex_vertices'])and np.array_equal(phys['triangles'],t['actual_physical_cortex_triangles'])
 assert np.array_equal(t['actual_old_physical_cortex_vertices'][phys['vertices'][:,2]<1.90],t['actual_new_physical_cortex_vertices'][phys['vertices'][:,2]<1.90])
 # Actual existing grass/litter and new shoots all conservative vertical bounds.
 oldgrass=old[6][3][3]['actual_grass_vertices'][0,:,2].max();oldlit=old[6][3][4]['actual_litter_vertices'][0,:,2].max();newgrass=old[5]['actual_grass_vertices'][0,:,2].max();crown_low=min(float(v.reshape(-1,3)[:,2].min())for n,v in old[3].items()if n.endswith('new_branch_vertices')or n.endswith('world_shapes'));v=z['actual_lenticel_vertices'];grassgap=float(v[:,2].min()-max(oldgrass,oldlit,newgrass));crowngap=float(crown_low-v[:,2].max());assert grassgap>.008 and crowngap>1.8
 return a,b,j,t,k,z,old,grassgap,crowngap
def canonical_old(a,b,old):
 proof=N.verify(*old);rows=proof['actual_crown_new_source']['actual_new_compound_final_shape_hashes'];assert len(rows)==16 and all(type(r)is tuple and len(r)==2 for r in rows);proof['actual_crown_new_source']['actual_new_compound_final_shape_hashes']=[list(r)for r in rows];assert proof==a['actual_stock_observations']==b['actual_stock_observations'];return proof
def coords(m):
 v=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',v);return v.reshape(-1,3)
def loops(m):
 v=np.empty(len(m.loops),'i4');m.loops.foreach_get('vertex_index',v);return v
def corkmat():
 m=bpy.data.materials.new(MAT);assert m.name==MAT;m.use_nodes=True;t=m.node_tree;bs=t.nodes.get('Principled BSDF');a=t.nodes.new('ShaderNodeAttribute');a.name=a.attribute_name=CLR;t.links.new(a.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.73;return m
def add(a,b,j,t,k,z,old,grassgap,crowngap):
 S=bpy.context.scene;col=bpy.data.collections.new(COL);S.collection.children.link(col);assert col.name==COL;prior=bpy.data.objects[P.ROOT];assert not prior.hide_render and not prior.hide_viewport and np.array_equal(coords(prior.data),t['actual_old_physical_cortex_vertices']);o=prior.copy();o.data=prior.data.copy();o.name=ROOT;o.data.name=ROOT;col.objects.link(o);assert o.name==ROOT and o.data.name==ROOT;o.data.vertices.foreach_set('co',t['actual_new_physical_cortex_vertices'].reshape(-1));o.data.update();o.data.normals_split_custom_set_from_vertices(t['actual_new_physical_cortex_normals'].tolist());o.data.update();prior.hide_render=True;prior.hide_viewport=True
 q=N.H.packed_mesh(CORK,z['actual_lenticel_vertices'],z['actual_lenticel_triangles'],[corkmat()],col);assert q.name==CORK and q.data.name==CORK;N.H.setfield(q.data,CLR,z['actual_lenticel_color_linear'],True);bpy.context.view_layer.update();assert len(col.objects)==2
def verify(a,b,j,t,k,z,old,grassgap,crowngap):
 S=bpy.context.scene;col=bpy.data.collections[COL];prior=bpy.data.objects[P.ROOT];assert prior.hide_render and prior.hide_viewport and len(col.objects)==2;S.collection.children.unlink(col);prior.hide_render=False;prior.hide_viewport=False;bpy.context.view_layer.update()
 try:proof=canonical_old(a,b,old)
 finally:prior.hide_render=True;prior.hide_viewport=True;S.collection.children.link(col);bpy.context.view_layer.update()
 o=col.objects[ROOT];m=o.data;assert np.array_equal(coords(prior.data),t['actual_old_physical_cortex_vertices'])and np.array_equal(coords(m),t['actual_new_physical_cortex_vertices'])and np.array_equal(loops(m).reshape(-1,3),t['actual_physical_cortex_triangles'])and np.array_equal(loops(prior.data),loops(m))and list(prior.data.materials)==list(m.materials)and np.array_equal(np.asarray(prior.matrix_world),np.asarray(o.matrix_world))and m.has_custom_normals and not o.hide_render and not o.hide_viewport
 phys=old[6][2]
 for key,name in P.N.N.N.ATTR.items():N.H.checkfield(m,name,phys[key],key=='color_linear')
 for name,key,kind in((P.DISP,'actual_physical_signed_relief_m','value'),(P.VEC,'actual_bark_longitudinal_tangent','vector')):
  v=phys[key];w=np.empty_like(v);m.attributes[name].data.foreach_get(kind,w.reshape(-1));assert np.array_equal(v,w)
 ids=loops(m);cn=np.empty(len(ids)*3,'f4');m.corner_normals.foreach_get('vector',cn);dp=np.einsum('ij,ij->i',cn.reshape(-1,3),t['actual_new_physical_cortex_normals'][ids]);assert np.min(dp)>.9990
 q=col.objects[CORK];N.H.exact(q,z['actual_lenticel_vertices'],z['actual_lenticel_triangles']);N.H.checkfield(q.data,CLR,z['actual_lenticel_color_linear'],True);assert q.data.materials[0].name==MAT and q.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].is_linked and not any(n.type=='BUMP'for n in q.data.materials[0].node_tree.nodes)
 return dict(actual_prior_complete_stock_exact=proof,actual_v5_coherent_cortex_source_sha256=TPS,actual_old_original_cortex_hidden_exact=True,actual_new_physical_cortex_exact=True,actual_custom_normal_min_dot=float(np.min(dp)),actual_old_geometry_bearing_cortex_material_fields_exact=True,actual_cork_lenticel_source_sha256=KPS,actual_raised_physical_cork_count=1100,actual_cork_vertex_count=24200,actual_cork_triangle_count=44000,actual_cork_color_exact=True,actual_cork_grass_vertical_gap_m=grassgap,actual_cork_crown_vertical_gap_m=crowngap,actual_artist_continuous_lifecycle_held=True)
def main(mode,out,ms,ars,permit):
 assert mode in('author','stock')and permit=='ROOT_COORDINATED_DEC29_SILK_MATURE_TAPER_CORK_LENTICELS_V1_'+mode.upper()+'_ONLY'and out==D/'dec29-silk-mature-taper-cork-lenticels-native-v1'and bpy.app.version[:3]==(4,3,2)
 p=inputs();master=out/'Persian-Silk-Mature-Taper-Cork-Lenticels-v1.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir())and Path(bpy.data.filepath).resolve()==BM;canonical_old(p[0],p[1],p[6]);add(*p);proof=verify(*p);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False);need(BM,BMS);ar.write_text(json.dumps(dict(scope='Actual mature Albizia source V5 true coherent taper and1100 real raised shallow cork dots/dashes, all old physical and crown/habitat source preserved. No optical or full lifecycle acceptance.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(master,ms);need(ar,ars);A=json.loads(ar.read_bytes());assert Path(bpy.data.filepath).resolve()==master and not sr.exists()and A['actual_fresh_native_author_pass']and A['actual_master_sha256']==ms;proof=verify(*p);assert proof==A['actual_stock_observations'];need(master,ms);need(BM,BMS);sr.write_text(json.dumps(dict(scope='Independent exact actual Silk taper cork native stock, no save/render/art acceptance.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
