"""Reopen the exact saved editable; verify stable leaf assignments and original autumn clock gates."""
from pathlib import Path
import bpy,sys,json,hashlib,numpy as np
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from under_the_scarlet import NS,DATA_ATTR,BASE,MAIN,MAT,DRY,H,sha,digest,graph_edges,HISTORIC_MAT,live_slots
D=bpy.data;P=Path(D.filepath);P0=Path(sys.argv[-1]);a=json.loads(D.texts[NS+'Native pigment supplement'].as_string());assert a['parent_commit']==MAIN and a['parent_sha256']==BASE
assert not P0.exists()and not bpy.utils.blend_paths(absolute=False,packed=False)
assert live_slots()==a['native_original_leaf_slot_binding']
assert not any(q.name.startswith(NS)for q in D.materials[HISTORIC_MAT].node_tree.nodes)
s=D.scenes['Maple | Between the Lobes'];N=D.materials[MAT].node_tree;orig=a['shader']
assert orig['litter_material_untouched']==DRY and not any(q.name.startswith(NS)for q in D.materials[DRY].node_tree.nodes)
old=[q for q in graph_edges(N)if not(q[0].startswith(NS)or q[2].startswith(NS))];old.append(tuple(orig['existing_source']+orig['target']));assert digest(sorted(old))==orig['original_edges_sha256']
A=N.animation_data.action;C=[(f.data_path,[tuple(p.co)for p in f.keyframe_points])for f in A.fcurves];assert digest(C)==orig['original_clock_sha256']
out={}
for j in a['stateless_original_attributes']['actors']:
 o=s.objects[j['actor']];M=o.data;u=M.attributes[DATA_ATTR]
 assert u.data_type=='FLOAT'and u.domain=='POINT' and len(u.data)==j['stations']==len(M.vertices)
 x=np.empty(len(u.data),'f');u.data.foreach_get('value',x)
 assert H(x)==j['attribute_sha256'] and np.isfinite(x).all()and x.min()>=.17-.000001 and x.max()<=1.
 out[o.name]=dict(exact_station_count=len(x),field_sha256=H(x),old_mesh_name=M.name)
assert sum(q['exact_station_count']for q in out.values())==49633
A0=A.fcurves.find('nodes["Autumn · pigment spread"].outputs[0].default_value')
D0=A.fcurves.find('nodes["Drying in winter"].outputs[0].default_value')
def smooth(x,a,b):
 t=float(np.clip((x-a)/(b-a),0.,1.));return t*t*t*(t*(6*t-15)+10)
st={}
for f in [1,124,760,1618,1749,2698,2824,2826,2846,2858,2897,2926,2944,2957,2972,2984,2994,3004,3008,3026,3033,3098,3120]:
 a0=float(A0.evaluate(f));d=float(D0.evaluate(f))
 v=smooth(a0,-.34,.17)*(1-smooth(d,.47,.87))
 if f in (1,760,1749,2698,2824,2826,2846,2858,2897,3004,3008,3026,3033,3098):assert v==0.,(f,a0,d,v)
 st[str(f)]=dict(inherited_pigment_clock=a0,inherited_drydown_clock=d,new_shelter_gate=v)
# The last stored source frame has already reached the original material’s
# next very early colour onset (-0.2558), not a held summer pose.
terminal=st['3120'];assert -.34<terminal['inherited_pigment_clock']<-.23 and 0.<terminal['new_shelter_gate']<.05
assert st['2957']['new_shelter_gate']>.5 and st['2972']['new_shelter_gate']>.8 and st['2984']['new_shelter_gate']<st['2972']['new_shelter_gate']
r=dict(parent_commit=MAIN,editable_sha256=sha(P),parent_sha256=BASE,original_living_shader_links_and_clock_exact_except_single_additive_patch=True,
   weathered_litter_mat_untouched=True,historical_datablock_lamina_untouched=True,native_object_slot_binding_exact=a['native_original_leaf_slot_binding'],exact_registered_leaf_station_attributes=out,analytical_existing_clock_gate_at_native_frames=st,
   shade_percentiles=a['stateless_original_attributes']['shade_percentiles'],
   terminal_frame_note='At source f3120 the inherited live lamina is already inside the next slight colour-onset interval; the shelter gate is below 0.05, not forced to zero. Protected spring, summer and bare winter are checked separately.',
   sample_scope='Independent re-opened native point fields and existing material clocks. A surface pigment phase change, not a biological/physical radiative-transfer simulation.')
with P0.open('x')as q:json.dump(r,q,indent=2,ensure_ascii=False);q.write('\n')
print('EXACT SCARLET STATIONS',sum(q['exact_station_count']for q in out.values()),'safe controls',sum(row['new_shelter_gate']==0. for row in st.values()),flush=True)
