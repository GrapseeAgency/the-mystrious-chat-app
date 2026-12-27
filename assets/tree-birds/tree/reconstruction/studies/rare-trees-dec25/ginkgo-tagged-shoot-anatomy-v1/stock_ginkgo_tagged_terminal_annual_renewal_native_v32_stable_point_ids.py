"""Cold actual native tagged terminal annual woody renewal stock.
All original raw keys reconstituted by only five exact prior tip vertices,
actual evaluated original host index/seam and physical extension cap/source
geometry, actual material age and native strict local crown contacts."""
import argparse,json,sys
sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent));from apply_ginkgo_tagged_terminal_annual_renewal_native_v32_stable_point_ids import PLAN,PROOF,CLOCK,CACHE,HOST,BIRTH,YEAR,NAME,sha,digest,need,source_frames,face_layout
P=Path(__file__).resolve().parent.parent/'paired-native-source-reconstruction-basal-roots-v1';sys.path.insert(0,str(P));from audit_exact_local_root_lifecycle import segtri
def tris(f,d):
 if len(f)==4 and d:return ((f[0],f[1],f[3]),(f[1],f[2],f[3]))
 return tuple((f[0],f[k],f[k+1])for k in range(1,len(f)-1))
def cross(A,B):
 la=A.min(1);ha=A.max(1);lb=B.min(1);hb=B.max(1);i,j=np.nonzero(np.all((ha[:,None,:]>=lb[None,:,:]-1e-9)&(la[:,None,:]<=hb[None,:,:]+1e-9),axis=2))
 if not len(i):return 0,0
 a=A[i];b=B[j];hit=np.zeros(len(i),bool)
 for k in range(3):hit|=segtri(a[:,k],a[:,(k+1)%3],b)|segtri(b[:,k],b[:,(k+1)%3],a)
 return len(i),int(hit.sum())
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','author','parent-stock','cache','stage','clock','plan','proof','out'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','parent-stock-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.author)==a.author_sha and sha(a.parent_stock)==a.parent_stock_sha and sha(a.clock)==CLOCK and sha(a.plan)==PLAN and sha(a.proof)==PROOF and not a.out.exists(),'exact actual native annual renewal and source parent')
 ar=json.loads(a.author.read_text());st=json.loads(a.parent_stock.read_text());plan=json.loads(a.plan.read_text());need(ar['schema']=='anuxeve.ginkgo.tagged-terminal-annual-renewal-v32-native-author'and ar['output_sha256']==a.master_sha and ar['source_parent_sha256']==st['actual_master_sha256']and ar['source_parent_full_stock_sha256']==a.parent_stock_sha and ar['source_unchanged'],'exact actual native author parent stock source')
 rr,ages,keys,pos=source_frames(a.cache,a.stage,a.clock,a.plan)
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;w=s.objects['Original seed topology | anatomical rings and rooted flares'];o=s.objects[NAME]
 need(len(w.data.vertices)==529990 and len(w.data.polygons)==572844 and len(w.data.shape_keys.key_blocks)==20 and len(o.data.vertices)==125 and len(o.data.polygons)==123 and len(o.data.shape_keys.key_blocks)==640,'actual native original mother and all editable annual shape topology counts')
 for i,(k,h,V)in enumerate(zip(w.data.shape_keys.key_blocks,ar['actual_parent_tip_shape_keys'],keys)):
  v=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',v);v=v.reshape(-1,3);need(digest(v)==h['actual_native_full_shape_sha256'] and digest(v[rr[-1]])==h['actual_new_tip_sha256'],'actual native tagged terminal repair shape exact')
  v[rr[-1]]=np.asarray(V[rr[-1]],np.float32);need(digest(v)==h['actual_original_full_shape_sha256'],'actual full original source mother geometry exact outside host-free five tip points')
  if 'actual_native_shape_key_sha256s' in st:need(digest(v)==st['actual_native_shape_key_sha256s'][i],'actual exact old parent full stock source')
  if 'actual_original_native_wood_key_sha256s' in st:need(digest(v)==st['actual_original_native_wood_key_sha256s'][i],'actual exact original annual cohort stock mother source')
 for k,p0,h in zip(o.data.shape_keys.key_blocks,pos,ar['actual_new_renewal_frame_key_sha256s']):
  v=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',v);need(digest(v)==h==digest(p0),'actual source all640 editable annual shape keys exact')
 faces,fy,fc=face_layout();need([list(x.vertices)for x in o.data.polygons]==[list(x)for x in faces],'actual exact new own annual physical topology')
 for n,x in [('actual_annual_new_section_year',fy),('actual_annual_terminal_cap_year',fc)]:
  v=np.empty(len(o.data.polygons),np.int32);o.data.attributes[n].data.foreach_get('value',v);need(np.array_equal(v,x),'actual source annual native cap and new tissue face year values exact')
 # Actual native evaluated strict original wood/new source shape geometry
 # at dormant/first flush, mature growth, next year's actual renewal.
 from actual_saved_clock_first_autumn_landing import wind
 from botanical_presets import SPEC
 results=[]
 for f in (175,196,210,226,250,390,438,467,506,615,640):
  s.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();we=w.evaluated_get(d);oe=o.evaluated_get(d);wm=we.to_mesh();om=oe.to_mesh()
  try:
   sr=plan['actual_640_frame_renewal_source'][f-1];n=len(sr['new_annual_sections']);need(len(wm.vertices)==529990 and len(wm.polygons)==572844-int(n>0),'actual original evaluated stable mother vertex index and only cap opens when new viable annual tissue')
   expected_verts=125;expected_faces=40*n+1 if n else 0
   need(len(om.vertices)==expected_verts and len(om.polygons)==expected_faces,'actual stable all native renewal point IDs, no dormant visible faces, exact active section/cap count')
   wav=np.empty(len(wm.vertices),np.float32);wm.attributes['anuxeve_actual_evaluated_wood_growth_age'].data.foreach_get('value',wav);need(np.max(np.abs(wav-float(s['Growth age'])))<.00002,'actual original repaired material age retained on every original mother vertex')
   seam=0.;delta=0.;hits=0;count=0;elapsed_age_max=0.
   if True:
    wv=np.empty(len(wm.vertices)*3,np.float32);wm.vertices.foreach_get('co',wv);wv=wv.reshape(-1,3);ov=np.empty(len(om.vertices)*3,np.float32);om.vertices.foreach_get('co',ov);ov=ov.reshape(-1,3)
    ids=np.empty(len(om.vertices),np.int32);om.attributes[HOST].data.foreach_get('value',ids);sel=np.flatnonzero(ids>=0);need(len(sel)==5 and set(ids[sel])==set(rr[-1]),'actual evaluated shared original five terminal hosts stable');seam=float(np.max(np.linalg.norm(ov[sel]-wv[ids[sel]],axis=1)));need(seam<.000002,'actual native shared terminal ring exact, no visible gap')
    pred=wind(pos[f-1][:expected_verts],float(s['Growth age']),f/24,SPEC['ginkgo']['height']).astype(np.float32);delta=float(np.max(np.linalg.norm(ov-pred,axis=1)));need(delta<.00004,'actual source/native annual stem trajectory exact')
    b=np.empty(len(om.vertices),np.float32);om.attributes[BIRTH].data.foreach_get('value',b);ag=np.empty(len(om.vertices),np.float32);om.attributes['actual_annual_shoot_elapsed_year'].data.foreach_get('value',ag);elapsed_age_max=float(np.max(np.abs(ag-(float(s['Season clock'])-b))));need(elapsed_age_max<.00002,'actual separate new shoot local annual material age')
    if f in (226,467,640):
     mn=ov.min(0);mx=ov.max(0);off=np.empty(len(wm.polygons),np.int32);ct=np.empty_like(off);wm.polygons.foreach_get('loop_start',off);wm.polygons.foreach_get('loop_total',ct);flat=np.empty(len(wm.loops),np.int32);wm.loops.foreach_get('vertex_index',flat);q=wv[flat];lo=np.minimum.reduceat(q,off,axis=0);hi=np.maximum.reduceat(q,off,axis=0);sel=np.flatnonzero(np.all((lo<=mx)&(hi>=mn),axis=1));of=[flat[off[i]:off[i]+ct[i]].tolist()for i in sel];nf=[list(p.vertices)for p in om.polygons]
     for d0 in (0,1):
      A=wv[np.asarray([t for f0 in of for t in tris(f0,d0)],np.int32)].astype(float)
      for d1 in (0,1):
       B=ov[np.asarray([t for f0 in nf for t in tris(f0,d1)],np.int32)].astype(float);c,h=cross(A,B);count+=c;hits+=h
     need(hits==0,'actual evaluated native renewal vs original full local crown strict contact')
   results.append({'frame':f,'actual_active_annual_sections':n,'actual_renewal_vertices':len(om.vertices),'actual_shared_terminal_native_seam_m':seam,'actual_new_native_geometry_source_max_error_m':delta,'actual_own_material_age_max_error':elapsed_age_max,'actual_native_strict_triangle_pairs':count,'actual_native_strict_crown_crossings':hits})
  finally:we.to_mesh_clear();oe.to_mesh_clear()
 need(sha(a.master)==a.master_sha,'actual independent stock no native save')
 a.out.write_text(json.dumps({'schema':'anuxeve.ginkgo.tagged-terminal-annual-renewal-v32-independent-full-native-stock','actual_master_sha256':a.master_sha,'actual_author_sha256':a.author_sha,'actual_parent_full_stock_sha256':a.parent_stock_sha,'actual_source_plan_sha256':PLAN,'actual_native_original_mother_shape_keys_exact_except_tagged_five_tip_vertices':True,'actual_native_640_new_frame_keys_exact':True,'actual_stable_native_renewal_point_ids_all_seasons':True,'actual_native_evaluated_renewal_frames':results,'source_unchanged':True,'scope':'Actual independent native annual woody renewal shared base and dynamic cap/material age/visible strict original wood contacts; new leaf source and macro optic acceptance separate.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
