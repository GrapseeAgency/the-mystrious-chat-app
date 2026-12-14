"""Open the saved One Bark scene in native Blender, no script autoexecution.
Per-frame checks on the original fruit sites and the individual released keys.
"""
import bpy, math, json, sys, hashlib
from pathlib import Path
import numpy as np
D=bpy.data
s=bpy.context.scene;g=bpy.context.evaluated_depsgraph_get()
d=Path(sys.argv[sys.argv.index('--')+1]);d.mkdir(exist_ok=True,parents=True)
h=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()
memo=json.loads(D.texts['Keys | bloom and release ledger'].as_string())
bending=json.loads(D.texts['Keys | shaded branch map'].as_string())
wood=D.objects['Wood 4573d88e6921806c6e4a13e6']
sites=memo['sites'];launches=[p for row in sites for p in row['launches']]
anchor=D.objects['The original 15 | moving leaf axils']
samaras=D.objects['Kaede | paired samaras']
assert samaras['annual_source_action'] in D.actions
assert len(launches)==s['wing_flight_count']==90
assert len(sites)==s['flower_sites']==15
assert sum(r['n']for r in sites)==s['bloom_count']
def xyz(o):
    o=o.evaluated_get(g);m=o.data
    P=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',P);M=np.array(o.matrix_world)
    return P.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def point(o):return np.array(o.evaluated_get(g).matrix_world.translation)
def coords(o,name):
    p=o.data.shape_keys.key_blocks[name].data;v=np.empty(len(p)*3,'f');p.foreach_get('co',v);return v.reshape(-1,3)
prev=coords(samaras,1).reshape(-1,263,3)
bas=coords(samaras,0).reshape(-1,263,3)
match=[]
for rec in sites:
    j=rec['site'];S=prev[j,50:55].mean(0)
    assert 10<=len(rec['flowers'])<=14 and sum(r['fertile'] for r in rec['flowers'])==3
    assert len(rec['launches'])==6 and all(D.objects[x['name']]['source_first_vertex']==x['source_vertex']for x in rec['launches'])
    assert np.linalg.norm(bas[j][0]-np.array(anchor.data.vertices[j].co))<1.e-6
    for p in rec['launches']:
        o=D.objects[p['name']];ix=p['source_vertex']-263*j
        assert ix in [55,159]
        delta=np.abs(coords(o,'Basis')+S-prev[j,ix:ix+104])
        match.append(float(delta.max()*1.e6))
assert max(match)<1.
watch=D.objects['Q · One wing to the grass']; wing=D.objects[s['follow_key']]
focus=[];apex=[];landing_t=s['follow_landing'];release_t=s['follow_launch']
frames={};origins=[];centres=[];dep=[];free=[];landing=[]
touches=set()
for t in sorted({release_t,round(release_t+(landing_t-release_t)*.5),landing_t,2470,2477,2486,2493,2499,2511,2531,2561,2574,2608,2624,2630,2645,2666,2693}|{r['t']for r in launches}):
    s.frame_set(t);A=xyz(anchor);H=xyz(samaras).reshape(-1,263,3)
    if release_t<=t<=landing_t:
        ev=watch.evaluated_get(g)
        delta=np.array(ev.matrix_world.inverted()@wing.evaluated_get(g).matrix_world.translation)
        focus.append(dict(frame=t,object_in_camera_space_m=delta.tolist()))
        assert abs(delta[0])<.03 and abs(delta[1])<.03 and -.21<delta[2]<-.145
    axis=xyz(wood).reshape(-1,16,3).mean(1);cp=axis[-1]-axis[0]
    bow=np.linalg.norm(np.cross(axis-axis[0],cp),axis=1)/np.linalg.norm(cp)
    current=dict(anchored_stalks=0,visible_florets=0,attached_wings=0,free_wings=0,released=0,landed=0,source_shoot_bend_mm=float(bow.max()*1000))
    for rec in sites:
        j=rec['site'];stem=D.objects[rec['stem']]
        if not stem.hide_render:
            current['anchored_stalks']+=1
            p=xyz(stem)[:5].mean(0)
            origins.append(float(np.linalg.norm(A[j]-p)*1000))
            centres.append(float(np.linalg.norm(A[j]-H[j].mean(0))*1000))
        for flower in rec['flowers']:
            ob=D.objects[flower['floret']]
            if not ob.hide_render:current['visible_florets']+=1
        for w in rec['launches']:
            ob=D.objects[w['name']]
            if ob.hide_render:continue
            target=D.objects[ob['parent_stigma']];q=point(ob);base=point(target)
            if ob.constraints[0].influence>.5:
                current['attached_wings']+=1
                dep.append(float(np.linalg.norm(q-base)*1000))
            else:
                current['free_wings']+=1
                if w['t']==t: 
                    current['released']+=1;free.append(float(np.linalg.norm(q-base)*1000))
                if t>=w['t']+w['duration']:
                    current['landed']+=1
                    if w['name']not in touches:
                        landing.append(float(q[2]*1000));touches.add(w['name'])
    print('BLOOM',t,*current.values(),flush=True);frames[t]=current
note=dict(master_sha256=h,tracked_wing=wing.name,launch=release_t,landing=landing_t,optical_checks=focus,scope='Timings and attachment coordinates pulled from native geometry. This inherited audit checks origin heights only. See ground.json for surface checks against the actual moss bed.',
    original_pairs=len(sites),cohort_flowers=s['bloom_count'],loose_wings=len(launches),blade_coordinate_readbacks=len(match),worst_micrometre_difference=max(match),
    flower_stalk_seating_max_mm=max(origins),former_origins_max_mm=max(centres),attached_key_offset_max_mm=max(dep),release_offsets=len(free),
    largest_departure_residual_mm=max(free),landings=len(landing),lowest_origin_mm=min(landing),highest_origin_mm=max(landing),samples=frames)
(d/'flight.json').write_text(json.dumps(note,indent=2))
assert frames[2486]['visible_florets']==frames[2666]['visible_florets']==s['bloom_count']
assert frames[2561]['attached_wings']==90 and frames[2624]['landed']==90 and frames[2645]['visible_florets']==0
assert len(free)==len(landing)==90 and min(landing)>2. and max(landing)<14.
assert max(origins)<.05 and max(dep)<.1 and max(free)<.5 and max(centres)<.05
print('Flight passed',len(landing),max(origins),max(dep),max(free))



