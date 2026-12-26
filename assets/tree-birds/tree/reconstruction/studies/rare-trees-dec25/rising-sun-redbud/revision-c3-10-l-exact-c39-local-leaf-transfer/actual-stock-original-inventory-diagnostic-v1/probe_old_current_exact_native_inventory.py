#!/usr/bin/env python3
"""Distinct independent two-source readback and exact per-row mismatch
isolation. No original file mutation, render, source acceptance or correction."""
from pathlib import Path
import argparse,hashlib,json,math,resource,sys,time,collections
import bpy
Q=Path(__file__).resolve().parent;D=Q.parent;P=D.parent/'revision-c3-9-true-root-collar-continuity'
TOKEN='BOUNDED_EXACT_REDBUD_C310L_OLD_CURRENT_NATIVE_INVENTORY_DIAGNOSTIC_ONLY'
def need(c,m):
 if not c:raise RuntimeError(m)
def H(p):
 need(p.is_file() and not p.is_symlink(),'exact regular input')
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def main():
 t=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--pins-sha256',required=True);p.add_argument('--report',type=Path,required=True);p.add_argument('--execution',choices=(TOKEN,),required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 pin=Q/'DIAGNOSTIC-INPUT-PINS.json';need(H(pin)==a.pins_sha256,'exact reviewed separate diagnostic pins');zz=J(pin);parent=P/'compressed-portable-v1/Rising-Sun-Redbud-Cambial-Rootplate-C3-9-True-Root-Collar-Continuity.portable.blend';current=D/'compressed-portable-v1/Rising-Sun-Redbud-Cambial-Rootplate-C3-10-L-Exact-C39-Local-Leaf-Transfer.portable.blend';au=D/'deliver/Rising-Sun-Redbud-Cambial-Rootplate-C3-10-L-Exact-C39-Local-Leaf-Transfer.author.json'
 need(Path(bpy.data.filepath)==parent and H(parent)==zz['parentCompactSHA256'] and H(current)==zz['currentCompactSHA256'] and H(au)==zz['currentAuthorSHA256'] and not a.report.exists() and a.report.parent==D/'proof-native-original-inventory-diagnostic-v1' and bpy.app.version[:3]==(4,3,2),'actual exact parent scene and fresh read-only diagnostic')
 sys.path.insert(0,str(D/'src'));import parent_scene_source_inventory as I
 author=J(au);info=author['model']['actualDirectLeafReleaseMassAndSoilContinuity'];expected=author['model']['actualComposableExactParentSceneNativePatch']['actualOriginalSourceInventorySHA256']
 need(expected==zz['originalWholeInventoryExpectedSHA256'],'exact actual author original inventory expected')
 def detailed():
  base=I.snapshot()
  nodes={g.name_full:I.node_graph(g) for g in bpy.data.node_groups}
  mats={m.name_full:I.node_graph(m.node_tree) for m in bpy.data.materials if m.use_nodes and m.node_tree}
  return base,nodes,mats
 before,nb,mb=detailed();oldhash=I.jhash(before);need(bpy.context.scene.frame_current==1 and bpy.context.scene.camera.name=='Main lifecycle portrait','actual old stock exact clock/camera')
 print('actual parent reopened original inventory',oldhash,'expected author',expected,flush=True)
 # Explicitly use the same original Blender API stock source load and avoid
 # holding two evaluated scenes. No save or source edit at any point.
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.wm.open_mainfile(filepath=str(current),load_ui=True,use_scripts=False)
 need(Path(bpy.data.filepath)==current and H(current)==zz['currentCompactSHA256'] and not bpy.data.libraries and not any(im.source=='FILE' for im in bpy.data.images),'exact distinct actual current neutral stock source')
 after,na,ma=detailed()
 for g,z in info.items():
  ob=bpy.data.objects['Attachment cloud • '+g];n=ob.name_full;m=ob.data.name_full;need(len(ob.modifiers)==2 and not ob.modifiers[0].show_render and not ob.modifiers[0].show_viewport and ob.modifiers[1].show_render and ob.modifiers[1].show_viewport and ob.modifiers[1].node_group.name_full==z['actualNativeNewPhysicalGraph'],'actual exactly declared legacy disabled and new active graph')
  for k,h in z['actualSourceFieldsSHA256'].items():
   # Stricter than blindly subtracting all differences: only expected exact
   # added fields can be filtered and their source hash is actually checked.
   att=after['meshes'][m]['attributes'];need(k not in before['meshes'][m]['attributes'] and att[k]['sha256']==h,'actual exact authorized new field identity');del att[k]
  old=after['objects'][n]['modifiers'];need(old[0]['name']==before['objects'][n]['modifiers'][0]['name'],'actual exact original legacy modifier retained')
  old.pop();old[0]['render']=True;old[0]['viewport']=True
  graph=z['actualNativeNewPhysicalGraph'];need(graph not in before['nodes'] and graph in after['nodes'],'actual distinct declared new graph');del after['nodes'][graph];del na[graph]
 currenthash=I.jhash(after)
 # Exact original source inventory diff. Every row resolvable to category
 # and stable identifier; detailed mismatches only for changed rows.
 def leaf(v):
  if isinstance(v,(bool,int,float)) and (not isinstance(v,float) or math.isfinite(v)):return v
  if v is None:return None
  return {'type':type(v).__name__,'sourceValueSHA256':I.jhash(v)}
 def differences(x,y,path=()):
  if x==y:return []
  if isinstance(x,dict) and isinstance(y,dict):
   r=[]
   for k in sorted(set(x)|set(y)):
    if k not in x:r.append({'fieldPath':list((*path,k)),'kind':'added','new':leaf(y[k])})
    elif k not in y:r.append({'fieldPath':list((*path,k)),'kind':'removed','old':leaf(x[k])})
    else:r.extend(differences(x[k],y[k],(*path,k)))
   return r
  if isinstance(x,list) and isinstance(y,list) and len(x)==len(y):
   r=[]
   for i,(a0,b0) in enumerate(zip(x,y)):r.extend(differences(a0,b0,(*path,i)))
   return r
  return [{'fieldPath':list(path),'kind':'different','old':leaf(x),'new':leaf(y)}]
 cats={}
 for cat in sorted(set(before)|set(after)):
  x=before[cat];y=after[cat]
  rows=[]
  for k in sorted(set(x)|set(y)):
   if k in x and k in y and I.jhash(x[k])==I.jhash(y[k]):continue
   rr={'actualCategoryRow':k,'actualOldRowSHA256':I.jhash(x[k]) if k in x else None,'actualCurrentRowSHA256':I.jhash(y[k]) if k in y else None}
   if k in x and k in y:
    if cat=='nodes':oldv,newv=nb[k],na[k]
    elif cat=='materials' and k in mb and k in ma:oldv,newv={'material':x[k],'actualGraph':mb[k]},{'material':y[k],'actualGraph':ma[k]}
    else:oldv,newv=x[k],y[k]
    dif=differences(oldv,newv,[k]);rr['actualDifferingLeafFieldCount']=len(dif);rr['actualDifferingFields']=dif
   else:rr['actualRowAddedOrRemoved']=True
   rows.append(rr)
  cats[cat]={'actualOriginalRowCount':len(x),'actualReopenedCurrentOriginalRowCount':len(y),'actualBeforeCategorySHA256':I.jhash(x),'actualAfterCategorySHA256':I.jhash(y),'actualDifferingRowCount':len(rows),'actualDifferingRows':rows}
 need(H(parent)==zz['parentCompactSHA256'] and H(current)==zz['currentCompactSHA256'],'both exact native original files still unchanged')
 r={'kind':'Distinct actual two independently native-loaded scenes, original inventory difference isolation. No scene modification, render, save, repair or stock proof acceptance.','actualBindingSHA256':a.pins_sha256,'actualParentNativeCompactSHA256':H(parent),'actualCurrentNativeCompactSHA256':H(current),'actualPriorOriginalAuthorInventorySHA256':expected,'actualParentNativeReopenedInventorySHA256':oldhash,'actualParentReopenedMatchesOriginalAuthorInventory':oldhash==expected,'actualCurrentReconstructedOriginalInventorySHA256':currenthash,'actualCurrentReconstructedMatchesOldReopenedInventory':currenthash==oldhash,'actualCurrentReconstructedMatchesOriginalAuthorInventory':currenthash==expected,'actualCategoryDifferences':cats,'nativeRendered':False,'nativeSaved':False,'originalsUnchanged':True,'actualStockAcceptanceNotGranted':True,'processRSSPeakKiB':int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),'wallSeconds':round(time.monotonic()-t,3)}
 with a.report.open('x') as h:json.dump(r,h,indent=2,sort_keys=True);h.write('\n')
 print('actual native difference counts',json.dumps({k:v['actualDifferingRowCount'] for k,v in cats.items()},sort_keys=True),flush=True)
if __name__=='__main__':main()
