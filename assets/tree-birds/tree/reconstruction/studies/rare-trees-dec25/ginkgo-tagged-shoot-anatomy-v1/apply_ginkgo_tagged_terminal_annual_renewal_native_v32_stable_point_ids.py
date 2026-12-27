"""Native candidate author for actual tagged annual woody terminal renewal.
Existing original wood vertex IDs/hosts preserved. Five actual old tip
coordinates repaired; only the original cap is removed once new tissue is
present. New physical editable 125-vertex chain with same original wind,
first ring sampled live from original evaluated wood to close shared seam.
New annual leaf actors are separate pending source clearance."""
import argparse,json,sys,hashlib,math
sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ginkgo_tagged_terminal_annual_renewal_source_v3 import CACHE,CLOCK,TAG,sha,need,digest,prepare_geometry,keypos,layout,evaluate,wind,tip_repair,extension
PLAN='96ab967893f0970e37706e81e58b1b122a4f672c8874147f2ab6bd3b6d525bfc'
PROOF='1dd469850bab26d22ce11cbb8aad8c4e5c57718c93411ef1274e835d91bfbc6b'
AGE='Growth age';YEAR='Season clock';HOST='actual_shared_original_terminal_host';YEARFACE='actual_annual_new_section_year';CAPFACE='actual_annual_terminal_cap_year';BIRTH='actual_new_shoot_tissue_birth_year'
NAME='Tagged Ginkgo | actual annual terminal woody renewal'
def source_frames(cache,stage,clock,plan):
 sys.path.insert(0,str(stage));from botanical_presets import SPEC
 c=cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(c)==CACHE,'exact original source cache');j=json.loads(c.read_text());m=json.loads((cache/'Source-Geometry-Metadata.json').read_text());d=np.fromfile(cache/'Dense-Vertex-Map.i32le',dtype='<i4');rr=d[m['offset'][TAG]:m['offset'][TAG]+35].reshape(7,5);p=json.loads(plan.read_text());need(rr[-1].tolist()==p['exact_original_terminal_ring_ids'],'actual original welded base ring')
 ages,keys,_=prepare_geometry(cache,j);clock=json.loads(clock.read_text())['actual_native_growth_season_fcurves'];g=layout(clock['["Growth age"]']['actual_native_key_rows']);y0=layout(clock['["Season clock"]']['actual_native_key_rows']);fs=np.arange(1,641);ga=evaluate(g,fs,0);ys=evaluate(y0,fs,0);pos=[]
 for f,age,y in zip(fs,ga,ys):
  q=tip_repair(keypos(keys,ages,np.full(35,age),rr.ravel()).reshape(7,5,3),age).astype(np.float32);r=q[-1];out=[r.copy()]
  for annual in (1,2,3):
   R,_,gr=extension(q,annual,y);raw=R.astype(np.float32)
   if gr>0:
    need(np.array_equal(raw[0],r),'actual original shared terminal ring source');W=wind(raw.reshape(-1,3),age,f/24,SPEC['ginkgo']['height']).reshape(raw.shape);w=p['actual_640_frame_renewal_source'][f-1]['new_annual_sections'][annual-1];need(digest(W)==w['actual_world_new_shoot_geometry_sha256'],'exact original source frame annual physical shape')
    out.append(raw[1:].reshape(40,3));r=raw[-1];q=raw
   else:out.append(np.repeat(r.mean(0)[None,:],40,axis=0).astype(np.float32))
  V=np.concatenate(out,axis=0);need(len(V)==125,'actual three-section source editable physical vertex count');pos.append(V)
 return rr,ages,keys,pos
def face_layout():
 f=[];years=[];caps=[]
 for t,y in enumerate((1,2,3)):
  o=t*40
  for i in range(8):
   for j in range(5):
    f.append((o+i*5+j,o+i*5+(j+1)%5,o+(i+1)*5+(j+1)%5,o+(i+1)*5+j));years.append(y);caps.append(0)
  f.append(tuple(o+40+j for j in range(5)));years.append(y);caps.append(y)
 return f,np.asarray(years,np.int32),np.asarray(caps,np.int32)
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','parent-stock','cache','stage','clock','plan','proof','output','receipt'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','parent-stock-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.parent_stock)==a.parent_stock_sha and sha(a.clock)==CLOCK and sha(a.plan)==PLAN and sha(a.proof)==PROOF and not a.output.exists()and not a.receipt.exists(),'exact actual stock parent and source plan')
 par=json.loads(a.parent_stock.read_text());need(par['actual_master_sha256']==a.master_sha and par['source_unchanged'] and (par.get('all_actual_evaluated_material_age_vertices_match_scene') or par.get('actual_original_bark_atlas_age_field_exact') or par.get('actual_original_mother_bark_age_and_geometry_retained') or par.get('actual_original_wood_material_age_exact')),'actual independently full-stocked source parent and repaired age')
 pr=json.loads(a.proof.read_text());need(not pr['actual_source_crossings'] and pr['actual_checked_active_source_frames']==443,'actual all active renewal source strict collision proof')
 sys.path.insert(0,str(a.stage));need(sha(a.stage/'botanical_nodes.py')=='c96dc43a3639a5c87a79cb49212adb1eec776b8288ca36c549ee0d2e80e9d937','exact original native clock/wind builder')
 from botanical_nodes import G,woodwind
 from botanical_presets import SPEC
 rr,ages,keys,pos=source_frames(a.cache,a.stage,a.clock,a.plan);plan=json.loads(a.plan.read_text())
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;wood=s.objects['Original seed topology | anatomical rings and rooted flares'];wm=wood.data
 need(len(wm.vertices)==529990 and len(wm.shape_keys.key_blocks)==20 and len(wm.polygons)==572844,'actual original indexed wood host topology')
 cap=plan['exact_original_terminal_cap_face_id'];need(set(wm.polygons[cap].vertices)==set(rr[-1]),'actual exact original terminal cap')
 h=[]
 for k,r0,t in zip(wm.shape_keys.key_blocks,plan['actual_original_20_tip_keys'],ages):
  v=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',v);v=v.reshape(-1,3);need(digest(v[rr[-1]])==r0['original_tip_sha256'],'actual unchanged original terminal ring coordinates parent')
  oldfull=digest(v);o=v[rr[-1]].copy();q=np.asarray(r0['new_actual_terminal_ring_xyz'],np.float32);need(digest(q)==r0['new_tip_sha256'],'actual exact biological terminal bud repair');v[rr[-1]]=q;k.data.foreach_set('co',v.reshape(-1));h.append({'age':t,'actual_original_full_shape_sha256':oldfull,'actual_original_tip_sha256':digest(o),'actual_new_tip_sha256':digest(q),'actual_native_full_shape_sha256':digest(v)})
 wm.update()
 # Remove only exact original terminal cap once actual first annual
 # extension exists. All old cap edge vertices participate in side faces.
 t=wood.modifiers[0].node_group;g=object.__new__(G);g.t=t;g.i=len(t.nodes)+15;g.d={};g.a=next(n for n in t.nodes if n.bl_idname=='NodeGroupInput');g.z=next(n for n in t.nodes if n.bl_idname=='NodeGroupOutput');idx=g.node('GeometryNodeInputIndex').outputs['Index'];sel=g.times(g.M('LESS_THAN',g.M('ABSOLUTE',g.minus(idx,float(cap))),.5),g.M('GREATER_THAN',g.a.outputs[YEAR],1.145));de=g.node('GeometryNodeDeleteGeometry','Actual original terminal cap opens only for new annual tissue');de.domain='FACE';de.mode='ONLY_FACE'
 old=g.z.inputs['Geometry'].links[0];src=old.from_socket;t.links.remove(old);g.set(de.inputs['Geometry'],src);g.set(de.inputs['Selection'],sel);g.set(g.z.inputs['Geometry'],de.outputs['Geometry'])
 fs,fy,fc=face_layout();me=bpy.data.meshes.new(NAME);me.from_pydata(pos[0].tolist(),[],fs);me.update();ob=bpy.data.objects.new(NAME,me);bpy.data.collections['01 | The same living plant'].objects.link(ob)
 for f in me.polygons:f.use_smooth=True
 for n,v in ((YEARFACE,fy),(CAPFACE,fc)):
  at=me.attributes.new(n,'INT','FACE');at.data.foreach_set('value',v)
 ids=np.r_[rr[-1],np.full(120,-1,np.int32)].astype(np.int32);at=me.attributes.new(HOST,'INT','POINT');at.data.foreach_set('value',ids)
 yrs=np.r_[np.ones(5,np.float32),np.repeat(np.array([1,2,3],np.float32),40)];at=me.attributes.new(BIRTH,'FLOAT','POINT');at.data.foreach_set('value',yrs)
 ob.shape_key_add(name='Basis | dormant real original terminal socket')
 for f,V in enumerate(pos[1:],2):
  q=ob.shape_key_add(name=f'Actual source frame {f:03d} | shared growing renewal');q.data.foreach_set('co',V.reshape(-1));dr=q.driver_add('value');dr.driver.type='SCRIPTED';dr.driver.expression=f'max(0,1-abs(frame-{f}))'
 # Actual new twig physiological shader: spring tender olive-green
 # becomes tawny young bark through its own local annual tissue age.
 material=bpy.data.materials.new('Actual annual Ginkgo renewal | local tissue age');material.use_nodes=True;nt=material.node_tree;bs=next(x for x in nt.nodes if x.bl_idname=='ShaderNodeBsdfPrincipled');at=nt.nodes.new('ShaderNodeAttribute');at.attribute_name='actual_annual_shoot_elapsed_year';at.attribute_type='GEOMETRY';at.label='True local annual shoot tissue age';mp=nt.nodes.new('ShaderNodeMapRange');mp.clamp=True;mp.interpolation_type='SMOOTHERSTEP';mp.inputs['From Min'].default_value=.16;mp.inputs['From Max'].default_value=.83;nt.links.new(at.outputs['Fac'],mp.inputs['Value']);mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MIX';nt.links.new(mp.outputs['Result'],mix.inputs[0]);mix.inputs[1].default_value=(.16,.20,.055,1);mix.inputs[2].default_value=(.19,.13,.071,1);nt.links.new(mix.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.82;me.materials.append(material)
 # Actual same original source wind. Then first five vertices sampled live
 # from original mother evaluated geometry to produce exact seamless seat.
 woodwind(ob,s,SPEC['ginkgo']);t=ob.modifiers[0].node_group;g=object.__new__(G);g.t=t;g.i=len(t.nodes)+15;g.d={};g.a=next(n for n in t.nodes if n.bl_idname=='NodeGroupInput');g.z=next(n for n in t.nodes if n.bl_idname=='NodeGroupOutput');y=g.a.outputs[YEAR];old=g.z.inputs['Geometry'].links[0];src=old.from_socket;t.links.remove(old)
 host=g.attr(HOST,'INT');sample=g.node('GeometryNodeSampleIndex','Actual original live terminal ring seat');sample.data_type='FLOAT_VECTOR';sample.domain='POINT';sample.clamp=False;g.set(sample.inputs['Geometry'],g.obj(wood));g.set(next(x for x in sample.inputs if x.name=='Value'and x.type=='VECTOR'and x.enabled),g.pos());g.set(sample.inputs['Index'],host)
 seat=g.node('GeometryNodeSetPosition','Exact actual first renewal ring follows original live wood');g.set(seat.inputs['Geometry'],src);g.set(seat.inputs['Selection'],g.M('GREATER_THAN',host,-.5));g.set(seat.inputs['Position'],next(x for x in sample.outputs if x.name=='Value'and x.type=='VECTOR'and x.enabled))
 store=g.node('GeometryNodeStoreNamedAttribute','Actual own annual woody tissue elapsed time');store.data_type='FLOAT';store.domain='POINT';store.inputs['Name'].default_value='actual_annual_shoot_elapsed_year';g.set(store.inputs['Geometry'],seat.outputs['Geometry']);g.set(next(x for x in store.inputs if x.name=='Value'and x.type=='VALUE'and x.enabled),g.minus(y,g.attr(BIRTH,'FLOAT')))
 yy=g.attr(YEARFACE,'INT');cc=g.attr(CAPFACE,'INT');inactive=g.M('LESS_THAN',y,g.plus(yy,.145));old_cap=g.times(g.M('GREATER_THAN',cc,.5),g.M('GREATER_THAN',y,g.plus(cc,1.145)));delete=g.node('GeometryNodeDeleteGeometry','No fictitious dormant extension; actual cap opens next annual flush');delete.domain='FACE';delete.mode='ONLY_FACE';g.set(delete.inputs['Geometry'],store.outputs['Geometry']);g.set(delete.inputs['Selection'],g.M('MAXIMUM',inactive,old_cap));g.set(g.z.inputs['Geometry'],delete.outputs['Geometry'])
 s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(a.output),compress=True)
 a.receipt.write_text(json.dumps({'schema':'anuxeve.ginkgo.tagged-terminal-annual-renewal-v32-native-author','source_parent_sha256':a.master_sha,'source_parent_full_stock_sha256':a.parent_stock_sha,'source_plan_sha256':PLAN,'source_strict_proof_sha256':PROOF,'actual_parent_tip_shape_keys':h,'actual_new_renewal_frame_key_sha256s':[digest(p)for p in pos],'actual_original_cap_face_id':cap,'actual_inactive_renewal_point_ids_retained_but_faces_hidden':True,'actual_native_renewal_vertices':len(me.vertices),'actual_native_renewal_faces':len(me.polygons),'actual_shared_ring_original_host_ids':ids[:5].tolist(),'output_sha256':sha(a.output),'output_bytes':a.output.stat().st_size,'source_unchanged':sha(a.master)==a.master_sha,'scope':'Actual native editable annual woody renewal candidate. Actual shared native ring and cap, native source key and geometry stock and same-camera macro separate. New annual leaf donor pose native source not yet applied.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
