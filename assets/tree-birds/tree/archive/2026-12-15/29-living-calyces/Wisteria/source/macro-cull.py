"""Cull distant out-of-field florets from the transient close-film copy.
This does not change the editable, full-plant views, geometry in the portrait,
or contours within the heavily padded optical field. The stem and each
native in-field petal and new calyx are rendered as normal. Off-field bounce
from culled flowers is not claimed to match the full assembly pixel-for-pixel.
"""
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as uv

def macro_cull(s,plant,shots):
    if not all(cam in (83,84) for cam,_,_,_,_ in shots):
        return set()
    if max(b for _,_,b,_,_ in shots)<685:
        return set()
    old=s.frame_current;cam0=s.camera
    byaxis={}
    for o in plant.all_objects:
        if o.type=='MESH' and 'Floret' in o and o.parent:
            byaxis.setdefault(o.parent,[]).append(o)
    keep=set()
    pad=.078  # meters around old axis, more than any petal length in this scene
    margin=1.55 # additionally keep large off-camera zones for depth of field
    def hits(e,c):
        if e.hide_render:return False
        lo=[min(p[i]for p in e.bound_box)-pad for i in range(3)]
        hi=[max(p[i]for p in e.bound_box)+pad for i in range(3)]
        coords=[uv(s,c,e.matrix_world@V((x,y,z)))for x in (lo[0],hi[0])for y in (lo[1],hi[1])for z in (lo[2],hi[2])]
        ks=[p for p in coords if p.z>c.data.clip_start]
        if not ks:return False
        if len(ks)<8:return True
        return (max(a.x for a in ks)>=-margin and min(a.x for a in ks)<=1.+margin
             and max(a.y for a in ks)>=-margin and min(a.y for a in ks)<=1.+margin)
    for lens,a,b,step,_ in shots:
        c=next(o for o in s.objects if o.type=='CAMERA'and o.name.startswith(str(lens)+' ·'))
        s.camera=c
        for f in range(a,b+1,step):
            s.frame_set(f);d=bpy.context.evaluated_depsgraph_get()
            keep.update(o for o in byaxis if hits(o.evaluated_get(d),c))
    assert keep and any('arm2.side2.shoot1__n6__raceme__9' in o.name for o in keep)
    s.camera=cam0;s.frame_set(old)
    removed={o for k,v in byaxis.items() if k not in keep for o in v}
    print('Transient macro lens, padded camera rays retain',len(keep),'of',len(byaxis),'racemes and omit only',len(removed),'off-field florets',flush=True)
    return removed
