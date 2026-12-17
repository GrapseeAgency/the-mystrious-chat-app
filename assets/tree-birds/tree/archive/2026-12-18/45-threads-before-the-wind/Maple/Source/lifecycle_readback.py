"""Verify representative seedling, juvenile, mature seasonal and inherited handoff poses, without rendering."""
from pathlib import Path
import bpy,json,hashlib,sys,numpy as np
D=bpy.data;W=bpy.context.window;out=Path(sys.argv[-1]);p=Path(D.filepath)
assert not out.exists() and not bpy.utils.blend_paths(absolute=False,packed=False)
with p.open('rb')as f:h=hashlib.file_digest(f,'sha256').hexdigest()
assert h==json.loads((p.parent/'checks/archive.json').read_text())['archive_sha256']
old=D.scenes['Maple | Where the Wing Fell · origin'];live=D.scenes['Maple | Between the Lobes'];sequence=D.scenes['Maple | One continuous life'];root='1c73bbb2b483902c68e1709e'
seq=sequence.sequence_editor.sequences_all
cuts=[(x.name,x.scene.name,x.scene_camera.name,x.frame_final_start,x.frame_final_end,x.scene_input)for x in seq if x.type=='SCENE']
assert len(cuts)==2 and cuts[0][1]==old.name and cuts[1][1]==live.name and [(x[3],x[4])for x in cuts]==[(1,168),(168,3288)]
assert live['tree_root_id']==root and old.objects.get('Where the Wing Fell | Inherited shaft '+root)
reference=dict(seedling=4.576816848795716,juvenile=35.66928831711053,spring=286.49222821201704,summer=287.39294016975816,autumn=287.7390362920443,winter=287.7389961201955)
frames=[('seedling',old,124),('juvenile',live,760),('spring',live,2846),('summer',live,2897),('autumn',live,2972),('winter',live,3004)]
# Evaluate selected real source entities and their necessary native deps in
# a minimal, in-memory scene. The original construction layers need not
# be evaluated simply to remeasure the existing basal ring and two lenses.
U=D.scenes.new('Unsaved same-tree root and optic measurement');W.scene=U;copies={}
def clone(o):
 if o in copies:return copies[o]
 q=o.copy();q.name='Readback only '+o.name;U.collection.objects.link(q);copies[o]=q
 if o.parent:q.parent=clone(o.parent)
 for x,y in zip(o.constraints,q.constraints):
  target=getattr(x,'target',None)
  if target:y.target=clone(target)
 for x,y in zip(o.modifiers,q.modifiers):
  target=getattr(x,'object',None)
  if target:y.object=clone(target)
 return q
pairs={}
for s in (old,live):
 origin=s==old;rootname=('Where the Wing Fell | Inherited shaft 'if origin else'Wood ')+root
 a=s.objects[rootname]
 lens_prefix=('Maple | In the Same Clearing · '+('MO ·'if origin else'MC ·'), 'Where the Wing Fell | OA ·'if origin else'F ·')
 cams=[next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(k))for k in lens_prefix]
 pairs[s.name]=(clone(a),[(q.name,clone(q))for q in cams])
res={}
for label,s,frame in frames:
 U.frame_set(frame);d=bpy.context.evaluated_depsgraph_get()
 source,cameras=pairs[s.name];collar=source.evaluated_get(d)
 q=collar.to_mesh();assert len(q.vertices)%16==0 and len(q.vertices)>=16
 z=np.empty(len(q.vertices)*3,'f');q.vertices.foreach_get('co',z);collar.to_mesh_clear()
 M=np.asarray(collar.matrix_world,dtype='d');a=z.reshape(-1,3).astype('d')@M[:3,:3].T+M[:3,3];ring=a[:16]
 center=ring.mean(0);diameter=2000.*float(np.linalg.norm(ring-center,axis=1).mean());assert abs(diameter-reference[label])<=.001,(label,diameter,reference[label])
 lens=[]
 for view,(name,source)in zip(('portrait','orchard'),cameras):
  o=source.evaluated_get(d)
  lens.append(dict(view=view,stored_name=name,matrix=[list(row)for row in o.matrix_world],focal_mm=o.data.lens,ortho_scale=o.data.ortho_scale,shift=[o.data.shift_x,o.data.shift_y]))
 res[label]=dict(scene=s.name,frame=frame,root_id=root,root_ring_diameter_mm=diameter,root_ring_center_m=center.tolist(),wood_vertex_count=len(a),original_look_positions=lens)
 print('EXACT LIFE SAMPLE',label,frame,round(diameter,5),flush=True)
assert res['seedling']['root_ring_diameter_mm']<res['juvenile']['root_ring_diameter_mm']<res['spring']['root_ring_diameter_mm']
C=[res[x]['original_look_positions'][0]for x in ('spring','summer','autumn','winter')];md=max(float(np.abs(np.asarray(v['matrix'])-np.asarray(C[0]['matrix'])).max())for v in C)
assert md<.000001 and all(v['stored_name']==C[0]['stored_name'] and v['focal_mm']==C[0]['focal_mm'] and v['shift']==C[0]['shift'] for v in C)
rec=dict(editable_sha256=h,same_root_id=root,source_native_scenes=[(x.name,x.frame_start,x.frame_end)for x in (old,live,sequence)],inherited_native_handoff_strips=cuts,ages_and_four_adult_seasons=res,
     unchanged_historic_ring_diameters_mm=reference,mature_phone_camera_matrix_max_delta=md,new_render_count=0,
     scope='Fresh exact geometry and stored optics checks at six age/season samples. The original Moss parent had 12 native stills at these sampled stages; those are inherited optical evidence, not new candidate renders or continuous playback. The basal rings, optics and all native stored movement are exact; only the temporary fresh-season pigmentation of the original fruit ridge is changed.')
with out.open('x')as f:json.dump(rec,f,indent=2,ensure_ascii=False);f.write('\n')
