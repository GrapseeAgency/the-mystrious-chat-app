"""Prepare distinct Rhodo f115 compact native composition from pinned AP3.
Recreate original AP3 baseline camera with original native source actor
geometry, do not reframe candidate. New native world geometry must match
the independently qualified source-double actors within conservative 1um.
Source preparation only; no native invocation or old historical recovery.
"""
import argparse,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert not a.output.exists()
parent=D/'ap3_rooted_f115_artist_specimen_author.py';assert sha(parent)=='b1207120c1adf85728009d77064f972ba59aee52c4e41b02e33d6821994da0b6'
proof=D/'floral-ap3-rhodo-dec28-composed-artist-source-proof.json';assert sha(proof)=='8c6f4e711be9cf4d70b820113dc568bbada5ef635ee4e3f5f88617f1652b6480'
q=json.loads(proof.read_text());assert q['pass_composed']
s=parent.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new)
replace("args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert not args.output.exists()","args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert not args.output.exists() and args.species=='rhododendron-arboreum'")
replace("sys.path.insert(0,str(args.engine))","sys.path.insert(0,str(args.engine));sys.path.insert(0,str(Path(__file__).resolve().parent))\nfrom floral_ap3_juvenile_root_transition_dec28 import transition,topology\nfrom floral_ap3_root_transition_native_attribute_adapter_dec28 import extend_numeric,extend_vector,extend_axis_id\nfrom floral_ap3_rhodo_dec28_qualified_artist_candidate import compose_grade_and_tips,apply_existing_leaf,QUALIFIED_LEAVES\nfrom floral_ap3_rhodo_native_double_readback_dec28 import exact_expected,verify_actual_obj,PROOF,PROOF_SHA")
replace("skin=Skin(cfg,axes,slug);points=skin.positions(FRAME);tracks=source_mounted_tracks(skin,axes,sites,slug,[FRAME])",
"""skin=Skin(cfg,axes,slug);basepoints=skin.positions(FRAME);tracks=source_mounted_tracks(skin,axes,sites,slug,[FRAME])
basal=cfg['base_radius']*depth_fraction(axes[0],FRAME)
candidate=transition(skin,basepoints,FRAME,basal);points=candidate.points;faces=candidate.faces
assert sha(PROOF)==PROOF_SHA and topology(candidate)==json.loads(PROOF.read_text())['new_root_topology']
""")
replace("me.from_pydata(points,[],skin.faces)","me.from_pydata(points,[],faces)")
replace("foreach_set('value',values)","foreach_set('value',extend_numeric(values,candidate))")
replace("foreach_set('vector',[x for q in values for x in q])","foreach_set('vector',[x for q in extend_vector(values,candidate) for x in q])")
replace("foreach_set('value',[i for i,k,j in skin.descriptors])","foreach_set('value',extend_axis_id([i for i,k,j in skin.descriptors],candidate))")
replace("fsha=hashlib.sha256(json.dumps(skin.faces,separators=(',',':')).encode()).hexdigest()","fsha=hashlib.sha256(json.dumps(faces,separators=(',',':')).encode()).hexdigest()\nassert rawsha==%r and fsha==%r"%(q['new_root_raw_sha256'],q['new_root_faces_sha256']))
replace("donors={};active=[];plant_objects=[];group,socket=make_native_tissue_senescence(bpy)","donors={};active=[];plant_objects=[];baseline_coords={};native_tips={};group,socket=make_native_tissue_senescence(bpy)")
replace("specific=i if i in upper_map or i in fol_map else None","specific=i if i in upper_map or i in fol_map or i in QUALIFIED_LEAVES else None")
replace("  roll=s['real_leaf_azimuth']if k=='upper'else", "  if i in QUALIFIED_LEAVES:\n   assert k=='upper' and i not in upper_map and i not in fol_map;baseline_coords[i]=list(g.v);apply_existing_leaf(g,i,v,FRAME)\n  roll=s['real_leaf_azimuth']if k=='upper'else")
replace("plant_objects.extend((seed,meristem))","""plant_objects.extend((seed,meristem))
# Actual new physically qualified V2 tips; isolated RNG and source-specific
# mesh, no original actor/owner or main meristem mutation.
import organs as native_organs
root_candidate,tip_data=compose_grade_and_tips(skin,basepoints,FRAME,basal,native_organs,M)
assert root_candidate.points==candidate.points and root_candidate.faces==candidate.faces
for axis,t in tip_data.items():
 tm=bpy.data.meshes.new('Dec28 living supported terminal V2 %d'%axis);tm.from_pydata(t['points'],[],t['faces']);tm.update()
 for mat in materials:tm.materials.append(mat)
 tm.polygons.foreach_set('material_index',t['material_indices']);tm.polygons.foreach_set('use_smooth',[True]*len(t['faces']));tm.update()
 to=obj('Dec28 actual living terminal %d'%axis,tm,leafc);to['actual_source_tip_axis']=axis;native_tips[axis]=to
expected=exact_expected(args.engine,skin,basepoints,tracks,sites,M,basal)
""")
replace("fitpoints=visible_core_points(points,mesh_grade)\nfor o in plant_objects:fitpoints.extend(o.matrix_world@v.co for v in o.data.vertices)",
"""# Reconstruct the original AP3 source camera, including exact unaltered
# old donor coordinates for the three changed sites. New tips excluded
# from baseline fit, never zoom the corrected candidate.
fitpoints=visible_core_points(basepoints,mesh_grade)
for o in plant_objects:
 i=o.get('source_site_id')
 fitpoints.extend(o.matrix_world@V(v)for v in baseline_coords[i])if i in baseline_coords else fitpoints.extend(o.matrix_world@v.co for v in o.data.vertices)
extra_receipts=[]
for i,o in native_tips.items():extra_receipts.append(verify_actual_obj(o,'tip-'+str(i),expected))
for i in QUALIFIED_LEAVES:extra_receipts.append(verify_actual_obj(scene.objects['Exact visible source upper %04d'%i],'leaf-'+str(i),expected))
assert len(extra_receipts)==5
""")
replace("slug+'-AP3-rooted-f115-artist-specimen.blend'","slug+'-AP3-dec28-composed-f115-artist-specimen.blend'")
replace("actual rooted f115 AP3 specimen from unchanged AP source; native author only","actual rooted f115 AP3 Dec28 distinct composition of qualified grade, V2 living tips and original low-sky leaf flex; freshly reconstructed original AP3 camera; native author only")
replace("receipt={'species':slug,","receipt={'composed_source_proof_sha256':PROOF_SHA,'actual_qualified_new_actor_native_source_readback':extra_receipts,'original_AP3_camera_reconstructed_from_unmodified_source_actors':True,'historical_native_recovery_claim':False,'species':slug,")
compile(s,str(a.output),'exec');a.output.write_text(s);print(sha(a.output),a.output.stat().st_size)
