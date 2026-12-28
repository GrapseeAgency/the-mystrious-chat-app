"""Prepare a distinct compact native author candidate from exact AP3 source.
No Blender execution, no native approval or guard modification. This keeps
all ordinary source engine files immutable. For Cam, camera is the exact
absolute prior AP3 native receipt, not reframed around the correction.
"""
import argparse,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=argparse.ArgumentParser()
p.add_argument('--output',type=Path,required=True)
p.add_argument('--baseline-proof',type=Path,required=True)
p.add_argument('--source-proof',type=Path,required=True)
a=p.parse_args()
assert not a.output.exists()
parent=P/'ap3_rooted_f115_artist_specimen_author.py'
assert sha(parent)=='b1207120c1adf85728009d77064f972ba59aee52c4e41b02e33d6821994da0b6'
b=json.loads(a.baseline_proof.read_text());q=json.loads(a.source_proof.read_text())
assert b['species']==q['species']=='camellia-japonica' and b['source_frame']==115 and q['pass_local']
assert b['source_manifest_sha256']==q['source_manifest_sha256']=='c4e2edf969f467873c8c213e0363ceeef1ad92daafa48b54beb6520a6253396d'
f=next(r for r in q['rows']if r['frame']==115)
assert f['original_raw_sha256']==b['actual_raw_wood_sha256']
assert sha(P/'floral_ap3_juvenile_root_transition_dec28.py')==q['candidate_sha256']
assert q['strength']==1.
s=parent.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new)
replace("p.add_argument('--manifest-sha256',required=True);", "p.add_argument('--root-proof',type=Path,required=True);p.add_argument('--baseline-proof',type=Path,required=True);p.add_argument('--manifest-sha256',required=True);")
replace("args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert not args.output.exists()", "args=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert not args.output.exists() and args.species=='camellia-japonica'")
replace("sys.path.insert(0,str(args.engine))","sys.path.insert(0,str(args.engine));sys.path.insert(0,str(Path(__file__).resolve().parent))\nfrom floral_ap3_juvenile_root_transition_dec28 import transition,topology\nfrom floral_ap3_root_transition_native_attribute_adapter_dec28 import extend_numeric,extend_vector,extend_axis_id")
replace("skin=Skin(cfg,axes,slug);points=skin.positions(FRAME);tracks=source_mounted_tracks(skin,axes,sites,slug,[FRAME])",
"""skin=Skin(cfg,axes,slug);basepoints=skin.positions(FRAME);tracks=source_mounted_tracks(skin,axes,sites,slug,[FRAME])
rootproof=json.loads(args.root_proof.read_text());baseproof=json.loads(args.baseline_proof.read_text())
assert sha(args.root_proof)==%r and sha(args.baseline_proof)==%r
candidate=transition(skin,basepoints,FRAME,cfg['base_radius']*depth_fraction(axes[0],FRAME))
assert topology(candidate)==next(r['topology']for r in rootproof['rows']if r['frame']==FRAME)
points=candidate.points;faces=candidate.faces
"""%(sha(a.source_proof),sha(a.baseline_proof)))
replace("me.from_pydata(points,[],skin.faces)","me.from_pydata(points,[],faces)")
replace("foreach_set('value',values)","foreach_set('value',extend_numeric(values,candidate))")
replace("foreach_set('vector',[x for q in values for x in q])","foreach_set('vector',[x for q in extend_vector(values,candidate) for x in q])")
replace("foreach_set('value',[i for i,k,j in skin.descriptors])","foreach_set('value',extend_axis_id([i for i,k,j in skin.descriptors],candidate))")
replace("fsha=hashlib.sha256(json.dumps(skin.faces,separators=(',',':')).encode()).hexdigest()","fsha=hashlib.sha256(json.dumps(faces,separators=(',',':')).encode()).hexdigest()\nassert rawsha==%r and fsha==%r"%(f['new_raw_sha256'],f['new_faces_sha256']))
replace("fit=portrait_fit(fitpoints);d=bpy.data.cameras.new","fit=baseproof['actual_f115_artist_portrait_fit'];d=bpy.data.cameras.new")
replace("slug+'-AP3-rooted-f115-artist-specimen.blend'","slug+'-AP3-dec28-root-transition-f115-artist-specimen.blend'")
replace("actual rooted f115 AP3 specimen from unchanged AP source; native author only","actual rooted f115 AP3 distinct Dec28 grade transition, same absolute previous optical camera; native author only")
replace("receipt={'species':slug,","receipt={'root_transition_source_proof_sha256':sha(args.root_proof),'baseline_native_author_receipt_sha256':sha(args.baseline_proof),'species':slug,")
# The original import slice does import plant_graph depth_fraction; if this
# ever changes, fail preparation rather than silently use another radius.
assert 'from plant_graph import' in (P/'ap3-integrated-engine-source'/'author.py').read_text()
compile(s,str(a.output),'exec');a.output.write_text(s)
print(sha(a.output),a.output.stat().st_size)
