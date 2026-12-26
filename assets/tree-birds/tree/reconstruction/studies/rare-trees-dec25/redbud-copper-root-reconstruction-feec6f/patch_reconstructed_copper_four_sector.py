#!/usr/bin/env python3
"""Native derivative of actual independently reopened fresh Copper root
source. Only source-proven asymmetrical four-sector basal cambium shape
keys change, all 8 complete source half-frame rest/wind/soil intervals
already clear. No historical binary restoration or render.
"""
import argparse,copy,hashlib,json,resource,sys,time,types
from pathlib import Path
import numpy as np
import bpy
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;S=ROOT/'copper-beech'
sys.path.insert(0,str(HERE));from copper_four_sector_basal_source import FourSector
sys.path.insert(0,str(S/'revision-c2-11-1-physical-root-aperture-receipt-key-fix/src'));from parent_scene_source_inventory import snapshot,jhash
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def coords(k,n):
 v=np.empty(n*3,dtype='<f4');k.data.foreach_get('co',v);return v.reshape(n,3)
def need(q,m):
 if not q:raise RuntimeError(m)
def J(p):return json.loads(p.read_text())
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for name in ('master','author','stock','out','report'):p.add_argument('--'+name,type=Path,required=True)
 for name in ('master-sha','author-sha','stock-sha'):p.add_argument('--'+name,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 need(bpy.app.version[:3]==(4,3,2) and Path(bpy.data.filepath)==a.master,'actual current native source')
 for q,w in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha)):need(H(q)==w,'current actual input hash')
 st=J(a.stock);au=J(a.author)
 need(st['actualNativeLoaded'] and st['sourceUnchanged'] and not st['nativeRendered'] and st['stage']=='root-refined' and st['actualSceneSHA256']==a.master_sha and st['actualNewAuthorSHA256']==a.author_sha,'independent actual fresh root stock')
 need(au['nativeSceneSHA256']==a.master_sha and not a.out.exists() and not a.report.exists(),'fresh additive author only')
 receipt=HERE/'COPPER-FOUR-SECTOR-BASAL-SOURCE.json';need(H(receipt)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2','fresh exact physical proof')
 proof=J(receipt);need(proof['allSourceHalfFrameContactsClear'] and proof['allHalfFrameSamples']==1076 and not proof['nativeStarted'] and proof['centralStemRingAndWholeRootShaftsAndTerminalsExact'],'all actual source gate')
 base=S/'revision-c2-9-persistent-spray-wood-node-leaves/src';sys.path.insert(0,str(base));import cambial_wood as cw
 _,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree)
 obj=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];m=obj.data;ks=m.shape_keys;dates=proof['dates'];n=len(m.vertices)
 need(n==221272==len(meta) and len(m.polygons)==len(faces)==205257 and len(ks.key_blocks)==len(dates)==23,'original complete topology and date roster')
 native=np.empty(len(m.loops),dtype='<i4');m.loops.foreach_get('vertex_index',native);source=np.asarray([p for face in faces for p in face[:-1]],dtype='<i4');need(np.array_equal(native,source),'current actual source indexed topology')
 old={frame:coords(key,n) for frame,key in zip(dates,ks.key_blocks)}
 wanted={v['frame']:v for v in proof['newRootFlareDateRecords']}
 need(all(h(v)==wanted[k]['old']==st['wood']['coordinates'][str(k)] for k,v in old.items()),'actual independent old full root coordinate hashes')
 # Same exact roster consumed by source FourSector; no SAT recomputation
 # in native author. Full receipt already proved all geometry fields and
 # we independently verify every resulting stored new pose hash here.
 roster={}
 for k,s in L.sockets.items():
  if tree[k].get('c1_root_class')!='primary' or s['host']!='stem':continue
  r0,r1=map(lambda x:np.array(x,int),s['transitionRings']);b,ns,_=L[k]
  roster[k]={'boundary':np.array(s['boundary'],int),'first':r0,'second':r1,'moved':np.r_[r0,r1],'shaft':np.arange(b,b+ns)}
 shape=FourSector(tree,L,types.SimpleNamespace(roster=roster),old)
 before=snapshot();expected=copy.deepcopy(before);oldInventory=jhash(before);allchanged=set()
 for i,(frame,x) in enumerate(old.items()):
  y,info=shape.apply(x,frame);w=wanted[frame];need(h(y)==w['new'] and h(x)==w['old'],'actual four-sector exact new source pose f'+str(frame))
  changed=np.flatnonzero(np.any(x!=y,axis=1));need(len(changed)==w['changed'],'geometry row count mismatch');allchanged.update(map(int,changed))
  if len(changed):need(i>0,'original basis unchanged');ks.key_blocks[i].data.foreach_set('co',np.asarray(y,dtype='<f4').ravel())
  need(h(coords(ks.key_blocks[i],n))==w['new'],'actual new native shape key readback')
  expected['meshes'][m.name_full]['shape_keys']['blocks'][i]['coordinates']=w['new']
 need(len(allchanged)==proof['actualChangedUniqueVertices']==908 and int(shape.outside.sum())==proof['allOutsideScopeVerticesExact'],'exact four-sector change scope')
 retained=[]
 for mat in bpy.data.materials:
  if mat.users==0 and not mat.use_fake_user:mat.use_fake_user=True;retained.append(mat.name_full)
 now=snapshot();need(now==expected,'any other original editable source field changed')
 need(H(a.master)==a.master_sha and H(a.author)==a.author_sha and H(a.stock)==a.stock_sha,'actual old source untouched before save')
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(a.out),compress=True)
 need(H(a.master)==a.master_sha and H(a.author)==a.author_sha and H(a.stock)==a.stock_sha,'actual previous native untouched')
 report={**au,'sourceRig':'Fresh root-refined reconstruction plus exact physical four-sector basal cambium advance; historical native bytes not restored',
  'nativeSceneSHA256':H(a.out),'nativeSceneBytes':a.out.stat().st_size,'runtimeSeconds':round(time.monotonic()-t,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'executedBeautyFrames':0,
  'actualFreshFourSectorNativeSource':{'actualFreshCurrentRootParentSHA256':a.master_sha,'actualFreshCurrentRootStockSHA256':a.stock_sha,'actualCompleteAllLifeSourceProofSHA256':H(receipt),'actualChangedUniqueVertices':len(allchanged),'actualOutsideScopeOriginalWoodVerticesExact':int(shape.outside.sum()),'actualAllOtherEditableSourceFieldsExact':True,'originalInventorySHA256':oldInventory,'newInventorySHA256':jhash(now),'unusedOriginalMaterialsRetained':retained,'actualNativeRootContactAndOpticalAcceptancePending':True},'note':'Fresh actual four-sector author/save, true root00/05, shafts, terminals and central sinker retained. Independent actual root/native visual remain pending.'}
 a.report.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('COPPER_FOUR_SECTOR_AUTHOR',H(a.out),H(a.report),flush=True)
if __name__=='__main__':main()
