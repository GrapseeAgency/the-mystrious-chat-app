"""Actual native source gate for all first annual Ginkgo long-shoot cohorts.
No original short spur actor edited; all existing leaf and prior litter
stable IDs, donor geometry, scale and release data remain intact. New
annual source selection/scale gates act on original named point field.
Parent actual full stock explicitly required. Native execution root only."""
import argparse,hashlib,json,sys
sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np
PLAN='34184d104be7fb7902503ccf2ecdb01ec04b049ddb9fc8c8200511683e76a307'
PROOF='bc7cbeb1a354c1cd2cb91a22e0ae6ebf1f5db94d6dc58c6abd6b1f6a2be6fdaa'
ATTR='actual_long_shoot_first_annual_leaf_year'
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def need(ok,m):
 if not ok:raise RuntimeError(m)
def vals(o,n):
 a=o.data.attributes[n];v=np.empty(len(a.data),np.int32 if a.data_type=='INT'else np.float32);a.data.foreach_get('value',v);return v
def expected_mode(mode,fy,y,fallbase):
 u=float(y%1);k=int(np.floor(y));islong=fy>=0
 if mode=='leaf':good=(fy==k)
 elif mode=='litter':good=((fy==k)&(u>fallbase))|((fy+1==k)&(u<.32))
 else:good=(k<=fy)|((fy+1==k)&(u<.32))
 return ~islong|good
def add_gate(t,mode,fallbase):
 import bpy
 g0=next(n for n in t.nodes if n.bl_idname=='NodeGroupInput');inst=[n for n in t.nodes if n.bl_idname=='GeometryNodeInstanceOnPoints'];need(len(inst)==1,'one actual original leaf/litter/bud instancer');inst=inst[0]
 oldscale=inst.inputs['Scale'].links[0].from_socket;oldsel=inst.inputs['Selection'].links[0].from_socket
 # Retain source immediate wires explicitly in named relay nodes for independent native field readback.
 def M(op,label,*v):
  n=t.nodes.new('ShaderNodeMath');n.operation=op;n.label=label
  for p,x in zip(n.inputs,v):
   if isinstance(x,bpy.types.NodeSocket):t.links.new(x,p)
   else:p.default_value=x
  return n.outputs[0]
 field=t.nodes.new('GeometryNodeInputNamedAttribute');field.label='Actual long-shoot original annual leaf birth year';field.data_type='FLOAT';field.inputs['Name'].default_value=ATTR
 fy=next(x for x in field.outputs if x.name=='Attribute' and x.enabled and not getattr(x,'is_unavailable',False));Y=g0.outputs['Season clock'];k=M('FLOOR','Actual unwrapped annual season year',Y);p=M('FRACT','Actual within-year original season fraction',Y)
 non=M('LESS_THAN','Persistent short spur/original nonlong plant stays exact',fy,-.5)
 eq=M('LESS_THAN','Only the original long-shoot first biological year',M('ABSOLUTE','Year difference',M('SUBTRACT','First year difference',k,fy)),.5)
 if mode=='leaf':ok=eq
 else:
  nxt=M('LESS_THAN','First following year only',M('ABSOLUTE','Following year difference',M('SUBTRACT','One following year',k,M('ADD','Next biological year',fy,1.))),.5)
  if mode=='litter':
   now=M('MULTIPLY','First real autumn release only',eq,M('GREATER_THAN','No fictitious earlier litter',p,fallbase))
   prev=M('MULTIPLY','Prior first autumn litter fades next spring',nxt,M('LESS_THAN','Existing old litter spring fade ends',p,.32));ok=M('MAXIMUM','Actual own previous fall and next spring only',now,prev)
  else:
   early=M('LESS_THAN','Original viable dormant bud before/within first year',k,M('ADD','First year end',fy,.5))
   nxt=M('MULTIPLY','Old neck bud only through following spring',nxt,M('LESS_THAN','Previous neck bud gone after flush',p,.32));ok=M('MAXIMUM','Actual original annual long-axis bud lifespan',early,nxt)
 gate=M('MAXIMUM','Annual long-shoot lifespan gate | all genuine short-spur rows pass',non,ok)
 relay=M('MULTIPLY','Annual source original Selection before gate',oldsel,1.)
 src=t.nodes.new('ShaderNodeVectorMath');src.operation='SCALE';src.label='Annual source original Scale before gate';t.links.new(oldscale,src.inputs[0]);next(z for z in src.inputs if z.name=='Scale'and z.enabled).default_value=1.
 outsel=M('MULTIPLY','Annual actual new instance Selection',relay,gate);sc=t.nodes.new('ShaderNodeVectorMath');sc.operation='SCALE';sc.label='Annual actual new instance Scale';t.links.new(src.outputs['Vector'],sc.inputs[0]);t.links.new(gate,next(z for z in sc.inputs if z.name=='Scale'and z.enabled))
 t.links.remove(inst.inputs['Selection'].links[0]);t.links.remove(inst.inputs['Scale'].links[0]);t.links.new(outsel,inst.inputs['Selection']);t.links.new(sc.outputs['Vector'],inst.inputs['Scale'])
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','parent-stock','plan','proof','stage','output','receipt'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','parent-stock-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.parent_stock)==a.parent_stock_sha and sha(a.plan)==PLAN and sha(a.proof)==PROOF and not a.output.exists()and not a.receipt.exists(),'exact actual native full parent/fresh output and source')
 st=json.loads(a.parent_stock.read_text());need(st['actual_master_sha256']==a.master_sha and st['source_unchanged'] and (st.get('all_actual_evaluated_material_age_vertices_match_scene') or st.get('actual_original_mother_bark_age_and_geometry_retained') or st.get('actual_original_bark_atlas_age_field_exact')),'actual fully stocked evaluated age parent')
 j=json.loads(a.plan.read_text());rows={r['stable_id']:r for r in j['actual_order6_source_long_leaf_rows']};need(len(rows)==11789,'actual original full long shoot actor rows')
 sys.path.insert(0,str(a.stage));from botanical_presets import SPEC
 fallbase=float(SPEC['ginkgo']['fall_base']);need(fallbase>=.70,'actual source current fall base pinned')
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;wood=s.objects['Original seed topology | anatomical rings and rooted flares'];rawkeys=[]
 need(len(wood.data.vertices)==529990 and len(wood.data.shape_keys.key_blocks)==20,'actual original source wood topology and all shapes')
 for k in wood.data.shape_keys.key_blocks:
  v=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',v);rawkeys.append(digest(v))
 charts={}
 for n in ('cambial_bark_axis_flow','cambial_bark_birth_age','living_bark_radial_metres','living_bark_axial_metres'):
  at=wood.data.attributes[n];v=np.empty(len(at.data)*(3 if at.data_type=='FLOAT_VECTOR'else 1),np.float32);at.data.foreach_get('vector'if at.data_type=='FLOAT_VECTOR'else'value',v);charts[n]=digest(v)
 if 'actual_native_shape_key_sha256s' in st:need(rawkeys==st['actual_native_shape_key_sha256s'],'actual native parent shape hashes before actor gate')
 if 'actual_native_physical_charts' in st:need(charts==st['actual_native_physical_charts'],'actual native parent charts before actor gate')
 leafseen=set();litterseen=set();budseen=set();actors=[]
 for mode,names in [('leaf',[f'Leaf and falling cohort {i}'for i in range(4)]),('litter',[f'Own last-fall litter {i}'for i in range(4)]),('bud',['Dormant true twig buds'])]:
  seen={'leaf':leafseen,'litter':litterseen,'bud':budseen}[mode]
  for n in names:
   o=s.objects[n];need(len(o.modifiers)==1 and ATTR not in o.data.attributes,'actual original source actor row/geometry nodes');ids=vals(o,'stable_organ_id');host=vals(o,'original_host');bid=vals(o,'branch_id');birth=vals(o,'born_age');phase=vals(o,'leaf_phase');sc=vals(o,'leaf_scale');fy=np.full(len(ids),-1,np.float32)
   for i,k in enumerate(ids):
    if int(k) not in rows:continue
    r=rows[int(k)];need(int(host[i])==r['original_host'] and int(bid[i])==r['axis']and np.float32(r['actual_original_born_age'])==birth[i] and np.float32(r['actual_original_leaf_phase'])==phase[i] and int(k)not in seen,'actual original stable long leaf actor field exact');fy[i]=r['first_actual_season_year'];seen.add(int(k))
   attr=o.data.attributes.new(ATTR,'FLOAT','POINT');attr.data.foreach_set('value',fy);add_gate(o.modifiers[0].node_group,mode,fallbase)
   actors.append({'name':n,'mode':mode,'actual_original_stable_ids_sha256':digest(ids),'actual_original_host_ids_sha256':digest(host),'actual_original_source_axis_sha256':digest(bid),'actual_original_birth_sha256':digest(birth),'actual_original_phase_sha256':digest(phase),'actual_original_scale_sha256':digest(sc),'actual_new_first_annual_year_attribute_sha256':digest(fy),'actual_changed_long_rows':int(np.count_nonzero(fy>=0)),'actual_other_rows_unchanged':int(np.count_nonzero(fy<0))})
 need(leafseen==set(rows)and litterseen=={k for k in rows if k%4==0}and budseen=={k for k in rows if k%13==0},'actual original full annual/litter/bud stable source row inventory exact')
 s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(a.output),compress=True)
 a.receipt.write_text(json.dumps({'schema':'anuxeve.ginkgo.annual-long-shoot-cohort-v2-native-author','source_parent_sha256':a.master_sha,'source_parent_stock_sha256':a.parent_stock_sha,'actual_source_plan_sha256':PLAN,'actual_source_proof_sha256':PROOF,'actual_original_native_wood_key_sha256s':rawkeys,'actual_original_native_wood_chart_sha256s':charts,'actual_native_actors':actors,'actual_source_first_fall_base':fallbase,'actual_original_long_leaf_count':len(leafseen),'actual_original_litter_count':len(litterseen),'actual_original_bud_count':len(budseen),'output_sha256':sha(a.output),'output_bytes':a.output.stat().st_size,'source_unchanged':sha(a.master)==a.master_sha,'scope':'Exact native annual long-shoot actor gate authored only; full independent evaluated point field stock and actual visuals pending.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
