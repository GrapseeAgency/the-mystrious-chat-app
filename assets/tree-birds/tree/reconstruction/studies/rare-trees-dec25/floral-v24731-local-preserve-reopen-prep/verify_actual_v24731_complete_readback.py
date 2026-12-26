"""Future stock native independent readback entry for V24731.
Run the exact existing complete verifier first, unchanged. Then add a small
read-only actual support-key receipt to the one existing native success
marker. No new dependency-graph frame sweep, rendering, source save or
new geometry. Must be launched by root's exact separate native guard only.
"""
import contextlib,hashlib,io,json,math,runpy,struct,sys
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
VERIFY=ROOT/'floral-v24731-coupled-collar-age-source/verify_native_v24731_candidate.py'
VERIFY_SHA='65dad98c61943d0b906f60e5c37a08f3bf13e95439e0de97fd1aaea3a09fdfc9'
APICAL=ROOT/'floral-v24731-coupled-collar-age-source/verify_apical_native_v24731.py'
APICAL_SHA='77a8a5f35d0b00bb645e8adddb4f55b280d63040cf84fe8d5ee4342b7dfe1b91'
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
receipt['actual_native_corrected_limit_support_track_receipt']=dict(scope='Actual stock native location channels/frame keys verified after the full V246 physical native readback; native evaluated radial insertion/ground witnesses are separately retained.',actual_support_count=node_count,actual_location_rows_per_axis_total=total,actual_all_axis_keyframe_point_total=3*total,actual_location_track_value_sha256=h.hexdigest(),actual_all_visible_integer_source_frames_verified=True,actual_old_body_sample_key_times_preserved=True,nodes=rows)
# New separately named actual fixed branch source support native keys, in
# addition to every previous main node key. Full source geometry verified
# independently above. Add real float32 location hash and exact active clock.
mbranch=(17,2935,'35707e380d98cf34148c00ba8317d1c8c623872d64c5930369c0e90f14216174') if species.startswith('cam')else (64,10878,'6c8468f6c563353a4bc44239b6c8c7d8902125e92a49a13df07f48e4eadcbe6c')
bc,bk,bd=mbranch
bdoc=json.loads(bpy.data.texts['V245 true branch flush node ledger.json'].as_string());bsource={x['id']:x for x in bdoc['nodes']}
bsupport={int(o['v245_actual_branch_node']):o for o in scene.objects if o.name.startswith('V245 actual branch node ')}
bactual=receipt['v245_actual_native_branch_leaf_proof']
need(hashlib.sha256(json.dumps(bdoc,sort_keys=True,separators=(',',':')).encode()).hexdigest()==bd==bactual['exact_actual_branch_source_ledger_sha256']==scene['v245_branch_node_ledger_sha256']and set(bsource)==set(bsupport)and len(bsource)==bc,'actual new independently verified fixed branch source ledger differs')
br=[];bh=hashlib.sha256();bt=0
for i,n in sorted(bsource.items()):
 o=bsupport[i];expected=sorted(body_frames|set(range(n['emergence_frame'],n['abscission_frame']+1)))
 channels=sorted((f for f in o.animation_data.action.fcurves if f.data_path=='location'),key=lambda f:f.array_index)
 need([f.array_index for f in channels]==[0,1,2]and o['v245_source_tissue_track_samples']==len(expected),'actual new three native branch support channels differ')
 for j,f in enumerate(channels):
  q=[(float(k.co.x),float(k.co.y),k.interpolation)for k in f.keyframe_points]
  need([v[0]for v in q]==expected and all(math.isfinite(y)and mode=='LINEAR'for x,y,mode in q),'actual branch full native integer source key time/value mismatch')
  for x,y,mode in q:bh.update(struct.pack('<iiif',i,j,int(x),y))
 bt+=len(expected);br.append(dict(node_id=i,actual_source_axis=n['source_axis'],actual_rows_per_channel=len(expected),actual_all_visible_integer_and_body_keys_verified=True))
need(bt==bk==bactual['actual_branch_support_location_rows_per_channel_total'],'actual new branch independent actual support location key count differs')
receipt['actual_native_v245_branch_support_full_track_receipt']=dict(actual_support_count=bc,actual_location_rows_per_axis_total=bt,actual_all_axis_keyframe_point_total=bt*3,actual_location_track_value_sha256=bh.hexdigest(),actual_all_visible_integer_source_frames_verified=True,actual_old_body_sample_key_times_preserved=True,nodes=br)
# Actual new growing-bud local source FCurve value seal, beyond actual
# every visible integer and actual evaluated world contact gates inside
# the full native verifier; no extra dependency-graph frame sweep.
growing=receipt['v246_actual_native_growing_floral_bud_proof']
rho=species.startswith('rho');nb=142 if rho else 199;expected=growing['actual_dynamic_source_sites']
need(len(expected)==len(set(expected))==nb,'actual dynamic bud source ID set differs')
bg=hashlib.sha256();nrows=0;brs=[]
for i in sorted(expected):
 o=scene.objects['Resting bud %04d'%i]
 channels=sorted((f for f in o.animation_data.action.fcurves if f.data_path=='location'),key=lambda f:f.array_index)
 need(o['v246_actual_growing_shoot_bud_seat']and [f.array_index for f in channels]==[0,1,2],'actual real growing bud location channels missing')
 n=len(channels[0].keyframe_points)
 need(n>=4 and all(len(f.keyframe_points)==n for f in channels),'actual dynamic donor location key row count differs')
 for j,f in enumerate(channels):
  for k in f.keyframe_points:
   x,y=float(k.co.x),float(k.co.y)
   need(x==int(x)and 1<=x<=720 and math.isfinite(y)and k.interpolation=='LINEAR','actual growing bud position key time/value differs')
   bg.update(struct.pack('<iiif',i,j,int(x),y))
 nrows+=n;brs.append(dict(source_site=i,actual_location_rows_per_channel=n))
need(nrows==growing['actual_dynamic_position_key_rows_per_axis_total'],'actual growing donor complete position key count mismatch')
receipt['actual_v246_growing_bud_complete_track_receipt']=dict(actual_support_actor_count=nb,actual_full_location_rows_per_axis_total=nrows,actual_all_location_keyframe_point_total=3*nrows,actual_location_track_value_sha256=bg.hexdigest(),actual_dynamic_support_site_rows=brs)
# New native full body and genuine body-key parent movement verified by
# the independently opened exact source, no duplicate body generation.
new=receipt['v24731_actual_native_independent_body_and_owner_motion']
need(new['actual_independent_native_all_body_float32_keys_verified']['actual_native_all_shape_coord_bytes_equal_exact_source']and new['actual_independent_native_all_body_float32_keys_verified']['actual_native_full_body_shape_frame_count']==56 and new['actual_exact_mature_zero_translation_verified']and new['exact_original_local_curve_points_and_shoot_seats']and new['actual_native_unique_owner_track_count']==(64 if rho else 60)and new['actual_native_original_curve_actor_count']==(145 if rho else 65)and new['actual_native_original_shoot_seat_actor_count']==(83 if rho else 79),'actual complete independently native new living body/source owner readback absent')
receipt['exact_original_full_stock_verifier_sha256']=VERIFY_SHA
src=ns['source'];need(sha(src)==receipt['sha256'],'actual complete neutral source changed')
print(prefix+json.dumps(receipt,separators=(',',':')),flush=True)
