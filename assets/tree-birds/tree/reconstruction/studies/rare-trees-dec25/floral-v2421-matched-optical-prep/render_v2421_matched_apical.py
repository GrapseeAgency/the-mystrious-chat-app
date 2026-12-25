"""Future source-only actual native V2421 apical optics candidate.

The common same-age leader camera reads ONLY original unchanged native body
geometry and fixed species optical margin, so V241 and V2421 can be compared
at identical frame/camera. New individual leaf handoff and ground contact
cameras use actual evaluated geometry and actual native visibility, never
hide obstructing objects. No native execution authorization; separately bound
master/source/reopen and root-only single shot guard required. No scene save,
geometry edit, lighting change, transfer or art-completion claim.
"""
import bpy,sys,hashlib,json,math,argparse
from pathlib import Path
from mathutils import Vector
V=Vector
ROOT=Path(__file__).resolve().parent.parent
PREP=ROOT/'floral-v241-matched-optical-prep';OLD=ROOT/'floral-v23-anatomy-scout-prep';MOTION=ROOT/'floral-v2421-apical-source-motion-proof/source-fall-proof.json'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(PREP/'render_v241_matched_scout.py')=='2849d60f92a1dc702494d5257aad40ecfdc4ea50b1e61c700d3e587b8fbeee1e'
assert sha(OLD/'render_v23_anatomy_scout.py')=='6555393ed06767b2df1ecf4f5b39c17bcece89b55e648118095ca831692f0b4d'
assert sha(MOTION)=='64ee89ba32b4e9c81e9184e88ccefd34b2d4adc7d441464e1849cc5c2e038871'
sys.path.insert(0,str(PREP))
from render_v241_matched_scout import read_points,evaluated_points,scene_at,camera_signature,record_projection,fit,new_cam,ray_visible,ground_height,bbox,bounds,center,sample,vtuple
SPECS={
 'camellia-japonica':dict(taxon='Camellia japonica L.',stem='Camellia-Japonica-Winter-Rose',axes=2608,sites=3739,crop=.72,pad=.19,near_stem=.13,nodes=(0,5),ledger='2bd4857a528eb30819c54c6033de387b42cb5a2078d6bd1a089dfd4cca6ca978'),
 'rhododendron-arboreum':dict(taxon='Rhododendron arboreum Sm.',stem='Rhododendron-Arboreum-Crimson-Corymb',axes=3446,sites=4618,crop=1.10,pad=.29,near_stem=.19,nodes=(1,5),ledger='4a80502716d449badd14b978066c05e37d306b5ae98926f2a2098533d5ad69b8')}
def need(x,msg):
 if not x:raise RuntimeError(msg)
def actual_mesh_points(obj,dg):
 e=obj.evaluated_get(dg);mesh=e.to_mesh()
 try:return [e.matrix_world@v.co for v in mesh.vertices]
 finally:e.to_mesh_clear()
def local_source_motion(slug,ix):
 return next(n for s in json.loads(MOTION.read_text())['species'] if s['species']==slug for n in s['rows'] if n['node_id']==ix)
def frame_body(core,spec,f):
 ident=[x.value for x in core.data.attributes['source_axis_id'].data]
 main=read_points(core,f,ident,0);need(len(main)>40,'actual original main living body coordinates absent')
 apex=max(main,key=lambda p:p.z);near=[p for p in main if apex.z-p.z<spec['crop']]
 need(len(near)>20,'live original growing upper body geometry absent')
 return apex,near

def common_leader(scene,core,stored,spec,rev,f):
 """At one exact physical age, the same camera matrix comes from unchanged
 original body positions only: identical in both source revisions. Fixed
 species-size optical pad is a camera envelope, not native rendered geometry.
 """
 apex,near=frame_body(core,spec,f);bb=bounds(near);points=[]
 pad=spec['pad']
 for x in (bb['min_m'][0]-pad,bb['max_m'][0]+pad):
  for y in (bb['min_m'][1]-pad,bb['max_m'][1]+pad):
   for z in (bb['min_m'][2]-pad,bb['max_m'][2]+pad):points.append(V((x,y,z)))
 tp=center(points);lens=53;loc,rot,dist=fit(points,tp,V((.38,-1,.23)).normalized(),lens,.10)
 cam=new_cam(scene,loc,rot,lens,'V2421 exact shared body-based leader optics')
 dg=scene_at(scene,f);body=sample(near,42);actual=body[:];rows=[]
 if rev=='v241':
  for o in scene.objects:
   if not o.name.startswith('Juvenile pioneer foliage '):continue
   i=int(o.name.split()[-1]);source=stored['sites'][i]
   if source['axis']!=0 or not source.get('interim'):continue
   e=o.evaluated_get(dg)
   if e.hide_render or e.scale.x<=.05:continue
   native=bbox(e);q=center(native)
   if apex.z-q.z>spec['crop']:continue
   actual+=native;rows.append(dict(native_old_cohort_site=i,source_station=source['station'],actual_native_scale=float(e.scale.x),actual_world_bounds=bounds(native),legacy_whole_cohort=True))
 else:
  for o in scene.objects:
   if not o.name.startswith('V242 attached actual leader leaf '):continue
   e=o.evaluated_get(dg);support=o.parent
   need(support and support.get('v242_actual_apical_node') is not None and o.get('v242_leaf_source_axis')==0,'actual measured source organ not seated')
   if e.hide_render or e.scale.x<=.05:continue
   native=bbox(e);q=center(native)
   if apex.z-q.z>spec['crop']:continue
   actual+=native;rows.append(dict(native_measured_leaf_node=int(o['v242_leaf_id']),source_station=float(o['v242_leaf_source_station']),actual_native_scale=float(e.scale.x),actual_world_bounds=bounds(native),actual_surface_support_world_m=vtuple(support.evaluated_get(dg).matrix_world.translation),legacy_whole_cohort=False))
 mer=scene.objects['Advancing main apical vegetative bud'];e=mer.evaluated_get(dg);need(not e.hide_render and e.scale.x>.05,'actual advancing meristem not visible')
 actual+=bbox(e);need(rows,'actual nearby pioneer leaf anatomy absent')
 # All actual included body, leaf and bud geometry must project into frame;
 # no local cropping correction can change the shared camera signature.
 p=record_projection(scene,cam,actual);refp=record_projection(scene,cam,points)
 return cam,dict(method='Common same-age physical camera formed only from unchanged real main-body source shape and fixed species-size optical pad. Different-age frames move with developing leader; same-age V241/V2421 should be camera-identical. Actual mesh bounds checked without crop/hiding.',actual_source_frame=f,revision=rev,actual_apex_world_m=vtuple(apex),reference_body_shape_bounds=bounds(near),camera_optical_envelope_bounds=bounds(points),unchanged_body_camera_signature=camera_signature(cam),camera_signature=camera_signature(cam),reference_projection=refp,actual_visible_native_pioneer_nodes=rows,actual_meristem_world_bounds=bounds(bbox(e)),projection=p)

def node_objects(scene,slug,ix,ledger):
 want=next(n for n in ledger['active_nodes'] if n['id']==ix);s=scene.objects['V242 apical real node %03d'%ix];a=scene.objects['V242 attached actual leader leaf %03d'%ix];d=scene.objects['V242 fallen actual leader leaf %03d'%ix]
 m=local_source_motion(slug,ix);drop=int(m['drop_frame']);land=int(m['land_frame'])
 need(s['v242_actual_apical_node']==a['v242_leaf_id']==d['v242_leaf_id']==ix and a.parent==s and d.parent is None and a.data==d.data and a['v242_abscission_frame']==d['v242_abscission_frame']==drop==want['abscission_frame'] and d['v242_landing_frame']==land,'actual native measured leaf/fall/source clock identity differs')
 need(tuple(s['v242_triangle_indices'])==tuple(want['triangle_indices']) and max(abs(x-y) for x,y in zip(s['v242_triangle_weights'],want['barycentric_weights']))<1e-8,'actual measured apical face identity differing')
 return s,a,d,m,want

def matched_handoff(scene,core,spec,s,a,d,m,want,target):
 """One real identifiable native leaf, unchanged camera for exact final
 attached, first detached and initial outward drift frames. No unrelated
 organ substitute. Actual visible geometric targets remain under original
 scene occlusion. If this node is occluded, the exact shot fails."""
 drop=int(m['drop_frame']);fs=(drop-1,drop,drop+2);rad=V(want['actual_radial_direction']);rad.z=0.;need(rad.length>.35,'native support radial basis missing');rad.normalize()
 reference=[];state_rows=[]
 for f in fs:
  dg=scene_at(scene,f);ae=a.evaluated_get(dg);de=d.evaluated_get(dg);e=ae if f==drop-1 else de;other=de if f==drop-1 else ae
  need(not e.hide_render and other.hide_render and abs(float(e.scale.x)-1.)<1e-6,'actual native full-size handoff visibility missing')
  pts=actual_mesh_points(a if f==drop-1 else d,dg);need(len(pts)>100,'actual finite source leaf mesh absent')
  reference+=sample(sorted(pts,key=lambda p:p.x),16)+sample(sorted(pts,key=lambda p:p.y),16)+sample(sorted(pts,key=lambda p:p.z),16)
  origin=s.evaluated_get(dg).matrix_world.translation
  stem=[p for p in evaluated_points(core,dg) if (p-origin).length<spec['near_stem']]
  need(len(stem)>10,'actual original living branch/body near physical source seat missing');reference+=sample(stem,32)
  state_rows.append(dict(frame=f,attached_visible=not ae.hide_render,fallen_visible=not de.hide_render,actual_displayed_native_leaf_scale=float(e.scale.x),actual_native_leaf_world_bounds=bounds(pts),actual_native_support_world_m=vtuple(origin)))
 tp=center(reference);lens=58;options=[]
 for k,angle in enumerate((-.78,-.42,-.17,.0,.17,.42,.78,1.08,-1.08)):
  v=V((math.cos(angle)*rad.x-math.sin(angle)*rad.y,math.sin(angle)*rad.x+math.cos(angle)*rad.y,.27)).normalized()
  loc,rot,dist=fit(reference,tp,v,lens,.10);options.append(dict(index=k,location=loc,rotation=rot,leaf_hits=[],stem_hits=[]))
 for f in fs:
  dg=scene_at(scene,f);o=a if f==drop-1 else d;origin=s.evaluated_get(dg).matrix_world.translation
  pts=actual_mesh_points(o,dg);probes=sample(pts,28)
  stem=sample([p for p in evaluated_points(core,dg) if (p-origin).length<spec['near_stem']],14)
  for q in options:
   q['leaf_hits'].append(sum(ray_visible(scene,dg,q['location'],p,o,.0035) for p in probes))
   q['stem_hits'].append(sum(ray_visible(scene,dg,q['location'],p,core,.010) for p in stem))
 valid=[q for q in options if min(q['leaf_hits'])>=1 and q['stem_hits'][0]>=2]
 need(valid,'same true leaf obscured in requested fixed native handoff views; no geometry hiding/retry')
 best=max(valid,key=lambda q:(min(q['leaf_hits']),sum(q['leaf_hits']),sum(q['stem_hits']),-q['index']))
 scene_at(scene,target);cam=new_cam(scene,best['location'],best['rotation'],lens,'V2421 exact same individual native leaf handoff')
 target_index=fs.index(target);return cam,dict(method='Actual same measured individual leaf mesh, three exact time witnesses with one fixed reference camera; f(drop-1) source attached to actual growing bark, f(drop) native detached initial pose, f(drop+2) actual outward drift; no visibility changes.',actual_leaf_node_id=int(a['v242_leaf_id']),same_camera_source_frames=list(fs),actual_native_state_witnesses=state_rows,all_same_view_actual_leaf_ray_hits=best['leaf_hits'],all_same_view_actual_stem_ray_hits=best['stem_hits'],actual_target_leaf_ray_hits=best['leaf_hits'][target_index],native_reference_view_index=best['index'],projection=record_projection(scene,cam,reference),camera_signature=camera_signature(cam))

def grounded_leaf(scene,soil,spec,s,a,d,m,want,target):
 land=int(m['land_frame']);dg=scene_at(scene,target);x=d.evaluated_get(dg);need(target==land and a.evaluated_get(dg).hide_render and not x.hide_render and abs(float(x.scale.x)-1.)<1e-6,'actual grounded full-size leaf missing')
 true=actual_mesh_points(d,dg);gd=soil.evaluated_get(dg);q=center(true);loc=ground_height(gd,q.x,q.y)
 probe=sample(true,36);refs=list(bbox(x));nearest=sorted(true,key=lambda p:p.z-ground_height(gd,p.x,p.y))[:5];clear=[p.z-ground_height(gd,p.x,p.y) for p in nearest]
 need(-.003<=min(clear)<=.0009,'actual fallen native leaf has no real soil contact')
 rad=max(.07,max(math.hypot(p.x-q.x,p.y-q.y) for p in true)*1.85)
 for k in range(12):
  theta=k*math.tau/12;xx=q.x+rad*math.cos(theta);yy=q.y+rad*math.sin(theta);refs.append(V((xx,yy,ground_height(gd,xx,yy))))
 tp=center(refs);lens=58;rank=[]
 for k,theta in enumerate((0,.62,1.24,1.86,2.48,3.10,3.72,4.34,4.96,5.58)):
  v=V((.58*math.cos(theta),.58*math.sin(theta),.86)).normalized();cl,rt,dist=fit(refs,tp,v,lens,.10)
  hits=sum(ray_visible(scene,dg,cl,p,d,.0035) for p in probe)
  if hits>=2:rank.append((hits,-k,cl,rt))
 need(rank,'actual same fallen leaf blocked in native scene, not artificially exposed')
 hits,k,cl,rt=max(rank,key=lambda row:row[:2]);cam=new_cam(scene,cl,rt,lens,'V2421 true native grounded individual leaf')
 return cam,dict(method='Exact same individual detached actual leaf at its real initial landing event beside authored terrain, roots and litter. Source scene intact, actual native soil ray matches contact.',actual_leaf_node_id=int(a['v242_leaf_id']),actual_landing_frame=land,actual_native_leaf_bounds=bounds(true),actual_native_minimum_ground_clearance_m=min(clear),actual_native_ground_witness_clearances_m=clear,actual_leaf_ray_hits=hits,native_reference_view_index=-k,projection=record_projection(scene,cam,refs),camera_signature=camera_signature(cam))

def main():
 p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--sha256',required=True);p.add_argument('--output',required=True);p.add_argument('--species',choices=sorted(SPECS),required=True);p.add_argument('--revision',choices=('v241','v2421'),required=True);p.add_argument('--shot',choices=('common-upper-leader','matched-leaf-handoff','grounded-leaf'),required=True);p.add_argument('--frames',type=int,required=True);p.add_argument('--node',type=int);p.add_argument('--samples',required=True,type=int,choices=(24,))
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);source=Path(a.input);out=Path(a.output);spec=SPECS[a.species];f=a.frames
 name=spec['stem']+('-v2.4.1-Surface-Laterals.blend' if a.revision=='v241' else '-v2.4.2.1-Apical-Emergence.blend')
 need(source.is_file() and not source.is_symlink() and source.name==name and sha(source)==a.sha256 and not out.exists(),'exact reviewed source and fresh output required')
 if a.shot=='common-upper-leader':
  need(a.node is None and f in (140,180,205),'one specified shared native upper-leader frame')
 else:
  need(a.revision=='v2421' and a.node in spec['nodes'],'exact one selected native apical leaf candidate required')
  motion=local_source_motion(a.species,a.node);drop=motion['drop_frame'];land=motion['land_frame']
  need(f in ((drop-1,drop,drop+2) if a.shot=='matched-leaf-handoff' else (land,)),'one exact selected source motion witness frame required')
 bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False);s=bpy.context.scene
 need(s['taxon']==spec['taxon'] and s.get('v241_surface_seat_model') and s.get('v24_juvenile_persistence_model') and s.get('v23_root_rib_model'),'previous exact connected surface source absent')
 need((s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(360,640,100) and s.render.engine=='CYCLES','exact native portrait source')
 stored=json.loads(bpy.data.texts['Living tree axial graph.json'].as_string());need(len(stored['axes'])==spec['axes'] and len(stored['sites'])==spec['sites'],'exact source axial counts')
 if a.revision=='v2421':
  need(s.get('v242_apical_emergence_source') and str(s['revision']).startswith('V2.4.2.1 candidate'),'exact actual corrected candidate root marker required')
  ledger=json.loads(bpy.data.texts['V242 apical emergence node ledger.json'].as_string());digest=hashlib.sha256(json.dumps(ledger,sort_keys=True,separators=(',',':')).encode()).hexdigest()
  need(digest==spec['ledger']==s['v242_apical_node_ledger_sha256'],'exact actual stored ledger required')
 else:need(not s.get('v242_apical_emergence_source'),'not baseline V241')
 core=s.objects['Connected cambial wood | roots and scaffold'];soil=s.objects['Rooted terrain • shade soil'];original={o.name:bool(o.hide_render) for o in s.objects};scene_at(s,f);before={o.name:bool(o.hide_render) for o in s.objects}
 if a.shot=='common-upper-leader':cam,proof=common_leader(s,core,stored,spec,a.revision,f)
 else:
  sup,at,fall,m,want=node_objects(s,a.species,a.node,ledger)
  if a.shot=='matched-leaf-handoff':cam,proof=matched_handoff(s,core,spec,sup,at,fall,m,want,f)
  else:cam,proof=grounded_leaf(s,soil,spec,sup,at,fall,m,want,f)
 need(s.frame_current==f and all(s.objects[n].hide_render==v for n,v in before.items()) and all(n in s.objects for n in original) and not any(i.source=='FILE' and not i.packed_file for i in bpy.data.images),'source object/visibility/asset identity changed')
 s.cycles.device='CPU';s.cycles.samples=24;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.render.threads_mode='FIXED';s.render.threads=2
 out.mkdir(mode=0o700);png=out/('frame-%04d.png'%f);s.render.filepath=str(png);bpy.ops.render.render(write_still=True)
 need(png.is_file() and png.stat().st_size>1000 and sha(source)==a.sha256,'actual render result missing or original source changed')
 result=dict(scene_sha256=a.sha256,species=spec['taxon'],revision=a.revision,source_frame=f,shot=a.shot,node_id=a.node,camera=cam.name,composition=proof,original_visibility_unchanged=True,no_scene_save=True,samples=24,denoiser='OPENIMAGEDENOISE',width=360,height=640,outputs=[dict(frame=f,file=png.name,size_bytes=png.stat().st_size,sha256=sha(png))],scope='Actual one local native scene optical shot. Independent actual visual review still required; no remote source readback, opaque upload, film, production or app claim.')
 (out/'complete.json').write_text(json.dumps(result,indent=2)+'\n');print('SEALED_NATIVE_FRAMES 1',flush=True)
if __name__=='__main__':main()
