"""Independent full native stock of Ginkgo V52 physical cortex candidate
after actual repaired V42 material. Mother geometry/age/material exact;
true new cortex geometry shape keys and actual visible triangle clearance.
No save/render or material/optical acceptance claim.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(R/'paired-native-source-reconstruction-basal-roots-v1'))
from audit_exact_local_root_lifecycle import segtri
sys.path.insert(0,str(R/'sweetgum-visible-root-taper-v2'))
from apply_sweetgum_v221_rounded_root_variable_soil_native import generate as soil_generate,expected as soil_expected,PROOF as SOIL_PROOF,AUDIT as SOIL_AUDIT,AGE as SOIL_AGE,ORIGINAL as ORIGINAL_SOIL
PARENT='f9599aa118c9b3b1c010841bd5ed3116d3790e0ec5ecec9edce48c3a773201c7'
PARENT_STOCK='d5f554fd6cda72587d006bb944e00f50ee8831dfd857b84c85bbdc7a9537e316'
PLAN='6cfd7af4fedc6b394274c0ab4af1760eafdc6822fc2d1e2724e4e92b2dc8131e'
PROOF='5111182702a8a66687a4ab3a29e323b42d990c52af8e5e0660a306530d4c794d'
ATTR='anuxeve_actual_evaluated_wood_growth_age'
ATLAS='49e8175b1047ef5370ae0a674834fb1fda8f1ee8b19e39c4accbc7d9ce58d895'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def tris(f,d):
 if len(f)==4 and d:return[[f[0],f[1],f[3]],[f[1],f[2],f[3]]]
 return[[f[0],f[j],f[j+1]]for j in range(1,len(f)-1)]
def crossing(A,B):
 la=A.min(1);ha=A.max(1);lb=B.min(1);hb=B.max(1);ok=np.all((la[:,None,:]<=hb[None,:,:]+1e-9)&(ha[:,None,:]>=lb[None,:,:]-1e-9),axis=2)
 i,j=np.nonzero(ok)
 if not len(i):return 0,0
 a=A[i];b=B[j];hit=np.zeros(len(i),bool)
 for k in range(3):hit|=segtri(a[:,k],a[:,(k+1)%3],b)|segtri(b[:,k],b[:,(k+1)%3],a)
 return len(i),int(hit.sum())
def physical_stock(mesh,o,plan,cache,parent):
 nv=len(mesh.vertices);dense=np.fromfile(cache/'Dense-Vertex-Map.i32le',dtype='<i4');meta=json.loads((cache/'Source-Geometry-Metadata.json').read_text());sel=np.zeros(nv,bool);x=dense[:22*42];sel[x[x>=0]]=True
 for a in meta['axes'][1:8]:
  i=meta['offset'][a['id']];x=dense[i:i+a['rings']*a['sides']];sel[x[x>=0]]=True
  for i in meta['collar_offsets'][a['id']]:
   x=dense[i:i+a['sides']];sel[x[x>=0]]=True
 sel[np.asarray(plan['host_vertices_sorted'])]=True
 origfaces=[list(p.vertices)for p in mesh.polygons if np.any(sel[np.asarray(p.vertices)])];wp=[np.asarray([t for f in origfaces for t in tris(f,d)],np.int32)for d in (0,1)]
 parts=[];n=21
 for j in range(len(plan['source_plates'])):
  fs=[[x-j*n for x in f]for f in plan['actual_faces'][j*20:(j+1)*20]]
  parts.append([np.asarray([t for f in fs for t in tris(f,d)],np.int32)for d in (0,1)])
 return wp,parts
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','author','parent-stock','plan','source-proof','cache','soil-audit','soil-proof','out'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','parent-stock-sha','parent-master-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.author)==a.author_sha and sha(a.parent_stock)==a.parent_stock_sha and sha(a.plan)==PLAN and sha(a.source_proof)==PROOF and sha(a.soil_audit)==SOIL_AUDIT and sha(a.soil_proof)==SOIL_PROOF and not a.out.exists(),'exact fresh actual native physical-cortex stock')
 ar=json.loads(a.author.read_bytes());parent=json.loads(a.parent_stock.read_bytes());plan=json.loads(a.plan.read_bytes());need(ar['schema']=='anuxeve.sweetgum.v34.integrated-cork-soil-native-author'and ar['source_parent_sha256']==a.parent_master_sha and ar['output_sha256']==a.master_sha and ar['source_unchanged']and parent['actual_master_sha256']==a.parent_master_sha and parent['schema']=='anuxeve.sweetgum.v22.rounded-root-evaluated-age-independent-full-stock' and parent['actual_rounded_root_source_sha256']=='a016ebb876939f687cdbac58fb98b14452425b4349c871b685a383b090d2af7b' and parent['all_actual_evaluated_material_age_vertices_match_scene'],'actual fully stocked repaired mother native and new cortex author')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)=='6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb','exact original index cache')
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;w=s.objects['Original seed topology | anatomical rings and rooted flares'];o=s.objects['Living outer cork | 214 mature trunk and root physical lamellae'];need(len(w.data.vertices)==290461 and len(o.data.vertices)==4494 and len(o.data.polygons)==4280,'exact mother and physical cortex mesh counts')
 wm=w.data;cmj=json.loads(cm.read_bytes());offs=np.empty(len(wm.polygons),np.int32);cnt=np.empty_like(offs);wm.polygons.foreach_get('loop_start',offs);wm.polygons.foreach_get('loop_total',cnt);off=np.r_[offs,offs[-1]+cnt[-1]].astype(np.int32);flat=np.empty(len(wm.loops),np.int32);wm.loops.foreach_get('vertex_index',flat);roles=np.empty_like(offs);wm.polygons.foreach_get('material_index',roles)
 for v,n in ((off,'Face-Offsets.i32le'),(flat,'Face-Indices.i32le'),(roles,'Face-Material-Roles.i32le')):need(digest(v)==cmj['members'][n]['sha256'],'exact actual original native mother topology and roles')
 for k,h in zip(w.data.shape_keys.key_blocks,parent['actual_native_shape_key_sha256s']):
  v=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',v);need(digest(v)==h,'exact mother native root shape keys retained')
 for k,r in zip(o.data.shape_keys.key_blocks,ar['actual_native_cork_shape_keys']):
  v=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',v);need(digest(v)==r['native_physical_plate_position_sha256'],'exact native physical cortex source shape')
 for obj,fields in ((w,parent['actual_native_physical_charts']),(o,ar['actual_cork_chart_fields'])):
  for n,h in fields.items():
   at=obj.data.attributes[n];prop='vector'if at.data_type=='FLOAT_VECTOR'else'value';v=np.empty(len(at.data)*(3 if prop=='vector'else 1),np.float32);at.data.foreach_get(prop,v);need(digest(v)==h,'actual original/new physical chart '+n)
 # Actual source plate topology and original parent material graph still exact.
 actualfaces=[list(f.vertices)for f in o.data.polygons];need(actualfaces==plan['actual_faces'],'actual native exact filtered cortex face list')
 nt=o.data.materials[0].node_tree;age=next(n for n in nt.nodes if n.label=='Actual evaluated native material age field');fade=next(n for n in nt.nodes if n.label=='Physical cortex visibility from evaluated tissue age');bs=next(n for n in nt.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled');need(age.attribute_name==ATTR and fade.inputs['Value'].links[0].from_node==age and bs.inputs['Alpha'].links[0].from_node==fade and fade.inputs['From Min'].default_value>=.2999,'actual per-vertex age physical cortex visibility, no obsolete material driver')
 for role,mat in enumerate((w.data.materials[0],w.data.materials[1],o.data.materials[0])):
  bp=next(n for n in mat.node_tree.nodes if n.label=='Physical longitudinal fissure and ridge height');st=next(n for n in mat.node_tree.nodes if n.label=='Real age-dependent physical relief');need(abs(bp.inputs['Distance'].default_value-[.0042,.002856,.0027][role])<1e-6 and abs(st.inputs[1].default_value-[.48,.48,.36][role])<1e-6,'actual restrained residual bump under real cortex geometry')
  a0=next(n for n in mat.node_tree.nodes if n.label=='Actual evaluated native material age field');sub=next(n for n in mat.node_tree.nodes if n.label=='Individual actual living wood age');need(a0.attribute_name==ATTR and sub.inputs[0].links[0].from_node==a0,'actual retained repaired material age graph')
  tex=[n for n in mat.node_tree.nodes if n.bl_idname=='ShaderNodeTexImage'];need(len(tex)==3 and all(n.image==tex[0].image for n in tex),'actual repaired atlas source graph');im=tex[0].image;v=np.empty(640*1152*4,np.float32);im.pixels.foreach_get(v);need(digest(np.rint(np.clip(v,0,1)*255).astype(np.uint8))==ATLAS,'exact actual repaired packed physical atlas')
 # Independently exact derived V461 contact terrain topology/keys and
 # original disconnected soil material preserved.
 sa,sk,sf=soil_generate(a.cache,json.loads(a.soil_audit.read_text()),json.loads(a.soil_proof.read_text()))
 soil=s.objects['Continuous textured near soil through far meadow'];gm=soil.data;need(len(gm.vertices)==73441 and len(gm.polygons)==72900 and len(gm.shape_keys.key_blocks)==20 and len(soil.modifiers)==1 and np.array_equal(np.asarray(soil.matrix_world,float),np.eye(4)),'actual integrated refined terrain and original matrix')
 gh=[]
 for k,v0 in zip(gm.shape_keys.key_blocks,sk):
  v=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',v);need(np.array_equal(v,v0.reshape(-1)),'actual all20 exact physical soil native shapes');gh.append(digest(v))
 loop=np.empty(len(gm.loops),np.int32);gm.loops.foreach_get('vertex_index',loop);need(np.array_equal(loop,sf.reshape(-1)),'actual exact native ground connectivity')
 old=next((x for x in bpy.data.meshes if len(x.vertices)==13456 and len(x.polygons)==13225),None);need(old is not None and old.use_fake_user and old.materials[0]==gm.materials[0],'actual original native soil data and material retained')
 v=np.empty(len(old.vertices)*3,np.float32);old.vertices.foreach_get('co',v);need(digest(v)==ORIGINAL_SOIL,'actual original native physical soil geometry exact');need(ar['actual_integrated_physical_soil_proof_sha256']==SOIL_PROOF and ar['actual_integrated_soil_key_sha256s']==gh,'actual independently rederived full soil source and author')
 soilframes=[]
 wp,parts=physical_stock(w.data,o,plan,a.cache,parent);frames=[]
 for expected in parent['actual_native_evaluated_geometry_and_age_frames']:
  f=expected['frame'];s.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();we=w.evaluated_get(d);oe=o.evaluated_get(d);wm=we.to_mesh();om=oe.to_mesh()
  try:
   arr=np.empty((290461,3),np.float32);wm.vertices.foreach_get('co',arr.reshape(-1));need(digest(arr)==expected['actual_evaluated_root_geometry_sha256'],'actual original V42 root geometry unchanged at native frame')
   q=np.empty((4494,3),np.float32);om.vertices.foreach_get('co',q.reshape(-1));q=q.reshape(214,21,3).astype(float)
   for mm,n in ((wm,290461),(om,4494)):
    at=mm.attributes[ATTR];v=np.empty(len(at.data),np.float32);at.data.foreach_get('value',v);need(len(v)==n and np.max(np.abs(v-float(s['Growth age'])))<.00002,'all actual mother/cortex evaluated ages match scene')
   count=0;hits=0;platehits=0;rec={'frame':f,'actual_source_mother_geometry_sha256':digest(arr),'actual_scene_age':float(s['Growth age']),'actual_evaluated_cortex_positions_sha256':digest(q.astype(np.float32))}
   if f in (506,615):
    W=[arr[x].astype(float)for x in wp];pmin=q.min(1);pmax=q.max(1)
    for d0 in (0,1):
     L=W[d0].min(1);H=W[d0].max(1)
     for i in range(len(q)):
      ok=np.all((pmax[i]>=L-1e-9)&(pmin[i]<=H+1e-9),axis=1)
      if not ok.any():continue
      for d1 in (0,1):
       n,h=crossing(q[i][parts[i][d1]],W[d0][ok]);count+=n;hits+=h
    for i in range(len(q)):
     for j in np.flatnonzero(np.all((pmax[i]>=pmin[i+1:]-1e-9)&(pmin[i]<=pmax[i+1:]+1e-9),axis=1))+i+1:
      for d0 in (0,1):
       for d1 in (0,1):
        n,h=crossing(q[i][parts[i][d0]],q[j][parts[j][d1]]);count+=n;platehits+=h
    need(hits==0 and platehits==0,'actual evaluated native visible cortex strict source-wood or plate crossing')
   rec.update({'actual_native_visible_broad_triangle_pairs':count,'strict_plate_vs_actual_native_wood_crossing_count':hits,'strict_actual_native_plate_pair_crossing_count':platehits});frames.append(rec)
  finally:we.to_mesh_clear();oe.to_mesh_clear()
  d=bpy.context.evaluated_depsgraph_get();se=soil.evaluated_get(d);sm=se.to_mesh()
  try:
   p=np.empty(len(sm.vertices)*3,np.float32);sm.vertices.foreach_get('co',p);v=np.empty(len(sm.vertices),np.float32);sm.attributes[SOIL_AGE].data.foreach_get('value',v);age=float(s['Growth age']);delta=float(np.max(np.abs(p.reshape(-1,3)-soil_expected(age,sa,sk))));ub=next(r for r in ar['actual_integrated_soil_wood_frames']if r['frame']==f);need(delta<.000035 and np.max(np.abs(v-age))<.00002 and digest(p)==ub['actual_new_soil_geometry_sha256'] and digest(v)==ub['actual_soil_age_sha256'],'actual independently exact integrated soil geometry and evaluated age');soilframes.append({'frame':f,'actual_soil_geometry_sha256':digest(p),'actual_soil_age_sha256':digest(v),'actual_source_max_error_m':delta})
  finally:se.to_mesh_clear()
 need(sha(a.master)==a.master_sha,'actual candidate unchanged')
 a.out.write_text(json.dumps({'schema':'anuxeve.sweetgum.v34.integrated-cork-soil-independent-full-native-stock','actual_master_sha256':a.master_sha,'actual_author_sha256':a.author_sha,'actual_parent_v22_master_sha256':a.parent_master_sha,'actual_parent_v22_stock_sha256':a.parent_stock_sha,'actual_original_mother_bark_age_and_geometry_retained':True,'actual_native_cortex_shape_keys':ar['actual_native_cork_shape_keys'],'actual_native_cortex_chart_fields':ar['actual_cork_chart_fields'],'actual_native_cortex_faces':len(o.data.polygons),'actual_native_cortex_verts':len(o.data.vertices),'actual_integrated_physical_soil_proof_sha256':SOIL_PROOF,'actual_integrated_soil_keys_sha256s':gh,'actual_integrated_soil_native_frames':soilframes,'actual_original_native_soil_retained':True,'actual_native_evaluated_frames':frames,'source_unchanged':True,'scope':'Independent actual physical source/cortex age and native evaluated triangle crossing stock at f506/615; optical acceptance distinct.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
