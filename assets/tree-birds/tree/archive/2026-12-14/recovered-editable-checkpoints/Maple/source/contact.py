"""Test a few individual handovers at subframes, then check their final skids.
The measured point is the petiole, not every moving vertex in the lamina.
"""
from pathlib import Path
import bpy,sys,hashlib,json,numpy as np
from math import floor
from mathutils import Vector as V
here=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(here))
from shelter import read
D=bpy.data;s=bpy.context.scene
g=bpy.context.evaluated_depsgraph_get()
field=D.objects['Acer | cohort stations 4']
p=read(field,'wr_touch');d=read(field,'wr_slide')
start=2469.+read(field,'abscission');contact=start+read(field,'float_days')
ages=read(field,'wr_age_limit');variant=read(field,'variant').astype(int)
span=read(field,'chord_m')
fans=sorted(D.collections['21 | In the litter · nineteen folded fans'].objects,key=lambda o:o['variant_id'])
def observe(t,point,wanted):
    s.frame_set(floor(t),subframe=t-floor(t))
    aim=V(point);obs=[];within=0
    for ob in g.object_instances:
        if not ob.is_instance or not ob.parent or ob.parent.original!=field:continue
        nm=ob.object.name
        if not nm.startswith(('Leaf ·','Windrow ·')):continue
        m=ob.matrix_world
        dist=(m.translation-aim).length
        if dist<.00025:within+=1
        if nm==wanted and dist<.005:
            obs.append((dist,m.copy()))
    assert obs and within==1,(t,point,wanted,len(obs),within)
    closest,pose=min(obs,key=lambda x:x[0])
    return pose,dict(frame=t,origin=pose.translation[:],target_error_mm=closest*1000.,matches_in_quarter_mm=within,object=wanted)
records=[]
for location in ((.32,-.624),(-.414,-.372),(.645,-.251)):
    dist=np.linalg.norm(p[:,:2]-np.asarray(location),axis=1)
    score=dist-.82*span+(ages<40.)*30.+(p[:,2]<.02)*30.
    i=int(np.argmin(score));t=float(contact[i]);f= fans[variant[i]]
    pre,before=observe(t-.0125,p[i],f['from_lamina'])
    post,after=observe(t+.0125,p[i],f.name)
    end,rest=observe(t+2.25,p[i]+d[i],f.name)
    diff=(post.translation-pre.translation).length*1000.
    ang=pre.to_quaternion().rotation_difference(post.to_quaternion()).angle
    variation=max(abs(v.col[0].xyz.length-float(span[i]))for v in (pre,post,end))
    travel=(end.translation-post.translation).length*1000.
    memo=dict(station=i,variant=int(variant[i]),source=field.name,release=float(start[i]),touch=t,
        span_mm=float(span[i]*1000.),origin_gap_mm=diff,roll_radians=ang,max_chord_error_mm=variation*1000.,
        skid_mm=travel,before=before,after=after,stop=rest)
    print('TOUCH',i,round(diff,5),round(ang,6),round(variation*1000.,5),round(travel,3),flush=True)
    assert diff<.1 and variation<.000001 and rest['target_error_mm']<.015
    records.append(memo)
p=Path(sys.argv[-1])
data=dict(master=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),contacts=records,scope='Three sampled petiole centres 0.0125 frames either side of the scheduled contact, plus their final points after a skid. Mesh folding is not constrained by this check.')
(p/'contacts.json').write_text(json.dumps(data,indent=2,ensure_ascii=False))
print('PASS CONTACTS',len(records),flush=True)
