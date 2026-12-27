#!/usr/bin/env python3
"""Root-only native derivative, material and coordinate attribute only.
Requires exact independently reopened current parent. Never edits that input.
No render here; first compare actual f282/young matched rays afterward.
"""
import argparse,copy,hashlib,importlib.util,json,resource,sys,time
from pathlib import Path
import bpy,numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(HERE));from bark_local_species_finish import apply_material,ATTR
SPECS={'rising-sun-redbud':('revision-c3-9-true-root-collar-continuity','revision-c3-10-l-exact-c39-local-leaf-transfer',282),'copper-beech':('revision-c2-9-persistent-spray-wood-node-leaves','revision-c2-11-1-physical-root-aperture-receipt-key-fix',282)}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def read(p):return json.loads(p.read_text())
def local_axis(tree,L,wood,root):
 p=root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/bark_axis_texture.py'
 spec=importlib.util.spec_from_file_location('shared_actual_bark_axis',p);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 return module.bark_axis_coordinates(tree,L,wood)
def main():
 q=argparse.ArgumentParser();q.add_argument('--species',choices=tuple(SPECS),required=True)
 for n in ('master','author','stock','out','report'):q.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','stock-sha'):q.add_argument('--'+n,required=True)
 a=q.parse_args(sys.argv[sys.argv.index('--')+1:]);t=time.monotonic();s=ROOT/a.species;base,inv,fr=SPECS[a.species]
 need(bpy.app.version[:3]==(4,3,2) and Path(bpy.data.filepath)==a.master,'exact current native input')
 for p,h in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha)):need(p.resolve().is_relative_to(s) and H(p)==h,'exact independently reopened parent')
 need(all(not p.exists() and p.parent.resolve().is_relative_to(s) for p in (a.out,a.report)),'fresh additive native source only')
 st=read(a.stock);au=read(a.author)
 need(st['actualNativeLoaded'] and st['sourceUnchanged'] and not st['nativeRendered'] and st['actualSceneSHA256']==a.master_sha and st['actualNewAuthorSHA256']==a.author_sha and au['nativeSceneSHA256']==a.master_sha,'actual independent stock parent')
 expected_stages=('redbud-four-buttress',) if a.species=='rising-sun-redbud' else ('four-sector','four-sector-detached-transfer')
 need(st['species']==a.species and st['stage'] in expected_stages,'actual complete source-proven advanced buttress/four-sector physical parent stock')
 axisproof=HERE/('REDBUD-LOCAL-BARK-AXIS-PROOF.json' if a.species=='rising-sun-redbud' else 'COPPER-LOCAL-BARK-AXIS-PROOF.json')
 need(H(axisproof)==('c7721ec312d48402309fa6dd45f97d93bd2c6ac564ab5926707e4bde6c0002ca' if a.species=='rising-sun-redbud' else 'ba9b605e71af6bc286f6d80b6df70a5fdcc2cdffc8f5b2853f6489a8bee6310e'),'actual separately measured pure axial source proof')
 A=read(axisproof);need(not A['nativeStarted'],'pure source proof precedes actual native material author')
 sys.path.insert(0,str(s/base/'src'));import cambial_wood as cw
 sys.path.insert(0,str(s/inv/'src'));import parent_scene_source_inventory as I
 _,tree=cw.grow_tree(a.species);faces,meta,L=cw.wood_geom(tree)
 obj=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];m=obj.data
 need(len(m.vertices)==len(meta) and len(m.polygons)==len(faces),'original exact indexed wood roster')
 topo=np.empty(len(m.loops),dtype='<i4');m.loops.foreach_get('vertex_index',topo);need(np.array_equal(topo,np.asarray([v for f in faces for v in f[:-1]],dtype='<i4')),'original indexed wood topology')
 date=max(map(int,st['wood']['coordinates']));need(date==282,'actual mature source date')
 k=m.shape_keys.key_blocks[-1];xyz=np.empty((len(m.vertices),3),dtype='<f4');k.data.foreach_get('co',xyz.ravel());need(F(xyz)==st['wood']['coordinates'][str(date)],'actual mature physical source hash')
 before=I.snapshot();expected=copy.deepcopy(before)
 values,witnesses=local_axis(tree,L,xyz,ROOT);need(values.shape==xyz.shape and np.isfinite(values).all() and len(witnesses)==len(L.sockets) and F(xyz)==A['actual_mature_mesh_sha256'] and F(values)==A['actual_material_attribute_sha256'] and len(witnesses)==A['actual_shared_socket_coordinate_witnesses'] and len(values)==A['material_point_count'],'complete actual measured material coordinates incl shared sockets, exact independent source parity')
 old=m.attributes.get(ATTR)
 if old is None:old=m.attributes.new(name=ATTR,type='FLOAT_VECTOR',domain='POINT')
 need(old.domain=='POINT' and old.data_type=='FLOAT_VECTOR' and len(old.data)==len(xyz),'all mature material coordinate rows')
 old.data.foreach_set('vector',values.ravel());stored=np.empty_like(values);old.data.foreach_get('vector',stored.ravel());need(F(stored)==F(values),'measured actual stored native material coordinates')
 expected['meshes'][m.name_full]['attributes'][ATTR]={'domain':'POINT','type':'FLOAT_VECTOR','count':len(xyz),'sha256':F(values)}
 names=[mat.name_full for mat in m.materials]
 need(len(names)==2 and all(n.startswith('Cercis' if a.species=='rising-sun-redbud' else 'Fagus') for n in names),'only actual original wood materials')
 records=[]
 for mat in m.materials:
  oldgraph=I.node_graph(mat.node_tree);oldclock=oldgraph['animation'];need(oldclock,'actual original animated local maturity clock')
  z=apply_material(mat,a.species);newgraph=I.node_graph(mat.node_tree)
  need(newgraph['animation']==oldclock,'original material age FCurve exact')
  oldnodes={n['name']:n for n in oldgraph['nodes']};newnodes={n['name']:n for n in newgraph['nodes']};need(all(newnodes[k]==v for k,v in oldnodes.items()),'original shader nodes and socket values retained')
  expected['materials'][mat.name_full]['nodes']=I.jhash(newgraph)
  z.update({'old_graph_sha256':I.jhash(oldgraph),'new_graph_sha256':I.jhash(newgraph),'age_clock_sha256':I.jhash(oldclock),'original_nodes':len(oldnodes),'new_nodes':len(newnodes)-len(oldnodes)})
  records.append(z)
 after=I.snapshot();need(after==expected,'any unexpected native edit outside material/axial coordinate scope')
 for mat in bpy.data.materials:
  if mat.users==0 and not mat.use_fake_user:mat.use_fake_user=True
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(a.out),compress=True)
 for p,h in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha)):need(H(p)==h,'old native untouched')
 receipt={**au,'nativeSceneSHA256':H(a.out),'nativeSceneBytes':a.out.stat().st_size,'sourceRig':'Fresh independently reopened parent with measured mature axial field and species-specific local aged bark source only','actualSpeciesBarkFinishSource':{'parent_scene_sha256':a.master_sha,'parent_stock_sha256':a.stock_sha,'pure_measured_axis_proof_sha256':H(axisproof),'mature_geometry_sha256':F(xyz),'mature_local_axial_sha256':F(values),'shared_socket_witnesses':len(witnesses),'material_graphs':records,'before_inventory_sha256':I.jhash(before),'after_inventory_sha256':I.jhash(after),'all_other_mesh_shape_clock_graph_and_camera_fields_exact':True,'native_optics_pending':True},'runtimeSeconds':round(time.monotonic()-t,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'executedBeautyFrames':0}
 a.report.write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print('SPECIES_BARK_FINISH_AUTHOR',H(a.out),H(a.report),flush=True)
if __name__=='__main__':main()
