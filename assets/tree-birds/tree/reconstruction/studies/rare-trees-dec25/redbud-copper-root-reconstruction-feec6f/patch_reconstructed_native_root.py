#!/usr/bin/env python3
"""Fresh native derivative of an actually reopened rebuilt source, using exact
surviving root material source. Historical native masters are not claimed.
No native input mutation, no render, all untouched editable source inventory
must match before save. Root-only shape keys and Redbud mature bark field.
"""
import argparse,copy,hashlib,json,resource,sys,time
from pathlib import Path
import numpy as np
import bpy
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(HERE));import replay_surviving_root_source_v2 as replay
INVENTORY=ROOT/'copper-beech/revision-c2-11-1-physical-root-aperture-receipt-key-fix/src'
sys.path.insert(0,str(INVENTORY));from parent_scene_source_inventory import snapshot,jhash
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def fh(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def co(k,n):
 v=np.empty(n*3,dtype='<f4');k.data.foreach_get('co',v);return v.reshape(n,3)
def need(q,m):
 if not q:raise RuntimeError(m)
def load(p):return json.loads(p.read_text())
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for name in ('master','author','stock','replay-receipt','out','report'):p.add_argument('--'+name,type=Path,required=True)
 for name in ('master-sha','author-sha','stock-sha','replay-sha'):p.add_argument('--'+name,required=True)
 p.add_argument('--species',choices=replay.BASES,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 need(bpy.app.version[:3]==(4,3,2) and Path(bpy.data.filepath)==a.master,'actual fresh source opened')
 for f,h in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha),(a.replay_receipt,a.replay_sha)):
  need(f.is_file() and not f.is_symlink() and H(f)==h,'current native source pin '+str(f))
 need(not a.out.exists() and not a.report.exists(),'fresh additive output only')
 s=load(a.stock);proof=load(a.replay_receipt);oldauth=load(a.author)
 need(s['actualNativeLoaded'] and not s['nativeRendered'] and s['sourceUnchanged'] and s['stage']=='base' and s['actualSceneSHA256']==a.master_sha and s['actualNewAuthorSHA256']==a.author_sha,'actual base independent stock required')
 need(proof['species']==a.species and not proof['native_started'] and not proof['native_scene_exact_bytes_recovered'],'actual pure reconstruction receipt')
 need(oldauth['species']==a.species and oldauth['nativeSceneSHA256']==a.master_sha,'base author receipt')
 obj=bpy.data.objects['Rooted perennial cambium; shared-vertex host collars'];m=obj.data;ks=m.shape_keys;dates=proof['dates'];n=proof['vertices']
 need(len(m.vertices)==n and len(ks.key_blocks)==len(dates) and len(m.polygons)==proof['polygons'],'exact original source topology/keys')
 # Read actual fresh native key coordinates, not an emulated old binary.
 old={f:co(k,n) for f,k in zip(dates,ks.key_blocks)}
 need(all(fh(x)==s['wood']['coordinates'][str(f)] for f,x in old.items()),'actual fresh independent stored wood parity')
 d,source_manifest=replay.BASES[a.species];source=ROOT/a.species/d
 replay.verify_base(source,source_manifest)
 before=snapshot();expected=copy.deepcopy(before);before_hash=jhash(before)
 sys.path.insert(0,str(source/'src'))
 if a.species=='rising-sun-redbud':
  import cambial_wood as cw
  _,g=cw.grow_tree(a.species);faces,meta,L=cw.wood_geom(g)
  need(len(faces)==len(m.polygons) and len(meta)==n,'source topology size')
  # Also verify actual native mesh corner index order, not merely counts.
  observed=np.empty(len(m.loops),dtype='<i4');m.loops.foreach_get('vertex_index',observed)
  wanted=np.array([v for face in faces for v in face[:-1]],dtype='<i4')
  need(np.array_equal(observed,wanted),'actual original indexed topology mismatch')
  patched,r=replay.apply_redbud(ROOT,cw,g,faces,meta,L,{},old)
  from bark_axis_texture import bark_axis_coordinates,ATTR
  bark,_=bark_axis_coordinates(g,L,patched[282]);need(fh(bark)==proof['mature_bark_field_sha256'],'new actual source axial bark')
  cur=m.attributes[ATTR];need(cur.domain=='POINT' and cur.data_type=='FLOAT_VECTOR' and len(cur.data)==n,'original actual bark field')
  cur.data.foreach_set('vector',np.asarray(bark,dtype='<f4').ravel())
  expected['meshes'][m.name_full]['attributes'][ATTR]['sha256']=fh(bark)
 else:
  patched,r=replay.apply_copper(ROOT,None,None,None,None,None,None,old)
 need(r['record']==proof['record'] or all(x['frame']==y['frame'] and x['before']==y['before'] and x['after']==y['after'] and x['changed']==y['changed'] for x,y in zip(r['record'],proof['record'])),'pure source replay differs from actual new native input')
 need(r['scope_vertices']==proof['scope_vertices'] and r['outside_exact']==proof['outside_exact'],'exact root scope count')
 for idx,(date,k) in enumerate(zip(dates,ks.key_blocks)):
  y=patched[date];w=next(x for x in proof['record'] if x['frame']==date)
  need(fh(y)==w['after'],'exact desired shape hash f'+str(date))
  if w['changed']:
   need(idx>0,'original basis must remain exact');k.data.foreach_set('co',np.asarray(y,dtype='<f4').ravel())
  need(fh(co(k,n))==w['after'],'actual native new shape readback f'+str(date))
  expected['meshes'][m.name_full]['shape_keys']['blocks'][idx]['coordinates']=w['after']
 # Retain any originally present unused material (including factory Material)
 # so save/reopen cannot silently discard its editable original graph.
 retained=[]
 for mat in bpy.data.materials:
  if mat.users==0 and not mat.use_fake_user:mat.use_fake_user=True;retained.append(mat.name_full)
 actual=snapshot()
 need(actual==expected,'actual non-root native source inventory changed')
 need(H(a.master)==a.master_sha and H(a.author)==a.author_sha and H(a.stock)==a.stock_sha,'input changed')
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(a.out),compress=True)
 need(H(a.master)==a.master_sha and H(a.author)==a.author_sha and H(a.stock)==a.stock_sha,'input changed after additive native save')
 receipt={**oldauth,'sourceRig':'Fresh reconstructed source with exact surviving physical root refinement; historical native leaf-transfer and later unpublished revisions were not restored',
  'nativeSceneSHA256':H(a.out),'nativeSceneBytes':a.out.stat().st_size,'runtimeSeconds':round(time.monotonic()-t,3),'processRssPeakKiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'executedBeautyFrames':0,
  'reconstructedRootSource':{'actualBaseNativeSHA256':a.master_sha,'actualBaseAuthorSHA256':a.author_sha,'actualBaseIndependentStockSHA256':a.stock_sha,'exactPureReplaySHA256':a.replay_sha,'scopeVertices':r['scope_vertices'],'outsideVerticesByteExact':r['outside_exact'],'allExactRootPoseReadback':True,'baseEditableSourceInventorySHA256':before_hash,
      'newEditableSourceInventorySHA256':jhash(actual),'allOtherMeshObjectMaterialGraphAndClockFieldsExact':True,'existingUnusedMaterialsRetained':retained,'historicalNativeBytesRecovered':False,'historicalLaterLeafGraphsRecovered':False,'nativeIndependentReopenAndOpticalAcceptancePending':True},
  'note':'Actual fresh additive author saved. Exact original physical root source geometry restored; current full native visual and independent stock gate remain pending.'}
 a.report.write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
 print('RECONSTRUCTED_ROOT_AUTHOR',json.dumps({'source':receipt['nativeSceneSHA256'],'author':H(a.report),'bytes':receipt['nativeSceneBytes'],'outside_exact':r['outside_exact'],'changed_scope':r['scope_vertices']}),flush=True)
if __name__=='__main__':main()
