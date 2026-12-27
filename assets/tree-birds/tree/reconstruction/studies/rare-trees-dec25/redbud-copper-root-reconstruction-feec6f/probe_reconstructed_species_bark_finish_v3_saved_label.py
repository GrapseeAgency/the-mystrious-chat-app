#!/usr/bin/env python3
"""Independent saved-scene stock: exact mesh, material graph and clock
inventory plus original stage clock. No beauty or geometry mutation."""
import argparse,hashlib,json,sys,time,resource
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
INV={'rising-sun-redbud':'revision-c3-10-l-exact-c39-local-leaf-transfer','copper-beech':'revision-c2-11-1-physical-root-aperture-receipt-key-fix'}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 t=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--species',choices=tuple(INV),required=True)
 for n in ('master','author','report'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);s=ROOT/a.species
 need(bpy.app.version[:3]==(4,3,2) and Path(bpy.data.filepath)==a.master and H(a.master)==a.master_sha and H(a.author)==a.author_sha,'exact fresh saved source')
 need(not a.report.exists() and a.report.parent.resolve().is_relative_to(s),'fresh stock output')
 au=json.loads(a.author.read_text());proof=au['actualSpeciesBarkFinishSource'];need(au['nativeSceneSHA256']==a.master_sha and proof['all_other_mesh_shape_clock_graph_and_camera_fields_exact'],'actual author linkage')
 sys.path.insert(0,str(s/INV[a.species]/'src'));import parent_scene_source_inventory as I
 stock=I.snapshot();need(I.jhash(stock)==proof['after_inventory_sha256'],'entire current scene inventory independent readback')
 obj=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];m=obj.data
 need(stock['meshes'][m.name_full]['attributes']['Bark local axial grain coordinates']['sha256']==proof['mature_local_axial_sha256'],'actual measured mature native shader coordinate source field')
 scene=bpy.context.scene;original=scene.frame_current
 need(original==1 and scene.frame_end==672 and scene.render.fps==24,'original clock/frame held')
 results=[]
 for r in proof['material_graphs']:
  mat=bpy.data.materials[r['material']];g=I.node_graph(mat.node_tree)
  need(I.jhash(g)==r['new_graph_sha256'] and I.jhash(g['animation'])==r['age_clock_sha256'],'native mature material actual shader and old age curve readback')
  tree=mat.node_tree;age_nodes=[n for n in tree.nodes if n.bl_idname=='ShaderNodeValue' and n.label=='Local cambial age clock (editorial growth only; seasons hold ma'];need(len(age_nodes)==1,'actual saved bNode age clock unique exact persisted 63-byte label');age=age_nodes[0]
  path=age.outputs[0].path_from_id('default_value');curves=[f for f in tree.animation_data.action.fcurves if f.data_path==path];need(len(curves)==1,'actual original shader age clock FCurve')
  curve=curves[0];dates=[1,28,82,180,282,360,540,672];values=[curve.evaluate(f) for f in dates];need(values==[float(min(f,282)) for f in dates],'exact held mature cambial age over seasonal clock')
  results.append({'material':mat.name_full,'graph_sha256':I.jhash(g),'actual_age_clock_samples':list(zip(dates,values)),'actual_persisted_age_clock_label':age.label,'actual_age_clock_path':path})
 need(H(a.master)==a.master_sha and H(a.author)==a.author_sha,'actual source remains unchanged')
 blocks=stock['meshes'][m.name_full]['shape_keys']['blocks']
 dates=[1]+[int(k['name'].split()[0]) for k in blocks[1:]]
 wood={'vertices':len(m.vertices),'dates':dates,'all_exact':True,'coordinates':{str(f):k['coordinates'] for f,k in zip(dates,blocks)},'shape_keys':len(blocks)}
 need(wood['coordinates']['282']==proof['mature_geometry_sha256'],'actual independently reopened mature geometry custody')
 out={'kind':'Independent actual saved native material stock reopen only; optics pending','species':a.species,'actualNativeLoaded':True,'nativeRendered':False,'sourceUnchanged':True,'actualSceneSHA256':a.master_sha,'actualNewAuthorSHA256':a.author_sha,'wood':wood,'stage':'species-bark-finish','scene_sha256':a.master_sha,'author_sha256':a.author_sha,'actualInventorySHA256':I.jhash(stock),'actualMatureLocalAxisSHA256':proof['mature_local_axial_sha256'],'material_graph_and_clock':results,'wallSeconds':round(time.monotonic()-t,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
 a.report.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('BARK_FINISH_STOCK',H(a.report),flush=True)
if __name__=='__main__':main()
