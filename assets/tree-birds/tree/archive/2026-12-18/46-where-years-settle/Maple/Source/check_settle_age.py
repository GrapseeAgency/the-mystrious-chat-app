"""Reopen the edited material and read the real existing fallen-leaf age fields."""
from pathlib import Path
import bpy,sys,json,numpy as np
R=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path.insert(0,str(R))
from where_years_settle import H,HG,ED,BASE,PARENT,NS,LIVING,LITTER,DRY_STALK,GROUP,PALETTE,AMPLITUDE
D=bpy.data;W=bpy.context.window;P=Path(D.filepath);out=Path(sys.argv[-1])
assert not out.exists()and not bpy.utils.blend_paths(absolute=False,packed=False)
sha=H(P);assert sha==json.loads((P.parent/'checks/archive.json').read_text())['archive_sha256']
T=json.loads(D.texts[NS+'Native porosity ledger'].as_string())
assert T['parent_sha256']==BASE and T['parent_commit']==PARENT
assert D.texts[NS+'Author code'].as_string().rstrip('\n')==(R/'where_years_settle.py').read_text().rstrip('\n')
g=D.materials[LITTER].node_tree
A=[z for z in ED(g)if not(z[0].startswith(NS)or z[2].startswith(NS))]
A.append(tuple(T['old_surface_reconnected_for_audit']));assert HG(sorted(A))==T['previous_shader_sha256']
for q in (LIVING,DRY_STALK):assert not any(n.name.startswith(NS)for n in D.materials[q].node_tree.nodes)
assert len(T['new_nodes'])==21 and set(T['new_nodes'])=={n.name for n in g.nodes if n.name.startswith(NS)}
store=D.node_groups[GROUP].nodes['Remember the arrival day']
assert store.inputs['Name'].default_value=='windrow_days' and store.domain=='POINT'
assert store.inputs['Value'].links[0].from_node.name=='Days on the grass'
clock=g.nodes['windrow_days'];wet=g.nodes['wr_shelter'];assert clock.attribute_type==wet.attribute_type=='INSTANCER'
assert clock.attribute_name=='windrow_days' and wet.attribute_name=='wr_shelter'
orig=D.scenes['Maple | Between the Lobes'];register=json.loads(D.texts['Maple | Staying with the Moss · Edit ledger'].as_string())
B=D.scenes.new('Unsaved native landed-leaf phase test');W.scene=B
# Keep the existing selection, age and position calculations. Expose only
# their native point values to a throwaway readback scene; do not instance blades.
old=D.node_groups[GROUP];G=old.copy();G.is_modifier=True
I=G.nodes['A leaf remains after the tree moves on'];J=G.nodes['Last year’s paper']
position=I.inputs['Points'].links[0].from_socket
data=[('readback_resting',I.inputs['Selection'].links[0].from_socket),('readback_days',G.nodes['Days on the grass'].outputs[0])]
for k,v in data:
 a=G.nodes.new('GeometryNodeStoreNamedAttribute');a.data_type='FLOAT';a.domain='POINT';a.inputs['Name'].default_value=k
 G.links.new(position,a.inputs['Geometry']);G.links.new(v,a.inputs['Value']);position=a.outputs[0]
G.links.new(position,J.inputs[0])
roles=[]
for q in register['actors']:
 o=orig.objects[q['actor']];m=o.modifiers[q['modifier']]
 assert m.node_group.name==q['active_outer'] and m.node_group.nodes[q['call']].node_tree==old
 assert o.data.attributes['wr_shelter'].domain=='POINT'
 t=D.objects.new('Unsaved sample '+o.name,o.data);B.collection.objects.link(t);t.modifiers.new('Read only the original grounded branch','NODES').node_group=G
 roles.append((o,t))
assert len(roles)==12 and sum(len(o.data.vertices)for o,_ in roles)==49633
def array(m,k):
 a=m.attributes[k];v=np.empty(len(a.data),'f');a.data.foreach_get('value',v);return v
def smooth(t):
 t=np.clip(t,0.,1.);return t*t*t*(t*(6*t-15)+10)
dry=g.animation_data.action.fcurves.find('nodes["Drying in winter"].outputs[0].default_value',index=0)
assert dry and len(dry.keyframe_points)==108
results={}
for f in (812,832,844,1240,2720,2826,2846,2897,2972,2984,2994,3004,3009,3017,3026):
 B.frame_set(f);x=bpy.context.evaluated_depsgraph_get()
 dormant=float(smooth((dry.evaluate(f)-.45)/.45))
 row=dict(source_frame=f,original_dormant_drying_weight=dormant,stations=0,landed=0,still_covered_by_original_young_gate=0,eligible_weathered=0,original_age_max=0.,maximum_shade_envelope=0.,source_winter_median_eligible_age=None)
 eligible=[]
 for a,z in roles:
  m=z.evaluated_get(x).data;day=array(m,'readback_days');shelter=array(m,'wr_shelter');landed=array(m,'readback_resting')>.5
  assert len(day)==len(shelter)==len(landed)==len(a.data.vertices)
  age=dormant*AMPLITUDE*smooth((day-8.8)/(24.-8.8))*smooth((day+8.*shelter-11.5)/(32.-11.5))
  assert (age[day<=8.8]==0.).all() and np.isfinite(age).all()
  mask=landed&(age>.00005)
  row['stations']+=len(day);row['landed']+=int(landed.sum());row['still_covered_by_original_young_gate']+=int((landed&(age==0.)).sum());row['eligible_weathered']+=int(mask.sum())
  if mask.any():row['maximum_shade_envelope']=max(row['maximum_shade_envelope'],float(age[mask].max()));eligible.extend(day[mask].tolist())
  if landed.any():row['original_age_max']=max(row['original_age_max'],float(day[landed].max()))
 if eligible:row['source_winter_median_eligible_age']=float(np.median(eligible))
 results[str(f)]=row
 if f in (844,2897,2972,3004):print('ACTUAL LANDED AGES',f,row['landed'],row['eligible_weathered'],row['original_age_max'],flush=True)
assert results['3004']['landed']==16017 and results['2972']['landed']==1486 and results['2897']['eligible_weathered']==0
assert results['3004']['eligible_weathered']>1000 and results['2897']['landed']==1796 and results['2897']['original_dormant_drying_weight']==0.
assert results['2972']['eligible_weathered']==0 and results['3004']['original_dormant_drying_weight']==1.
assert H(P)==sha
with out.open('x')as f:json.dump(dict(editable_sha256=sha,parent_sha256=BASE,physical_litter_group_preserved=True,old_litter_routing_exact_except_single_surface_insert=True,
  untreated_living_lamina_and_old_petioles=True,retained_actors=len(roles),unchanged_dormant_prototypes=len(D.collections[PALETTE].objects),
  point_time_observations=len(results)*49633,native_ages=results,scope='The original Geometry Nodes group provides per-leaf days and real landed selection. Eligibility is the continuous age-and-weather envelope; rim/rib protection and local pores remain lighter within that envelope. These are native authored units, not physical days of decomposition.'),f,indent=2);f.write('\n')
print('SETTLED NATIVE AGES',len(results)*49633,results['3004']['eligible_weathered'],flush=True)
