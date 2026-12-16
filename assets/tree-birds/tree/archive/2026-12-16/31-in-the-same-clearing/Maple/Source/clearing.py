"""Add only two optional lenses and a continuous foreground to Finding the Crown."""
import bpy,sys,hashlib,json
from pathlib import Path
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from optics import NS,make_plans,author_cam,locked,ASPECT
import meadow
D=bpy.data;W=bpy.context.window
S=D.scenes['Maple | Between the Lobes'];O=D.scenes['Maple | Where the Wing Fell · origin'];V=D.scenes['Maple | One continuous life']
B='558748645441a06b3c8c50cb5750050656d5b76f3ef290146d06c38f43ca7eec'
P=Path(D.filepath);assert hashlib.sha256(P.read_bytes()).hexdigest()==B
survey,target,report=map(Path,sys.argv[sys.argv.index('--')+1:]);d=json.loads(survey.read_text())
assert d['parent_sha256']==B and d.get('schema')==2 and not target.exists(), 'This final fit requires the isolated attached-canopy survey, not the preflight union'
prior=[(q.name,q.camera.name,q.frame_end,q.render.resolution_x,q.render.resolution_y,q.render.resolution_percentage,[(l.name,l.use)for l in q.view_layers])for q in (O,S)]
strip=[(x.scene.name,x.scene_camera.name,x.frame_final_start,x.frame_final_end)for x in sorted(V.sequence_editor.sequences,key=lambda a:a.frame_start)]
assert [O.frame_end,S.frame_end,V.frame_end]==[168,3120,3287]
assert [a[2:]for a in strip]==[(1,168),(168,3288)]
frames={q.name:q.frame_current for q in (O,S,V)};active=W.scene;layer=W.view_layer.name
p,q,static=make_plans(d)
print('CLEARING LENS PLAN',len(p),len(q),p[168]['ortho'],q[1]['ortho'],static['ortho'],flush=True)
a=author_cam(O,'MO · from wing to the first fork',p)
b=author_cam(S,'MC · the same growing crown',q)
G=meadow.make(S,O)
for s in (S,O,V):s.frame_set(frames[s.name])
W.scene=active;W.view_layer=active.view_layers[layer]
assert len(D.scenes)==3 and[(z.name,z.camera.name,z.frame_end,z.render.resolution_x,z.render.resolution_y,z.render.resolution_percentage,[(l.name,l.use)for l in list(z.view_layers)[:-1]])for z in (O,S)]==prior
rec=dict(parent_sha256=B,parent_github_main='ef44100bcd7681b77e40f706c633e65c95b27236',prior_strips=strip,prior_display=prior,
         source_survey_sha256=hashlib.sha256(survey.read_bytes()).hexdigest(),new_cameras=dict(origin=a.name,main=b.name),
         exact_opt_in_layout=[390,844],mature_camera_locks_at=locked,steady_mature_camera=static,authored_pose_count=[len(p),len(q)],
         new_meadow=G,scope='Only opt-in portrait cameras and foreground. No original tree, organ, material, motion, layer, app, growth or calendar edits.')
D.texts.new(NS+'Native portrait ledger').from_string(json.dumps(rec,ensure_ascii=False,separators=(',',':')))
D.texts.new(NS+'How to look').from_string('''Two optional 390 × 844 cameras frame the exact existing maple through the seed handoff, the first shoots and the native late seasons. The grown crown is not made smaller with a late photographic zoom. The same mature lens and location stay locked through autumn, winter, flowers and returning foliage.
Use MO with Maple portrait · wing to first fork in the origin scene; use MC with Maple portrait · first fork to crown for the established tree. Set the render to 390 × 844. The old landscape and portrait cameras, normal view choices, previous tree work, and the original 3,287-frame live timeline are still there.
The new low irregular meadow is visible only in those two optional portrait layers. Wind and botanical chronology are the inherited authored motion; no new biological simulation or mobile implementation is included.
''')
for f in ('clearing.py','optics.py','meadow.py','first_green_utils.py'):
 D.texts.new(NS+f).from_string((H/f).read_text())
S['one_clearing_parent_sha256']=B
bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
bpy.ops.wm.save_as_mainfile(filepath=str(target.resolve()),compress=True)
report.write_text(json.dumps(rec,indent=2,ensure_ascii=False))
print('CLEARING AUTHOR SAVED',target.stat().st_size,flush=True)
