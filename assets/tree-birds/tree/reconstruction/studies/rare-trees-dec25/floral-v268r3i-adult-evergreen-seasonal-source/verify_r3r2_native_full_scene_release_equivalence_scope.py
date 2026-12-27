"""Independent actual adult lifecycle stock for R3i53d/R3k. Root only;
read-only reopen, no save/render. Separate from original H3 juvenile guard."""
import argparse,sys,hashlib,json,math
from pathlib import Path
import bpy
from mathutils import Vector,Quaternion
p=argparse.ArgumentParser()
for k in ('engine','input','manifest','author-receipt'):p.add_argument('--'+k,required=True,type=Path)
p.add_argument('--sha256',required=True);p.add_argument('--species',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
ref=json.loads(a.manifest.read_text());assert sha(a.input)==a.sha256 and all(sha(a.engine/n)==h for n,h in ref['prepared_source_sha256'].items())
ar=json.loads(a.author_receipt.read_text());assert ar['sha256']==a.sha256 and ar['source_sha256']==ref['prepared_source_sha256']
sys.path.insert(0,str(a.engine))
from plant_graph import graph
from animation_plan import seasonal_renewal_site,renewal_rows,scale_rows,foliage_turnover_rows,evaluated_scalar_rows,capsule_dehiscence_rows,fruit_maturity_rows
from seasonal_tip_renewal import renewal_branch_plan,leaf_seat_rows,leaf_scale_rows
from organs import adult_annual_foliage_geo,local_anthesis_donor
cfg,axes,sites=graph(a.species);rho=a.species.startswith('rho')
bpy.ops.wm.open_mainfile(filepath=str(a.input),load_ui=False,use_scripts=False);sc=bpy.context.scene
def date(f):
 sc.frame_set(f);bpy.context.view_layer.update();return bpy.context.evaluated_depsgraph_get()
def read_scalar(ob,name,prop):
 return float(ob.modifiers[name][ob[prop]])
# Three actual existing renewal sites spreading across their own original
# spring schedule, preserve real old tissue while new fixed petals expand.
eligible=[(j,s) for j,s in enumerate(sites)if seasonal_renewal_site(s,rho)]
assert len(eligible)==ar['actual_adult_turnover_actors']
choose=[eligible[0],eligible[len(eligible)//2],eligible[-1]]
leaf_rows=[]
for j,s in choose:
 old=sc.objects[f'Evergreen leaf cohort {j:04d}'];new=sc.objects[f'New flush {j:04d}']
 dates=[renewal_rows(s,rho)[3][0],renewal_rows(s,rho)[4][0],720]
 raw=old.data;selected=raw.attributes['native_tissue_selected'].data;threshold=raw.attributes['native_abscission_threshold'].data
 for f in dates:
  dg=date(f);eo=old.evaluated_get(dg);en=new.evaluated_get(dg)
  x=read_scalar(eo,'Adult tissue member senescence','native_member_senescence_socket')
  y=read_scalar(en,'Native spring leaf fixed petiole expansion','native_fixed_renewal_socket')
  assert abs(x-evaluated_scalar_rows(foliage_turnover_rows(s,rho),f))<3e-6 and abs(y-evaluated_scalar_rows(scale_rows(renewal_rows(s,rho)),f))<3e-6
  count=sum(bool(v.value>.5 and x>t.value)for v,t in zip(selected,threshold));assert len(eo.data.vertices)==len(raw.vertices)-count
  src=new.data;pivot=src.attributes['fixed_renewal_leaf_base'].data;mat=en.data.attributes['native_leaf_maturity'].data
  assert len(en.data.vertices)==len(src.vertices) and len(mat)==len(src.vertices)
  err=max((en.data.vertices[i].co-(pivot[i].vector+(v.co-pivot[i].vector)*y)).length for i,v in enumerate(src.vertices));assert err<3e-6
  maturity=max(0.,min(1.,(y-.35)/.65));assert max(abs(v.value-maturity)for v in mat)<3e-6
  if f==720:assert y>.999 and count>0 and len(eo.data.vertices)>0
  leaf_rows.append(dict(site=j,frame=f,actual_old_vertices=len(eo.data.vertices),actual_original_old_vertices=len(raw.vertices),actual_new_growth=y,actual_new_maturity=maturity,actual_new_fixed_pivot_error_m=err))
# Actual native valve and seed fields/geometry for true source capsules.
j,s=next((j,s)for j,s in enumerate(sites)if s['flower'] and s['phase']<.32);ob=sc.objects[f'Fruit capsule {j:04d}'];raw=ob.data
seed=raw.attributes['native_capsule_seed'].data;target=raw.attributes['native_capsule_open_position'].data;delay=raw.attributes['native_valve_open_delay'].data
cap=[]
for f in (550,600,615,650):
 dg=date(f);ev=ob.evaluated_get(dg);w=read_scalar(ev,'Actual capsule valve dehiscence','native_capsule_dehiscence_socket');m=read_scalar(ev,'Actual capsule ripening','native_capsule_maturity_socket')
 assert abs(w-evaluated_scalar_rows(capsule_dehiscence_rows(s,rho),f))<3e-6 and abs(m-evaluated_scalar_rows(fruit_maturity_rows(s,rho),f))<3e-6
 removed=[i for i,v in enumerate(seed)if w>.90 and v.value>.5];kept=[i for i in range(len(raw.vertices))if i not in set(removed)]
 assert len(ev.data.vertices)==len(kept);err=0.;motion=0.
 for n,i in enumerate(kept):
  t=max(0.,min(1.,(w-delay[i].value)/(1-delay[i].value)));q=raw.vertices[i].co+(target[i].vector-raw.vertices[i].co)*t
  err=max(err,(ev.data.vertices[n].co-q).length);motion=max(motion,(q-raw.vertices[i].co).length)
 assert err<4e-6
 cap.append(dict(frame=f,actual_capsule_maturity=m,actual_dehiscence=w,actual_seed_vertices_removed=len(removed),actual_valve_displacement_m=motion,actual_native_coordinate_error_m=err))
assert max(x['actual_valve_displacement_m']for x in cap)>.001 and max(x['actual_seed_vertices_removed']for x in cap)>0
# Exactly four real new distal extension curves and 16 fixed petiole leaves.
plan=renewal_branch_plan(axes,sites,rho);assert sc['adult_live_renewal_extension_count']==len(plan)==4 and sc['adult_live_renewal_individual_leaf_count']==16
tip=[]
for f in (115,480,720):
 dg=date(f)
 for branch,members in plan:
  ob=next(x for x in sc.objects if x.get('adult_renewal_extension') and x['axis_id']==branch.id)
  assert ob['real_existing_host_axis']==branch.parent and len(ob.data.splines[0].points)==len(branch.points)
  assert max(math.dist(tuple(v.co)[:3],q)for v,q in zip(ob.data.splines[0].points,branch.points))<3e-6
  for k,m in enumerate(members):
   leaf=sc.objects[f'Adult true new branch tip leaf {branch.id:04d}-{k:02d}'];ev=leaf.evaluated_get(dg);g=read_scalar(ev,'Native spring leaf fixed petiole expansion','native_fixed_renewal_socket')
   assert abs(g-evaluated_scalar_rows(scale_rows(leaf_scale_rows(m)),f))<3e-6
   assert leaf.parent.get('adult_renewal_extension_id')==branch.id
   radial=leaf.parent.rotation_quaternion@Vector((math.cos(m['azimuth']),math.sin(m['azimuth']),0.));seat=Vector(m['point'])+radial*dict(leaf_seat_rows(branch,m))[f]
   assert (leaf.parent.location-seat).length<3e-6
   if f==115:assert ob.hide_render and leaf.hide_render
   if f==720:assert not ob.hide_render and not leaf.hide_render and g>.999
   tip.append(dict(frame=f,axis=branch.id,member=k,actual_leaf_growth=g))
# Independent actual source-member visibility transition and final physical
# terrain contact, every selected last source donor represented once.
falls=ar['actual_original_member_fall_receipts'];assert len(falls)==16
# Independent exact FULL-scene actual release geometry from the same donor
# actors. Test isolated capture's stored native transform/geometry against
# the reopened complete scene; no source proxy or previous receipt alone.
M={ma.name:i for i,ma in enumerate(sc.objects['Open flower %04d'%next(j for j,s in enumerate(sites)if s['flower'])].data.materials)}
donors={}
for v in range(8):
 donors['leaf',v]=adult_annual_foliage_geo(rho,cfg,v,M)[0]
 donors['corolla',v]=local_anthesis_donor(cfg,v,rho,M)
release_equivalence=[]
def actual_fc(o,path,index,f):
 fc=next(x for x in o.animation_data.action.fcurves if x.data_path==path and x.array_index==index)
 return float(fc.evaluate(f))
for drop in sorted({x['actual_detachment_frame'] for x in falls}):
 for f in (drop-1,drop):
  dg=date(f)
  for x in (q for q in falls if q['actual_detachment_frame']==drop):
   j=x['source_site_id'];prefix='Detached evergreen leaf ' if x['kind']=='leaf' else 'Detached flower actual member '
   ob=sc.objects[prefix+f'{j:04d}'];assert len(ob.data.vertices)==x['actual_original_donor_vertices'] and len(ob.data.polygons)==x['actual_original_donor_faces']
   assert ob['actual_release_frame']==drop and ob.hide_render==(f<drop)
   srcob=sc.objects[('Evergreen leaf cohort ' if x['kind']=='leaf' else 'Open flower ')+f'{j:04d}']
   donor=donors[x['kind'],sites[j]['variant']];indices=donor.senescence_members[x['member_index']][0]
   ev=srcob.evaluated_get(dg)
   if f==drop-1:
    assert len(ev.data.vertices)==len(donor.v) and len(indices)==len(ob.data.vertices)
    actual_scale=ev.matrix_world.to_scale()
    location=Vector(tuple(actual_fc(ob,'location',k,f)for k in range(3)))
    rotation=Quaternion(tuple(actual_fc(ob,'rotation_quaternion',k,f)for k in range(4))).normalized()
    err=max((location+rotation@Vector(tuple(v.co[k]*actual_scale[k]for k in range(3)))-(ev.matrix_world@ev.data.vertices[i].co)).length for v,i in zip(ob.data.vertices,indices))
    assert err<5e-6
    release_equivalence.append(dict(site=j,kind=x['kind'],actual_native_full_scene_release_vertex_error_m=err,actual_original_member_vertices=len(indices)))
   else:assert len(ev.data.vertices)<=len(donor.v)-len(indices)
dg=date(720);soil=sc.objects['Rooted terrain • shade soil'].evaluated_get(dg);inv=soil.matrix_world.inverted();direction=(inv.to_3x3()@Vector((0,0,-1))).normalized();landing=[]
for x in falls:
 j=x['source_site_id'];prefix='Detached evergreen leaf ' if x['kind']=='leaf' else 'Detached flower actual member ';ob=sc.objects[prefix+f'{j:04d}'];gaps=[]
 for v in ob.data.vertices:
  q=ob.matrix_world@v.co;hit,r,normal,index=soil.ray_cast(inv@Vector((q.x,q.y,20)),direction);assert hit;gaps.append(q.z-(soil.matrix_world@r).z)
 assert .00008<=min(gaps)<=.00025
 landing.append(dict(site=j,kind=x['kind'],actual_native_final_grade_margin_m=min(gaps)))
assert sha(a.input)==a.sha256
print('NATIVE_REOPEN_VERIFIED '+json.dumps(dict(species=a.species,sha256=a.sha256,actual_native_old_new_leaf=leaf_rows,actual_native_capsule=cap,actual_native_tip_renewal=tip,actual_native_original_member_landings=landing,actual_full_scene_original_member_release_equivalence=release_equivalence,source_sha256=ref['prepared_source_sha256'],scope='Read-only actual native adult lifecycle; no visual acceptance'),sort_keys=True),flush=True)
