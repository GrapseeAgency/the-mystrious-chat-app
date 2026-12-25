"""Future stock native independent readback entry for V244.1.
Run the exact existing complete verifier first, unchanged. Then add a small
read-only actual support-key receipt to the one existing native success
marker. No new dependency-graph frame sweep, rendering, source save or
new geometry. Must be launched by root's exact separate native guard only.
"""
import contextlib,hashlib,io,json,math,runpy,struct,sys
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
VERIFY=ROOT/'floral-v2441-runtime-metadata-candidate/verify_native_v2441_candidate.py'
VERIFY_SHA='ec3fb757f9d6cca1d887400cd612bf0f9ad7528fadcffd4fa60f40f6408d3a3e'
APICAL=ROOT/'floral-v244-integrated-physical-candidate/verify_apical_native_v244.py'
APICAL_SHA='f36abcdb27d7bd74070eb8966da7b93020329b5592ced3cbd0d57a99aab052aa'
MODEL={'camellia-japonica':(44,7255,'1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644'),'rhododendron-arboreum':(100,16730,'c720abcfb011ac25169bcfa422b9ebbc33a29e6a1c8db27724ed6a1c7766abda')}
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
need(sha(VERIFY)==VERIFY_SHA and sha(APICAL)==APICAL_SHA,'exact prior complete independent stock native verifier source changed')
raw=io.StringIO()
try:
 with contextlib.redirect_stdout(raw):ns=runpy.run_path(str(VERIFY),run_name='__main__')
except BaseException:
 # Preserve the exact first failing check, not a false success marker.
 # There is no native result unless the unchanged full verifier exits.
 print(raw.getvalue(),end='',flush=True);raise
lines=raw.getvalue().splitlines();prefix='NATIVE_REOPEN_VERIFIED '
markers=[x[len(prefix):]for x in lines if x.startswith(prefix)]
need(len(markers)==1,'actual original full native verification marker missing')
receipt=json.loads(markers[0])
for x in lines:
 if not x.startswith(prefix):print(x,flush=True)
scene=ns['s'];core=ns['core'];species=ns['slug'];bpy=ns['bpy']
need(bpy.app.version[:2]==(4,3)and receipt.get('v244_actual_limit_surface_support_verification')is True and species in MODEL,'actual prior stock native physical verification not complete')
node_count,key_count,ledger=MODEL[species];ap=receipt['v2421_native_apical_emergence']
need(ap['exact_apical_ledger_sha256']==ledger and scene['v242_apical_node_ledger_sha256']==ledger and scene.get('v244_actual_limit_surface_seats')is True,'actual physical native accepted ledger differs')
doc=json.loads(bpy.data.texts['V242 apical emergence node ledger.json'].as_string())
need(doc['species']==species and hashlib.sha256(json.dumps(doc,sort_keys=True,separators=(',',':')).encode()).hexdigest()==ledger,'actual accepted complete exact node source ledger differs')
nodes={x['id']:x for x in doc['active_nodes']};support={int(o['v242_actual_apical_node']):o for o in scene.objects if o.get('v242_actual_apical_node')is not None}
need(len(nodes)==len(support)==node_count and set(nodes)==set(support) and scene['v244_physical_support_sample_count']==key_count,'actual exact new support node/set/cardinality differs')
body_frames=set(int(f)for f in core['shape_source_frames']);rows=[];total=0;h=hashlib.sha256()
for i,n in sorted(nodes.items()):
 o=support[i];start=n['emergence_frame'];drop=n['abscission_frame'];expected=sorted(body_frames|set(range(start,drop+1)))
 need(o.get('v244_actual_limit_surface_seat')is True and o['v244_source_tissue_track_samples']==len(expected) and .0002999999<=o['v244_source_limit_body_inset_min_m']<=o['v244_source_limit_body_inset_max_m']<=.0007500001,'actual native corrected support metadata/source count differs')
 action=o.animation_data.action;channels=sorted((f for f in action.fcurves if f.data_path=='location'),key=lambda f:f.array_index)
 need([f.array_index for f in channels]==[0,1,2],'actual native three physical position channels required')
 actual=[[(float(k.co.x),float(k.co.y),k.interpolation)for k in f.keyframe_points] for f in channels]
 for axis,seq in enumerate(actual):
  need(len(seq)==len(expected)and [f for f,x,mode in seq]==expected and all(math.isfinite(x)and mode=='LINEAR'for f,x,mode in seq),'actual native support frame positions/interpolation differs')
  for f,x,mode in seq:h.update(struct.pack('<iiif',i,axis,int(f),x))
 total+=len(expected)
 rows.append(dict(node_id=i,actual_native_three_linear_location_channels=True,actual_rows_per_channel=len(expected),actual_first_visible_integer_frame=start,actual_handoff_integer_frame=drop,actual_all_visible_integer_frames_and_old_body_sample_keys=True))
need(total==key_count,'actual corrected native support source key count differs')
receipt['actual_native_corrected_limit_support_track_receipt']=dict(scope='Actual stock native location channels/frame keys verified after unchanged full physical V244.1 native readback; native evaluated radial insertion/ground witnesses are separately retained.',actual_support_count=node_count,actual_location_rows_per_axis_total=total,actual_all_axis_keyframe_point_total=3*total,actual_location_track_value_sha256=h.hexdigest(),actual_all_visible_integer_source_frames_verified=True,actual_old_body_sample_key_times_preserved=True,nodes=rows)
receipt['exact_original_full_stock_verifier_sha256']=VERIFY_SHA
src=ns['source'];need(sha(src)==receipt['sha256'],'actual complete neutral source changed')
print(prefix+json.dumps(receipt,separators=(',',':')),flush=True)
