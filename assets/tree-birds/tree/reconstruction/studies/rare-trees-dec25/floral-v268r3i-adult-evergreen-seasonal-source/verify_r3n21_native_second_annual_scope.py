"""Read-only actual independent native source second-year cohort proof.
Separate actual new site geometry, first old actors remain hidden, old dry
fruit persists independently; root-only authorized native invocation."""
import argparse,hashlib,json,sys,math
from pathlib import Path
import bpy
from mathutils import Vector,Euler
p=argparse.ArgumentParser()
for k in ('engine','input','manifest'):p.add_argument('--'+k,type=Path,required=True)
p.add_argument('--sha256',required=True);p.add_argument('--species',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
def sha(f):
 with f.open('rb')as x:return hashlib.file_digest(x,'sha256').hexdigest()
ref=json.loads(a.manifest.read_text());assert sha(a.input)==a.sha256 and all(sha(a.engine/n)==h for n,h in ref['prepared_source_sha256'].items())
sys.path.insert(0,str(a.engine))
from plant_graph import graph
from animation_plan import second_year_reproductive_plan,scale_rows,evaluated_scalar_rows
from organs import foliage_geo,second_year_branchlet_geo
import re
M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.engine/'author.py').read_text()))}
cfg,axes,sites=graph(a.species);rho=a.species.startswith('rho')
bpy.ops.wm.open_mainfile(filepath=str(a.input),load_ui=False,use_scripts=False);sc=bpy.context.scene
plans={i:second_year_reproductive_plan(i,s,rho)for i,s in enumerate(sites)if s['flower']}
selected={i for i,x in plans.items()if x['selected']};fruit={i for i in plans if sites[i]['phase']<.32}
assert not selected&fruit and sc['actual_second_year_reproductive_branchlets']==len(selected)==sc['actual_second_year_new_flower_sites'] and sc['actual_second_year_new_vegetative_leaf_sites']==2*len(selected)
actual_stems={int(o.name.split()[-1]):o for o in sc.objects if o.name.startswith('Second annual living reproductive branchlet ')}
actual_buds={int(o.name.split()[-1]):o for o in sc.objects if o.name.startswith('Second annual actual new bud ')}
actual_flower={int(o.name.split()[-1]):o for o in sc.objects if o.name.startswith('Second annual actual new flower ')}
assert set(actual_stems)==set(actual_buds)==set(actual_flower)==selected
prototypes={}
for v in range(8):
 old,L=foliage_geo(rho,cfg,v,M);g,tip,tan,leaves=second_year_branchlet_geo(rho,cfg,v,M)
 prototypes[v]=(L,g,tip,tan,leaves)
rows=[];direct=[]
for i in sorted(selected):
 s=sites[i];L,g,tip,tan,leaves=prototypes[s['variant']];base=Vector((0,0,L*.975))
 ob=actual_stems[i];fl=actual_flower[i];old=sc.objects[f'Open flower {i:04d}']
 assert ob.parent==fl.parent==old.parent and (ob.location-base).length<3e-6 and (fl.location-(base+Vector(tip))).length<3e-6
 assert (fl.location-old.location).length>.045 and len(ob.data.vertices)==len(g.v) and len(ob.data.polygons)==len(g.f)
 orient=Vector((0,0,1)).rotation_difference(Vector(tan).normalized())
 if not rho:
  phase=s['phase'];orient=orient@Euler((.16*math.sin(phase*math.tau),.32*math.cos(phase*math.tau),phase*math.tau),'XYZ').to_quaternion()
 assert abs(fl.rotation_quaternion.dot(orient))>.999999
 if s['variant'] not in [q['variant']for q in direct]:
  err=max((v.co-Vector(q)).length for v,q in zip(ob.data.vertices,g.v));assert err<3e-6;direct.append(dict(variant=s['variant'],actual_new_native_stem_vertex_error_m=err,actual_new_old_flower_separation_m=(fl.location-old.location).length))
 for j,(q,t,r,az,v) in enumerate(leaves):
  leaf=sc.objects[f'Second annual separate new leaf {i:04d}-{j:02d}'];assert leaf.parent==ob.parent
  rot=Vector((0,0,1)).rotation_difference(Vector(t).normalized());radial=rot@Vector((math.cos(az),math.sin(az),0.));seat=base+Vector(q)+radial*(r*.78)
  assert (leaf.location-seat).length<3e-6 and leaf.get('original_individual_petiole_expansion')
for f in (115,720):
 sc.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 if f==115:
  assert all(o.hide_render for o in actual_stems.values()) and all(o.hide_render for o in actual_flower.values())
 else:
  assert all(not o.hide_render and o.scale.x>.999 for o in actual_stems.values())
  assert all(sc.objects[f'Open flower {i:04d}'].hide_render for i in plans)
  assert all(not actual_flower[i].hide_render and actual_flower[i].scale.x>.90 for i in selected)
  assert all(not sc.objects[f'Fruit capsule {i:04d}'].hide_render and sc.objects[f'Fruit capsule {i:04d}'].scale.x>.999 for i in fruit)
  chosen=sorted(selected)[::max(1,len(selected)//8)];actual_native_seats=[]
  for i in chosen:
   for j in (0,1):
    ob=sc.objects[f'Second annual separate new leaf {i:04d}-{j:02d}'];ev=ob.evaluated_get(dg);mod=ev.modifiers['Native spring leaf fixed petiole expansion'];w=float(mod[ob['native_fixed_renewal_socket']]);attr=ev.data.attributes['native_leaf_maturity'].data
    assert not ob.hide_render and w>.999 and min(v.value for v in attr)>.999
    stem=actual_stems[i].evaluated_get(dg);inverse=stem.matrix_world.inverted()
    seat=inverse@ob.matrix_world.translation;direction=(inverse.to_3x3()@(ob.matrix_world.to_3x3()@Vector((1,0,0)))).normalized()
    hit,q,n,index=stem.ray_cast(seat,direction,distance=.004);assert hit
    gap=(q-seat).length;assert 0<=gap<.0015
    actual_native_seats.append(dict(site=i,leaf=j,actual_petiole_bark_ray_depth_m=gap))
  rows.append(dict(frame=f,actual_new_visible_second_year_flower_count=len(selected),actual_previous_flower_actor_visible_count=0,actual_old_persistent_capsule_count=len(fruit),actual_new_leaf_stem_seats=actual_native_seats))
assert sha(a.input)==a.sha256
print('NATIVE_REOPEN_VERIFIED '+json.dumps(dict(species=a.species,sha256=a.sha256,actual_new_source_site_count=len(selected),actual_separate_leaf_count=2*len(selected),actual_old_persistent_capsules=len(fruit),actual_distinct_native_donor_variants=direct,actual_native_season_states=rows,source_sha256=ref['prepared_source_sha256'],scope='Read-only actual independent second annual reproductive source cohort; visual acceptance separate.'),sort_keys=True),flush=True)
