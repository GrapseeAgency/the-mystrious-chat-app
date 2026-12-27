"""Prepare all original native data/actor scalar values at saved frame1
from their actual FCurves before linking the full scene. Preserve every
original action and render visibility curve, avoid accidental adult
default scale/shape/bevel allocation before evaluation."""
import argparse,hashlib,json,pathlib,shutil,re
p=argparse.ArgumentParser()
for k in ('previous','previous-manifest','output','manifest'):p.add_argument('--'+k,type=pathlib.Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'author.py';s=f.read_text()
old=""" o.hide_viewport=bool(vfc.evaluate(1)>.5)
 o['exact_dormant_viewport_render_visibility_mirror']=True;mirror_objects+=1
# Start the saved complete editable lifecycle"""
new=""" o.hide_viewport=bool(vfc.evaluate(1)>.5)
 o['exact_dormant_viewport_render_visibility_mirror']=True;mirror_objects+=1
# Original action-generated scalar data at the actual saved seedling
# frame. This is not retiming or deleting actors; it prevents default
# adult scale or adult cambium from being allocated before animation.
initial_curve_values=0;initial_shape_values=0;initial_object_values=0
for o in wood_objects:
 o.data.bevel_factor_end=actual_channel(o.data,'bevel_factor_end',1)
 o.data.bevel_depth=actual_channel(o.data,'bevel_depth',1);initial_curve_values+=2
for coll,o in pending_links:
 ad=o.animation_data
 if ad is not None and ad.action is not None:
  paths={fc.data_path for fc in ad.action.fcurves}
  if 'scale' in paths:
   o.scale=tuple(actual_channel(o,'scale',1,j)for j in range(3));initial_object_values+=3
  if 'hide_render' in paths:
   o.hide_render=bool(actual_channel(o,'hide_render',1)>.5);initial_object_values+=1
  if 'location' in paths:
   o.location=tuple(actual_channel(o,'location',1,j)for j in range(3));initial_object_values+=3
  if 'rotation_quaternion' in paths:
   o.rotation_quaternion=tuple(actual_channel(o,'rotation_quaternion',1,j)for j in range(4));initial_object_values+=4
  if 'delta_rotation_quaternion' in paths:
   o.delta_rotation_quaternion=tuple(actual_channel(o,'delta_rotation_quaternion',1,j)for j in range(4));initial_object_values+=4
 data=o.data
 if data is not None and getattr(data,'shape_keys',None) is not None:
  keys=data.shape_keys;adk=keys.animation_data
  if adk is not None and adk.action is not None:
   for block in keys.key_blocks[1:]:
    path='key_blocks["%s"].value'%block.name
    fc=next(x for x in adk.action.fcurves if x.data_path==path)
    block.value=float(fc.evaluate(1));initial_shape_values+=1
stage("actual_native_saved_frame1_source_values_initialized",actual_curve_scalars=initial_curve_values,actual_shape_key_values=initial_shape_values,actual_object_scalars=initial_object_values)
# Start the saved complete editable lifecycle"""
assert s.count(old)==1;s=s.replace(old,new)
s=s.replace('actual_initial_saved_lifecycle_frame=1,blender_version=','actual_initial_saved_lifecycle_frame=1,actual_initial_native_curve_scalars=initial_curve_values,actual_initial_native_shape_values=initial_shape_values,actual_initial_native_object_scalars=initial_object_values,blender_version=',1)
s=s.replace('scene["revision"]="Fresh ','scene["revision"]="Fresh '+a.revision+' exact initialized native scalar data before full link, continued from ',1);s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s);f.write_text(s)
for f in a.output.glob('*.py'):compile(f.read_text(),str(f),'exec')
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Exact source actor/curve/shape FCurve initial frame1 data before linking complete native scene; ordinary source only, original render animations unchanged.'),indent=2,sort_keys=True)+'\n')
