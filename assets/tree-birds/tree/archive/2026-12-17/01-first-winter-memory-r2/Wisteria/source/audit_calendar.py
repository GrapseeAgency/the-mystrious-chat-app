"""Inspect physical source linkage and enumerate every frame's source span."""
import bpy,hashlib,json
from pathlib import Path
D=bpy.data
source=next(s for s in D.scenes if s.name.startswith('Nokori R2 •'))
review=next(s for s in D.scenes if s.name.startswith('Hibiki |'))
assert source.frame_end==1092 and source.frame_start==1
assert len(D.scenes)==2 and review.frame_start==1 and review.frame_end==1815
assert len(review.objects)==0
assert source.sequence_editor is None or not len(source.sequence_editor.sequences)
strips=sorted(review.sequence_editor.sequences,key=lambda q:q.frame_final_start)
assert len(strips)==3
parts=[]
for n,a in enumerate(strips,1):
 assert a.type=='SCENE'and a.scene==source and a.scene_input=='CAMERA'
 assert a.scene_camera==source.camera and source.camera is not None
 assert a.blend_type in ('REPLACE','ALPHA_OVER') and a.blend_alpha==1.
 lo=int(a.frame_final_start);hi=int(a.frame_final_end)-1
 in0=int(lo-a.frame_start+source.frame_start);in1=in0+hi-lo
 assert (in0,in1)==[(1,1090),(729,1089),(729,1092)][n-1]
 parts.append(dict(strip=a.name,saved_source=source.name,review_dates=[lo,hi],source_dates=[in0,in1],
    camera=a.scene_camera.name,kind=a.type))
ranges=[date for p in parts for date in range(p['review_dates'][0],p['review_dates'][1]+1)]
assert ranges==list(range(1,1816))
assert not D.movieclips
assert not [i for i in D.images if i.source in ('MOVIE','SEQUENCE')]
assert not D.libraries
fields={}
copies=[m for m in D.materials if 'Nokori · donor original material'in m]
assert len(copies)==2 and all(D.materials.get(m['Nokori · donor original material']) not in (None,m)for m in copies)
for m in D.materials:
 if m in copies:continue
 if not m.use_nodes or not any(n.label.startswith('Hibiki ·') for n in m.node_tree.nodes):continue
 p=m.node_tree.nodes['Principled BSDF']
 result={}
 for label in ('Base Color','Roughness','Specular IOR Level'):
    seen=set()
    def collect(n):
        if n in seen:return 
        seen.add(n)
        for sock in n.inputs:
            for v in sock.links:collect(v.from_node)
    for v in p.inputs[label].links:collect(v.from_node)
    new=[q.label for q in seen if q.label.startswith('Hibiki ·')]
    if label=='Base Color':assert not new
    else:assert new
    result[label]=dict(nodes=len(new),native_fields=sorted(q.attribute_name for q in seen if q.type=='ATTRIBUTE'))
 fields[m.name]=result
assert len(fields)==8
sha=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()
record={'master_sha256':sha,'original_editable_scene_frames':[1,1092],'review_frame_range':[1,1815],
 'target_fps':review.render.fps,'scene_strips':parts,'linked_native_materials':fields,
 'opening_scene':bpy.context.scene.name,
 'scope':'Three overlapping source intervals trim the same actual scene. Not baked clips, copies of the vine, new per-year tree growth, or runtime seasons. Readback checks native references, not visual identity at the two editorial joins.'}
Path('calendar-readback.json').write_text(json.dumps(record,indent=2))
print('NATIVE CALENDAR',parts,'materials',list(fields),flush=True)
