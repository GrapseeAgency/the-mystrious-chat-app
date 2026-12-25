"""Distinct actual native f43 point/bounding diagnostic after rejected D6
whole-tree optical scope. Reads exact same clean master; no render, save,
geometry modification, or camera creation. Reports point categories and the
failed camera calculation, not a revised image/looser threshold.
"""
import sys,math,json,hashlib,importlib.util,collections
from pathlib import Path
from mathutils import Vector
import bpy
sys.dont_write_bytecode=True
def H(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
base,out=map(Path,sys.argv[sys.argv.index('--')+1:]);assert not out.exists()
master=Path(bpy.data.filepath);assert H(master)=='75f55f54c78a41205260a0ea5c50411d2d81484c6c42445ad9ccc83493bebb0c'and master.stat().st_size==24272503
planpath=base/'d6-young-structural-scout-v1/visual-plan.json';assert H(planpath)=='07e3859930754964a94da12b1622dde73d2f75e26e3fe11c917a7de99ad01c61'
P=json.loads(planpath.read_text());spec=P['source'];assert P['shots']['young-visible-whole-f43']['frame']==43
for p,h in P['provenance'].items():assert H(base/p)==h
for p,h in P['code'].items():assert H(planpath.parent/p)==h
failed=base/'colorado-blue-spruce/native-structural-scout-d6/young-visible-whole-f43/native.log';assert H(failed)=='8b362a8af0e72f3b238ffd51a23b1210a0618da0775cdd0d164ebab89c7be70f'
assert 'AssertionError' in failed.read_text() and not list(failed.parent.glob('*.png'))
F=load('framing',base/'eucalyptus-e2-structural-scout-portable-v2/structural_close_framing_portable.py')
Y=load('exact_D6_rejected_source',planpath.parent/'spruce_d6_young_optics.py')
expected=json.loads((base/spec['expected_geometry']).read_text());authority=json.loads((base/spec['juvenile_reopen']).read_text())
assert authority['native_sha256']==H(master)
S,dg=F.setframe(bpy,43);original=S.camera;dp,lp,bp,needle=Y.direct(bpy,F,authority)
ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'];rig={int(x['native_axis_id']):x for x in S.objects if 'native_axis_id'in x}
basepoint=rig[0].evaluated_get(dg).matrix_world.translation;soil=F.ground_z(ground,basepoint.x,basepoint.y);age=needle['age_years'];wood=bpy.data.objects['Wood continuous bole · shared annual rings']
def bounds(points):
    if not points:return None
    return [[min(q[k]for q in points)for k in range(3)],[max(q[k]for q in points)for k in range(3)]]
def radius(p):return math.hypot(p.x-basepoint.x,p.y-basepoint.y)
groups={'trunk':[],'root_axes':[],'other_wood':[],'direct_needles':dp,'linked_sprays':lp,'buds':bp};group_heights={k:[]for k in ('trunk','root_axes','other_wood')};rows=[]
def add(o,kind,i=None):
    pts=F.worldpts(o,dg);v=[]
    for p in pts:
        if p.z<=soil-.08:continue
        h=p.z-F.ground_z(ground,p.x,p.y)
        if h>=-.0015:v.append((p,float(h)))
    groups[kind].extend(p for p,h in v);group_heights[kind].extend(v)
    row=dict(source_native_object=o.name,source_axis=i,kind=kind,actual_total_points=len(pts),actual_world_bounds=bounds(pts),exact_failed_fit_eligible_points=len(v),actual_failed_fit_eligible_bounds=bounds([p for p,h in v]))
    row['above_actual_grade_thresholds']=[dict(physical_height_m=t,count=sum(h>=t for p,h in v),max_horizontal_radius_m=max((radius(p)for p,h in v if h>=t),default=0.),world_bounds=bounds([p for p,h in v if h>=t]))for t in (-.0015,0.,.0005,.0015,.003,.005,.010)]
    if v:
        q,h=max(v,key=lambda x:radius(x[0]));row['actual_widest_point_m']=list(q);row['actual_grade_at_widest_point_m']=q.z-h;row['actual_height_over_grade_at_widest_point_m']=h
    rows.append(row)
add(wood,'trunk')
for o in S.objects:
    if o==wood or not o.name.startswith('Wood ')or o.hide_render or o.parent is None or 'native_axis_id'not in o.parent:continue
    i=int(o.parent['native_axis_id']);q=expected['source_rig_ancestry'][str(i)]
    if float(q[1])>=age or o.evaluated_get(dg).hide_render:continue
    add(o,'root_axes'if i in range(32,39)else 'other_wood',i)
plant=sum(groups.values(),[]);assert plant and S.camera==original
top=max(p.z for p in plant);old=next(q for q in authority['actual_blue_spruce_early_source_observations']if q['frame']==43);tip=old['actual_live_leader_tip_height_m'];assert top>tip-.025 and top<tip+.18
az=expected['branch_source']['root_azimuth']+.92;direction=Vector((math.cos(az),math.sin(az),0));aim=F.vmean([Vector((basepoint.x,basepoint.y,soil)),Vector((basepoint.x,basepoint.y,top))]);dist=max(1.10,3.1*(top-soil));eye=aim+direction*dist+Vector((0,0,.35*dist))
basis=(aim-eye).to_track_quat('-Z','Y').to_matrix();right=basis.col[0];up=basis.col[1]
gp=[Vector((basepoint.x+x,basepoint.y+y,F.ground_z(ground,basepoint.x+x,basepoint.y+y)))for x,y in ((-.08,-.08),(-.08,.08),(.08,-.08),(.08,.08))]
def sizing(pts):
    xx=[float((p-aim).dot(right))for p in pts];yy=[float((p-aim).dot(up))for p in pts]
    aspect=432/832;span=max(.23,(max(yy)-min(yy))*1.20,(max(xx)-min(xx))*1.20/aspect)
    return dict(raw_projection_bounds_m=[min(xx),max(xx),min(yy),max(yy)],orthographic_scale_m=span)
allfit=sizing(plant+gp);sc=allfit['orthographic_scale_m'];ys=[float((p-aim).dot(up))for p in plant];frac=(max(ys)-min(ys))/sc
summary={k:dict(actual_count=len(v),actual_world_bounds=bounds(v),actual_radius_m=max((radius(p)for p in v),default=0.),projected=sizing(v)if v else None)for k,v in groups.items()}
candidates={}
for t in (-.0015,0.,.0005,.0015,.003,.005,.010):
    q=[p for v in group_heights.values()for p,h in v if h>=t]+dp+lp+bp
    k=sizing(q+gp);yy=[float((p-aim).dot(up))for p in q]
    candidates[str(t)]=dict(k,actual_selected_plant_vertical_fraction=(max(yy)-min(yy))/k['orthographic_scale_m'],actual_points=len(q))
# No changed camera, no image, no save: source age is reset to original
# frame if necessary only in this disposable process.
result=dict(scope='Read-only actual native failed f43 camera bounding diagnosis; no new image/author/save or changed acceptance threshold.',source_native_sha256=H(master),failed_scope_log_sha256=H(failed),source_frame=43,source_clock_age_years=age,source_day=needle['local_day'],same_actual_needle_seat_proof=needle,actual_original_camera_unchanged=S.camera==original,actual_plant_top_m=top,actual_plant_base_grade_m=soil,actual_group_summary=summary,actual_wood_object_census=rows,exact_failed_fit_projection=allfit,exact_failed_fit_actual_vertical_fraction=frac,original_failure_factual=not(frac>.45 and sc<1.45),physical_grade_sensitivity_candidates=candidates)
assert result['original_failure_factual'] and H(master)==result['source_native_sha256']
with out.open('x')as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
