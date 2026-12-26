"""Explicit real material age property binding omitted by the prior isolated
source, plus independent actual evaluated age checks on existing life dates.
No original donor/wood/ground/season data changes."""
import inspect
import bpy
import direct_lateral_root_native_stock_check as old

def need(v,m):
 if not bool(v):raise RuntimeError(m)
def bind(wood,scene,modify=False):
 out={}
 for i in (0,1):
  mat=wood.data.materials[i];nt=mat.node_tree;nodes=[n for n in nt.nodes if n.bl_idname=='ShaderNodeValue'and n.label=='Actual original woody tissue age'];need(len(nodes)==1,'actual distinct target old rooted bark material age source');n=nodes[0];drivers=nt.animation_data.drivers;need(len(drivers)==1,'one actual new physical bark age driver per role');f=drivers[0];d=f.driver;need(f.data_path==n.outputs[0].path_from_id('default_value') and d.type=='SCRIPTED'and d.expression=='v'and len(d.variables)==1,'exact native age driver socket and expression');v=d.variables[0];t=v.targets[0];need(v.name=='v'and v.type=='SINGLE_PROP'and t.id_type=='SCENE'and t.data_path=='["Growth age"]','actual existing original exact growth age property path')
  if modify:
   need(t.id is None,'previous exact isolated builder omitted target scene id; only this omission corrected');t.id=scene;nt.update_tag()
  need(t.id==scene and t.data_path=='["Growth age"]','actual live shader driver references exact original scene and original growth age');out[str(i)]={'actual_scene_driver_id_is_original_scene':True,'actual_age_driver_socket':f.data_path,'actual_age_driver_path':t.data_path,'actual_age_driver_expression':d.expression,'value_node':n.name}
 return out
def sample(wood,scene,dep,f):
 q=bind(wood,scene);want=float(scene['Growth age']);out={}
 for i in (0,1):
  mat=wood.data.materials[i];ev=mat.evaluated_get(dep);nt=ev.node_tree;n=nt.nodes[q[str(i)]['value_node']];v=float(n.outputs[0].default_value);need(abs(v-want)<=2e-6,'actual native material driver evaluated original age; not fallback default');out[str(i)]={'evaluated_original_growth_age':v,'absolute_age_error':abs(v-want)}
 return {'frame':int(f),'actual_original_scene_age':want,'actual_native_material_driver_roles':out}
def stock(script,sha,s,k,oldnv,oldfaces,oldedges,newnv,newfaces,newedges,params,wood):
 t=inspect.getsource(old.run);a='def run(oldscript,scriptsha,scene,species,oldnv,oldfaces,oldedges,newnv,newfaces,newedges,params):';b='def life_with_bark(oldscript,scriptsha,scene,species,oldnv,oldfaces,oldedges,newnv,newfaces,newedges,params):';need(t.count(a)==1,'exact old native R8L stock function');t=t.replace(a,b);anchor=' env={"__name__":"exact_extended_native_original_biology_stock"';need(t.count(anchor)==1,'exact R8L native stock environment anchor')
 t=t.replace(anchor,' rep(\'s.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()\',\'s.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()\\n  if f in (1,506,640): BARK_AGE_SAMPLE(s,d,f)\')\n env={"BARK_AGE_SAMPLE":BARK_AGE_SAMPLE,"__name__":"exact_extended_native_original_biology_stock"');result=[]
 def check(scene,dep,f):result.append(sample(wood,scene,dep,f))
 e=dict(vars(old),BARK_AGE_SAMPLE=check);exec(compile(t,'exact_existing_R8L_bark_actual_age_stock.py','exec'),e);frames,an=e['life_with_bark'](script,sha,s,k,oldnv,oldfaces,oldedges,newnv,newfaces,newedges,params);need([x['frame']for x in result]==[1,506,640]and result[0]['actual_original_scene_age']<result[1]['actual_original_scene_age'],'actual independent original lifecycle native bark aging observed on existing dates');return frames,an,result
