"""Preserve all final actors/render actions, explicitly initialize visual
dormancy at actual saved frame1 before full linking. Release only old
capture graph references on the proven small dependency subset."""
import argparse,hashlib,json,pathlib,shutil,re
p=argparse.ArgumentParser()
for k in ('previous','previous-manifest','output','manifest'):p.add_argument('--'+k,type=pathlib.Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'author.py';s=f.read_text()
old="""  rows=[(float(x.co.x),bool(x.co.y>.5))for x in fc.keyframe_points]
  bulk_rows(o,'hide_viewport',rows,1,'CONSTANT')
  vfc=next(x for x in act.fcurves if x.data_path=='hide_viewport')
  assert [(float(x.co.x),float(x.co.y),x.interpolation)for x in vfc.keyframe_points]==[(float(x.co.x),float(x.co.y),x.interpolation)for x in fc.keyframe_points]
  mirror_actions.add(key);mirrored_curves+=1
 o['exact_dormant_viewport_render_visibility_mirror']=True;mirror_objects+=1"""
new="""  original_key_data=[(float(x.co.x),float(x.co.y),x.interpolation)for x in fc.keyframe_points]
  rows=[(f,bool(v>.5))for f,v,_ in original_key_data]
  bulk_rows(o,'hide_viewport',rows,1,'CONSTANT')
  vfc=next(x for x in act.fcurves if x.data_path=='hide_viewport')
  assert [(float(x.co.x),float(x.co.y),x.interpolation)for x in vfc.keyframe_points]==original_key_data
  mirror_actions.add(key);mirrored_curves+=1
 # Shared action instances also have their present viewport flag
 # initialized before full scene link, using actual saved frame1 curve.
 vfc=next(x for x in act.fcurves if x.data_path=='hide_viewport')
 o.hide_viewport=bool(vfc.evaluate(1)>.5)
 o['exact_dormant_viewport_render_visibility_mirror']=True;mirror_objects+=1"""
assert s.count(old)==1;s=s.replace(old,new)
old="scene.frame_set(1)\nassert len(scene.objects)==len(capture_ids)"
new="""scene.frame_set(1)
bpy.context.view_layer.update()
assert len(scene.objects)==len(capture_ids)
# Only temporary source capture references, not final authored objects,
# can be released here. No host-global cache/process manipulation.
del dg,pending
import gc
gc.collect()"""
assert s.count(old)==1;s=s.replace(old,new)
s=s.replace('scene["revision"]="Fresh ','scene["revision"]="Fresh '+a.revision+' exact initialized dormant viewport state, continued from ',1);s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s);f.write_text(s)
for f in a.output.glob('*.py'):compile(f.read_text(),str(f),'exec')
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Lower-memory complete native author initial viewport only; prior source geometry/render all exact, all full native stock/optical requirements remain. No guard cap changes.'),indent=2,sort_keys=True)+'\n')
