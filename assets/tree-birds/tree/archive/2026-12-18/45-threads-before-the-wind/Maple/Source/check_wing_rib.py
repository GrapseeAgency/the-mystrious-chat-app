"""Independent reopen of the stored early tissue recipe and all existing wing clocks."""
from pathlib import Path
import json,sys,math,bpy
R=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path.insert(0,str(R))
from threads_before_the_wind import BASE,NS,M0,M1,M2,PROP,AMP,PARENT_COMMIT,H,ed,kd,digest,native_weight
D=bpy.data;P=Path(D.filepath);out=Path(sys.argv[-1])
s=D.scenes['Maple | Between the Lobes'];t=json.loads(D.texts[NS+'Native tissue ledger'].as_string())
assert t['parent_commit']==PARENT_COMMIT and t['parent_sha256']==BASE and not out.exists()
assert H(P)==json.loads((P.parent/'checks/archive.json').read_text())['archive_sha256']
assert D.texts[NS+'Reproducible author code'].as_string().rstrip('\n')==(R/'threads_before_the_wind.py').read_text().rstrip('\n')
assert not bpy.utils.blend_paths(absolute=False,packed=False)
G=D.materials[M1].node_tree;O=D.materials[M0].node_tree;P0=D.node_groups[t['clocks']['added_group']]
assert D.materials[M1].users==D.materials[M0].users==D.materials[M2].users==90
assert G.animation_data is None and all(n.name.startswith(NS) for n in P0.nodes if n.type!='GROUP_OUTPUT')
raw=[q for q in ed(G)if not q[0].startswith(NS)and not q[2].startswith(NS)]
raw.extend(tuple(v['from_before']+v['to'])for v in t['replaced_edges'])
assert digest(sorted(raw))==t['original_rib_edges_sha256']
assert not any(q.name.startswith(NS)for k in (M0,M2)for q in D.materials[k].node_tree.nodes)
c=[q for q in G.nodes if q.type=='ATTRIBUTE'and q.attribute_name==PROP]
assert len(c)==1 and c[0].attribute_type=='OBJECT'
a=O.animation_data.action;b=P0.animation_data.action
assert a.name==t['clocks']['original_membrane_action'] and b.name==t['clocks']['added_action'] and len(b.fcurves)==9
frame=next(f for f in b.fcurves if f.data_path not in [q['added'] for q in t['clocks']['colour_channels']])
assert all(abs(frame.evaluate(f)-float(f))<.001 for f in (1,124,760,2478,2515,2520,2564,2609,2877,2972,3004,3117,3120))
errors={}
for j in t['clocks']['colour_channels']:
 u=a.fcurves.find(j['original'],index=j['channel']);v=b.fcurves.find(j['added'],index=j['channel'])
 assert digest(kd(u))==j['keys_sha256']
 scan=[2458.+i/3 for i in range(3*(3121-2458))]
 z=max(abs(u.evaluate(f)-v.evaluate(f))for f in scan)
 assert z<=.000005,(j['face'],j['channel'],z)
 errors['%s:%s'%(j['face'],j['channel'])]=z
assert len(t['actors'])==90
C=[];samples=0;fresh=[[],[]];unchanged=0
for q in t['actors']:
 w=s.objects[q['name']]
 a=w.animation_data.action;k=w.data.shape_keys.animation_data.action
 assert w[PROP]==q['stored_birth'] and w['parent_stigma']==q['original_parent_stigma'] and w.data.name==q['original_mesh'] 
 assert [x.material.name for x in w.material_slots]==q['original_slots']
 assert a.name==q['original_placement_action'] and k.name==q['original_shape_action']
 assert w['release_frame']==q['original_release'] and w['touchdown_frame']==q['original_touchdown']
 h=a.fcurves.find('hide_render');fold=k.fcurves.find('key_blocks["Veined wing | folded before growth"].value')
 assert [float(x.co.x)for x in h.keyframe_points if x.co.y<.5]==q['old_exact_shows_at']
 for i,(born,full)in enumerate(zip(q['old_exact_shows_at'],q['old_folded_shape_fully_open_at'])):
  assert full-born==36. and fold.evaluate(full)==0. and h.evaluate(born)==0.
  released=q['original_release']+180*i;lands=q['original_touchdown']+180*i
  assert native_weight(released,q['stored_birth'])==native_weight(lands,q['stored_birth'])==0.
  assert native_weight(born+.5,q['stored_birth'])>.55 and native_weight(full,q['stored_birth'])>.50
  assert native_weight(born+59.,q['stored_birth'])==0.
  samples+=6;unchanged+=2
 for i,d in enumerate((2515,2520)):fresh[i].append(native_weight(d,q['stored_birth']))
 C.append(dict(name=w.name,parent_stigma=w['parent_stigma'],native_age_field=w[PROP],release=w['release_frame'],touchdown=w['touchdown_frame']))
assert min(fresh[0])>.55 and min(fresh[1])>.55 and unchanged==720 and samples==2160
rec=dict(editable_sha256=H(P),parent_sha256=BASE,parent_commit=PARENT_COMMIT,exact_wings=C,clock_phase_checks=samples,
  original_visible_yearly_passes=360,exact_no_tint_release_and_landing_checks=unchanged,
  unchanged_original_membrane_and_nutlet=True,exact_source_membrane_channel_proxy_max_delta=errors,
  original_object_slot_and_material_interfaces_unchanged=True,source_holdout={'2515':(min(fresh[0]),max(fresh[0])),'2520':(min(fresh[1]),max(fresh[1]))},
  scope='Readback compares original fruit-shape clocks and sampled pigment source curves; exact global stored motion is measured separately. The visible change is confirmed only in matched authored optics.')
with out.open('x')as f:json.dump(rec,f,indent=2,ensure_ascii=False);f.write('\n')
print('NATIVE INITIAL RIB GATES',len(C),samples,unchanged,max(errors.values()),flush=True)
