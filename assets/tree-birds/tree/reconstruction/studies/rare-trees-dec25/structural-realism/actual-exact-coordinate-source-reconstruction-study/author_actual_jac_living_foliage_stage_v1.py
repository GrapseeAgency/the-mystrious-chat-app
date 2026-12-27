"""Meaningful standalone Jac living foliage stage after independently
stocked actual living wood anatomy. Exact archived artist native donor
leaflet XY anatomy, first genuine leaf openings, 3,306 real new opposite
bipinnate foliage actors on existing actual source axes. Original wood,
flower/fruit, camera and ground retained. No reproductive/terrain author,
historical native binary/final art claim."""
from pathlib import Path
import sys,json,hashlib,ast,array,math,random
from math import sin,cos,pi,exp
import numpy as np,bpy
from mathutils import Vector as V
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
import reconstruct_archived_prior_wood_key_coordinates_v1 as source
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def bind_recipe(base,hist):
 P=source.PINS['jac'];artist=source.bound(base,P['adapt']);L,env=source.source_modules(base,'jac');old=env['old'];extra=env['extra'];axes=env['axes'];assert len(old)==593 and len(extra)==209 and len(hist)==len(axes)==802
 for w in hist:
  i=w['id'];ar=axes[i];o=bpy.data.objects[w['native_object']];assert ar.n==i and (ar.par.n if ar.par else None)==w['parent']and abs(ar.t-w['parent_station'])<1.e-10 and int(o['First emergence native frame'])==w['born']
  ar.live=w['born'];ar.O=o
 return L,old,extra,axes,artist
def foliage_ast(artist):
 n=ast.parse(artist.read_bytes()).body
 assert n[71].lineno==92 and n[74].lineno==102 and n[75].lineno==113 and n[77].lineno==121 and n[85].lineno==171 and n[93].lineno==179 and n[94].lineno==204
 # One independently useful physical foliage component: donor anatomy,
 # original early leaf açfiguration, actual opposite new leaf actors.
 # Exclude all old wood author and all reproduction/ground source.
 q=ast.Module(body=n[71:78]+n[85:95],type_ignores=[]);ast.fix_missing_locations(q);return q
def main(master,ms,ss,out,permit):
 assert permit=='ROOT_COORDINATED_ACTUAL_JAC_LIVING_FOLIAGE_STAGE_AUTHOR_ONLY'and Path(bpy.data.filepath).resolve()==master and sha(master)==ms and not out.exists()
 p=D/'actual-jac-living-wood-stage-native-stock-v2/actual-jac-living-wood-stage-stock-receipt.json';assert sha(p)==ss;S0=json.loads(p.read_bytes());assert S0['actual_wood_stage_native_stock_pass']and S0['actual_native_wood_stage_master_sha256']==ms and S0['actual_original_organ_actors_exact']==3783
 A=json.loads(master.with_suffix('.author.json').read_bytes());assert A['sha256']==ms and len(A['leaf_anchor_witnesses'])==2822 and len(A['flower_anchor_witnesses'])==725 and len(A['fruit_anchor_witnesses'])==236
 base=D.parents[1];L,old,extra,axes,artist=bind_recipe(base,A['stable_axis_history']);H=json.loads(source.bound(base,source.PINS['jac']['author']).read_bytes());assert H['stable_axis_history']==A['stable_axis_history']
 D0=bpy.data;S=bpy.context.scene;F=A['physical_pose_frames'];assert F==L.wind and len(F)==55 and (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)
 CL=D0.collections['Jacaranda V2 • real additional compound foliage'];assert not CL.objects
 orig={o.name:(o.data.name if o.data else None,o.parent.name if o.parent else None)for o in S.objects};origflowers=list(A['flower_anchor_witnesses']);origfruit=list(A['fruit_anchor_witnesses'])
 def actual(n):o=D0.objects.get(n);assert o is not None;return o
 env={'__name__':'distinct_actual_jac_living_foliage_stage','__file__':str(artist),'A':A,'D':D0,'S':S,'F':F,'L':L,'old':old,'extra':extra,'axes':axes,'CL':CL,'actual':actual,'V':V,'W':2*pi,'Z':V((0,0,1)),'array':array,'math':math,'random':random,'sin':sin,'cos':cos,'pi':pi,'exp':exp,'np':np}
 exec(compile(foliage_ast(artist),str(artist),'exec'),env)
 assert env['leaf_add']==3306 and len(A['leaf_anchor_witnesses'])==6128 and A['leaf_anchor_witnesses']==H['leaf_anchor_witnesses']
 assert A['flower_anchor_witnesses']==origflowers and A['fruit_anchor_witnesses']==origfruit and A['stable_axis_history']==H['stable_axis_history'] and all(orig[o.name]==(o.data.name if o.data else None,o.parent.name if o.parent else None)for o in S.objects if o.name in orig)and len(S.objects)==len(orig)+3306
 A['summary']['real_compound_leaf_count']=6128;A['status']=A['status']+' Distinct provisional living opposite bipinnate foliage source. Original reproductive and terrain retained.'
 A['master']=out.name
 R=dict(scope='Actual standalone native Jac physical foliage stage after actual independent wood stock. Exact original archived source donor XY correction and genuine first leaf timing, 3,306 new opposite source-station bipinnate native actors; original flower/fruit and terrain intact. Actual complete original leaf actor metadata matches historical source; no reproductive or visual acceptance.',actual_native_parent_master_sha256=ms,actual_native_prior_wood_stock_sha256=ss,actual_archived_foliage_artist_sha256=sha(artist),actual_original_leaf_actors=2822,actual_new_leaf_actors=3306,actual_total_leaf_actors=6128,actual_original_first_leafsets_adjusted=env['young_count'],actual_all_original_historical_leaf_metadata_exact=True,actual_original_flower_actors_unchanged=725,actual_original_fruit_actors_unchanged=236,actual_original_actor_data_and_parent_routes_unchanged=True,actual_native_foliage_author_pass=True)
 A['distinct_actual_living_foliage_stage']=R
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False);assert sha(master)==ms
 A['sha256']=sha(out);A['nbytes']=out.stat().st_size;out.with_suffix('.author.json').write_text(json.dumps(A,ensure_ascii=False,indent=2)+'\n')
 (out.parent/'actual-jac-living-foliage-stage-author-receipt.json').write_text(json.dumps(dict(**R,actual_saved_master_sha256=A['sha256'],actual_saved_master_bytes=A['nbytes'],actual_saved_author_sha256=sha(out.with_suffix('.author.json'))),indent=2)+'\n')
if __name__=='__main__':
 p,h,s,o,t=sys.argv[sys.argv.index('--')+1:];main(Path(p).resolve(),h,s,Path(o).resolve(),t)
