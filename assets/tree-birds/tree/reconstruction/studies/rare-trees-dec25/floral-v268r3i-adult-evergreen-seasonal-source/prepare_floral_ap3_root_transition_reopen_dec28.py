"""Distinct independent native reopen source preparation. No native launch.
Preserves original actor/material/packed grade/camera readback predicates and
independently rebuilds the actual compact root transition from exact AP3."""
import argparse,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;p=argparse.ArgumentParser()
for k in ('output','source-proof','baseline-proof'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();assert not a.output.exists()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
parent=P/'verify_ap3_rooted_f115_artist_specimen.py';assert sha(parent)=='fd95274bcc288c19f584e1cf9fe7f8aa9fb9f734e919bb9bae60295c5bfc6dbf'
q=json.loads(a.source_proof.read_text());b=json.loads(a.baseline_proof.read_text());assert q['pass_local'] and q['species']==b['species']=='camellia-japonica'
f=next(r for r in q['rows']if r['frame']==115);assert f['original_raw_sha256']==b['actual_raw_wood_sha256']
s=parent.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new)
replace("for k in ('engine','manifest','input','receipt','artist-contract')","for k in ('engine','manifest','input','receipt','artist-contract','root-proof','baseline-proof')")
replace("sys.path.insert(0,str(a.engine))","sys.path.insert(0,str(a.engine));sys.path.insert(0,str(Path(__file__).resolve().parent))\nfrom floral_ap3_juvenile_root_transition_dec28 import transition,topology\nfrom floral_ap3_root_transition_native_attribute_adapter_dec28 import extend_numeric,extend_axis_id")
replace("from plant_graph import graph,source_mounted_tracks","from plant_graph import graph,source_mounted_tracks,depth_fraction")
replace("raw=skin.positions(FRAME);tracks=source_mounted_tracks(skin,axes,sites,slug,[FRAME])","base=skin.positions(FRAME);tracks=source_mounted_tracks(skin,axes,sites,slug,[FRAME])\nassert slug=='camellia-japonica' and sha(a.root_proof)==%r and sha(a.baseline_proof)==%r\nrootproof=json.loads(a.root_proof.read_text());baseproof=json.loads(a.baseline_proof.read_text())\nassert ar['root_transition_source_proof_sha256']==sha(a.root_proof) and ar['baseline_native_author_receipt_sha256']==sha(a.baseline_proof)\ncandidate=transition(skin,base,FRAME,cfg['base_radius']*depth_fraction(axes[0],FRAME));assert topology(candidate)==next(r['topology']for r in rootproof['rows']if r['frame']==FRAME)\nraw=candidate.points"%(sha(a.source_proof),sha(a.baseline_proof)))
replace("json.dumps(skin.faces,separators=(',',':'))","json.dumps(candidate.faces,separators=(',',':'))")
replace("assert mesh_sha(core.data)==rawsha==ar['actual_raw_wood_sha256'] and faces_sha(core.data)==faces==ar['actual_raw_faces_sha256']","assert mesh_sha(core.data)==rawsha==ar['actual_raw_wood_sha256']==%r and faces_sha(core.data)==faces==ar['actual_raw_faces_sha256']==%r\nids=extend_axis_id([i for i,k,j in skin.descriptors],candidate);arr=array('i',[0]*len(ids));core.data.attributes['source_axis_id'].data.foreach_get('value',arr);assert arr==array('i',ids)"%(f['new_raw_sha256'],f['new_faces_sha256']))
replace("at=core.data.attributes[name];arr=array('f',[0.]*len(values))","values=extend_numeric(values,candidate);at=core.data.attributes[name];arr=array('f',[0.]*len(values))")
replace("assert fit==ar['actual_f115_artist_portrait_fit']","assert fit==ar['actual_f115_artist_portrait_fit']==baseproof['actual_f115_artist_portrait_fit']")
compile(s,str(a.output),'exec');a.output.write_text(s);print(sha(a.output),a.output.stat().st_size)
