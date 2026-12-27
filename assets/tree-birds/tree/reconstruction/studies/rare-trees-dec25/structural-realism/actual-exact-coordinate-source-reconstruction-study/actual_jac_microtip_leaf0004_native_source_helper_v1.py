"""Exact native original structural Leaf0004 local material seat handling.
Preserve original full action in archive, change only three real location
curves; old source donor, scale, rotation, gate, owner/material clock and
the other50 early actors exact. No save/run here."""
from pathlib import Path
import sys,json,hashlib
import numpy as np,bpy
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from verify_reauthored_v1_native_editable_stock_v1 import coords
from author_reconstructed_supported_emergence_v1 import fingerprint,readfc,set_points,preserve_local,boolean_curves
from native_actual_jac_young_height_owner_field_v2 import verify_structural_early_leaf_readback
SOURCE='ea680cb4497c0da8e159ef009f7aaf6fc9ca27adb8fa23ea14240690cd33cd41'
ARCH='Exact original structural Leaf0004 material action'
NEW='Actual Leaf0004 microtip material translation'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def read_source():
 p=D/'actual-jac-microtip-leaf0004-material-reseat-source-v1.json';assert sha(p)==SOURCE;return json.loads(p.read_bytes())
def sig(a,hide=True):return {f'{f.data_path}:{f.array_index}':fingerprint(f)for f in a.fcurves if hide or not f.data_path.startswith('hide_')}
def author(hist):
 expected=verify_structural_early_leaf_readback(hist);R=read_source();o=bpy.data.objects[R['actor']];old=o.animation_data.action;assert old.users==1 and ARCH not in bpy.data.actions and NEW not in bpy.data.actions and sig(old,False)==R['actual_old_structural_local_action_fingerprints']==expected[o.name]
 for j,v in enumerate(R['actual_original_location_xyz_curves']):assert np.array_equal(readfc(old.fcurves.find('location',index=j),'LINEAR'),np.asarray(v,dtype='f4'))
 old.name=ARCH;old.use_fake_user=True;new=old.copy();new.name=NEW;new.use_fake_user=False;o.animation_data.action=new
 for j,v in enumerate(R['actual_new_location_xyz_curves']):set_points(new.fcurves.find('location',index=j),np.asarray(v,dtype='f4'),'LINEAR')
 return verify(hist)
def verify(hist):
 R=read_source();p=D/'actual-jac-early-structural-leaf-source-actions-v1/actual-jac-early-structural-leaf-source-actions-receipt-v1.json';assert sha(p)==R['actual_structural_leaf_source_sha256'];J=json.loads(p.read_bytes());n=p.parent/'actual-jac-early-structural-leaf-source-actions-v1.npz';assert sha(n)==J['actual_numeric_archive_sha256']
 ep=D/'actual-jac-early-original-leaf-source-actions-pure-v2/actual-jac-early-original-leaf-source-actions-receipt-v2.json';assert sha(ep)==J['actual_original_early_leaf_source_sha256'];E=json.loads(ep.read_bytes());donor={x['donor']:x for x in E['donors']};expected={};now={};local=None
 with np.load(n,allow_pickle=False)as z:
  for w in J['rows']:
   o=bpy.data.objects[w['actor']];assert o.parent==bpy.data.objects[hist[w['axis']]['native_object']] and o.data.name==w['actual_native_donor'] and not o.modifiers and hd(coords(o.data.vertices,'co',3))==donor[o.data.name]['actual_exact_living_v2_recipe_xy_position_sha256'];g=boolean_curves(o);assert hd(g)==w['actual_expected_supported_gate_sha256']and np.array_equal(g,z[w['actual_native_source_curves']['hide_render:0']['array']]);expected[o.name]=w['actual_structural_source_local_action_fingerprint'];now[o.name]=preserve_local(o)
   if o.name!=R['actor']:assert now[o.name]==expected[o.name];continue
   old=bpy.data.actions[ARCH];new=o.animation_data.action;assert old.use_fake_user and old!=new and new.name==NEW and sig(old,False)==expected[o.name]==R['actual_old_structural_local_action_fingerprints']and hd(g)==R['actual_original_visibility_gate_sha256']
   oldsig=sig(old);newsig=sig(new);assert {k:v for k,v in oldsig.items()if not k.startswith('location:')}=={k:v for k,v in newsig.items()if not k.startswith('location:')}
   for j,v in enumerate(R['actual_original_location_xyz_curves']):assert np.array_equal(readfc(old.fcurves.find('location',index=j),'LINEAR'),np.asarray(v,dtype='f4'))
   for j,v in enumerate(R['actual_new_location_xyz_curves']):assert np.array_equal(readfc(new.fcurves.find('location',index=j),'LINEAR'),np.asarray(v,dtype='f4'))
   local=dict(actor=o.name,actual_old_exact_action_signatures=oldsig,actual_new_exact_action_signatures=newsig,actual_source_visibility_gate_sha256=hd(g),actual_original_action_archive=ARCH)
 assert len(expected)==len(now)==51 and local is not None
 return dict(actual_original_51_archived_local_fingerprints=expected,actual_current_51_local_fingerprints=now,actual_leaf0004_location_only=local)
