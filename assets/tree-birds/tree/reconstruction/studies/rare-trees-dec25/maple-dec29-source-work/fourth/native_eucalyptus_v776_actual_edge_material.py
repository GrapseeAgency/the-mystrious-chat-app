"""Root-author helper only: V772 actual exposure boundary and measured-scale
optical relief on one literal living bole material slot. Old paper geometry,
old material users, all previous clock/domain pixels preserved. This helper
does not launch Blender, save a master, claim optics or update repository."""
import hashlib,json,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True
THIRD=HERE.parent/'third';sys.path.insert(0,str(THIRD))
from native_eucalyptus_v7382_exact_efficient_custody import fingerprint_geometry,read_image,packed_image
from native_eucalyptus_v7381_typed_author_reopen_matched_close import graph
OLD='V751 smooth actual living cortex age continuum';NEW='V776 natural layered age cortex and edge microrelief';ORIGINALS=('V751 actual continuum primary exposure phase','V751 actual continuum neighboring phase');NAMES=('V773 true exposure-phase primary','V773 true exposure-phase neighbor','V773 actual older exposure edge current-date microrelief');EXPECTED=('f2f35cdd97a99eb58dfae78e74db55a44e30d84f64648a5478d1e9c64c56f1f4','67e4746173c6dd9f56dd66852f487af5e4d88da1d8da660f6af62fcea1798e0f','681382649cf2223525429d7be13af82e2f9f22f23c75c3300486844e4c4ba65b');PRIOR=('7be9d58baf0e60dc4c9adf19f853eb85b626d934fed6d742691bea9aef55db71','33201655c1641d51c936bd067cdefd6fadc6a58493f7018459a5a6fc41f23ff1')
MESH='Wood continuous bole · shared annual rings'
def H(b):return hashlib.sha256(b).hexdigest()
def source():
 p=HERE/'v772-proof/eucalyptus-v772-actual-exfoliation-edge-proof.json';q=json.loads(p.read_bytes());assert q['actual_source_dominant_labels_exact']and q['actual_old_paper_and_weather_exact']and q['actual_original_locked_cells']==372310 and q['actual_new_lower_bole_blend_fraction']<q['actual_old_lower_bole_blend_fraction'] and q['actual_max_optical_microrelief_m']==.00018
 data=tuple((HERE/'v772-proof'/k).read_bytes()for k in ('eucalyptus-v772-primary.raw','eucalyptus-v772-neighbor.raw','eucalyptus-v772-current-day203-optical-relief.raw'));assert tuple(H(b)for b in data)==EXPECTED;return data,q
def material_install(bpy):
 D=bpy.data;S=bpy.context.scene;assert S.frame_current==423;data,q=source();orig=D.materials[OLD];assert D.materials.get(NEW)is None and D.objects[MESH].data.materials[0]==orig;old_graph=graph(orig.node_tree);oldimg=[D.images[k]for k in ORIGINALS];assert tuple(H(read_image(x))for x in oldimg)==PRIOR
 before=fingerprint_geometry(bpy,S,D);orig.use_fake_user=True;new=orig.copy();new.name=NEW;assert len(NEW.encode('utf-8'))<=63 and new.name==NEW and D.materials[NEW]==new;print('V776 exact material ID name roundtrip',new.name,flush=True);G=new.node_tree;images=tuple(packed_image(D,n,b)for n,b in zip(NAMES,data));links=[]
 for node in G.nodes:
  if node.bl_idname=='ShaderNodeTexImage' and node.image in oldimg:
   j=oldimg.index(node.image);node.image=images[j];links.append((node.name,j))
 assert len(links)>=4 and set(j for n,j in links)=={0,1}and graph(G,{n:o for n,o in zip(NAMES,ORIGINALS)})==old_graph
 # Actual same original bole chart vector for both phase and micro relief.
 uv=next(n for n,j in links if j==0);sock=G.nodes[uv].inputs['Vector'];assert len(sock.links)==1;coord=sock.links[0].from_socket;assert coord.node.bl_idname=='ShaderNodeUVMap'
 oldbs=[n for n in G.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled'];assert len(oldbs)==1;P=oldbs[0]
 normal=P.inputs['Normal'];rough=P.inputs['Roughness'];assert len(normal.links)==1 and len(rough.links)==1;prevnormal=normal.links[0].from_socket;prevrough=rough.links[0].from_socket
 def node(t,name):
  assert G.nodes.get(name)is None;n=G.nodes.new(t);n.name=name;n.label=name;assert n.name==name;return n
 tex=node('ShaderNodeTexImage','V773 exact current day203 source cortical microfield');tex.image=images[2];tex.interpolation='Linear';tex.extension='REPEAT';G.links.new(coord,tex.inputs['Vector'])
 sep=node('ShaderNodeSeparateColor','V773 real older tissue micro height and roughness');sep.mode='RGB';G.links.new(tex.outputs['Color'],sep.inputs[0])
 def mathnode(name,op,a,b):
  n=node('ShaderNodeMath',name);n.operation=op
  for i,v in enumerate((a,b)):
   if hasattr(v,'bl_idname'):G.links.new(v,n.inputs[i])
   else:n.inputs[i].default_value=v
  return n.outputs[0]
 strength=mathnode('V773 exact unbound gate times micro strength','MULTIPLY',tex.outputs['Alpha'],.80)
 bump=node('ShaderNodeBump','V773 true 0.18mm older exposure edge relief');bump.inputs['Distance'].default_value=.00018;G.links.new(strength,bump.inputs['Strength']);G.links.new(sep.outputs[0],bump.inputs['Height']);G.links.new(prevnormal,bump.inputs['Normal']);G.links.new(bump.outputs['Normal'],normal)
 # Preserve prior normal/roughness graph as input, no artificial tint. Young
 # smooth vs older matte unbound living tissue modest blend only.
 gate=mathnode('V773 exact old-clock lock roughness gate','MULTIPLY',tex.outputs['Alpha'],.45);inv=mathnode('V773 retained old optical roughness weight','SUBTRACT',1.,gate);r0=mathnode('V773 old living roughness preserved','MULTIPLY',prevrough,inv);r1=mathnode('V773 actual older living texture roughness','MULTIPLY',sep.outputs[2],gate);r=mathnode('V773 physical roughness blend','ADD',r0,r1);G.links.new(r,rough)
 assert graph(orig.node_tree)==old_graph;D.objects[MESH].data.materials[0]=new;after=fingerprint_geometry(bpy,S,D);expected=json.loads(json.dumps(before));name=D.objects[MESH].data.name;expected['material_slots'][name][0]=NEW;
 if after!=expected:
  print('V776 exact fingerprint mismatch',json.dumps(dict(non_slot={k:dict(expected=expected[k],actual=after[k])for k in expected if k!='material_slots'and expected[k]!=after[k]},slots={k:dict(expected=expected['material_slots'].get(k),actual=after['material_slots'].get(k))for k in set(expected['material_slots'])|set(after['material_slots'])if expected['material_slots'].get(k)!=after['material_slots'].get(k)}),sort_keys=True),flush=True)
 assert after==expected
 fact=dict(scope='Actual source V772 only exact continuous living bole material slot, old materials all archived, same-date optical microtexture only.',actual_prior_material_graph_sha256=old_graph,actual_new_material_graph_sha256=graph(G),actual_image_node_replacements=links,actual_exact_old_image_hashes=list(PRIOR),actual_exact_new_image_hashes=list(EXPECTED),actual_bole_mesh_name=name,actual_unchanged_raw_geometry_clocks_sha256=before['geometry_sha256'],actual_snapshot=after,actual_original_prior_snapshot=before,actual_material_role_only=True,actual_older_relief_distance_m=.00018,actual_roughness_blend_max=.45,art_accepted=False);verify(bpy,fact);return fact
def verify(bpy,fact):
 D=bpy.data;S=bpy.context.scene;assert S.frame_current==423;old=D.materials[OLD];new=D.materials[NEW];assert old.use_fake_user and D.objects[MESH].data.materials[0]==new and D.objects[MESH].data.name==fact['actual_bole_mesh_name'];assert graph(old.node_tree)==fact['actual_prior_material_graph_sha256']and graph(new.node_tree)==fact['actual_new_material_graph_sha256'];assert tuple(H(read_image(D.images[n]))for n in ORIGINALS)==PRIOR and tuple(H(read_image(D.images[n]))for n in NAMES)==EXPECTED
 for n,j in fact['actual_image_node_replacements']:assert new.node_tree.nodes[n].image.name==NAMES[j] and old.node_tree.nodes[n].image.name==ORIGINALS[j]
 assert new.node_tree.nodes['V773 exact current day203 source cortical microfield'].image.name==NAMES[2];b=new.node_tree.nodes['V773 true 0.18mm older exposure edge relief'];assert abs(float(b.inputs['Distance'].default_value)-.00018)<1e-10;assert new.node_tree.nodes['V773 exact old-clock lock roughness gate'].inputs[1].default_value==np.float32(.45)
 assert fingerprint_geometry(bpy,S,D)==fact['actual_snapshot'];assert fact['actual_snapshot']['geometry_sha256']==fact['actual_unchanged_raw_geometry_clocks_sha256'];assert not bpy.utils.blend_paths(absolute=False,packed=False);return True
