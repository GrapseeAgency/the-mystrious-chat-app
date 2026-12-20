"""Read only; single native open, zero frame_set / geometry / render / save.
Measures authored visibility/actions of actual fruit/leaf objects before any
plant edit. Names seed search, not proof a poetic camera proves plant anatomy.
"""
import argparse,hashlib,json,statistics,re
from pathlib import Path
import bpy
REF="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
SPRING=((665,765),(1017,1092))
FRUIT=re.compile(r'pod|fruit|seed|valve|testa|ovary|seam|saya|mame',re.I)
LEAF=re.compile(r'__leaf__|lamina|leaflet|pinna',re.I)
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def fc(o):
    a=o.animation_data.action if o.animation_data else None
    if a is None:return []
    return list(a.fcurves)
def morph(o):
    key=o.data.shape_keys if o.type=='MESH' and o.data else None
    return (list(key.key_blocks.keys()),fc(key)) if key else ([],[])
def support(o, f):
    for x in (o,o.parent,o.parent.parent if o.parent else None):
        if x is None:continue
        h=next((c for c in fc(x) if c.data_path=='hide_render'),None)
        if h is not None and h.evaluate(f)>.5:return False
        if h is None and x.hide_render:return False
    return True
def inventory(s):
    markers=[[m.name,m.frame,m.camera.name if m.camera else None] for m in sorted(s.timeline_markers,key=lambda x:x.frame)]
    fruit=[o for o in s.objects if FRUIT.search(o.name) and o.type in ('MESH','CURVE')]
    foliage=[o for o in s.objects if LEAF.search(o.name) and o.type=='MESH' and not FRUIT.search(o.name)]
    exact_fruit=[]
    for o in sorted(fruit,key=lambda o:o.name):
        keys, morph_actions=morph(o)
        shows=[c for c in fc(o) if c.data_path in ('hide_render','hide_viewport')]
        props=sorted((str(k),str(o[k])[:120]) for k in o.keys() if k!='_RNA_UI')
        exact_fruit.append({'name':o.name,'mesh':o.data.name,'parent':o.parent.name if o.parent else None,
              'shape_keys':keys,'shape_keys_animated':[c.data_path for c in morph_actions],
              'object_properties':props, 'visibility_key_values':{c.data_path:[[float(p.co[0]),float(p.co[1])] for p in c.keyframe_points] for c in shows}})
    counts={}
    # These are monthly-stage scouting anchors of the old compressed artist timeline,
    # not inferred dates. Candidate cameras/markers are reported separately.
    for f in (320,527,622,665,711,726,752,765,810,884,936,978,1016,1050,1084):
        selected=[o.name for o in fruit if support(o,f)]
        counts[f]={'authored_view_candidates':len(selected),'candidate_names':selected,'support_filtered_leaf_name_matches':sum(support(o,f) for o in foliage)}
    return {'name':s.name,'range':[s.frame_start,s.frame_end],'camera_markers':markers,
       'fruit_like_candidate_names_count':len(fruit),'leaf_like_mesh_names_count':len(foliage),
       'fruit_like_candidate_inventory':exact_fruit,'raw_action_visibility_estimate_not_evaluated_geometry':counts}
def run():
    path=Path(bpy.data.filepath); assert bpy.app.version==(4,3,2) and digest(path)==REF
    p=argparse.ArgumentParser();p.add_argument('out',type=Path)
    import sys
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    target=bpy.data.scenes['Ochiba • Japanese wisteria']
    check=inventory(target)
    assert digest(path)==REF
    with args.out.open('x') as f:json.dump({'source_sha256':REF,'no_master_edits':True,'no_render_or_frame_eval':True,
       'phenology_reference':'https://www.missouribotanicalgarden.org/PlantFinder/PlantFinderDetails.aspx?taxonid=368417',
       'scoped_policy':'Raw visible keys not actual evaluated visibility; follow with three same-seat native stage poses only when a concrete gap exists. Do not add generic pods or claim all should persist.',
       'scene':check},f,indent=2,ensure_ascii=False,allow_nan=False)
    print('WISTERIA_NATIVE_POD_INVENTORY',len(check['fruit_like_candidate_inventory']),len(check['raw_action_visibility_estimate_not_evaluated_geometry']),flush=True)
if __name__=='__main__':run()
