"""Actual standalone living Jac reproductive author. Exact archived terminal
violet tubular panicles and native developing/retained woody capsule cohorts;
actual prior rooted wood/foliage independently stocked. Preserve all other
actors and previous native masters. Historical complete optics not claimed."""
from pathlib import Path
import sys,json,hashlib,ast,array,math,random
from math import sin,cos,pi,exp
import numpy as np,bpy
from mathutils import Vector as V
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from author_actual_jac_living_foliage_stage_v1 import bind_recipe
import reconstruct_archived_prior_wood_key_coordinates_v1 as source
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hs(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def routes(objects):return sorted((o.name,o.data.name if o.data else None,o.parent.name if o.parent else None,o.animation_data.action.name if o.animation_data and o.animation_data.action else None,sorted(c.name for c in o.users_collection))for o in objects)
def main(master,ms,ss,out,permit):
 assert permit=='ROOT_COORDINATED_ACTUAL_JAC_LIVING_REPRODUCTIVE_STAGE_AUTHOR_ONLY'and Path(bpy.data.filepath).resolve()==master and sha(master)==ms and not out.exists()
 p=D/'actual-jac-living-foliage-stage-native-stock-v1/actual-jac-living-foliage-stage-stock-receipt.json';assert sha(p)==ss;S0=json.loads(p.read_bytes());assert S0['actual_native_master_sha256']==ms and S0['actual_native_foliage_stage_stock_pass']and S0['actual_total_leaf_actors']==6128 and S0['actual_prior_wood_source_keys_exact']==31427 and S0['actual_original_flower_fruit_actor_rows_verified']==961
 A=json.loads(master.with_suffix('.author.json').read_bytes());assert A['sha256']==ms and len(A['leaf_anchor_witnesses'])==6128 and len(A['flower_anchor_witnesses'])==725 and len(A['fruit_anchor_witnesses'])==236
 base=D.parents[1];L,old,extra,axes,artist=bind_recipe(base,A['stable_axis_history']);H=json.loads(source.bound(base,source.PINS['jac']['author']).read_bytes());assert H['stable_axis_history']==A['stable_axis_history']and H['leaf_anchor_witnesses']==A['leaf_anchor_witnesses']
 S=bpy.context.scene;B=bpy.data;F=A['physical_pose_frames'];assert F==L.wind and len(F)==55
 CF=B.collections['Jacaranda V2 • clustered violet tubular panicles'];CP=B.collections['Jacaranda V2 • fruit cohorts'];assert not CF.objects and not CP.objects
 orig={o.name for o in S.objects};before=routes(S.objects);beforehash=hs(before);leaf=list(A['leaf_anchor_witnesses']);n=ast.parse(artist.read_bytes()).body
 assert n[75].lineno==113 and n[77].lineno==121 and n[85].lineno==171 and n[95].lineno==208 and n[104].lineno==236 and n[110].lineno==251 and n[111].lineno==265
 def actual(n):o=B.objects.get(n);assert o is not None;return o
 env={'__name__':'distinct_actual_jac_reproductive_stage','__file__':str(artist),'A':A,'D':B,'S':S,'F':F,'L':L,'old':old,'extra':extra,'axes':axes,'CF':CF,'CP':CP,'actual':actual,'V':V,'W':2*pi,'Z':V((0,0,1)),'array':array,'math':math,'random':random,'sin':sin,'cos':cos,'pi':pi,'exp':exp,'np':np,'leaf_add':3306}
 tree=ast.Module(body=n[75:78]+n[85:90]+n[95:112],type_ignores=[]);ast.fix_missing_locations(tree);exec(compile(tree,str(artist),'exec'),env)
 assert env['flower_add']==len(CF.objects)==len(H['flower_anchor_witnesses'])-725 and env['fruit_add']==len(CP.objects)==len(H['fruit_anchor_witnesses'])-236 and A['flower_anchor_witnesses']==H['flower_anchor_witnesses']and A['fruit_anchor_witnesses']==H['fruit_anchor_witnesses']and A['leaf_anchor_witnesses']==leaf and routes(o for o in S.objects if o.name in orig)==before
 A['summary'].update(native_flowering_cohorts=len(A['flower_anchor_witnesses']),native_persistent_and_green_fruit_actors=len(A['fruit_anchor_witnesses']));A['status']+=' Distinct actual terminal panicle and woody capsule cohorts; old living foliage and wood retained. Ground/visual pending.';A['master']=out.name
 R=dict(scope='Actual standalone native Jac living terminal violet tubular panicle and developing/retained flattened woody capsule cohorts, archival source flower pigment corrections, exact frozen source metadata. Prior actual foliage and all wood unchanged, ground/optics held.',actual_native_parent_master_sha256=ms,actual_native_prior_foliage_stock_sha256=ss,actual_archived_reproduction_source_sha256=sha(artist),actual_new_flower_actors=env['flower_add'],actual_new_fruit_actors=env['fruit_add'],actual_total_flower_actors=len(A['flower_anchor_witnesses']),actual_total_fruit_actors=len(A['fruit_anchor_witnesses']),actual_all_old_native_actor_routes_sha256=beforehash,actual_all_old_native_actor_count=len(orig),actual_complete_legacy_organ_metadata_exact=True,actual_native_reproductive_stage_author_pass=True,actual_final_art_held=True)
 A['distinct_actual_living_reproductive_stage']=R;bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False);assert sha(master)==ms;A['sha256']=sha(out);A['nbytes']=out.stat().st_size;out.with_suffix('.author.json').write_text(json.dumps(A,ensure_ascii=False,indent=2)+'\n');(out.parent/'actual-jac-living-reproductive-stage-author-receipt.json').write_text(json.dumps(dict(**R,actual_saved_master_sha256=A['sha256'],actual_saved_master_bytes=A['nbytes'],actual_saved_author_sha256=sha(out.with_suffix('.author.json'))),indent=2)+'\n')
if __name__=='__main__':
 p,h,s,o,t=sys.argv[sys.argv.index('--')+1:];main(Path(p).resolve(),h,s,Path(o).resolve(),t)
