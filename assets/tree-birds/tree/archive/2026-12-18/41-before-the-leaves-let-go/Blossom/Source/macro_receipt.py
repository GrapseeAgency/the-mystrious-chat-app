"""Exact target donor from editables, verified optics and original transforms. Stills stay outside Git."""
from pathlib import Path
import json,hashlib,sys
from PIL import Image,ImageDraw
w,a=map(Path,sys.argv[1:])
old,winner=(w/x for x in ('old-macro','final-macro'))
trial=w/'trial-macro';R=json.loads((trial/'Macro.json').read_text())
registered_trial={x['frame']:x for x in R['frames']}
S=json.loads((w/'real-donor.json').read_text())
B=json.loads((old/'Macro.json').read_text());F=json.loads((winner/'Macro.json').read_text())
assert B['mode']=='current' and F['mode']=='final'
assert B['native_original_donor']==F['native_original_donor']==S['original_source_id']==11421
assert B['input_body_sha256']==S['exact_previous_candidate_sha256']
build=json.loads((a/'Studio-Build.json').read_text())
assert F['input_body_sha256']==build['sha256']
A={r['frame']:r for r in B['frames']};Z={r['frame']:r for r in F['frames']}
assert A.keys()==Z.keys()
frames={}
sheet=Image.new('RGB',(720,1100),(24,31,21));d=ImageDraw.Draw(sheet)
start=(1504.75,1505.0,1505.25,1505.5,1505.75,1506.)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for n,(x,y) in enumerate(zip(A.values(),Z.values(),strict=True)):
 f=x['frame'];assert f==y['frame']
 assert y['original_pose_matrix_exact'] and x['original_pose_matrix_exact'] and x['true_original_raw_release_clock']==y['true_original_raw_release_clock']
 assert x['native_untouched_glide']==y['native_untouched_glide']
 if y['native_untouched_glide']>1e-8:
  assert y['actual_bound_delay_strength']==0. and y['actual_color_phase_with_delay']==y['native_original_material_phase']
 if 'png' in x:
  assert 'png' in y and x['exact_matched_camera']==y['exact_matched_camera']
  r=registered_trial[f];assert r['exact_matched_camera']==y['exact_matched_camera']
  z=trial/r['png'];q=winner/y['png']
  assert sha(z)==r['sha256'] and sha(q)==y['sha256']
  assert Image.open(z).convert('RGB').tobytes()==Image.open(q).convert('RGB').tobytes()
  i=start.index(f)
  for j,(g,q,lab) in enumerate(((old,x,'Earlier private trial'),(winner,y,'Before the Leaves Let Go'))):
   p=g/q['png'];assert sha(p)==q['sha256']
   im=Image.open(p).convert('RGB');im.thumbnail((340,158))
   left=8+360*j+(340-im.width)//2
   d.text((8+360*j,i*183+5),f'F{f:g} / {lab}',fill='#e7e5c8')
   sheet.paste(im,(left,i*183+22))
 frames[f]=dict(actual_unchanged_raw_release_clock=x['true_original_raw_release_clock'],
   actual_original_normalized_flight=x['native_untouched_glide'],coincident_actual_native_pose=True,
   same_pose_old_and_final_color_phase=[x['actual_color_phase_with_delay'],y['actual_color_phase_with_delay']],
   old_and_new_native_surface_frames=[x['sha256'],y['sha256']]if 'png' in x else None)
m=[r['same_pose_old_and_final_color_phase']for r in frames.values()]
q=[[0.,0.]]
for i in range(1,len(m)):
 if list(frames)[i]-list(frames)[i-1]<=.250001:q.append([m[i][j]-m[i-1][j]for j in (0,1)])
old_step=max(abs(r[0])for r in q);now_step=max(abs(r[1])for r in q)
assert old_step>.40 and now_step<.05 and min(r[1]for r in q)>-1e-6
assert sum('png'in n for n in A.values())==sum('png'in n for n in Z.values())==6
sheet.save(w/'Original-Blade-11421-native-release-witness.jpg',quality=93)
(a/'Native-Release-Witness.json').write_text(json.dumps(dict(
 registered_original_donor=11421,original_donor_bank=S['bank'],native_original_prototype=S['original_prototype'],original_body_style=S['original_style'],
 actual_unchanged_donor_original_world_matrices=[x['original_donor_world_matrix']for x in S['frames']],
 old_registered_private_trial_sha256=B['input_body_sha256'],new_master_sha256=F['input_body_sha256'],
 all_six_review_lenses_exactly_matched=True,saved_witness_six_rgb_arrays_equal_to_approved_native_trial=True,original_candidate_peak_quarter_frame_step=old_step,final_peak_quarter_frame_step=now_step,
 render_scope='Centered original native source instance, matched diagnostic camera per subframe, extraneous leaf banks temporarily hidden during the proof only. Evidence is not itself a different tree or animation driver.',
 registered_subframes=frames),indent=2,ensure_ascii=False)+'\n')
print('REGISTERED EXACT LEAF',11421,old_step,now_step,flush=True)
