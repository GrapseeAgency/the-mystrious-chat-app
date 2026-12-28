"""Prepare independent read-only native reopen of distinct qualified compact
Rhodo. Original AP3 source camera is independently reconstructed with
unmodified geometry, source clocks preserved; actual changed actor mesh
world arrays must independently match the qualified source within 1um.
No native execution in this source preparation."""
import argparse,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert not a.output.exists()
parent=D/'verify_ap3_rooted_f115_artist_specimen.py';assert sha(parent)=='fd95274bcc288c19f584e1cf9fe7f8aa9fb9f734e919bb9bae60295c5bfc6dbf'
proof=D/'floral-ap3-rhodo-dec28-composed-artist-source-proof.json';assert sha(proof)=='8c6f4e711be9cf4d70b820113dc568bbada5ef635ee4e3f5f88617f1652b6480'
q=json.loads(proof.read_text());assert q['pass_composed'];s=parent.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new)
replace("sys.path.insert(0,str(a.engine))","sys.path.insert(0,str(a.engine));sys.path.insert(0,str(Path(__file__).resolve().parent))\nfrom floral_ap3_juvenile_root_transition_dec28 import transition,topology\nfrom floral_ap3_root_transition_native_attribute_adapter_dec28 import extend_numeric,extend_axis_id\nfrom floral_ap3_rhodo_dec28_qualified_artist_candidate import compose_grade_and_tips,apply_existing_leaf,QUALIFIED_LEAVES\nfrom floral_ap3_rhodo_native_double_readback_dec28 import exact_expected,verify_actual_obj,PROOF,PROOF_SHA")
replace("from plant_graph import graph,source_mounted_tracks","from plant_graph import graph,source_mounted_tracks,depth_fraction")
replace("from juvenile_artist_camera import FRAME,RESOLUTION,source_rows","from juvenile_artist_camera import FRAME,RESOLUTION,source_rows,visible_core_points,portrait_fit")
replace("slug=ar['species'];rho=slug.startswith('rho');cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug);raw=skin.positions(FRAME);tracks=source_mounted_tracks(skin,axes,sites,slug,[FRAME])",
"""slug=ar['species'];assert slug=='rhododendron-arboreum' and ar['composed_source_proof_sha256']==PROOF_SHA and ar['original_AP3_camera_reconstructed_from_unmodified_source_actors'] and not ar['historical_native_recovery_claim']
rho=True;cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug);base=skin.positions(FRAME);tracks=source_mounted_tracks(skin,axes,sites,slug,[FRAME])
basal=cfg['base_radius']*depth_fraction(axes[0],FRAME)
candidate=transition(skin,base,FRAME,basal);raw=candidate.points
assert sha(PROOF)==PROOF_SHA and topology(candidate)==json.loads(PROOF.read_text())['new_root_topology']
""")
replace("json.dumps(skin.faces,separators=(',',':'))","json.dumps(candidate.faces,separators=(',',':'))")
replace("assert mesh_sha(core.data)==rawsha==ar['actual_raw_wood_sha256'] and faces_sha(core.data)==faces==ar['actual_raw_faces_sha256']","assert mesh_sha(core.data)==rawsha==ar['actual_raw_wood_sha256']==%r and faces_sha(core.data)==faces==ar['actual_raw_faces_sha256']==%r\nids=extend_axis_id([i for i,k,j in skin.descriptors],candidate);arr=array('i',[0]*len(ids));core.data.attributes['source_axis_id'].data.foreach_get('value',arr);assert arr==array('i',ids)"%(q['new_root_raw_sha256'],q['new_root_faces_sha256']))
replace("at=core.data.attributes[name];arr=array('f',[0.]*len(values))","values=extend_numeric(values,candidate);at=core.data.attributes[name];arr=array('f',[0.]*len(values))")
replace("expected=[];donors={};posemax=0.","expected=[];donors={};posemax=0.;baseline_coords={};baseline_actors=[]")
replace("specific=i if i in upper or i in fol else None","specific=i if i in upper or i in fol or i in QUALIFIED_LEAVES else None")
replace("  donors[key]=g","  if i in QUALIFIED_LEAVES:\n   assert k=='upper' and i not in upper and i not in fol;baseline_coords[i]=list(g.v);apply_existing_leaf(g,i,v,FRAME)\n  donors[key]=g")
replace(" record=next(q for q in rr if q['site']==i)"," baseline_actors.append(o)\n record=next(q for q in rr if q['site']==i)")
replace("assert expected==[x['site']for x in rr] and len(expected)==(54 if rho else 55)","""assert expected==[x['site']for x in rr] and len(expected)==54
# Independent native source rebuild and exact independent source-double
# world comparison for actual changed actor geometry.
import organs as native_organs
root2,tip_data=compose_grade_and_tips(skin,base,FRAME,basal,native_organs,M);assert root2.points==raw and root2.faces==candidate.faces
double_expected=exact_expected(a.engine,skin,base,tracks,sites,M,basal)
scene.frame_set(FRAME);bpy.context.view_layer.update();extra=[]
for i,t in tip_data.items():
 o=scene.objects['Dec28 actual living terminal %d'%i]
 assert o['actual_source_tip_axis']==i and o.parent is None and o.location.length<2e-6 and all(abs(x-1)<2e-6 for x in o.scale)
 assert mesh_sha(o.data)==hashlib.sha256(b''.join(struct.pack('<fff',*v)for v in t['points'])).hexdigest() and faces_sha(o.data)==hashlib.sha256(json.dumps(t['faces'],separators=(',',':')).encode()).hexdigest()
 assert [f.material_index for f in o.data.polygons]==t['material_indices']
 extra.append(verify_actual_obj(o,'tip-'+str(i),double_expected))
for i in QUALIFIED_LEAVES:extra.append(verify_actual_obj(scene.objects['Exact visible source upper %04d'%i],'leaf-'+str(i),double_expected))
assert extra==ar['actual_qualified_new_actor_native_source_readback'] and len(extra)==5
""")
replace("cam=scene.camera;fit=json.loads(cam['actual_f115_comparable_portrait_fit']);assert fit==ar['actual_f115_artist_portrait_fit']",
"""# Original source AP3 camera independently reconstructed using old
# unaltered geometry for the three flexed source sites; no candidate
# reframing or historical lost native file assumed.
fitpoints=visible_core_points(base,grade)
baseline_actors.extend((scene.objects['Exact source initial juvenile true leaves'],scene.objects['Exact source advancing apical vegetative bud']))
for o in baseline_actors:
 i=o.get('source_site_id')
 fitpoints.extend(o.matrix_world@Vector(v)for v in baseline_coords[i])if i in baseline_coords else fitpoints.extend(o.matrix_world@v.co for v in o.data.vertices)
cam=scene.camera;fit=json.loads(cam['actual_f115_comparable_portrait_fit']);assert json.loads(json.dumps(portrait_fit(fitpoints)))==fit==ar['actual_f115_artist_portrait_fit']
""")
replace("r={'species':slug,","r={'composed_source_proof_sha256':PROOF_SHA,'actual_qualified_new_actor_native_source_readback':extra,'original_AP3_camera_reconstructed_from_unmodified_source_actors':True,'historical_native_recovery_claim':False,'species':slug,")
compile(s,str(a.output),'exec');a.output.write_text(s);print(sha(a.output),a.output.stat().st_size)
