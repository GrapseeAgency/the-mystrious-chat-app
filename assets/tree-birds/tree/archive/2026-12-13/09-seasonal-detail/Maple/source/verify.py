"""Read this saved, script-free model through the Blender 4.3 dependency graph.
Use: blender -b -t 2 --disable-autoexec Maple-Turning-Edge.blend --python-exit-code 2 -P source/verify.py -- checks"""
from pathlib import Path
import sys,bpy,json,math,hashlib,numpy as np
from mathutils.kdtree import KDTree
from collections import Counter
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
D=bpy.data;C=D.collections;s=bpy.context.scene;g=bpy.context.evaluated_depsgraph_get()
W={o['source_organ_id']:o for o in C['Source woody axes'].objects}
B=next(o for o in s.objects if o.name.startswith('Acer | young leaf pairs'))
Y=list(C['Editable leaf organs'].objects)
L=next(o for o in s.objects if o.name.startswith('Cambium | fluted collar'))
r=W[s['tree_root_id']]
v0=min((o for o in W.values() if o['source_parent_id'] and o['attachment_along']<.999),key=lambda o:o['spring_frame'])
assert s.frame_end==2772 and s.frame_start==1 and s.camera.name.startswith('F ·')
assert len(W)==2889 and len(Y)==3678 and len(B.data.vertices)%2==0
assert not [f for f in bpy.utils.blend_paths(absolute=False,packed=False,local=True) if f]
assert not [i for i in D.texts if i.use_module]
notes=json.loads(next(t for t in D.texts if t.name.startswith('First forks')).as_string())
assert len(notes['pairs'])==len(B.data.vertices)==s['young_blades']
assert all(notes['pairs'][i][1:3]==notes['pairs'][i+1][1:3]and notes['pairs'][i][3]==-notes['pairs'][i+1][3] for i in range(0,len(notes['pairs']),2))
for k,o in W.items():
    p=o['source_parent_id']
    assert (not p or W[p]['tip_frame']<=o['spring_frame'])and o['spring_frame']<o['tip_frame']
    assert all(name in o.data.shape_keys.key_blocks for name in ('In the bud','First-year wood','Annual cambium'))
def xyz(ob):
    me=ob.evaluated_get(g).data
    a=np.empty(len(me.vertices)*3,dtype='f');me.vertices.foreach_get('co',a)
    return a.reshape((-1,3))+np.array(ob.location)
def dia(o):
    r=xyz(o)[:16]
    return round(float(np.linalg.norm(r[:8]-r[8:16],axis=1).mean()*1000),4)
def mantle(o):
    if o.hide_render:return 0.
    r=xyz(o)[:76]
    return round(float(np.linalg.norm(r-r.mean(0),axis=1).mean()*2000),4)
def nub(segs):
    # The actual midline joins retain each original attachment fraction.
    # Report distance to the corresponding parent's centreline, not a
    # silhouette test or a blanket assertion of watertight intersections.
    v={k:xyz(W[k]).reshape(-1,16,3).mean(1) for k in segs}
    gaps=[];hr=[]
    for k in segs:
        p=W[k]['source_parent_id'];hr.append(v[k][-1,2])
        if not p:continue
        assert p in v
        t=W[k]['attachment_along']
        gap=np.linalg.norm(v[k][0]-(v[p][0]*(1-t)+v[p][-1]*t))
        gaps.append(gap)
    return dict(tallest_early_wood_tip_m=round(float(max(hr)),5),join_offset_median_mm=round(float(np.median(gaps)*1000),5),join_offset_max_mm=round(float(max(gaps)*1000),5))
# This copy exposes coordinates after wind and before instancing. It is never saved.
tmp=B.copy();s.collection.objects.link(tmp);tmp.modifiers.remove(tmp.modifiers[-1])
bpy.context.view_layer.update()
report={};anchors={};loads={};continuity=[];travellers=[];kinematics=[]
scales=[x for x in s.objects if x.name.startswith('Winter bud |')]
assert len(scales)==s['tip_scales']
field=next(o for o in s.objects if o.name.startswith('Acer | higher resolution sway'))
assert B.modifiers[0].type=='NODES' and B.modifiers[1].type=='LATTICE'
assert s['active_extension_count']>=8 and s['travelling_petiole_bases']>80
whip=W['ecd5b1a03671dc3cb0d2357f']
def profile(ob):
    V=xyz(ob).reshape(-1,16,3)
    z=V.mean(1);rad=np.linalg.norm(V-z[:,None],axis=2).mean(axis=1)
    return z,rad
def tissue(points,indices):
    # Compare each petiole with actual wind-evaluated wood at its recorded
    # parent, not just with the matching point on the geometry-nodes field.
    tri={};out=[];errors=[]
    for i in indices:
        p=points[i];k=notes['pairs'][i][1];axis=W[k]
        assert not axis.hide_render and axis['spring_frame']<=f and B.data.attributes['first_flush'].data[i].value+1800<f
        if k not in tri:tri[k]=profile(axis)
        c,r=tri[k];q=c[1:]-c[:-1]
        t=(((p-c[:-1])*q).sum(1)/np.maximum((q*q).sum(1),1.e-14)).clip(0,1)
        delta=np.linalg.norm(p-c[:-1]-t[:,None]*q,axis=1)
        j=int(np.argmin(delta));r1=r[j]+t[j]*(r[j+1]-r[j])
        gap=max(0.,delta[j]-r1)
        errors.append(gap)
        if gap>.00025:out.append((k,i,gap))
    return dict(max_beyond_mean_radius_mm=round(float(1000*max(errors)),5),over_025mm=len(out),n=len(indices))

for f in [1,4,8,14,21,31,45,51,82,110,118,122,128,130,145,172,197,270,365,545,688,707,725,735,744,748,752,756,760,764,768,905,915,1081,1240,1255,1260,1440,1610,1620,1669,1735,1748,1749,1788,1801,2003,2190,2377,2552,2570,2596,2601,2609,2615,2645,2669]:
    s.frame_set(f)
    live={k for k,o in W.items()if not o.hide_render}
    tips=live-{W[k]['source_parent_id']for k in live}
    assert live=={k for k,o in W.items() if not o.hide_viewport}
    assert all(not W[k]['source_parent_id'] or W[k]['source_parent_id'] in live for k in live)
    blades=np.asarray([item.matrix_world.translation[:]for item in g.object_instances if item.is_instance and item.object.name.startswith('Leaf ·')],dtype='f').reshape(-1,3)
    garden=dict(visible_source_segments=len(live),terminal_source_segments=len(tips),visible_framework_side_starts=sum(1 for k in live if W[k]['source_parent_id']and W[k]['attachment_along']<.999 and W[k]['shoot_kind']=='framework'),root_wood_mm=dia(r),first_low_side_branch_mm=dia(v0),basal_mantle_mm=mantle(L),generated_blades_above_10cm=int((blades[:,2]>.10).sum()),generated_leaves_at_or_below_10cm=int((blades[:,2]<=.10).sum()),original_visible_leaf_objects=sum(1 for o in Y if not o.hide_render and o.scale.length>.00001))
    if f in (1,8,31,82,172,365,545,688,707,725,735,744,748,752,756,760,764,768,905,915,1081,1240,1255,1260,1440,1610,1620,1748,1801):garden.update(nub(live))
    if f in (1,14,31,172,365,545,725,735,744,748,752,756,760,764,768,905,915,1081,1240,1255,1260,1440,1610,1620):
        pt=xyz(tmp);kd=KDTree(len(pt))
        for i,v in enumerate(pt):kd.insert(v,i)
        kd.balance()
        err=np.array([kd.find(v)[2] for v in blades if v[2]>.10])
        anchors[f]=dict(count=len(err),unmatched_over_10um=int((err>.00001).sum()),worst_um=round(float(err.max()*1000000),6))
        hits=[kd.find(v)[1] for v in blades if v[2]>.10]
        loads[f]=tissue(pt,hits)
        moving_hits=[i for i in hits if W[notes['pairs'][i][1]]['tip_frame']>f]
        if moving_hits:
            z=tissue(pt,moving_hits)
            travellers.append(dict(frame=f,**z))
        if f in (1,725,744,752,760,768,905,1260,1610):
            bud_dist=[]
            for q in scales:
                if q.hide_render:continue
                parent=W[q['axis']];assert not parent.hide_render
                tip=profile(parent)[0][-1]
                ob=q.evaluated_get(g)
                verts=np.array([tuple(ob.matrix_world@v.co) for v in ob.data.vertices[:7]])
                bud_dist.append(float(np.linalg.norm(verts.mean(0)-tip)*1000))
            if bud_dist:continuity.append(dict(frame=f,buds=len(bud_dist),max_first_bract_mm=max(bud_dist)))
    if f in (760,1260,1801,2596):
        c,r1=profile(whip)
        wing=dict(basal_mm=round(float(r1[0]*2000),5),tip_mm=round(float(r1[-1]*2000),5),smallest_mm=round(float(r1.min()*2000),5))
        garden['long_shoot_diameters']=wing
        print('LONG SHOOT',f,wing,loads.get(f),flush=True)
    q=field.data.shape_keys.key_blocks
    kinematics.append(dict(frame=f,lift=q[10].value,wave=q[11].value,reply=q[12].value,root_mm=(profile(r)[0][0]*1000).tolist(),tip_m=profile(whip)[0][-1].tolist() if not whip.hide_render else None))
    report[f]=garden
    print('OBS',f,len(live),garden['root_wood_mm'],garden['first_low_side_branch_mm'],garden['generated_blades_above_10cm'],garden.get('tallest_early_wood_tip_m'),garden.get('join_offset_max_mm'),anchors.get(f),flush=True)
bpy.data.objects.remove(tmp,do_unlink=True)
checks=dict(moving_bases=s['travelling_petiole_bases'],active_extensions=s['active_extension_count'],folded_buds=s['tip_scales'],leaf_travel=travellers,branch_motion=kinematics,bud_alignment=continuity,sha256=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),frame_range=[s.frame_start,s.frame_end],fps=s.render.fps,external_assets_needed=0,verified_parent_schedules=len(W),source_segment_types=dict(Counter(o['shoot_kind']for o in W.values())),young_sites=len(B.data.vertices)//2,leaf_stations=len(B.data.vertices),frames=report,young_attachment=anchors,contact_with_parent=loads,supported_shoots=s['supported_axes'],method='Visible source segments count the original 2,889 woody meshes only, not later annual extensions. A side start is one framework attachment <0.999 of its parent. Diameters from opposing vertices of the first 16-sided ring; mantle is twice the mean radius at the collar. Generated counts separate from the original individual leaf objects. Attachments compare generated blade origins above 10 cm to wind-evaluated station vertices. Join offsets are centre distances, not surface gaps.')
(out/'growth.json').write_text(json.dumps(checks,indent=2))
assert all(i['unmatched_over_10um']==0 for i in anchors.values())
assert report[1]['visible_framework_side_starts']==2 and report[1]['root_wood_mm']<7.
assert report[1801]['visible_source_segments']==2889
for a,b in zip(report.values(),list(report.values())[1:]):
    assert b['visible_source_segments']>=a['visible_source_segments']
    assert b['root_wood_mm']>=a['root_wood_mm']-.05
assert report[760]['long_shoot_diameters']['smallest_mm']>1.25
assert report[2596]['basal_mantle_mm']>365
assert report[128]['generated_blades_above_10cm']==0 and report[2645]['generated_blades_above_10cm']==0
assert report[172]['generated_blades_above_10cm']>20 and report[2669]['generated_blades_above_10cm']>1000
print('CONTACTS',loads,flush=True)
assert len(travellers)>3 and all(row['over_025mm']==0 for row in travellers)
assert max(x['max_first_bract_mm'] for x in continuity)<3.5
print('PASS',len(report),sum(i['count'] for i in anchors.values()))

