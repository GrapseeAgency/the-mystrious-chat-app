#!/usr/bin/env python3
"""Independent actual saved Redbud root03 intermediate taper readback, no render.
Validates full authored scene inventory, exact original/source shape key
date hashes, new measured material field and unchanged other scene fields."""
import argparse,hashlib,json,sys,time,resource
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent;S=HERE.parent/'rising-sun-redbud'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for n in ('master','author','report'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(bpy.app.version[:3]==(4,3,2) and Path(bpy.data.filepath)==a.master and H(a.master)==a.master_sha and H(a.author)==a.author_sha,'actual exact fresh native source')
 need(not a.report.exists() and a.report.parent.resolve().is_relative_to(S),'fresh source stock output')
 au=json.loads(a.author.read_text());q=au['actualRoot03NaturalCrestBurial'];need(au['nativeSceneSHA256']==a.master_sha and q['actualAllOtherEditableInventoryExact'] and q['sourceProofSHA256']=='bcb39501510817320ed05e4063d092c01953396c865a0e9882facff54c73496a' and q['actualUniqueChangedRootPoints']==190 and q['officialIndependentAxisProofSHA256']=='cdde81130a4a67c40dbe68761ae27c9e1dbf09a4eb5203b4ea2adb4937abadc5' and q['actualNewMatureLocalBarkAxisSHA256']=='4883a49447079dfb3aabc142c38d49cd3edcefd2f71ffb96f4c134b9f6bb1777' and q['actualChildApertureAndOneHopFanExact'],'actual current author custody')
 sys.path.insert(0,str(S/'revision-c3-10-l-exact-c39-local-leaf-transfer/src'));import parent_scene_source_inventory as I
 stock=I.snapshot();need(I.jhash(stock)==q['actualAfterInventorySHA256'],'independent actual complete saved scene inventory exact')
 m=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'].data;row=stock['meshes'][m.name_full];blocks=row['shape_keys']['blocks'];dates=[1]+[int(k['name'].split()[0]) for k in blocks[1:]]
 w={'vertices':len(m.vertices),'dates':dates,'all_exact':True,'coordinates':{str(f):k['coordinates'] for f,k in zip(dates,blocks)},'shape_keys':len(blocks)}
 expected={str(f):r['new'] for f,r in q['actualNewShapeKeyHashes'].items()};need(len(blocks)==35 and w['coordinates']==expected and w['coordinates']['282']==q['actualNewMatureGeometrySHA256']=='5661ee0ea07bc59707056cd23bffeb8942d1e19f0cc3c03834ab8f831037a6d3','actual all 35 indexed geometry keys exact')
 need(row['attributes']['Bark local axial grain coordinates']['sha256']==q['actualNewMatureLocalBarkAxisSHA256'],'actual measured material field exact')
 scene=bpy.context.scene;need(scene.frame_current==1 and scene.frame_end==672 and scene.render.fps==24,'original scene clock exact')
 for r in au['actualSpeciesBarkFinishSource']['material_graphs']:
  mat=bpy.data.materials[r['material']];graph=I.node_graph(mat.node_tree);need(I.jhash(graph)==r['new_graph_sha256'] and I.jhash(graph['animation'])==r['age_clock_sha256'],'actual unchanged original species finish shader and local age clock')
 need(H(a.master)==a.master_sha and H(a.author)==a.author_sha,'actual source remains untouched')
 out={'kind':'Independent actual root03 intermediate taper native saved scene stock; no optical acceptance','species':'rising-sun-redbud','stage':'redbud-root03-natural-crest-burial','actualNativeLoaded':True,'sourceUnchanged':True,'nativeRendered':False,'actualSceneSHA256':a.master_sha,'actualNewAuthorSHA256':a.author_sha,'actualInventorySHA256':I.jhash(stock),'actualUniqueChangedWoodPoints':q['actualUniqueChangedRootPoints'],'actualNaturalCrestBurialSourceProofSHA256':q['sourceProofSHA256'],'actualMatureLocalAxisSHA256':q['actualNewMatureLocalBarkAxisSHA256'],'wood':w,'wallSeconds':round(time.monotonic()-t,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
 a.report.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('ACTUAL_REDBUD_ROOT03_NATURAL_CREST_BURIAL_STOCK',H(a.report),flush=True)
if __name__=='__main__':main()
